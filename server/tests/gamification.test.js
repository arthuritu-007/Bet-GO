// Tests de gamificación: misiones, logros, progreso y ranking.
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { startTestServer } from '../testutil.js';

let ctx;

before(async () => {
  ctx = await startTestServer();
});

after(async () => {
  await ctx.close();
});

test('reclamar misión con progreso insuficiente devuelve 409', async () => {
  const reg = await ctx.register();
  const token = reg.data.token;
  const misiones = await ctx.req('/missions', { token });
  assert.equal(misiones.status, 200);
  assert.ok(misiones.data.length > 0);
  const m = misiones.data[0];
  assert.equal(m.progreso, 0);
  assert.equal(m.reclamada, 0);

  const r = await ctx.req(`/missions/${m.id}/claim`, { method: 'POST', token });
  assert.equal(r.status, 409);
});

test('reclamar misión completa suma el XP de la misión', async () => {
  const reg = await ctx.register();
  const token = reg.data.token;
  const uid = reg.data.user.id;

  const misiones = await ctx.req('/missions', { token });
  const m = misiones.data.find((x) => x.objetivo === 1) || misiones.data[0];
  // Se simula progreso suficiente (el servidor es la fuente de verdad del XP, no del progreso).
  ctx.db.prepare(
    'INSERT INTO usuario_misiones (usuario_id, mision_id, progreso, reclamada) VALUES (?,?,?,0)',
  ).run(uid, m.id, m.objetivo);

  const antes = ctx.db.prepare('SELECT xp, nivel FROM usuarios WHERE id = ?').get(uid);
  const r = await ctx.req(`/missions/${m.id}/claim`, { method: 'POST', token });
  assert.equal(r.status, 200);
  assert.equal(r.data.xp, antes.xp + m.xp);
  assert.ok(r.data.nivel >= 1);

  // Reclamada dos veces → 409.
  const otra = await ctx.req(`/missions/${m.id}/claim`, { method: 'POST', token });
  assert.equal(otra.status, 409);
});

test('completar una lección incrementa el progreso de la misión de tipo Lección', async () => {
  const reg = await ctx.register();
  const token = reg.data.token;
  const uid = reg.data.user.id;

  const r = await ctx.req('/lessons/1/complete', { method: 'POST', token, body: { respuestas: [0, 0] } });
  assert.equal(r.status, 200);

  const misiones = await ctx.req('/missions', { token });
  const mLeccion = misiones.data.find((m) => m.tipo === 'Lección');
  assert.ok(mLeccion);
  assert.equal(mLeccion.progreso, 1);

  const row = ctx.db.prepare(
    'SELECT progreso FROM usuario_misiones WHERE usuario_id = ? AND mision_id = ?',
  ).get(uid, mLeccion.id);
  assert.equal(row.progreso, 1);
});

test('crear una simulación desbloquea el logro de primera simulación', async () => {
  const reg = await ctx.register();
  const token = reg.data.token;

  const r = await ctx.req('/simulations', {
    method: 'POST',
    token,
    body: { partido_id: 1, resultado_elegido: 'local', stake: 20, modo: 'instantanea' },
  });
  assert.equal(r.status, 201);

  const logros = await ctx.req('/achievements', { token });
  assert.equal(logros.status, 200);
  const ach7 = logros.data.find((l) => l.codigo === 'ach-7');
  assert.ok(ach7, 'el logro ach-7 debe existir');
  assert.ok(ach7.desbloqueado, 'ach-7 debe quedar desbloqueado tras la primera simulación');
});

test('GET /progress devuelve el agregado del usuario', async () => {
  const reg = await ctx.register();
  const token = reg.data.token;
  await ctx.req('/lessons/1/complete', { method: 'POST', token, body: { respuestas: [1, 1] } });

  const p = await ctx.req('/progress', { token });
  assert.equal(p.status, 200);
  assert.ok(p.data.xp > 0);
  assert.equal(p.data.nivel, 1);
  assert.ok(Array.isArray(p.data.completedLessons));
  assert.equal(p.data.completedLessons.length, 1);
  assert.ok(Array.isArray(p.data.missions));
  assert.ok(Array.isArray(p.data.achievements));
  assert.ok(Array.isArray(p.data.simulations));
  assert.ok(Array.isArray(p.data.fantasyLineups));
});

test('GET /ranking incluye la posición propia (es_yo)', async () => {
  const reg = await ctx.register();
  const token = reg.data.token;
  const r = await ctx.req('/ranking', { token });
  assert.equal(r.status, 200);
  assert.ok(Array.isArray(r.data));
  assert.ok(r.data.length > 0);
  const yo = r.data.find((u) => u.es_yo === 1);
  assert.ok(yo, 'debe incluir al usuario actual');
  assert.equal(yo.id, reg.data.user.id);
});

test('plantilla fantasy dentro de presupuesto otorga +12 XP', async () => {
  const reg = await ctx.register();
  const token = reg.data.token;
  const jugadores = await ctx.req('/fantasy/players', { token });
  assert.equal(jugadores.status, 200);
  const baratos = jugadores.data.slice().sort((a, b) => a.precio - b.precio).slice(0, 3);
  const ids = baratos.map((j) => j.id);

  const antes = ctx.db.prepare('SELECT xp FROM usuarios WHERE id = ?').get(reg.data.user.id);
  const r = await ctx.req('/fantasy/lineups', { method: 'POST', token, body: { jugador_ids: ids } });
  assert.equal(r.status, 201);
  assert.equal(r.data.xp, antes.xp + 12);
});

test('plantilla que supera el presupuesto devuelve 400', async () => {
  const reg = await ctx.register();
  const token = reg.data.token;
  const jugadores = await ctx.req('/fantasy/players', { token });
  const caros = jugadores.data.slice().sort((a, b) => b.precio - a.precio).slice(0, 8);
  const coste = caros.reduce((acc, j) => acc + j.precio, 0);
  if (coste <= 60) {
    // Con el seed actual 8 caros superan 60M; si no, se fuerza con el máximo.
    assert.ok(coste > 60, 'el seed debe permitir superar el presupuesto');
  }
  const r = await ctx.req('/fantasy/lineups', { method: 'POST', token, body: { jugador_ids: caros.map((j) => j.id) } });
  assert.equal(r.status, 400);
});
