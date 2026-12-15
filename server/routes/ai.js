// BetGO — pasarela autenticada hacia el servicio de IA (ai/, FastAPI :8001).
// Valida entradas, protege credenciales y degrada a 503 si el servicio no responde.
import { Router } from 'express';
import { authRequired, requireRole } from '../auth.js';
import {
  HttpError, reqString, optString, optInt, optNumber, optEnum, reqEnum, queryInt,
} from '../validate.js';

const AI_URL = () => (process.env.AI_SERVICE_URL || 'http://127.0.0.1:8001').replace(/\/$/, '');
const AI_TOKEN = () => process.env.AI_SERVICE_TOKEN || 'betgo-ai-dev-token';
const TIMEOUT_MS = 20000;

async function callAi(path, { method = 'POST', body } = {}) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), TIMEOUT_MS);
  let res;
  try {
    res = await fetch(`${AI_URL()}${path}`, {
      method,
      headers: {
        'Content-Type': 'application/json',
        'X-AI-Service-Token': AI_TOKEN(),
      },
      body: body !== undefined ? JSON.stringify(body) : undefined,
      signal: ctrl.signal,
    });
  } catch {
    throw new HttpError(503, 'El servicio de IA no está disponible; inténtalo más tarde');
  } finally {
    clearTimeout(timer);
  }
  const data = await res.json().catch(() => ({}));
  if (res.status === 401) throw new HttpError(503, 'El servicio de IA rechazó la comunicación interna');
  if (!res.ok) {
    const msg = typeof data.detail === 'string' ? data.detail : data.detail?.[0]?.msg || data.error || 'El servicio de IA rechazó la solicitud';
    throw new HttpError(res.status === 422 ? 400 : res.status, msg);
  }
  return data;
}

const CATEGORICAL_FEATURES = new Set(['liga'])

function featuresFromBody(raw) {
  if (raw === undefined || raw === null) return null
  if (typeof raw !== 'object' || Array.isArray(raw)) {
    throw new HttpError(400, 'features debe ser un objeto con variables numéricas')
  }
  const out = {}
  for (const [k, v] of Object.entries(raw)) {
    if (!/^[a-z_][a-z0-9_]{0,40}$/i.test(k)) throw new HttpError(400, `Nombre de feature inválido: ${k}`)
    if (CATEGORICAL_FEATURES.has(k)) {
      if (typeof v !== 'string' || v.length > 40) throw new HttpError(400, `Valor inválido en feature ${k}`)
      out[k] = v
      continue
    }
    const n = Number(v)
    if (!Number.isFinite(n)) throw new HttpError(400, `Valor no numérico en feature ${k}`)
    out[k] = n
  }
  return out
}

export default function aiRoutes() {
  const router = Router();

  // GET /ai/health — estado del servicio de IA y del modelo cargado
  router.get('/ai/health', authRequired, async (req, res, next) => {
    try {
      const data = await callAi('/health', { method: 'GET' });
      res.json(data);
    } catch (err) {
      next(err);
    }
  });

  // GET /ai/status — diagnóstico completo del módulo (panel de administración):
  // modelo, métricas reales, datasets y uso real de la plataforma.
  router.get('/ai/status', authRequired, requireRole('admin', 'editor'), async (req, res, next) => {
    try {
      const data = await callAi('/ai/status', { method: 'GET' });
      const db = req.app.locals.db;
      const count = (sql) => db.prepare(sql).get().n;
      data.uso = {
        interacciones_chat: count('SELECT COUNT(*) AS n FROM chatbot_sesiones'),
        usuarios: count("SELECT COUNT(*) AS n FROM usuarios WHERE estado = 'activo'"),
        lecciones: count('SELECT COUNT(*) AS n FROM lecciones'),
        preguntas: count('SELECT COUNT(*) AS n FROM preguntas'),
        partidos_cache: count('SELECT COUNT(*) AS n FROM partidos'),
        simulaciones: count('SELECT COUNT(*) AS n FROM simulaciones'),
        respuestas_quiz: count('SELECT COUNT(*) AS n FROM respuestas_usuario'),
      };
      res.json(data);
    } catch (err) {
      next(err);
    }
  });

  // POST /ai/analyze-scenario — análisis educativo de un escenario del simulador
  router.post('/ai/analyze-scenario', authRequired, async (req, res, next) => {
    try {
      const partidoId = optInt(req.body, 'partido_id', { min: 1 });
      const resultado = optEnum(req.body, 'resultado_elegido', ['local', 'empate', 'visitante']);
      const stake = optNumber(req.body, 'stake', { min: 10, max: 500 });

      let payload = {
        partido_id: partidoId ?? null,
        resultado_elegido: resultado ?? null,
        stake: stake ?? null,
        features: featuresFromBody(req.body.features),
        equipo_local: req.body.equipo_local,
        equipo_visitante: req.body.equipo_visitante,
        liga: req.body.liga,
        cuota_local: req.body.cuota_local,
        cuota_empate: req.body.cuota_empate,
        cuota_visitante: req.body.cuota_visitante,
      };

      if (partidoId) {
        const row = req.app.locals.db
          .prepare('SELECT id, liga, equipo_local, equipo_visit, cuota_local, cuota_empate, cuota_visit, estado, estadisticas FROM partidos WHERE id = ?')
          .get(partidoId);
        if (!row) throw new HttpError(404, 'Partido no encontrado');
        payload = {
          ...payload,
          equipo_local: row.equipo_local,
          equipo_visitante: row.equipo_visit,
          liga: row.liga,
          cuota_local: row.cuota_local,
          cuota_empate: row.cuota_empate,
          cuota_visitante: row.cuota_visit,
          estado: row.estado,
          estadisticas: row.estadisticas ? JSON.parse(row.estadisticas) : null,
        };
      } else if (!req.body.equipo_local || !req.body.equipo_visitante) {
        throw new HttpError(400, 'Debes indicar partido_id o los equipos del escenario');
      }

      const data = await callAi('/ml/analyze-scenario', { body: payload });
      res.json(data);
    } catch (err) {
      next(err);
    }
  });

  // GET /ai/conversacion — dataset de conversación cargado (gestión admin)
  router.get('/ai/conversacion', authRequired, requireRole('admin', 'editor'), async (req, res, next) => {
    try {
      const data = await callAi('/conversacion', { method: 'GET' });
      res.json(data);
    } catch (err) {
      next(err);
    }
  });

  // POST /ai/conversacion — añade una entrada al dataset de conversación (persiste en CSV)
  router.post('/ai/conversacion', authRequired, requireRole('admin', 'editor'), async (req, res, next) => {
    try {
      const intent = reqString(req.body, 'intent', { min: 2, max: 40 });
      const ejemplo = reqString(req.body, 'ejemplo_usuario', { min: 1, max: 300 });
      const variante = reqString(req.body, 'variante_respuesta', { min: 1, max: 300 });
      const tono = optString(req.body, 'tono', { max: 40 }) || 'neutro';
      const data = await callAi('/conversacion', {
        body: { intent, ejemplo_usuario: ejemplo, variante_respuesta: variante, tono },
      });
      res.status(201).json(data);
    } catch (err) {
      next(err);
    }
  });

  // POST /ai/assistant — asistente educativo con fuentes del contenido real
  router.post('/ai/assistant', authRequired, async (req, res, next) => {
    try {
      const mensaje = reqString(req.body, 'mensaje', { min: 2, max: 500 });
      let historial = req.body.historial;
      if (historial !== undefined) {
        if (!Array.isArray(historial) || historial.length > 10) {
          throw new HttpError(400, 'historial debe ser una lista de máximo 10 turnos');
        }
        historial = historial.map((h) => {
          const rol = reqEnum({ rol: h?.rol }, 'rol', ['usuario', 'asistente'])
          const texto = reqString({ texto: h?.texto }, 'texto', { min: 1, max: 500 })
          return { rol, texto }
        })
      }
      const data = await callAi('/assistant', {
        body: { mensaje, historial: historial ?? [], usuario_id: req.user.id },
      });
      // Historial persistido en la tabla existente del chatbot.
      req.app.locals.db
        .prepare('INSERT INTO chatbot_sesiones (usuario_id, mensaje, respuesta) VALUES (?, ?, ?)')
        .run(req.user.id, mensaje, String(data.respuesta ?? '').slice(0, 2000));
      res.json(data);
    } catch (err) {
      next(err);
    }
  });

  // GET /ai/recommendations — recomendaciones sobre el progreso real del usuario.
  // Con ?usuario_id= (solo admin/editor) se analiza a otro usuario; si no, al propio.
  router.get('/ai/recommendations', authRequired, async (req, res, next) => {
    try {
      const requested = queryInt(req.query.usuario_id, 'usuario_id', { min: 1 })
      const isManager = req.user.rol === 'admin' || req.user.rol === 'editor'
      const usuarioId = requested && isManager ? requested : req.user.id
      const data = await callAi('/recommendations', {
        body: { usuario_id: usuarioId },
      });
      res.json(data);
    } catch (err) {
      next(err);
    }
  });

  // POST /ai/predict — predicción directa (solo edición/administración y pruebas)
  router.post('/ai/predict', authRequired, requireRole('admin', 'editor'), async (req, res, next) => {
    try {
      const features = featuresFromBody(req.body.features)
      if (!features || Object.keys(features).length === 0) {
        throw new HttpError(400, 'Debes enviar un objeto features con variables numéricas')
      }
      const data = await callAi('/ml/predict', { body: { features } });
      res.json(data);
    } catch (err) {
      next(err);
    }
  });

  return router;
}
