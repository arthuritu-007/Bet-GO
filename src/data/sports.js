// Datos deportivos de demostración (sin API externa en el MVP).

export const leagues = [
  { id: 'laliga', name: 'LaLiga' },
  { id: 'fcnews', name: 'FC News' },
  { id: 'nfl', name: 'NFL' },
  { id: 'nba', name: 'NBA' },
  { id: 'nhl', name: 'NHL' },
]

export const teams = {
  RAY: { code: 'RAY', name: 'Rayo Vallecano', color: '#E85B5B' },
  GIR: { code: 'GIR', name: 'Girona', color: '#D9455B' },
  RMA: { code: 'RMA', name: 'Real Madrid', color: '#D8D8D8' },
  BAR: { code: 'BAR', name: 'Barcelona', color: '#7A8CFF' },
  LIV: { code: 'LIV', name: 'Liverpool', color: '#E05B5B' },
  ARS: { code: 'ARS', name: 'Arsenal', color: '#E86A6A' },
  MIL: { code: 'MIL', name: 'Milan', color: '#D96A6A' },
  INT: { code: 'INT', name: 'Inter', color: '#6A87D9' },
  SEV: { code: 'SEV', name: 'Sevilla', color: '#E07A5B' },
  BET: { code: 'BET', name: 'Betis', color: '#5BBE7A' },
  ATM: { code: 'ATM', name: 'Atlético', color: '#E05B6A' },
  VAL: { code: 'VAL', name: 'Valencia', color: '#E0A45B' },
}

export const featuredMatch = {
  id: 'fx-1',
  league: 'LaLiga',
  when: 'Vie / 11:00 pm',
  status: 'EN VIVO',
  home: { code: 'RAY', name: 'Rayo Vallecano', letter: 'R', color: '#E85B5B' },
  away: { code: 'GIR', name: 'Girona', letter: 'G', color: '#D9455B' },
  venue: 'LaLiga',
  viewers: '4.2K',
  likes: 45,
  comments: 10,
  odds: { home: 2.15, draw: 3.30, away: 3.45 },
  stats: { possessionHome: 55, possessionAway: 45, shotsHome: 11, shotsAway: 8, xgHome: 1.2, xgAway: 0.9 },
}

export const liveMatches = [
  {
    id: 'lv-1',
    period: '2T / 67\u2032',
    home: 'Real Madrid',
    away: 'Barcelona',
    score: '2 - 1',
    possessionHome: 62,
    possessionAway: 38,
    league: 'LaLiga',
    odds: { home: 1.85, draw: 3.60, away: 4.20 },
  },
  {
    id: 'lv-2',
    period: '2T / 53\u2032',
    home: 'Liverpool',
    away: 'Arsenal',
    score: '1 - 0',
    possessionHome: 58,
    possessionAway: 42,
    league: 'Premier League',
    odds: { home: 1.70, draw: 3.80, away: 4.60 },
  },
  {
    id: 'lv-3',
    period: '1T / 34\u2032',
    home: 'Milan',
    away: 'Inter',
    score: '0 - 0',
    possessionHome: 48,
    possessionAway: 52,
    league: 'Serie A',
    odds: { home: 2.40, draw: 3.20, away: 2.95 },
  },
]

export const upcomingMatches = [
  { id: 'up-1', when: 'Sáb / 2:00 pm', home: 'Sevilla', away: 'Betis', league: 'LaLiga', odds: { home: 2.30, draw: 3.25, away: 3.10 } },
  { id: 'up-2', when: 'Sáb / 5:15 pm', home: 'Atlético', away: 'Valencia', league: 'LaLiga', odds: { home: 1.60, draw: 3.90, away: 5.50 } },
  { id: 'up-3', when: 'Dom / 12:30 pm', home: 'Real Madrid', away: 'Sevilla', league: 'LaLiga', odds: { home: 1.35, draw: 5.00, away: 8.00 } },
  { id: 'up-4', when: 'Dom / 4:00 pm', home: 'Barcelona', away: 'Betis', league: 'LaLiga', odds: { home: 1.50, draw: 4.40, away: 6.25 } },
]

export const news = [
  {
    id: 'n-1',
    source: 'FC News',
    author: 'NewsSleeperFC',
    age: '18h',
    badge: 'DESTACADO',
    title: 'Analiza antes de predecir',
    text: 'Consulta forma reciente, posesión, tiros y rendimiento para construir mejores análisis deportivos.',
    watermark: 'SPORTS ANALYSIS',
    cta: 'Leer más',
  },
  {
    id: 'n-2',
    source: 'FC News',
    author: 'StatsLab',
    age: '1d',
    badge: 'ESTADÍSTICAS',
    title: 'El margen del libro: por qué la suma supera el 100%',
    text: 'La probabilidad implícita revela cuánto cobra el mercado por el servicio. Aprende a calcular el overround con cuotas reales.',
    watermark: 'IMPLIED PROB',
    cta: 'Leer más',
  },
]

// Fantasy: jugadores de demostración para armar equipos.
export const fantasyPlayers = [
  { id: 'fp-1', name: 'Unai Simón', team: 'ATH', pos: 'POR', price: 5.5, form: 7.8 },
  { id: 'fp-2', name: 'Courtois', team: 'RMA', pos: 'POR', price: 6.2, form: 8.1 },
  { id: 'fp-3', name: 'Carvajal', team: 'RMA', pos: 'DEF', price: 6.8, form: 7.4 },
  { id: 'fp-4', name: 'Koundé', team: 'BAR', pos: 'DEF', price: 6.5, form: 7.9 },
  { id: 'fp-5', name: 'Giménez', team: 'ATM', pos: 'DEF', price: 5.9, form: 7.1 },
  { id: 'fp-6', name: 'Cucurella', team: 'CHE', pos: 'DEF', price: 5.4, form: 7.6 },
  { id: 'fp-7', name: 'Pedri', team: 'BAR', pos: 'MED', price: 8.9, form: 8.6 },
  { id: 'fp-8', name: 'Bellingham', team: 'RMA', pos: 'MED', price: 9.4, form: 9.0 },
  { id: 'fp-9', name: 'Griezmann', team: 'ATM', pos: 'MED', price: 8.1, form: 8.2 },
  { id: 'fp-10', name: 'Fede Valverde', team: 'RMA', pos: 'MED', price: 7.7, form: 7.9 },
  { id: 'fp-11', name: 'Lewandowski', team: 'BAR', pos: 'DEL', price: 9.6, form: 8.8 },
  { id: 'fp-12', name: 'Vinícius', team: 'RMA', pos: 'DEL', price: 9.8, form: 9.2 },
  { id: 'fp-13', name: 'Morata', team: 'ATM', pos: 'DEL', price: 7.2, form: 7.3 },
  { id: 'fp-14', name: 'Oyarzabal', team: 'RSO', pos: 'DEL', price: 7.0, form: 7.7 },
]

export const fantasyPositions = ['POR', 'DEF', 'MED', 'DEL']
