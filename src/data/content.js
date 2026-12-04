// Rutas de aprendizaje, lecciones y cuestionarios.

export const routes = [
  {
    id: 'fundamentos',
    order: 1,
    icon: 'compass',
    title: 'Fundamentos',
    tag: 'Nivel 1',
    description: 'Qué son las apuestas deportivas, las cuotas y la probabilidad básica.',
    color: '#5B9CFF',
    lessons: [
      {
        id: 'f-1',
        title: '¿Qué es una apuesta deportiva?',
        minutes: 6,
        summary: 'Definición, origen de las cuotas y por qué este curso no usa dinero real.',
        body: [
          'Una apuesta deportiva es un acuerdo sobre el resultado de un evento deportivo. En esta plataforma se estudia únicamente su lógica matemática y estadística: no hay depósitos, retiros ni dinero real.',
          'El libro de apuestas publica una cuota por cada resultado posible. Esa cuota resume cuánto se pagaría por cada unidad apostada y, al revés, qué probabilidad le asigna el mercado.',
          'BetGO usa saldo virtual (BG) para practicar. El objetivo es que sepas interpretar números, no que arriesgues dinero.',
        ],
        quiz: [
          {
            q: '¿Cuál es el propósito principal de BetGO?',
            options: ['Apostar dinero real', 'Aprender probabilidad y análisis con saldo virtual', 'Vender pronósticos', 'Retirar ganancias'],
            correct: 1,
          },
          {
            q: 'La cuota publicada por un libro de apuestas representa:',
            options: ['El resultado garantizado', 'El pago potencial y la probabilidad implícita del mercado', 'La estadística del equipo', 'El número de goles'],
            correct: 1,
          },
          {
            q: 'En BetGO el saldo virtual (BG):',
            options: ['Se deposita con tarjeta', 'Sirve solo para practicar y no tiene valor monetario', 'Se puede retirar', 'Es una criptomoneda'],
            correct: 1,
          },
        ],
      },
      {
        id: 'f-2',
        title: 'Cuotas decimales',
        minutes: 8,
        summary: 'Cómo leer una cuota decimal y convertirla en ganancia potencial.',
        body: [
          'La cuota decimal indica el pago total bruto por cada unidad apostada (stake). Ganancia neta = stake × (cuota − 1).',
          'Ejemplo: con una cuota de 2.00 y un stake virtual de 100 BG, el retorno total sería 200 BG (100 de ganancia neta) si aciertas.',
          'Cuotas más altas implican resultados que el mercado considera menos probables. Comparar cuotas es comparar escenarios de riesgo.',
        ],
        quiz: [
          {
            q: '¿Qué retorno total da una cuota decimal de 2.00 con 100 BG?',
            options: ['100 BG', '150 BG', '200 BG', '2.00 BG'],
            correct: 2,
          },
          {
            q: 'La ganancia neta con cuota 3.50 y stake 40 BG es:',
            options: ['40 BG', '100 BG', '140 BG', '35 BG'],
            correct: 1,
          },
          {
            q: 'Una cuota decimal de 1.20 corresponde a un resultado que el mercado considera:',
            options: ['Muy poco probable', 'Moderado', 'Muy probable', 'Imposible'],
            correct: 2,
          },
        ],
      },
      {
        id: 'f-3',
        title: 'Probabilidad básica',
        minutes: 8,
        summary: 'Frecuencia relativa, espacio muestral y eventos simples.',
        body: [
          'La probabilidad de un evento A es P(A) = casos favorables / casos posibles, con valores entre 0 y 1.',
          'Si un equipo gana 9 de 30 partidos, su frecuencia relativa de victoria es 0.30 (30%). Eso es una estimación empírica, no una garantía.',
          'La probabilidad clásica asume resultados igualmente probables; la frecuentista usa datos observados. En deporte casi siempre trabajamos con datos.',
        ],
        quiz: [
          {
            q: 'Si un equipo ganó 9 de 30 partidos, su frecuencia relativa de victoria es:',
            options: ['0.09', '0.30', '0.33', '0.90'],
            correct: 1,
          },
          {
            q: 'La probabilidad de un evento imposible vale:',
            options: ['0', '0.5', '1', 'Depende'],
            correct: 0,
          },
          {
            q: 'P(A) siempre cumple que:',
            options: ['P(A) > 1', '0 ≤ P(A) ≤ 1', 'P(A) = casos posibles / favorables', 'P(A) es negativa'],
            correct: 1,
          },
        ],
      },
    ],
  },
  {
    id: 'probabilidad',
    order: 2,
    icon: 'chart',
    title: 'Probabilidad',
    tag: 'Nivel 2',
    description: 'Probabilidad implícita, probabilidad matemática, riesgo y valor esperado.',
    color: '#38BDF8',
    lessons: [
      {
        id: 'p-1',
        title: 'Probabilidad implícita',
        minutes: 9,
        summary: 'Convertir cuotas en probabilidades y detectar el margen del mercado.',
        body: [
          'Probabilidad implícita = 1 / cuota decimal. Una cuota de 2.00 implica 50%; una de 1.25 implica 80%.',
          'Si sumas las probabilidades implícitas de todos los resultados de un partido, el total supera 100%. El exceso es el margen (overround) del libro.',
          'Ejemplo: cuotas 2.10 / 3.40 / 3.60 → 47.6% + 29.4% + 27.8% = 104.8%. El margen es 4.8%.',
        ],
        quiz: [
          {
            q: 'La probabilidad implícita de una cuota de 2.00 es:',
            options: ['25%', '40%', '50%', '100%'],
            correct: 2,
          },
          {
            q: 'La suma de probabilidades implícitas de un mercado suele ser:',
            options: ['Exactamente 100%', 'Menor que 100%', 'Mayor que 100%', '0%'],
            correct: 2,
          },
          {
            q: 'El exceso sobre el 100% en la suma de implícitas se llama:',
            options: ['Valor esperado', 'Margen u overround', 'Varianza', 'Cuota justa'],
            correct: 1,
          },
        ],
      },
      {
        id: 'p-2',
        title: 'Riesgo y valor esperado',
        minutes: 10,
        summary: 'EV, volatilidad y por qué aciertos frecuentes no implican beneficio.',
        body: [
          'Valor esperado (EV) = P(acierto) × ganancia neta − P(fallo) × stake. Si el EV es negativo, el mercado te cobra caro el riesgo.',
          'Apostar a cuotas bajas con frecuencia alta puede seguir generando pérdidas si la probabilidad real es menor que la implícita.',
          'El riesgo no solo es la probabilidad de error: también es cuánto puedes perder y qué tan variable es el resultado.',
        ],
        quiz: [
          {
            q: 'El valor esperado negativo indica que:',
            options: ['Ganarás seguro', 'A largo plazo el escenario pierde', 'La cuota es alta', 'No hay riesgo'],
            correct: 1,
          },
          {
            q: 'EV se calcula como:',
            options: ['Cuota × stake', 'P(acierto) × ganancia − P(fallo) × stake', 'Stake / cuota', '1 / cuota'],
            correct: 1,
          },
          {
            q: 'Una cuota baja con alta frecuencia de acierto:',
            options: ['Siempre es buena decisión', 'Puede ser mala si la probabilidad real es menor que la implícita', 'No tiene riesgo', 'Garantiza beneficio'],
            correct: 1,
          },
        ],
      },
    ],
  },
  {
    id: 'estadistica',
    order: 3,
    icon: 'brain',
    title: 'Estadística deportiva',
    tag: 'Nivel 3',
    description: 'Promedios, tendencias, rendimiento de equipos e interpretación de datos.',
    color: '#22D3EE',
    lessons: [
      {
        id: 'e-1',
        title: 'Promedios y tendencias',
        minutes: 9,
        summary: 'Media, mediana, rachas y muestras pequeñas.',
        body: [
          'El promedio de goles por partido resume rendimiento, pero esconde la variabilidad: 1 gol siempre ≠ 0, 2, 0, 2, 1 goles.',
          'Una racha (forma reciente) pesa más que la media anual cuando el contexto del equipo cambió (lesiones, entrenador, calendario).',
          'Cuidado con las muestras pequeñas: 3 partidos no definen la calidad de un equipo.',
        ],
        quiz: [
          {
            q: '¿Qué limitación tienen los promedios?',
            options: ['Ocultan la variabilidad', 'Son imposibles de calcular', 'Solo sirven en fútbol', 'No se pueden redondear'],
            correct: 0,
          },
          {
            q: 'La forma reciente (últimos 5 partidos) es útil porque:',
            options: ['Garantiza el próximo resultado', 'Refleja el contexto actual del equipo', 'Elimina el azar', 'Es más fácil de leer'],
            correct: 1,
          },
          {
            q: 'Una muestra de 3 partidos es:',
            options: ['Suficiente para predecir', 'Demasiado pequeña para conclusiones firmes', 'El estándar estadístico', 'Igual que 30 partidos'],
            correct: 1,
          },
        ],
      },
      {
        id: 'e-2',
        title: 'Enfrentamientos directos (H2H)',
        minutes: 8,
        summary: 'Cómo leer el historial sin sobrevalorarlo.',
        body: [
          'El H2H aporta contexto (estilos, rivalidad), pero los equipos cambian: plantillas, cuerpo técnico y forma actual distorsionan el historial.',
          'Úsalo como una señal más dentro del análisis, nunca como argumento único.',
          'Preguntas útiles: ¿cuántos de esos partidos son recientes?, ¿se jugaron con plantillas similares?, ¿en qué condición (local/visita)?',
        ],
        quiz: [
          {
            q: 'El historial H2H debe usarse:',
            options: ['Como único criterio', 'Como una señal más dentro del análisis', 'Nunca', 'Solo si hay más de 50 partidos'],
            correct: 1,
          },
          {
            q: '¿Qué distorsiona el H2H?',
            options: ['El color del uniforme', 'Cambios de plantilla, técnico y forma actual', 'La hora del partido', 'El precio de la entrada'],
            correct: 1,
          },
          {
            q: 'Antes de citar un H2H conviene preguntarse:',
            options: ['Si el árbitro es el mismo', 'Cuántos partidos son recientes y en qué condición', 'Cuántos seguidores tiene el equipo', 'El clima de la ciudad'],
            correct: 1,
          },
        ],
      },
    ],
  },
  {
    id: 'analisis',
    order: 4,
    icon: 'layers',
    title: 'Análisis',
    tag: 'Nivel 4',
    description: 'Comparación de equipos, interpretación de datos y análisis de escenarios.',
    color: '#A5B4FC',
    lessons: [
      {
        id: 'a-1',
        title: 'Comparar equipos con datos',
        minutes: 10,
        summary: 'Métricas clave: xG, posesión, tiros, ritmo y eficiencia.',
        body: [
          'Comparar equipos es comparar procesos, no solo resultados. Métricas como goles esperados (xG), tiros a puerta y presión indican calidad de juego.',
          'La posesión por sí sola no dice quién domina: un equipo puede tener el 70% y generar poco peligro.',
          'Construye tu análisis con 3–5 métricas relevantes y explica por qué importan en ese partido concreto.',
        ],
        quiz: [
          {
            q: 'Los goles esperados (xG) miden:',
            options: ['Los goles ya marcados', 'La calidad de las ocasiones creadas', 'El número de faltas', 'La posesión'],
            correct: 1,
          },
          {
            q: 'Alta posesión sin ocasiones indica:',
            options: ['Dominio total', 'Control estéril o estilo conservador', 'Victoria segura', 'Mala defensa'],
            correct: 1,
          },
          {
            q: 'Un buen análisis comparativo usa:',
            options: ['Un solo dato', 'Varias métricas relevantes con contexto', 'Solo el resultado del último partido', 'La cuota del mercado'],
            correct: 1,
          },
        ],
      },
      {
        id: 'a-2',
        title: 'Análisis de escenarios',
        minutes: 10,
        summary: 'Trabajar con hipótesis: localía, bajas, ritmo y clima.',
        body: [
          'Un escenario combina factores: localía, lesiones, calendario, estilo y motivación. Analizar es plantear hipótesis y contrastarlas con datos.',
          'Ejemplo: "Si el equipo visitante presiona alto y el local juega en largo, habrá más transiciones" es una hipótesis verificable.',
          'Un buen análisis declara sus supuestos. Si cambian los supuestos, puede cambiar la conclusión.',
        ],
        quiz: [
          {
            q: 'Un escenario de análisis combina:',
            options: ['Solo la cuota', 'Factores como localía, bajas, estilo y calendario', 'Únicamente el H2H', 'La predicción del público'],
            correct: 1,
          },
          {
            q: 'Una hipótesis de análisis debe:',
            options: ['Ser infalible', 'Estar declarada y poder contrastarse con datos', 'Basarse solo en intuición', 'Ignorar el contexto'],
            correct: 1,
          },
          {
            q: 'Si cambian los supuestos del escenario:',
            options: ['Nada cambia', 'Puede cambiar la conclusión', 'El análisis sigue válido siempre', 'Se elimina el riesgo'],
            correct: 1,
          },
        ],
      },
    ],
  },
  {
    id: 'simulacion',
    order: 5,
    icon: 'target',
    title: 'Simulación',
    tag: 'Nivel 5',
    description: 'Aplica lo aprendido con escenarios y saldo virtual BG.',
    color: '#93C5FD',
    lessons: [
      {
        id: 's-1',
        title: 'Del análisis a la decisión',
        minutes: 9,
        summary: 'Criterios para decidir cuándo practicar un escenario y cuándo abstenerse.',
        body: [
          'Decidir bien incluye no decidir: si tus datos no justifican un escenario, la mejor práctica es abstenerse.',
          'Define antes tu stake virtual y tu límite de pérdidas. Nunca aumentes el stake para "recuperar".',
          'Registra el motivo de cada simulación. El registro te permite aprender de aciertos y errores.',
        ],
        quiz: [
          {
            q: 'La abstención (no simular) es:',
            options: ['Un error', 'Una decisión válida cuando los datos no justifican el escenario', 'Una pérdida de XP', 'Una opción solo para expertos'],
            correct: 1,
          },
          {
            q: 'Tras una pérdida virtual, la práctica recomendada es:',
            options: ['Doblar el stake', 'Respetar el límite y revisar el análisis', 'Cambiarse de deporte', 'Simular sin registrar'],
            correct: 1,
          },
          {
            q: 'Registrar el motivo de cada simulación sirve para:',
            options: ['Ganar más XP', 'Aprender de aciertos y errores', 'Evitar el margen', 'Subir la cuota'],
            correct: 1,
          },
        ],
      },
      {
        id: 's-2',
        title: 'Gestión de bankroll virtual',
        minutes: 8,
        summary: 'Unidades, exposición y disciplina con saldo BG.',
        body: [
          'Trata tu saldo BG como una banca: define unidades (por ejemplo 1–2% del saldo) y respeta tu exposición máxima.',
          'La varianza existe incluso con buenas decisiones: una racha de pérdidas no prueba que tu análisis sea malo, ni una racha de ganancias que sea bueno.',
          'El objetivo educativo es la disciplina de proceso, no el saldo final.',
        ],
        quiz: [
          {
            q: 'Una "unidad" de bankroll virtual sirve para:',
            options: ['Apostar todo el saldo', 'Estandarizar el tamaño de cada práctica', 'Calcular el margen', 'Eliminar la varianza'],
            correct: 1,
          },
          {
            q: 'Una racha de pérdidas demuestra que:',
            options: ['Tu análisis siempre es malo', 'Puede haber varianza; conviene revisar el proceso', 'Hay que doblar stakes', 'El sistema está roto'],
            correct: 1,
          },
          {
            q: 'El objetivo educativo del simulador es:',
            options: ['Maximizar el saldo BG', 'La disciplina de proceso y el criterio', 'Ganar el ranking', 'Convertir BG en dinero'],
            correct: 1,
          },
        ],
      },
    ],
  },
]

export function getRoute(routeId) {
  return routes.find((r) => r.id === routeId) || null
}

export function getLesson(routeId, lessonId) {
  const route = getRoute(routeId)
  return route ? route.lessons.find((l) => l.id === lessonId) || null : null
}

export function allLessonIds() {
  return routes.flatMap((r) => r.lessons.map((l) => l.id))
}
