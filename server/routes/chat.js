// BetGO — chatbot educativo con motor de reglas local (/chat).
import { Router } from 'express';
import { authRequired } from '../auth.js';
import { reqString } from '../validate.js';

const REGLAS = [
  {
    claves: ['cuota', 'cuotas', 'decimal', 'decimales'],
    respuesta:
      'La cuota decimal indica el pago total por cada unidad apostada (virtual). Ganancia neta = stake × (cuota − 1). Por ejemplo, con cuota 2.00 y 50 BG obtendrías 100 BG de retorno (50 de beneficio).',
  },
  {
    claves: ['probabilidad', 'probabilidades', 'implícita', 'implicita'],
    respuesta:
      'La probabilidad implícita es 1 / cuota. Una cuota de 2.00 implica un 50%. Si sumas las implícitas de todos los resultados y supera el 100%, la diferencia es el margen del mercado.',
  },
  {
    claves: ['margen', 'overround'],
    respuesta:
      'El margen u overround es el exceso sobre el 100% al sumar las probabilidades implícitas de todos los resultados. Es la ventaja del mercado; por eso una cuota "justa" rara vez existe.',
  },
  {
    claves: ['valor esperado', 'ev', 'esperado'],
    respuesta:
      'EV = P(acierto) × ganancia neta − P(fallo) × stake. Un EV negativo indica que, a largo plazo, el escenario pierde: acertar mucho no implica beneficio.',
  },
  {
    claves: ['xp', 'experiencia', 'puntos'],
    respuesta:
      'Ganas XP al completar lecciones por primera vez (+10), acertar preguntas en el primer envío (+5 cada una, +15 si el quiz es perfecto), reclamar misiones (su XP), crear simulaciones (+20), publicar plantillas fantasy (+12) y mantener tu racha diaria (+10).',
  },
  {
    claves: ['nivel', 'niveles', 'umbral'],
    respuesta:
      'El nivel se deriva de tu XP: Nivel 1 desde 0, Nivel 2 desde 300, Nivel 3 desde 800, y así hasta Nivel 10 en 18.000 XP. El servidor lo recalcula siempre.',
  },
  {
    claves: ['racha', 'rachas', 'diaria'],
    respuesta:
      'La racha diaria suma +10 XP una vez al día cuando vuelves y tienes actividad formativa previa. Si dejas pasar más de un día, la racha se reinicia en 1.',
  },
  {
    claves: ['saldo', 'banca', 'bankroll', 'bg'],
    respuesta:
      'El saldo BG es virtual: no hay depósitos ni retiros, y no representa dinero real. Trátalo como una banca de práctica: define unidades y respeta tu exposición máxima.',
  },
  {
    claves: ['simulacion', 'simulación', 'simular', 'simulaciones'],
    respuesta:
      'Una simulación practica un escenario con saldo virtual. En modo instantánea se estima al momento con el modelo de probabilidad implícita; en modo seguimiento queda pendiente hasta que el partido finaliza y se liquida con el resultado real.',
  },
  {
    claves: ['fantasy', 'plantilla', 'once'],
    respuesta:
      'En fantasy educativo montas un once con presupuesto de 60M. Publicar tu plantilla otorga +12 XP. Es una herramienta de análisis y gestión, sin dinero real.',
  },
  {
    claves: ['logro', 'logros', 'insignia'],
    respuesta:
      'Los logros se desbloquean automáticamente al cumplir sus condiciones: primera lección, 5 lecciones, rutas completas, quiz perfecto, simulaciones, rachas y niveles. Puedes verlos en la sección de logros.',
  },
  {
    claves: ['mision', 'misión', 'misiones', 'reclamar'],
    respuesta:
      'Las misiones tienen un objetivo y una recompensa de XP. Cuando tu progreso alcanza el objetivo puedes reclamarlas; el servidor valida el progreso real antes de otorgar el XP.',
  },
  {
    claves: ['apuesta', 'apuestas', 'dinero real', 'retirar', 'depósito', 'deposito'],
    respuesta:
      'BetGO es una plataforma educativa (18+) que estudia la lógica matemática de las apuestas con saldo virtual. No hay dinero real, ni depósitos, ni retiros.',
  },
  {
    claves: ['stake', 'cuanto', 'cuánto', 'apostar'],
    respuesta:
      'La stake (cantidad simulada) va de 10 a 500 BG y nunca puede superar tu saldo virtual. Registra siempre el motivo de tu decisión: la práctica educativa es sobre el razonamiento.',
  },
];

function responder(mensaje) {
  const texto = mensaje.toLowerCase();
  for (const regla of REGLAS) {
    if (regla.claves.some((k) => texto.includes(k))) return regla.respuesta;
  }
  return 'Puedo ayudarte con cuotas, probabilidad, XP, niveles, rachas, simulaciones, fantasy, misiones y logros. Prueba a preguntar, por ejemplo: "¿Qué es una cuota decimal?" o "¿Cómo funcionan los XP?".';
}

export default function chatRoutes() {
  const router = Router();

  // GET /chat — historial propio (máx. 50)
  router.get('/chat', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const rows = db
      .prepare(
        `SELECT id, mensaje, respuesta, fecha FROM chatbot_sesiones
         WHERE usuario_id = ? ORDER BY fecha DESC, id DESC LIMIT 50`,
      )
      .all(req.user.id);
    res.json(rows.reverse());
  });

  // POST /chat {mensaje} → {respuesta}
  router.post('/chat', authRequired, (req, res) => {
    const db = req.app.locals.db;
    const mensaje = reqString(req.body, 'mensaje', { min: 1, max: 1000 });
    const respuesta = responder(mensaje);
    const r = db
      .prepare('INSERT INTO chatbot_sesiones (usuario_id, mensaje, respuesta) VALUES (?,?,?)')
      .run(req.user.id, mensaje, respuesta);
    res.status(201).json({
      id: Number(r.lastInsertRowid),
      mensaje,
      respuesta,
    });
  });

  return router;
}
