// BetGO — pruebas de la pasarela /api/ai/* (auth, validación, proxy y degradación).
import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { startTestServer } from '../testutil.js';

let ctx;
let mockServer;
let mockUrl;
let lastRequest = null;

async function nuevoUsuario() {
  const reg = await ctx.register();
  return { token: reg.data.token, id: reg.data.user.id, email: reg.email };
}

async function nuevoEditor() {
  const email = `editor-${Date.now()}-${Math.random().toString(36).slice(2, 6)}@betgo.test`;
  await ctx.register({ email, password: 'Password123!' });
  ctx.db.prepare("UPDATE usuarios SET rol = 'editor' WHERE email = ?").run(email);
  const { data } = await ctx.login(email, 'Password123!');
  return { token: data.token, id: data.user.id };
}


const MOCK = {
  health: { status: 'ok', model_loaded: true, model_version: 'test-1', llm_provider: 'recuperacion_local', dataset_version: 'test' },
  analyze: {
    probabilidades: { local: 0.48, empate: 0.27, visitante: 0.25 },
    datos_suficientes: true,
    variables_influyentes: [
      { variable: 'forma_puntos_5', peso: 0.31, lectura: 'La forma reciente favorece al local' },
    ],
    comparativa_cuota: { prob_implicita: 0.465, prob_modelo: 0.48, margen_pct: 5.1, valor_esperado_bg: 1.2, lectura: 'Ligero valor educativo a favor del local' },
    explicacion: 'El modelo pondera forma reciente y promedios de goles.',
    advertencia: 'Estimación educativa; no garantiza resultados.',
    modelo_version: 'test-1',
  },
  assistant: {
    respuesta: 'La probabilidad implícita es 1 / cuota (fuente: lección de prueba).',
    fuentes: [{ tipo: 'leccion', id: 1, titulo: 'Probabilidad implícita' }],
    proveedor: 'recuperacion_local',
  },
  recommendations: {
    temas_debiles: [{ tema: 'Probabilidad', tasa_acierto: 0.5, intentos: 4 }],
    recomendaciones: [{ tipo: 'leccion', id: 2, titulo: 'Probabilidad implícita', razon: 'Fallaste 2 de 4 en este tema' }],
    explicacion: 'Conviene reforzar probabilidad antes de avanzar.',
  },
  predict: {
    probabilidades: { local: 0.4, empate: 0.3, visitante: 0.3 },
    datos_suficientes: true,
    variables_influyentes: [{ variable: 'rating_elo', peso: 0.4, lectura: 'El rating favorece al local' }],
    comparativa_cuota: { prob_implicita: null, prob_modelo: 0.4, margen_pct: null, valor_esperado_bg: null, lectura: 'Sin cuota publicada' },
    explicacion: 'Predicción directa para pruebas.',
    advertencia: 'Estimación educativa; no garantiza resultados.',
    modelo_version: 'test-1',
  },
  status: {
    status: 'ok',
    model_loaded: true,
    model_version: 'test-1',
    dataset_version: 'test',
    llm_provider: 'recuperacion_local',
    ganador: 'logistic_regression',
    metricas: { accuracy: 0.4875, f1_macro: 0.4775, roc_auc_ovr_macro: 0.6701, log_loss: 1.0122, precision_macro: 0.48, recall_macro: 0.48 },
    comparativa_modelos: [{ modelo: 'logistic_regression', f1_macro: 0.4775, accuracy: 0.4875, roc_auc_ovr_macro: 0.6701, cv_f1_macro_mean: 0.4799 }],
    datasets: [{ archivo: 'dataset_partidos.csv', filas: 6000, columnas: 15, fuente: 'sintetico' }],
    conversacion: { intents: 9, ejemplos: 40, variantes: 30 },
    entrenamiento: { fecha: '2026-12-15T00:00:00Z', features: ['rating_elo'], clases: { local: 0.34 } },
    advertencia: 'Uso educativo.',
  },
};

before(async () => {
  ctx = await startTestServer();
  process.env.AI_SERVICE_TOKEN = 'test-ai-token';
  mockServer = http.createServer((req, res) => {
    let body = '';
    req.on('data', (c) => { body += c; });
    req.on('end', () => {
      lastRequest = {
        path: req.url,
        method: req.method,
        token: req.headers['x-ai-service-token'] || null,
        body: body ? JSON.parse(body) : null,
      };
      res.setHeader('Content-Type', 'application/json');
      if (req.url === '/health') return res.end(JSON.stringify(MOCK.health));
      if (req.url === '/ai/status') return res.end(JSON.stringify(MOCK.status));
      if (req.url === '/ml/analyze-scenario') return res.end(JSON.stringify(MOCK.analyze));
      if (req.url === '/assistant') return res.end(JSON.stringify(MOCK.assistant));
      if (req.url === '/recommendations') return res.end(JSON.stringify(MOCK.recommendations));
      if (req.url === '/ml/predict') return res.end(JSON.stringify(MOCK.predict));
      res.statusCode = 404;
      res.end(JSON.stringify({ detail: 'no encontrado' }));
    });
  });
  await new Promise((r) => mockServer.listen(0, r));
  mockUrl = `http://127.0.0.1:${mockServer.address().port}`;
  process.env.AI_SERVICE_URL = mockUrl;
});

after(async () => {
  await ctx.close();
  await new Promise((r) => mockServer.close(r));
});

test('ai: sin token de usuario devuelve 401', async () => {
  const r = await ctx.req('/ai/health');
  assert.equal(r.status, 401);
});

test('ai: health hace proxy con el secreto interno', async () => {
  const { token } = await nuevoUsuario();
  const r = await ctx.req('/ai/health', { token });
  assert.equal(r.status, 200);
  assert.equal(r.data.status, 'ok');
  assert.equal(r.data.model_loaded, true);
  assert.equal(lastRequest.token, 'test-ai-token');
});

test('ai: analyze-scenario valida el enum de resultado (400)', async () => {
  const { token } = await nuevoUsuario();
  const r = await ctx.req('/ai/analyze-scenario', {
    method: 'POST',
    token,
    body: { partido_id: 1, resultado_elegido: 'victoria' },
  });
  assert.equal(r.status, 400);
});

test('ai: analyze-scenario requiere partido o equipos (400)', async () => {
  const { token } = await nuevoUsuario();
  const r = await ctx.req('/ai/analyze-scenario', { method: 'POST', token, body: {} });
  assert.equal(r.status, 400);
});

test('ai: analyze-scenario enriquece el partido desde la BD y devuelve el análisis', async () => {
  const { token } = await nuevoUsuario();
  const info = ctx.db
    .prepare(`INSERT INTO partidos (liga, equipo_local, equipo_visit, fecha, estado, cuota_local, cuota_empate, cuota_visit)
              VALUES ('LaLiga', 'Real Madrid', 'Barcelona', '2027-01-10 20:00', 'programado', 2.1, 3.3, 3.4)`)
    .run();
  const r = await ctx.req('/ai/analyze-scenario', {
    method: 'POST',
    token,
    body: { partido_id: info.lastInsertRowid, resultado_elegido: 'local', stake: 50 },
  });
  assert.equal(r.status, 200);
  assert.equal(r.data.datos_suficientes, true);
  assert.ok(Math.abs(r.data.probabilidades.local + r.data.probabilidades.empate + r.data.probabilidades.visitante - 1) < 0.01);
  assert.ok(r.data.variables_influyentes.length >= 1);
  assert.ok(r.data.advertencia.length > 0);
  assert.equal(lastRequest.body.equipo_local, 'Real Madrid');
  assert.equal(lastRequest.body.cuota_local, 2.1);
});

test('ai: analyze-scenario con partido inexistente devuelve 404', async () => {
  const { token } = await nuevoUsuario();
  const r = await ctx.req('/ai/analyze-scenario', { method: 'POST', token, body: { partido_id: 999999 } });
  assert.equal(r.status, 404);
});

test('ai: assistant rechaza mensaje vacío (400)', async () => {
  const { token } = await nuevoUsuario();
  const r = await ctx.req('/ai/assistant', { method: 'POST', token, body: { mensaje: '' } });
  assert.equal(r.status, 400);
});

test('ai: assistant devuelve respuesta con fuentes y proveedor', async () => {
  const { token } = await nuevoUsuario();
  const r = await ctx.req('/ai/assistant', {
    method: 'POST',
    token,
    body: { mensaje: '¿Qué es la probabilidad implícita?', historial: [{ rol: 'usuario', texto: 'Hola' }] },
  });
  assert.equal(r.status, 200);
  assert.ok(r.data.respuesta.length > 0);
  assert.ok(Array.isArray(r.data.fuentes));
  assert.ok(['llm', 'recuperacion_local'].includes(r.data.proveedor));
  assert.ok(Number.isInteger(lastRequest.body.usuario_id) && lastRequest.body.usuario_id > 0);
});

test('ai: recommendations usa el usuario autenticado', async () => {
  const { token } = await nuevoUsuario();
  const r = await ctx.req('/ai/recommendations', { token });
  assert.equal(r.status, 200);
  assert.ok(Array.isArray(r.data.temas_debiles));
  assert.ok(Array.isArray(r.data.recomendaciones));
  if (r.data.recomendaciones.length) {
    assert.ok(r.data.recomendaciones[0].razon.length > 0);
  }
});

test('ai: predict prohído a un usuario normal (403)', async () => {
  const { token } = await nuevoUsuario();
  const r = await ctx.req('/ai/predict', {
    method: 'POST',
    token,
    body: { features: { forma_puntos_5: 6, rating_elo: 1500 } },
  });
  assert.equal(r.status, 403);
});

test('ai: predict acepta al editor y valida features', async () => {
  const { token: editorToken } = await nuevoEditor();
  const ok = await ctx.req('/ai/predict', {
    method: 'POST',
    token: editorToken,
    body: { features: { forma_puntos_5: 6, rating_elo: 1500, liga: 'LaLiga' } },
  });
  assert.equal(ok.status, 200);
  assert.equal(ok.data.model_loaded ?? true, true);
  const bad = await ctx.req('/ai/predict', {
    method: 'POST',
    token: editorToken,
    body: { features: { 'x;drop': 1 } },
  });
  assert.equal(bad.status, 400);
});

test('ai: sin servicio de IA responde 503', async () => {
  const { token } = await nuevoUsuario();
  process.env.AI_SERVICE_URL = 'http://127.0.0.1:1';
  try {
    const r = await ctx.req('/ai/health', { token });
    assert.equal(r.status, 503);
    assert.ok(r.data.error.includes('IA'));
  } finally {
    process.env.AI_SERVICE_URL = mockUrl;
  }
});

test('ai: status exige rol de gesti�n (403 para usuario normal)', async () => {
  const { token } = await nuevoUsuario();
  const r = await ctx.req('/ai/status', { token });
  assert.equal(r.status, 403);
});

test('ai: status devuelve modelo, metricas y uso de la plataforma', async () => {
  const { token } = await nuevoEditor();
  const r = await ctx.req('/ai/status', { token });
  assert.equal(r.status, 200);
  assert.equal(r.data.model_loaded, true);
  assert.ok(Number.isFinite(r.data.metricas?.f1_macro));
  assert.ok(Array.isArray(r.data.datasets));
  assert.ok(Number.isInteger(r.data.uso?.interacciones_chat));
  assert.ok(Number.isInteger(r.data.uso?.partidos_cache));
});

test('ai: recommendations acepta usuario_id para administradores', async () => {
  const { token: editorToken } = await nuevoEditor();
  const target = await nuevoUsuario();
  const r = await ctx.req(`/ai/recommendations?usuario_id=${target.id}`, { token: editorToken });
  assert.equal(r.status, 200);
  assert.equal(lastRequest.body.usuario_id, target.id);

  // Un usuario normal no puede analizar a otros: se usa su propio id.
  const { token: userToken, id: ownId } = await nuevoUsuario();
  const r2 = await ctx.req(`/ai/recommendations?usuario_id=${target.id}`, { token: userToken });
  assert.equal(r2.status, 200);
  assert.equal(lastRequest.body.usuario_id, ownId);
});
