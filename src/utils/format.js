export function formatNumber(n) {
  return new Intl.NumberFormat('es-ES').format(Math.round(n))
}

export function formatXp(n) {
  return `${formatNumber(n)} XP`
}

export function formatDate(iso) {
  if (!iso) return '—'
  try {
    return new Date(iso).toLocaleDateString('es-ES', { day: 'numeric', month: 'short', year: 'numeric' })
  } catch {
    return iso
  }
}

export function initialsOf(name) {
  if (!name) return 'U'
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0].toUpperCase())
    .join('')
}

export function probabilityFromOdd(odd) {
  if (!odd || odd <= 0) return 0
  return Math.round((1 / odd) * 1000) / 10
}

export function impliedMargin(odds) {
  const sum = odds.reduce((acc, o) => acc + 1 / o, 0)
  return Math.round((sum - 1) * 1000) / 10
}

export function expectedValue(probPercent, odd, stake) {
  const p = probPercent / 100
  return Math.round((p * (odd - 1) * stake - (1 - p) * stake) * 10) / 10
}
