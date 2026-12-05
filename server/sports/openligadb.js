// BetGO — proveedor alternativo OpenLigaDB (gratuito, sin clave).
// Datos reales de la 1. Bundesliga: https://api.openligadb.de
// Se usa como respaldo cuando ESPN no responde, y como fuente adicional de partidos.

const BASE = 'https://api.openligadb.de'

async function fetchJson(url, timeoutMs = 8000) {
  const ctrl = new AbortController()
  const t = setTimeout(() => ctrl.abort(), timeoutMs)
  try {
    const res = await fetch(url, { signal: ctrl.signal, headers: { Accept: 'application/json' } })
    if (!res.ok) throw new Error(`OpenLigaDB HTTP ${res.status}`)
    return await res.json()
  } finally {
    clearTimeout(t)
  }
}

function mapMatch(m) {
  const results = Array.isArray(m.matchResults) ? m.matchResults : []
  const final =
    results.find((r) => r.resultName === 'Endergebnis' || r.resultTypeKind === 'After90Minutes') ||
    results.find((r) => r.resultName === 'Final') ||
    results[results.length - 1] ||
    null
  const finished = !!m.matchIsFinished
  // OpenLigaDB da hora de Europa Central (CET, +01:00 en invierno); se guarda
  // en UTC ISO para comparar con el resto de fuentes de forma consistente.
  let fecha = null
  if (m.matchDateTime) {
    const d = new Date(`${String(m.matchDateTime).slice(0, 19)}+01:00`)
    if (!Number.isNaN(d.getTime())) fecha = d.toISOString()
  }
  const home = m.team1 || {}
  const away = m.team2 || {}
  return {
    id_externo: `olb:${m.matchID}`,
    liga: 'Bundesliga',
    equipo_local: home.teamName || home.shortName || 'Local',
    equipo_visit: away.teamName || away.shortName || 'Visitante',
    abrev_local: (home.shortName || home.teamName || '').slice(0, 3).toUpperCase() || null,
    abrev_visit: (away.shortName || away.teamName || '').slice(0, 3).toUpperCase() || null,
    logo_local: home.teamIconUrl || null,
    logo_visit: away.teamIconUrl || null,
    color_local: null,
    color_visit: null,
    fecha,
    estado: finished ? 'finalizado' : 'programado',
    marcador_local: final ? final.pointsTeam1 : null,
    marcador_visit: final ? final.pointsTeam2 : null,
    cuota_local: null,
    cuota_empate: null,
    cuota_visit: null,
    estadisticas: null,
  }
}

/** Inserta/actualiza los partidos de la jornada actual de Bundesliga. */
export async function syncOpenLigaDB(db, { timeoutMs = 8000, season } = {}) {
  const url = season ? `${BASE}/getmatchdata/bl1/${season}` : `${BASE}/getmatchdata/bl1`
  const rows = await fetchJson(url, timeoutMs)
  if (!Array.isArray(rows)) throw new Error('Respuesta OpenLigaDB inesperada')
  let sincronizados = 0
  const upsert = db.prepare(`
    INSERT INTO partidos (id_externo, liga, equipo_local, equipo_visit, abrev_local, abrev_visit,
      logo_local, logo_visit, color_local, color_visit, fecha, estado, marcador_local, marcador_visit,
      cuota_local, cuota_empate, cuota_visit, estadisticas)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(id_externo) DO UPDATE SET
      liga = excluded.liga,
      equipo_local = excluded.equipo_local,
      equipo_visit = excluded.equipo_visit,
      logo_local = excluded.logo_local,
      logo_visit = excluded.logo_visit,
      fecha = excluded.fecha,
      estado = excluded.estado,
      marcador_local = excluded.marcador_local,
      marcador_visit = excluded.marcador_visit
  `)
  db.exec('BEGIN')
  try {
    for (const raw of rows) {
      const m = mapMatch(raw)
      upsert.run(
        m.id_externo, m.liga, m.equipo_local, m.equipo_visit, m.abrev_local, m.abrev_visit,
        m.logo_local, m.logo_visit, m.color_local, m.color_visit, m.fecha, m.estado,
        m.marcador_local, m.marcador_visit, m.cuota_local, m.cuota_empate, m.cuota_visit, m.estadisticas,
      )
      sincronizados++
    }
    db.exec('COMMIT')
  } catch (err) {
    db.exec('ROLLBACK')
    throw err
  }
  db.prepare(
    "INSERT INTO configuracion (clave, valor) VALUES ('sync:openligadb', ?) ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor",
  ).run(new Date().toISOString())
  return { sincronizados }
}
