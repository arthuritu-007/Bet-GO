# Diccionario de datos — Módulo de IA BetGO

> Datasets educativos. Los registros con `fuente = sintetico` NO representan
> estadísticas históricas reales. Uso exclusivamente didáctico (18+, sin dinero real).

## 1. `dataset_partidos.csv` — escenarios deportivos

| Variable | Tipo | Descripción | Dominio |
| --- | --- | --- | --- |
| id_partido | texto | Identificador técnico (no entra al modelo) | único |
| fecha | fecha | Fecha del partido (soporta split temporal) | ISO 8601 (YYYY-MM-DD) |
| liga | categórica nominal | Competición (one-hot en el modelo) | LaLiga, Premier League, Serie A, Bundesliga, NFL, NBA, NHL |
| es_local_bin | binaria | 1 si el equipo analizado juega como local | 0 / 1 |
| forma_puntos_5 | numérica | Puntos promedio obtenidos en los últimos 5 partidos | 0 – 12 |
| prom_goles_favor | numérica | Promedio de goles a favor por partido | 0 – 15 |
| prom_goles_contra | numérica | Promedio de goles en contra por partido | 0 – 15 |
| prom_tiros_puerta | numérica | Promedio de tiros a puerta por partido | 0 – 40 |
| prom_posesion_pct | numérica | Promedio de posesión (%) | 0 – 100 |
| dias_descanso | numérica | Días desde el partido anterior del equipo | 0 – 30 |
| racha_sin_ganar | ordinal | Partidos consecutivos sin ganar (codificación ordinal) | 0 – 20 |
| rating_elo | numérica | Rating de fuerza relativa del equipo | 800 – 2200 |
| resultado | objetivo (3 clases) | Resultado observado del partido | local / empate / visitante |
| fuente | etiqueta de procedencia | Origen del registro (transparencia) | sintetico / espn_cache |

## 2. `dataset_cuotas.csv` — mercado y probabilidades

| Variable | Tipo | Descripción | Dominio |
| --- | --- | --- | --- |
| id_partido | texto | Enlace con el dataset de partidos | único |
| cuota_local | numérica | Cuota decimal del resultado local | ≥ 1,01 |
| cuota_empate | numérica | Cuota decimal del empate | ≥ 1,01 |
| cuota_visitante | numérica | Cuota decimal del resultado visitante | ≥ 1,01 |
| prob_implicita_local | numérica | Probabilidad implícita = 1 / cuota_local | 0 – 1 |
| prob_implicita_empate | numérica | Probabilidad implícita = 1 / cuota_empate | 0 – 1 |
| prob_implicita_visitante | numérica | Probabilidad implícita = 1 / cuota_visitante | 0 – 1 |
| margen_mercado_pct | numérica | Exceso sobre el 100% de la suma de implícitas | 0 – 30 |
| prob_modelo_local | numérica | Probabilidad estimada por el modelo (se rellena tras entrenar) | 0 – 1 |
| prob_modelo_empate | numérica | Probabilidad estimada por el modelo | 0 – 1 |
| prob_modelo_visitante | numérica | Probabilidad estimada por el modelo | 0 – 1 |
| valor_esperado_bg | numérica | EV educativo con stake de referencia | numérica |

## 3. `dataset_ejercicios.csv` — ejercicios y errores

| Variable | Tipo | Descripción | Dominio |
| --- | --- | --- | --- |
| id_pregunta | entero | Enlace con la tabla preguntas de la base de datos | entero |
| id_leccion | entero | Lección asociada | entero |
| id_curso | entero | Curso / ruta de la lección | entero |
| tema | categórica | Tema (título de la lección) | texto |
| dificultad | ordinal | Fácil / media / difícil (según estadísticas de acierto) | 1 – 3 |
| tasa_acierto | numérica | Proporción de aciertos históricos en la plataforma (null si sin datos) | 0 – 1 |

## 4. `dataset_conversacion.csv` — conversación orgánica del asistente

| Variable | Tipo | Descripción | Dominio |
| --- | --- | --- | --- |
| intent | categórica nominal | Intención conversacional | saludo, despedida, agradecimiento, animo, capacidades, identidad, estado_animo, broma, fuera_de_tema |
| ejemplo_usuario | texto | Mensaje de usuario representativo | libre |
| variante_respuesta | texto | Variante de respuesta orgánica (sin emojis) | libre |
| tono | categórica nominal | Tono de la variante | cercano / profesional / entusiasta / honesto |

Detalle completo en [`diccionario_conversacion.md`](diccionario_conversacion.md).
El proveedor de estas respuestas es `conversacion_local` (no es un LLM).

## Notas

- Los identificadores (`id_partido`, `id_pregunta`) no se usan como predictores.
- Las reglas de validación deportivas se aplican en `ml/prepare.py`.
- La generación es determinista con semilla 42 (`ml/dataset.py`).
- `dataset_conversacion.csv` es un archivo estático (no se regenera con
  `ml.dataset`) y alimenta la capa `assistant/conversacion.py`.
