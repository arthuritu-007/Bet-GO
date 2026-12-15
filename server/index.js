// BetGO — bootstrap del backend Express (Node 26 + node:sqlite).
import express from 'express';
import { pathToFileURL } from 'node:url';
import { openDb, DEFAULT_DB_PATH } from './db.js';
import { touchActivity } from './xp.js';
import { HttpError } from './validate.js';
import authRoutes from './routes/auth.js';
import meRoutes from './routes/me.js';
import progressRoutes from './routes/progress.js';
import gamificationRoutes from './routes/gamification.js';
import learningRoutes from './routes/learning.js';
import matchesRoutes from './routes/matches.js';
import simulationsRoutes from './routes/simulations.js';
import fantasyRoutes from './routes/fantasy.js';
import chatRoutes from './routes/chat.js';
import adminRoutes from './routes/admin.js';
import aiRoutes from './routes/ai.js';

const ALLOWED_ORIGINS = new Set(['http://localhost:5173', 'http://127.0.0.1:5173']);

export function createApp({ dbPath = process.env.DB_PATH || DEFAULT_DB_PATH } = {}) {
  const db = openDb(dbPath);
  const app = express();
  app.locals.db = db;
  app.locals.touchActivity = (user) => touchActivity(db, user.id);

  app.disable('x-powered-by');
  app.use((req, res, next) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    next();
  });

  // CORS restringido al frontend de desarrollo.
  app.use((req, res, next) => {
    const origin = req.headers.origin;
    if (origin && ALLOWED_ORIGINS.has(origin)) {
      res.setHeader('Access-Control-Allow-Origin', origin);
      res.setHeader('Vary', 'Origin');
      res.setHeader('Access-Control-Allow-Methods', 'GET,POST,PATCH,DELETE,OPTIONS');
      res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');
      res.setHeader('Access-Control-Max-Age', '600');
    }
    if (req.method === 'OPTIONS') return res.status(204).end();
    next();
  });

  app.use(express.json({ limit: '1mb' }));

  const api = express.Router();
  api.use(authRoutes());
  api.use(meRoutes());
  api.use(progressRoutes());
  api.use(gamificationRoutes());
  api.use(learningRoutes());
  api.use(matchesRoutes());
  api.use(simulationsRoutes());
  api.use(fantasyRoutes());
  api.use(chatRoutes());
  api.use(adminRoutes());
  api.use(aiRoutes());
  app.use('/api', api);

  app.use((req, res) => res.status(404).json({ error: 'Ruta no encontrada' }));

  // Errores uniformes {error} sin stack traces.
  // eslint-disable-next-line no-unused-vars
  app.use((err, req, res, next) => {
    if (err instanceof HttpError) {
      return res.status(err.status).json({ error: err.message });
    }
    if (err?.type === 'entity.parse.failed') {
      return res.status(400).json({ error: 'JSON inválido' });
    }
    if (err?.type === 'entity.too.large') {
      return res.status(413).json({ error: 'Cuerpo demasiado grande' });
    }
    console.error('[betgo]', err?.message || err);
    return res.status(500).json({ error: 'Error interno del servidor' });
  });

  return app;
}

const isMain = process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href;
if (isMain) {
  const app = createApp();
  const port = Number(process.env.PORT) || 3001;
  app.listen(port, () => {
    console.log(`BetGO API escuchando en http://127.0.0.1:${port}/api`);
  });
}
