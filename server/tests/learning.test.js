// Tests de aprendizaje: XP de lecciones, quizzes y niveles.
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

async function nuevoAlumno() {
  const reg = await ctx.register();
  assert.equal(reg.status, 201);
  return { token: reg.data.token, id: reg.data.user.id };
}

test('completar lección otorga XP solo la primera vez', async () => {
  const { token } = await nuevoAlumno();
  // Lección 1 del seed tiene 2 preguntas (correcta = 1 en ambas).
  const lec = await ctx.req('/lessons/1', { token });
  assert.equal(lec.status, 200);
  const total = lec.data.preguntas.length;
  assert.equal(total, 2);

  // Se responde mal a propósito: solo cuenta el +10 de primera finalización.
  const r1 = await ctx.req('/lessons/1/complete', { method: 'POST', token, body: { respuestas: [0, 0] } });
  assert.equal(r1.status, 200);
  assert.equal(r1.data.xpGained, 10);
  assert.equal(r1.data.correct, 0);
  assert.equal(r1.data.total, total);

  const r2 = await ctx.req('/lessons/1/complete', { method: 'POST', token, body: { respuestas: [0, 0] } });
  assert.equal(r2.status, 200);
  assert.equal(r2.data.xpGained, 0, 'la segunda vez no debe volver a otorgar XP de lección');
});

test('quiz perfecto en primer envío otorga +5 por acierto y +15 de bonus', async () => {
  const { token } = await nuevoAlumno();
  const lec = await ctx.req('/lessons/1', { token });
  const total = lec.data.preguntas.length;
  assert.equal(total, 2);

  const r = await ctx.req('/lessons/1/complete', { method: 'POST', token, body: { respuestas: [1, 1] } });
  assert.equal(r.status, 200);
  assert.equal(r.data.correct, total);
  assert.equal(r.data.xpGained, 10 + total * 5 + 15);
});

test('el nivel sube al cruzar un umbral de XP', async () => {
  const { token, id } = await nuevoAlumno();
  // Umbral de nivel 2 = 300 XP. Se deja al usuario justo por debajo.
  ctx.db.prepare('UPDATE usuarios SET xp = 290, nivel = 1 WHERE id = ?').run(id);

  // Lección 5 del seed tiene 1 pregunta (correcta=1).
  const lec = await ctx.req('/lessons/5', { token });
  assert.equal(lec.data.preguntas.length, 1);
  const r = await ctx.req('/lessons/5/complete', { method: 'POST', token, body: { respuestas: [1] } });
  assert.equal(r.status, 200);
  // +10 lección + 5 acierto + 15 perfecto = 30 → 320 XP ≥ 300
  assert.equal(r.data.xpGained, 30);
  assert.equal(r.data.nivel, 2);
  assert.ok(r.data.xp >= 300);
});

test('validación: respuestas con enum inválido o longitud incorrecta devuelve 400', async () => {
  const { token } = await nuevoAlumno();
  const lec = await ctx.req('/lessons/2', { token });
  const n = lec.data.preguntas.length;
  assert.ok(n > 0);

  // Longitud incorrecta: falta una respuesta.
  const rCorta = await ctx.req('/lessons/2/complete', {
    method: 'POST',
    token,
    body: { respuestas: n === 1 ? [] : [0] },
  });
  assert.equal(rCorta.status, 400);

  // Valor fuera del enum 0–3.
  const rEnum = await ctx.req('/lessons/2/complete', {
    method: 'POST',
    token,
    body: { respuestas: Array(n).fill(7) },
  });
  assert.equal(rEnum.status, 400, 'un valor fuera de 0–3 debe ser 400');
});

test('GET /lessons/:id no filtra la respuesta correcta', async () => {
  const { token } = await nuevoAlumno();
  const lec = await ctx.req('/lessons/1', { token });
  assert.equal(lec.status, 200);
  for (const p of lec.data.preguntas) {
    assert.equal(p.correcta, undefined);
    assert.ok(p.enunciado && p.opcion_a !== undefined);
  }
});

test('el editor sí ve las preguntas con correcta', async () => {
  const loginEd = await ctx.login('editor@betgo.local', 'Editor123!');
  const r = await ctx.req('/lessons/1/questions', { token: loginEd.data.token });
  assert.equal(r.status, 200);
  assert.ok(r.data.length > 0);
  assert.ok(r.data.every((p) => Number.isInteger(p.correcta)));
});
