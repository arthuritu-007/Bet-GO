// Tests de simulaciones: validación de saldo, liquidación instantánea y seguimiento con sync ESPN.
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { startTestServer, espnEvent, mockEspnFetch } from '../testutil.js';
import { americanToDecimal } from '../sports/espn.js';

let ctx;

before(async () => {
  ctx = await startTestServer();
});

after(async () => {
  await ctx.close();
});

async function nuevoAlumno() {
  const reg = await ctx.register();
  assert.equal(reg.status, 201);
  return { token: reg.data.token, id: reg.data.user.id };
}

test('conversión de cuota americana a decimal', () => {
  assert.ok(Math.abs(americanToDecimal('-105') - (1 + 100 / 105)) < 1e-9);
  assert.ok(Math.abs(americanToDecimal('+320') - 4.2) < 1e-9);
  assert.equal(americanToDecimal('basura'), null);
  assert.equal(americanToDecimal(0), null);
});

test('stake mayor que el saldo devuelve 400', async () => {
  const { token, id } = await nuevoAlumno();
  ctx.db.prepare('UPDATE usuarios SET saldo_virtual = 50 WHERE id = ?').run(id);
  const r = await ctx.req('/simulations', {
    method: 'POST',
    token,
    body: { partido_id: 1, resultado_elegido: 'local', stake: 100, modo: 'instantanea' },
  });
  assert.equal(r.status, 400);
  assert.ok(r.data.error);
});

test('stake fuera del rango 10–500 devuelve 400', async () => {
  const { token } = await nuevoAlumno();
  const r = await ctx.req('/simulations', {
    method: 'POST',
    token,
    body: { partido_id: 1, resultado_elegido: 'local', stake: 5, modo: 'instantanea' },
  });
  assert.equal(r.status, 400);
});

test('simulación instantánea se liquida al momento y otorga +20 XP', async () => {
  const { token, id } = await nuevoAlumno();
  const antes = ctx.db.prepare('SELECT xp, saldo_virtual FROM usuarios WHERE id = ?').get(id);
  const r = await ctx.req('/simulations', {
    method: 'POST',
    token,
    body: { partido_id: 1, resultado_elegido: 'local', stake: 50, motivo: 'Práctica de decisión', modo: 'instantanea' },
  });
  assert.equal(r.status, 201);
  assert.ok(['ganada', 'perdida'].includes(r.data.resultado), 'debe quedar liquidada');
  assert.notEqual(r.data.delta_saldo, 0);
  assert.equal(r.data.xp_otorgado, 20);
  assert.equal(r.data.xp, antes.xp + 20);

  const despues = ctx.db.prepare('SELECT saldo_virtual FROM usuarios WHERE id = ?').get(id);
  assert.ok(Math.abs(despues.saldo_virtual - (antes.saldo_virtual + r.data.delta_saldo)) < 1e-9);
});

test('seguimiento queda pendiente y liquida con el resultado real del sync ESPN', async () => {
  const { token, id } = await nuevoAlumno();

  // 1) Sync inicial con un partido programado (evento simulado de ESPN).
  let restore = mockEspnFetch({
    'soccer/esp.1': [espnEvent({ id: 'it-1', state: 'pre', name: 'STATUS_SCHEDULED', hs: '0', as: '0' })],
  });
  let sync = await ctx.req('/matches/sync', { method: 'POST', token: (await ctx.login('editor@betgo.local', 'Editor123!')).data.token });
  restore();
  assert.equal(sync.status, 200);
  assert.ok(sync.data.sincronizados >= 1);

  const lista = await ctx.req('/matches', { token });
  const partido = lista.data.find((p) => p.id_externo === 'it-1');
  assert.ok(partido, 'el partido sincronizado debe existir');
  assert.equal(partido.estado, 'programado');

  // 2) Simulación en modo seguimiento → pendiente.
  const sim = await ctx.req('/simulations', {
    method: 'POST',
    token,
    body: { partido_id: partido.id, resultado_elegido: 'local', stake: 100, motivo: 'Localía', modo: 'seguimiento' },
  });
  assert.equal(sim.status, 201);
  assert.equal(sim.data.resultado, 'pendiente');
  assert.equal(sim.data.delta_saldo, 0);

  // 3) El partido termina 2–1 (gana el local) y el sync liquida con el resultado REAL.
  restore = mockEspnFetch({
    'soccer/esp.1': [espnEvent({ id: 'it-1', state: 'post', name: 'STATUS_FINAL', hs: '2', as: '1' })],
  });
  sync = await ctx.req('/matches/sync', { method: 'POST', token: (await ctx.login('editor@betgo.local', 'Editor123!')).data.token });
  restore();
  assert.equal(sync.status, 200);
  assert.ok(sync.data.liquidadas >= 1, 'debe liquidar la simulación pendiente');

  const sims = await ctx.req('/simulations', { token });
  const liquidada = sims.data.find((s) => s.id === sim.data.id);
  assert.equal(liquidada.resultado, 'ganada');
  const cuota = liquidada.cuota;
  assert.ok(Math.abs(liquidada.delta_saldo - 100 * (cuota - 1)) < 0.01);

  const user = ctx.db.prepare('SELECT saldo_virtual FROM usuarios WHERE id = ?').get(id);
  assert.ok(Math.abs(user.saldo_virtual - (1000 + liquidada.delta_saldo)) < 0.01);
});

test('un usuario normal no puede lanzar el sync ESPN (403)', async () => {
  const { token } = await nuevoAlumno();
  const r = await ctx.req('/matches/sync', { method: 'POST', token });
  assert.equal(r.status, 403);
});

test('validación: resultado_elegido con enum inválido devuelve 400', async () => {
  const { token } = await nuevoAlumno();
  const r = await ctx.req('/simulations', {
    method: 'POST',
    token,
    body: { partido_id: 1, resultado_elegido: 'mañana', stake: 20, modo: 'instantanea' },
  });
  assert.equal(r.status, 400);
});
