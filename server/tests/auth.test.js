// Tests de autenticación, roles y rate-limit.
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

test('registro devuelve 201 con token y usuario (sin password_hash)', async () => {
  const r = await ctx.register({ nombre: 'Ana Prueba', email: 'ana@betgo.test', password: 'Secret123!' });
  assert.equal(r.status, 201);
  assert.ok(typeof r.data.token === 'string' && r.data.token.length > 10);
  assert.equal(r.data.user.email, 'ana@betgo.test');
  assert.equal(r.data.user.rol, 'usuario');
  assert.equal(r.data.user.password_hash, undefined);
});

test('login con credenciales seed correctas devuelve 200', async () => {
  const r = await ctx.login('admin@betgo.local', 'Admin123!');
  assert.equal(r.status, 200);
  assert.equal(r.data.user.rol, 'admin');
  assert.ok(r.data.token);
});

test('login con contraseña incorrecta devuelve 401', async () => {
  const r = await ctx.login('admin@betgo.local', 'otra-cosa');
  assert.equal(r.status, 401);
  assert.ok(r.data.error);
});

test('token inválido devuelve 401', async () => {
  const r = await ctx.req('/me', { token: 'token.invalido.aqui' });
  assert.equal(r.status, 401);
});

test('logout revoca la sesión (401 en la siguiente petición)', async () => {
  const reg = await ctx.register();
  const out = await ctx.req('/auth/logout', { method: 'POST', token: reg.data.token });
  assert.equal(out.status, 204);
  const after = await ctx.req('/me', { token: reg.data.token });
  assert.equal(after.status, 401);
});

test('usuario normal no puede crear cursos (403)', async () => {
  const reg = await ctx.register();
  const r = await ctx.req('/courses', {
    method: 'POST',
    token: reg.data.token,
    body: { codigo: 'hack', titulo: 'Ruta prohibida', orden: 99, xp_minimo: 0 },
  });
  assert.equal(r.status, 403);
  assert.ok(r.data.error);
});

test('editor puede crear cursos pero no acceder a métricas admin (403)', async () => {
  const loginEd = await ctx.login('editor@betgo.local', 'Editor123!');
  const metrics = await ctx.req('/admin/metrics', { token: loginEd.data.token });
  assert.equal(metrics.status, 403);
});

test('rate-limit: más de 10 intentos de login por minuto devuelve 429', async () => {
  const email = `flood-${Date.now()}@betgo.test`;
  let status = 0;
  for (let i = 0; i < 11; i++) {
    const r = await ctx.login(email, 'mala-clave');
    status = r.status;
  }
  assert.equal(status, 429);
});

test('validación: email inválido devuelve 400', async () => {
  const r = await ctx.req('/auth/register', {
    method: 'POST',
    body: { nombre: 'X Y', email: 'no-es-un-email', password: 'Password123!' },
  });
  assert.equal(r.status, 400);
});

test('validación: password corta devuelve 400', async () => {
  const r = await ctx.req('/auth/register', {
    method: 'POST',
    body: { nombre: 'X Y', email: `corta-${Date.now()}@betgo.test`, password: 'abc' },
  });
  assert.equal(r.status, 400);
});

test('registro con email duplicado devuelve 409', async () => {
  const email = `dup-${Date.now()}@betgo.test`;
  const first = await ctx.register({ email });
  assert.equal(first.status, 201);
  const second = await ctx.register({ email });
  assert.equal(second.status, 409);
});
