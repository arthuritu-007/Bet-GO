// Misiones diarias, logros y ranking de demostración.

export const missions = [
  {
    id: 'm-1',
    type: 'Lección',
    title: 'Completa una lección',
    description: 'Termina cualquier lección de una ruta de aprendizaje.',
    xp: 15,
    target: 1,
    icon: 'book',
  },
  {
    id: 'm-2',
    type: 'Quiz',
    title: 'Responde 3 preguntas correctamente',
    description: 'Acierta al menos 3 preguntas en los cuestionarios de hoy.',
    xp: 20,
    target: 3,
    icon: 'check',
  },
  {
    id: 'm-3',
    type: 'Simulación',
    title: 'Ejecuta una simulación',
    description: 'Practica un escenario deportivo con saldo virtual BG.',
    xp: 25,
    target: 1,
    icon: 'activity',
  },
  {
    id: 'm-4',
    type: 'Análisis',
    title: 'Revisa un partido en vivo',
    description: 'Consulta las estadísticas de un partido en vivo y su posesión.',
    xp: 10,
    target: 1,
    icon: 'chart',
  },
]

export const achievements = [
  { id: 'ach-1', title: 'Primeros pasos', description: 'Completa tu primera lección.', condition: '1 lección completada', icon: 'footprints' },
  { id: 'ach-2', title: 'Mente curiosa', description: 'Completa 5 lecciones.', condition: '5 lecciones', icon: 'brain' },
  { id: 'ach-3', title: 'Ruta iniciada', description: 'Completa todas las lecciones de una ruta.', condition: '1 ruta completa', icon: 'map' },
  { id: 'ach-4', title: 'Sin errores', description: 'Obtén 100% en un cuestionario.', condition: 'Quiz perfecto', icon: 'star' },
  { id: 'ach-5', title: 'Probabilidad clara', description: 'Completa la ruta de Probabilidad.', condition: 'Ruta 2 completa', icon: 'percent' },
  { id: 'ach-6', title: 'Analista de datos', description: 'Completa la ruta de Estadística deportiva.', condition: 'Ruta 3 completa', icon: 'chart' },
  { id: 'ach-7', title: 'Primera simulación', description: 'Ejecuta tu primera simulación virtual.', condition: '1 simulación', icon: 'activity' },
  { id: 'ach-8', title: 'Banca disciplinada', description: 'Ejecuta 10 simulaciones registradas.', condition: '10 simulaciones', icon: 'wallet' },
  { id: 'ach-9', title: 'Racha de 3', description: 'Mantén una racha de 3 días.', condition: 'Racha 3 días', icon: 'flame' },
  { id: 'ach-10', title: 'Racha de 7', description: 'Mantén una racha de 7 días.', condition: 'Racha 7 días', icon: 'flame' },
  { id: 'ach-11', title: 'Nivel 5', description: 'Alcanza el nivel 5 por XP.', condition: '2.500 XP', icon: 'award' },
  { id: 'ach-12', title: 'Estratega fantasy', description: 'Publica tu primer once fantasy.', condition: '1 plantilla fantasy', icon: 'shield' },
]

export const rankingBoard = [
  { id: 'u-1', name: 'Valeria S.', level: 9, xp: 14250, streak: 21 },
  { id: 'u-2', name: 'Marcos T.', level: 8, xp: 11080, streak: 14 },
  { id: 'u-3', name: 'Lucía R.', level: 8, xp: 9640, streak: 12 },
  { id: 'u-4', name: 'Andrés P.', level: 7, xp: 7210, streak: 9 },
  { id: 'u-5', name: 'Camila V.', level: 7, xp: 6480, streak: 8 },
  { id: 'u-6', name: 'Diego M.', level: 6, xp: 4920, streak: 6 },
  { id: 'u-7', name: 'Sofía L.', level: 6, xp: 4310, streak: 5 },
  { id: 'u-8', name: 'Mateo C.', level: 5, xp: 3120, streak: 4 },
  { id: 'u-9', name: 'Elena G.', level: 5, xp: 2760, streak: 3 },
  { id: 'u-10', name: 'Tomás H.', level: 4, xp: 1890, streak: 2 },
]

export const adminMetrics = {
  users: 128,
  activeToday: 47,
  lessonsCompleted: 862,
  simulations: 314,
  avgXp: 2410,
  newThisWeek: 12,
}
