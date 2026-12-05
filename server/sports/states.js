// BetGO — normalización del estado de los partidos según su fecha.
// Un partido "en vivo" cuya fecha ya pasó es un registro desactualizado y se
// marca como finalizado; uno "programado" que ya empezó se reclasifica.

export function parseFecha(fecha) {
  if (!fecha) return null
  const s = String(fecha).trim()
  // 'YYYY-MM-DD HH:MM' sin zona → se interpreta como hora local del servidor.
  const iso = /^\d{4}-\d{2}-\d{2} \d{2}:\d{2}/.test(s) ? s.replace(' ', 'T') : s
  const d = new Date(iso)
  return Number.isNaN(d.getTime()) ? null : d
}

/**
 * Recalcula `estado` de los partidos programados/en vivo según la hora actual.
 * Reglas:
 *  - en vivo que empezó hace más de 2 h  → finalizado (desactualizado)
 *  - en vivo cuya fecha aún no empieza   → programado (clasificado mal)
 *  - programado cuya fecha pasó (>2 h)   → finalizado (desactualizado)
 * Devuelve el número de partidos actualizados.
 */
export function refreshMatchStates(db, now = Date.now()) {
  const rows = db.prepare("SELECT id, fecha, estado FROM partidos WHERE estado IN ('en_vivo','programado')").all()
  const upd = db.prepare('UPDATE partidos SET estado = ? WHERE id = ?')
  let actualizados = 0
  for (const r of rows) {
    const d = parseFecha(r.fecha)
    if (!d) continue
    const deltaMin = (d.getTime() - now) / 60000
    let next = r.estado
    if (r.estado === 'en_vivo') {
      if (deltaMin < -120) next = 'finalizado'
      else if (deltaMin > 30) next = 'programado'
    } else if (r.estado === 'programado' && deltaMin < -120) {
      next = 'finalizado'
    }
    if (next !== r.estado) {
      upd.run(next, r.id)
      actualizados++
    }
  }
  return { actualizados }
}

/** ¿Es un partido futuro (apto para el simulador)? */
export function isUpcoming(row, now = Date.now()) {
  if (row.estado === 'finalizado' || row.estado === 'en_vivo') return false
  const d = parseFecha(row.fecha)
  if (!d) return true // sin fecha: se considera disponible
  return d.getTime() > now - 15 * 60000
}
