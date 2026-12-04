// Sistema de niveles por XP (sin rangos tipo "Aprendiz/Amateur").
// El nivel se deriva exclusivamente de los XP acumulados.

export const LEVELS = [
  { level: 1, xp: 0, title: 'Iniciando' },
  { level: 2, xp: 300, title: 'Iniciando' },
  { level: 3, xp: 800, title: 'En formación' },
  { level: 4, xp: 1500, title: 'En formación' },
  { level: 5, xp: 2500, title: 'Con criterio' },
  { level: 6, xp: 4000, title: 'Con criterio' },
  { level: 7, xp: 6000, title: 'Analítico' },
  { level: 8, xp: 9000, title: 'Analítico' },
  { level: 9, xp: 13000, title: 'Avanzado' },
  { level: 10, xp: 18000, title: 'Avanzado' },
]

export const XP_REWARDS = {
  lessonCompleted: 10,
  quizCorrect: 5,
  quizPerfect: 15,
  missionCompleted: 15,
  simulationRun: 20,
  dailyStreak: 10,
  fantasyLineup: 12,
}

export function levelFromXp(xp) {
  const total = Math.max(0, Math.floor(xp))
  let current = LEVELS[0]
  for (const l of LEVELS) {
    if (total >= l.xp) current = l
  }
  const next = LEVELS.find((l) => l.level === current.level + 1) || null
  const progress = next
    ? Math.min(100, Math.round(((total - current.xp) / (next.xp - current.xp)) * 100))
    : 100
  return {
    level: current.level,
    title: current.title,
    xp: total,
    currentXp: current.xp,
    nextXp: next ? next.xp : null,
    xpToNext: next ? next.xp - total : 0,
    progress,
    isMax: !next,
  }
}
