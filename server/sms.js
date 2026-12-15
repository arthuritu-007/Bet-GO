// BetGO — verificación por SMS (Textbelt) para registro y recuperación de contraseña.
//
// Reglas del sistema de pruebas:
//   - Código de verificación FIJO (SMS_FIXED_CODE, por defecto 482910): es el mismo
//     para registro, recuperación y futuros registros, porque la integración es
//     educativa/de pruebas.
//   - El número de prueba por defecto es 2711732174 (precargado en el formulario).
//   - Se envía UN SMS real por día como máximo (cuota global del día). Textbelt
//     gratuito permite 1 envío/día con key=textbelt; pasado ese envío, el sistema
//     SIMULA el envío y lo declara en la respuesta (nunca finje un SMS real).
//
// Credenciales: SMS_API_KEY en variables de entorno o en el archivo local
// server/sms.env (NO se sube al repositorio). La clave nunca se expone al cliente.
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

// Carga simple de server/sms.env (KEY=VALUE por línea) sin dependencias.
try {
  const envPath = join(dirname(fileURLToPath(import.meta.url)), 'sms.env');
  if (existsSync(envPath)) {
    for (const line of readFileSync(envPath, 'utf-8').split(/\r?\n/)) {
      const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/);
      if (m && process.env[m[1]] === undefined) process.env[m[1]] = m[2];
    }
  }
} catch {
  // Sin archivo local: se usan las variables de entorno o la clave gratuita.
}

const FIXED_CODE = process.env.SMS_FIXED_CODE || '482910';
const DEFAULT_PHONE = process.env.SMS_TEST_PHONE || '2711732174';
const SMS_API_KEY = process.env.SMS_API_KEY || 'textbelt';
const TEXTBELT_URL = 'https://textbelt.com/text';
const CONFIG_LAST_SEND = 'sms_ultimo_envio_real';
const CONFIG_TOTAL_SENDS = 'sms_total_envios_reales';

/** Normaliza a formato internacional E.164: acepta "+52..." o 10 dígitos (México). */
export function normalizePhone(input) {
  const raw = String(input ?? '').trim();
  const digits = raw.replace(/[^\d+]/g, '');
  if (digits.startsWith('+')) {
    const body = digits.slice(1).replace(/\D/g, '');
    if (body.length < 8 || body.length > 15) return null;
    return `+${body}`;
  }
  const only = digits.replace(/\D/g, '');
  if (only.length === 10) return `+52${only}`;
  if (only.length >= 8 && only.length <= 15) return `+${only}`;
  return null;
}

export function codigoPrueba() {
  return FIXED_CODE;
}

export function telefonoPrueba() {
  return DEFAULT_PHONE;
}

/** ¿Ya hubo un envío real hoy (UTC)? */
function yaSeEnvioHoy(db) {
  const row = db.prepare('SELECT valor FROM configuracion WHERE clave = ?').get(CONFIG_LAST_SEND);
  if (!row?.valor) return false;
  const ultimo = new Date(row.valor);
  if (Number.isNaN(ultimo.getTime())) return false;
  const hoy = new Date().toISOString().slice(0, 10);
  return ultimo.toISOString().slice(0, 10) === hoy;
}

function registrarEnvioReal(db, telefono) {
  const now = new Date().toISOString();
  db.prepare(
    'INSERT INTO configuracion (clave, valor) VALUES (?, ?) ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor',
  ).run(CONFIG_LAST_SEND, now);
  const row = db.prepare('SELECT valor FROM configuracion WHERE clave = ?').get(CONFIG_TOTAL_SENDS);
  const total = row ? Number(row.valor) || 0 : 0;
  db.prepare(
    'INSERT INTO configuracion (clave, valor) VALUES (?, ?) ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor',
  ).run(CONFIG_TOTAL_SENDS, String(total + 1));
  return { total: total + 1 };
}

/**
 * Envía (o simula) el código de verificación por SMS.
 * Devuelve siempre {envio, telefono_normalizado, codigo_prueba, detalle}.
 *  - envio='real'     → Textbelt confirmó el envío.
 *  - envio='simulado' → cuota diaria ya usada, error de red o cuota agotada en Textbelt.
 * Nunca lanza: el flujo de autenticación no debe fallar por el SMS.
 */
export async function enviarCodigoSms(db, telefono, { fetchImpl = fetch } = {}) {
  const tel = normalizePhone(telefono);
  if (!tel) {
    return { ok: false, error: 'Teléfono inválido: usa 10 dígitos (México) o formato internacional +52…' };
  }

  if (yaSeEnvioHoy(db)) {
    return {
      ok: true,
      envio: 'simulado',
      motivo: 'cuota_diaria',
      telefono_normalizado: tel,
      codigo_prueba: FIXED_CODE,
      detalle: 'El envío real de hoy ya se utilizó (1 SMS real al día). Código simulado para pruebas.',
    };
  }

  const mensaje = `Tu código BetGO es: ${FIXED_CODE}`;
  try {
    const body = new URLSearchParams({ phone: tel, message: mensaje, key: SMS_API_KEY });
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 12000);
    let res;
    try {
      res = await fetchImpl(TEXTBELT_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: body.toString(),
        signal: ctrl.signal,
      });
    } finally {
      clearTimeout(timer);
    }
    const data = await res.json().catch(() => ({}));
    if (res.ok && data.success) {
      const { total } = registrarEnvioReal(db, tel);
      return {
        ok: true,
        envio: 'real',
        telefono_normalizado: tel,
        codigo_prueba: FIXED_CODE,
        detalle: `SMS enviado de verdad a ${tel} (envíos reales totales: ${total}).`,
      };
    }
    return {
      ok: true,
      envio: 'simulado',
      motivo: data.error ? String(data.error) : `http_${res.status}`,
      telefono_normalizado: tel,
      codigo_prueba: FIXED_CODE,
      detalle: 'No se pudo enviar el SMS real (cuota agotada o proveedor). Código simulado para pruebas.',
    };
  } catch {
    return {
      ok: true,
      envio: 'simulado',
      motivo: 'error_red',
      telefono_normalizado: tel,
      codigo_prueba: FIXED_CODE,
      detalle: 'Sin conexión con el proveedor SMS. Código simulado para pruebas.',
    };
  }
}

/** Comprueba el código de verificación (fijo en esta integración de pruebas). */
export function verificarCodigo(codigo) {
  return String(codigo ?? '').trim() === FIXED_CODE;
}
