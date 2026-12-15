// BetGO — pruebas de la verificación SMS (Textbelt): código fijo, cuota diaria real y simulación.
import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import { startTestServer } from '../testutil.js';
import { normalizePhone, verificarCodigo, codigoPrueba, telefonoPrueba } from '../sms.js';

let ctx;
const realFetch = globalThis.fetch;

function mockTextbelt(payload, { ok = true } = {}) {
  globalThis.fetch = async (url, opts) => {
    if (String(url).includes('textbelt.com')) {
      return { ok, status: ok ? 200 : 502, json: async () => payload };
    }
    return realFetch(url, opts);
  };
}

before(async () => {
  ctx = await startTestServer();
});

after(async () => {
  globalThis.fetch = realFetch;
  await ctx.close();
});

test('sms: normalizePhone acepta 10 dígitos mexicanos e internacional', () => {
  assert.equal(normalizePhone('2711732174'), '+522711732174');
  assert.equal(normalizePhone('+52 271 173 2174'), '+522711732174');
  assert.equal(normalizePhone('27117'), null);
  assert.equal(normalizePhone('abc'), null);
});

test('sms: el código de prueba es fijo y verifica', () => {
  assert.equal(codigoPrueba(), '482910');
  assert.ok(verificarCodigo('482910'));
  assert.ok(!verificarCodigo('000000'));
});

test('sms: primer envío del día es real; los siguientes se simulan', async () => {
  mockTextbelt({ success: true, textId: 'test-1' });
  const r1 = await ctx.req('/auth/sms/send', { method: 'POST', body: { telefono: telefonoPrueba() } });
  assert.equal(r1.status, 200);
  assert.equal(r1.data.envio, 'real');
  assert.equal(r1.data.telefono_normalizado, '+522711732174');
  assert.equal(r1.data.codigo_prueba, '482910');

  const r2 = await ctx.req('/auth/sms/send', { method: 'POST', body: { telefono: telefonoPrueba() } });
  assert.equal(r2.status, 200);
  assert.equal(r2.data.envio, 'simulado');
  assert.equal(r2.data.motivo, 'cuota_diaria');
});

test('sms: si el proveedor no envía, se simula sin romper el flujo', async () => {
  // Nuevo servidor = nueva base = nueva cuota diaria; el proveedor responde que no hay saldo.
  const ctx2 = await startTestServer();
  try {
    mockTextbelt({ success: false, error: 'Quota exceeded' }, { ok: true });
    const r = await ctx2.req('/auth/sms/send', { method: 'POST', body: { telefono: '2711732174' } });
    assert.equal(r.status, 200);
    assert.equal(r.data.envio, 'simulado');
    assert.ok(String(r.data.motivo).length > 0);
    assert.equal(r.data.codigo_prueba, '482910');
  } finally {
    await ctx2.close();
    mockTextbelt({ success: true });
  }
});

test('sms: verify acepta el código fijo y rechaza otros', async () => {
  const ok = await ctx.req('/auth/sms/verify', { method: 'POST', body: { codigo: '482910' } });
  assert.equal(ok.status, 200);
  assert.equal(ok.data.ok, true);
  const bad = await ctx.req('/auth/sms/verify', { method: 'POST', body: { codigo: '111111' } });
  assert.equal(bad.status, 400);
});

test('sms: registro con teléfono exige código correcto', async () => {
  const email = `sms-${Date.now()}@betgo.test`;
  const bad = await ctx.req('/auth/register', {
    method: 'POST',
    body: { nombre: 'SMS Test', email, password: 'Password123!', telefono: '2711732174', codigo_sms: '000000' },
  });
  assert.equal(bad.status, 400);

  const ok = await ctx.req('/auth/register', {
    method: 'POST',
    body: { nombre: 'SMS Test', email, password: 'Password123!', telefono: '2711732174', codigo_sms: '482910' },
  });
  assert.equal(ok.status, 201);
  assert.equal(ok.data.user.email, email);
});

test('sms: registro sin teléfono sigue funcionando (compatibilidad)', async () => {
  const reg = await ctx.register();
  assert.equal(reg.status, 201);
});

test('sms: recuperar contraseña con código y renovar sesión', async () => {
  const email = `rec-${Date.now()}@betgo.test`;
  await ctx.register({ email, password: 'Password123!' });

  const badCode = await ctx.req('/auth/recover', {
    method: 'POST',
    body: { email, telefono: '2711732174', codigo_sms: '999999', password_nueva: 'NuevaClave123!' },
  });
  assert.equal(badCode.status, 400);

  const unknown = await ctx.req('/auth/recover', {
    method: 'POST',
    body: { email: 'nadie@betgo.test', telefono: '2711732174', codigo_sms: '482910', password_nueva: 'NuevaClave123!' },
  });
  assert.equal(unknown.status, 404);

  const ok = await ctx.req('/auth/recover', {
    method: 'POST',
    body: { email, telefono: '2711732174', codigo_sms: '482910', password_nueva: 'NuevaClave123!' },
  });
  assert.equal(ok.status, 200);
  assert.equal(ok.data.ok, true);

  const loginNew = await ctx.login(email, 'NuevaClave123!');
  assert.equal(loginNew.status, 200);
  const loginOld = await ctx.login(email, 'Password123!');
  assert.equal(loginOld.status, 401);
});
