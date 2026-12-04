// Tests de CRUD editor/admin y permisos.
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { startTestServer } from '../testutil.js';

let ctx;
let editorToken;

before(async () => {
  ctx = await startTestServer();
  const loginEd = await ctx.login('editor@betgo.local', 'Editor123!');
  editorToken = loginEd.data.token;
});

after(async () => {
  await ctx.close();
});

test('el editor puede crear, editar y borrar una lección', async () => {
  const curso = await ctx.req('/courses', {
    method: 'POST',
    token: editorToken,
    body: { codigo: `ruta-${Date.now()}`, titulo: 'Ruta de prueba', descripcion: 'x', orden: 42, xp_minimo: 0 },
  });
  assert.equal(curso.status, 201);

  const lec = await ctx.req(`/courses/${curso.data.id}/lessons`, {
    method: 'POST',
    token: editorToken,
    body: { titulo: 'Lección de prueba', contenido: 'Contenido educativo de ejemplo.', minutos: 5, orden: 1 },
  });
  assert.equal(lec.status, 201);
  assert.equal(lec.data.titulo, 'Lección de prueba');

  const patch = await ctx.req(`/lessons/${lec.data.id}`, {
    method: 'PATCH',
    token: editorToken,
    body: { titulo: 'Lección editada', minutos: 7 },
  });
  assert.equal(patch.status, 200);
  assert.equal(patch.data.titulo, 'Lección editada');
  assert.equal(patch.data.minutos, 7);

  const del = await ctx.req(`/lessons/${lec.data.id}`, { method: 'DELETE', token: editorToken });
  assert.equal(del.status, 204);
  const get = await ctx.req(`/lessons/${lec.data.id}`, { token: editorToken });
  assert.equal(get.status, 404);
});

test('el editor puede crear, editar y borrar una pregunta', async () => {
  const curso = await ctx.req('/courses', {
    method: 'POST',
    token: editorToken,
    body: { codigo: `ruta-q-${Date.now()}`, titulo: 'Ruta preguntas', orden: 43, xp_minimo: 0 },
  });
  const lec = await ctx.req(`/courses/${curso.data.id}/lessons`, {
    method: 'POST',
    token: editorToken,
    body: { titulo: 'Lección con preguntas', contenido: 'Texto', orden: 1 },
  });

  const pre = await ctx.req(`/lessons/${lec.data.id}/questions`, {
    method: 'POST',
    token: editorToken,
    body: {
      enunciado: '¿Cuánto es 2 + 2?',
      opcion_a: '3', opcion_b: '4', opcion_c: '5', opcion_d: '22',
      correcta: 1,
    },
  });
  assert.equal(pre.status, 201);
  assert.equal(pre.data.correcta, 1);

  const patch = await ctx.req(`/questions/${pre.data.id}`, {
    method: 'PATCH',
    token: editorToken,
    body: { correcta: 2 },
  });
  assert.equal(patch.status, 200);
  assert.equal(patch.data.correcta, 2);

  const del = await ctx.req(`/questions/${pre.data.id}`, { method: 'DELETE', token: editorToken });
  assert.equal(del.status, 204);
});

test('un usuario normal no puede crear ni borrar contenido (403)', async () => {
  const reg = await ctx.register();
  const crear = await ctx.req('/courses', {
    method: 'POST',
    token: reg.data.token,
    body: { codigo: 'no-puede', titulo: 'No puede', orden: 1, xp_minimo: 0 },
  });
  assert.equal(crear.status, 403);

  const borrar = await ctx.req('/lessons/1', { method: 'DELETE', token: reg.data.token });
  assert.equal(borrar.status, 403);

  const pregunta = await ctx.req('/lessons/1/questions', { method: 'POST', token: reg.data.token, body: {} });
  assert.equal(pregunta.status, 403);
});

test('el admin puede editar usuarios y ver métricas', async () => {
  const admin = await ctx.login('admin@betgo.local', 'Admin123!');
  const token = admin.data.token;

  const metrics = await ctx.req('/admin/metrics', { token });
  assert.equal(metrics.status, 200);
  assert.ok(metrics.data.usuarios >= 3);
  assert.ok(Number.isFinite(metrics.data.xp_medio));

  const reg = await ctx.register();
  const patch = await ctx.req(`/admin/users/${reg.data.user.id}`, {
    method: 'PATCH',
    token,
    body: { rol: 'editor', saldo_virtual: 250, xp: 100 },
  });
  assert.equal(patch.status, 200);
  assert.equal(patch.data.rol, 'editor');
  assert.equal(patch.data.saldo_virtual, 250);
  assert.equal(patch.data.xp, 100);
  assert.equal(patch.data.nivel, 1, 'con 100 XP sigue en nivel 1');

  const users = await ctx.req('/admin/users?rol=editor', { token });
  assert.equal(users.status, 200);
  assert.ok(users.data.every((u) => u.rol === 'editor'));
  assert.ok(users.data.every((u) => u.password_hash === undefined));
});

test('PATCH /config valida pares clave/valor', async () => {
  const admin = await ctx.login('admin@betgo.local', 'Admin123!');
  const ok = await ctx.req('/config', {
    method: 'PATCH',
    token: admin.data.token,
    body: { registro_abierto: 'false' },
  });
  assert.equal(ok.status, 200);
  assert.equal(ok.data.registro_abierto, 'false');

  const mal = await ctx.req('/config', {
    method: 'PATCH',
    token: admin.data.token,
    body: { 'clave con espacios!!': 'x' },
  });
  assert.equal(mal.status, 400);
});
