// BetGO — sincronización con la API pública de ESPN (sin clave) y liquidación con resultados reales.

export const LEAGUES = [
  { slug: 'soccer/esp.1', nombre: 'LaLiga' },
  { slug: 'soccer/eng.1', nombre: 'Premier League' },
  { slug: 'soccer/ita.1', nombre: 'Serie A' },
  { slug: 'football/nfl', nombre: 'NFL' },
  { slug: 'basketball/nba', nombre: 'NBA' },
  { slug: 'hockey/nhl', nombre: 'NHL' },
];

export function espnScoreboardUrl(slug, dates) {
  const base = `https://site.api.espn.com/apis/site/v2/sports/${slug}/scoreboard`;
  return dates ? `${base}?dates=${dates}` : base;
}

/** Cuota americana ("-105", "+320") → decimal. */
export function americanToDecimal(value) {
  if (value === null || value === undefined || value === '') return null;
  const n = typeof value === 'number' ? value : Number(String(value).trim());
  if (!Number.isFinite(n) || n === 0) return null;
  return n > 0 ? 1 + n / 100 : 1 + 100 / Math.abs(n);
}

function mapStatus(statusType) {
  const state = statusType?.state;
  const name = String(statusType?.name || '').toUpperCase();
  if (state === 'pre' || name.includes('SCHEDULED')) return 'programado';
  if (state === 'in' || name.startsWith('STATUS_IN') || name.includes('HALFTIME') || name.includes('HALF_TIME')) {
    return 'en_vivo';
  }
  if (state === 'post' || name.includes('POST') || name.includes('FINAL') || name.includes('FULL_TIME') || name.includes('END')) {
    return 'finalizado';
  }
  return 'programado';
}

function teamInfo(competitor) {
  const t = competitor?.team || {};
  return {
    nombre: t.displayName || t.name || t.shortDisplayName || 'Equipo',
    abrev: t.abbreviation || null,
    logo: t.logo || (t.logos && t.logos[0]?.href) || null,
    color: t.color || null,
    score: competitor?.score !== undefined && competitor?.score !== null && competitor?.score !== ''
      ? Number(competitor.score)
      : null,
  };
}

/** Extrae las cuotas moneyline (local/empate/visitante) en decimal. */
function extractOdds(competition) {
  const out = { local: null, empate: null, visit: null };
  const odds = competition?.odds;
  if (!Array.isArray(odds) || odds.length === 0) return out;
  const ml = odds[0]?.moneyline;
  if (!ml) return out;
  out.local = americanToDecimal(ml.home?.odds ?? ml.home?.moneyline);
  out.empate = americanToDecimal(ml.draw?.odds ?? ml.draw?.moneyline);
  out.visit = americanToDecimal(ml.away?.odds ?? ml.away?.moneyline);
  return out;
}

/** Convierte un evento del scoreboard de ESPN en fila de `partidos`. */
export function parseEspnEvent(event, ligaNombre) {
  const comp = event?.competitions?.[0];
  const competitors = comp?.competitors || [];
  const home = competitors.find((c) => c.homeAway === 'home') || competitors[0];
  const away = competitors.find((c) => c.homeAway === 'away') || competitors[1];
  if (!home || !away) return null;
  const h = teamInfo(home);
  const a = teamInfo(away);
  const odds = extractOdds(comp);
  const estado = mapStatus(event.status?.type);
  // ESPN publica "0" como marcador de partidos aún no jugados: se normaliza a null.
  const enJuego = estado !== 'programado';
  return {
    id_externo: String(event.id ?? ''),
    liga: ligaNombre,
    equipo_local: h.nombre,
    equipo_visit: a.nombre,
    abrev_local: h.abrev,
    abrev_visit: a.abrev,
    logo_local: h.logo,
    logo_visit: a.logo,
    color_local: h.color,
    color_visit: a.color,
    fecha: event.date || null,
    estado,
    marcador_local: enJuego ? h.score : null,
    marcador_visit: enJuego ? a.score : null,
    cuota_local: odds.local,
    cuota_empate: odds.empate,
    cuota_visit: odds.visit,
    estadisticas: null,
  };
}

/** Descarga y parsea una liga. Lanza Error si la red falla. */
export async function fetchLeagueEvents(slug, ligaNombre, { fetchImpl = fetch, timeoutMs = 10_000, dates } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetchImpl(espnScoreboardUrl(slug, dates), { signal: controller.signal });
    if (!res.ok) throw new Error(`ESPN respondió ${res.status}`);
    const data = await res.json();
    const events = Array.isArray(data?.events) ? data.events : [];
    return events.map((ev) => parseEspnEvent(ev, ligaNombre)).filter(Boolean);
  } finally {
    clearTimeout(timer);
  }
}

function round2(n) {
  return Math.round(n * 100) / 100;
}

/**
 * Liquida las simulaciones `pendientes` de un partido ya `finalizado`
 * usando el resultado real del marcador (local/empate/visitante).
 * Devuelve el número de simulaciones liquidadas.
 */
export function settlePendingForMatch(db, partidoId) {
  const p = db.prepare('SELECT * FROM partidos WHERE id = ?').get(partidoId);
  if (!p || p.estado !== 'finalizado') return 0;
  if (p.marcador_local === null || p.marcador_visit === null) return 0;
  const real = p.marcador_local > p.marcador_visit ? 'local' : p.marcador_local < p.marcador_visit ? 'visitante' : 'empate';
  const pendientes = db
    .prepare("SELECT * FROM simulaciones WHERE partido_id = ? AND resultado = 'pendiente'")
    .all(partidoId);
  for (const s of pendientes) {
    const ganada = s.resultado_elegido === real;
    const delta = round2(ganada ? s.stake * (s.cuota - 1) : -s.stake);
    db.prepare("UPDATE simulaciones SET resultado = ?, delta_saldo = ? WHERE id = ?").run(
      ganada ? 'ganada' : 'perdida',
      delta,
      s.id,
    );
    db.prepare('UPDATE usuarios SET saldo_virtual = saldo_virtual + ? WHERE id = ?').run(delta, s.usuario_id);
  }
  return pendientes.length;
}

/** Liquida todas las simulaciones pendientes de partidos ya finalizados. */
export function settleAllPending(db) {
  const rows = db
    .prepare("SELECT DISTINCT partido_id FROM simulaciones WHERE resultado = 'pendiente'")
    .all();
  let total = 0;
  for (const r of rows) total += settlePendingForMatch(db, r.partido_id);
  return total;
}

function upsertPartido(db, row) {
  const existing = db.prepare('SELECT id FROM partidos WHERE id_externo = ?').get(row.id_externo);
  if (existing) {
    db.prepare(
      `UPDATE partidos SET liga = ?, equipo_local = ?, equipo_visit = ?, abrev_local = ?, abrev_visit = ?,
       logo_local = ?, logo_visit = ?, color_local = ?, color_visit = ?, fecha = ?, estado = ?,
       marcador_local = ?, marcador_visit = ?, cuota_local = ?, cuota_empate = ?, cuota_visit = ?
       WHERE id = ?`,
    ).run(
      row.liga, row.equipo_local, row.equipo_visit, row.abrev_local, row.abrev_visit,
      row.logo_local, row.logo_visit, row.color_local, row.color_visit, row.fecha, row.estado,
      row.marcador_local, row.marcador_visit, row.cuota_local, row.cuota_empate, row.cuota_visit,
      existing.id,
    );
    return existing.id;
  }
  const res = db
    .prepare(
      `INSERT INTO partidos (id_externo, liga, equipo_local, equipo_visit, abrev_local, abrev_visit,
       logo_local, logo_visit, color_local, color_visit, fecha, estado, marcador_local, marcador_visit,
       cuota_local, cuota_empate, cuota_visit, estadisticas)
       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL)`,
    )
    .run(
      row.id_externo, row.liga, row.equipo_local, row.equipo_visit, row.abrev_local, row.abrev_visit,
      row.logo_local, row.logo_visit, row.color_local, row.color_visit, row.fecha, row.estado,
      row.marcador_local, row.marcador_visit, row.cuota_local, row.cuota_empate, row.cuota_visit,
    );
  return Number(res.lastInsertRowid);
}

/**
 * Meses a sincronizar (por defecto el actual y el siguiente) en formato ESPN YYYYMM.
 * El endpoint scoreboard acepta un solo periodo por petición.
 */
export function monthWindow(months = 2, from = new Date()) {
  const pad = (n) => String(n).padStart(2, '0');
  const out = [];
  for (let i = 0; i < months; i++) {
    const d = new Date(Date.UTC(from.getUTCFullYear(), from.getUTCMonth() + i, 1));
    out.push(`${d.getUTCFullYear()}${pad(d.getUTCMonth() + 1)}`);
  }
  return out;
}

/**
 * Sincroniza las 6 ligas desde ESPN e inserta/actualiza partidos por `id_externo`.
 * Descarga el mes actual y el siguiente para incluir los partidos próximos.
 * Después liquida simulaciones pendientes con el resultado real.
 * Devuelve { sincronizados, liquidadas, errores }.
 */
export async function syncAllLeagues(db, { fetchImpl = fetch, timeoutMs = 10_000, dates } = {}) {
  const periodos = Array.isArray(dates) ? dates : dates ? [dates] : monthWindow();
  let sincronizados = 0;
  const errores = [];
  let ok = 0;

  for (const liga of LEAGUES) {
    try {
      let alguna = false;
      for (const periodo of periodos) {
        try {
          const events = await fetchLeagueEvents(liga.slug, liga.nombre, { fetchImpl, timeoutMs, dates: periodo });
          for (const row of events) {
            upsertPartido(db, row);
            sincronizados += 1;
          }
          alguna = true;
        } catch (err) {
          // Un mes sin datos no descarta el resto de periodos.
          if (!alguna && periodos.length === 1) throw err;
        }
      }
      if (!alguna) throw new Error(`sin datos de ${liga.slug}`);
      ok += 1;
      db.prepare('INSERT INTO configuracion (clave, valor) VALUES (?,?) ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor').run(
        `sync:${liga.slug}`,
        new Date().toISOString(),
      );
    } catch (err) {
      errores.push({ slug: liga.slug, error: String(err?.message || err) });
    }
  }

  if (ok === 0 && errores.length > 0) {
    const error = new Error('No se pudo contactar con la API de ESPN');
    error.status = 502;
    error.detail = errores;
    throw error;
  }

  const liquidadas = settleAllPending(db);
  return { sincronizados, liquidadas, errores };
}

/** Estado de sincronización por liga para `GET /sports/leagues`. */
export function leaguesStatus(db) {
  return LEAGUES.map((liga) => {
    const partidos = db.prepare('SELECT COUNT(*) AS n FROM partidos WHERE liga = ?').get(liga.nombre).n;
    const row = db.prepare('SELECT valor FROM configuracion WHERE clave = ?').get(`sync:${liga.slug}`);
    return {
      nombre: liga.nombre,
      slug: liga.slug,
      partidos,
      ultima_sincronizacion: row?.valor || null,
    };
  });
}
