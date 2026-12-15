# Módulo de IA de BetGO

Servicio **educativo** de machine learning, asistente y recomendaciones para la
plataforma BetGO (18+, **sin dinero real**, saldo virtual BG).

> **Aviso de datos y uso**: los datasets de entrenamiento iniciales son
> **sintéticos** (etiquetados `fuente = sintetico`) y NO representan estadísticas
> históricas reales. Ninguna estimación del modelo garantiza resultados deportivos
> ni constituye asesoramiento financiero. Uso exclusivamente didáctico.

Este módulo se integra como un servicio FastAPI interno (puerto **8001**). El
backend Express actúa como pasarela autenticada (`/api/ai/*`). **No** modifica
`server/`, `src/`, `db/` ni otras carpetas del repositorio.

## Estructura

```
ai/
├── app.py                 # FastAPI: /health, /ai/status, /ml/analyze-scenario,
│                          #          /ml/predict, /assistant, /recommendations
├── config.py              # variables de entorno
├── start.ps1              # arranque del servicio
├── requirements.txt
├── .env.example
├── ml/
│   ├── dataset.py         # generación de CSV (python -m ml.dataset)
│   ├── prepare.py         # limpieza, codificación, escalado, split
│   ├── train.py           # entrenamiento real (python -m ml.train)
│   ├── predict.py         # inferencia + explicabilidad
│   └── models/            # modelo_resultados.joblib + metadatos + reporte
├── assistant/
│   ├── retriever.py       # BM25-lite sobre lecciones/cursos/preguntas (BD real)
│   ├── conversacion.py    # capa conversacional local (NO es un LLM)
│   ├── llm.py             # cliente httpx compatible OpenAI (opcional)
│   └── prompts.py         # guardrails educativos
├── recommender/
│   └── engine.py          # recomendaciones por progreso real del usuario
├── data/
│   ├── dataset_partidos.csv
│   ├── dataset_cuotas.csv
│   ├── dataset_ejercicios.csv
│   ├── dataset_conversacion.csv
│   ├── diccionario_datos.md
│   ├── diccionario_conversacion.md
│   └── knowledge.md       # apuntes de apoyo al retriever
└── tests/                 # pytest
```

## Instalación

```powershell
# 1) Crea el venv dedicado (Python 3.12)
& $env:MIMO_PYTHON -m venv C:\Users\axelo\XiaomiMiMoProjects\BetGO\ai\.venv

# 2) Instala dependencias
C:\Users\axelo\XiaomiMiMoProjects\BetGO\ai\.venv\Scripts\python.exe -m pip install --upgrade pip
C:\Users\axelo\XiaomiMiMoProjects\BetGO\ai\.venv\Scripts\python.exe -m pip install -r C:\Users\axelo\XiaomiMiMoProjects\BetGO\ai\requirements.txt
```

Todos los comandos siguientes usan `ai\.venv\Scripts\python.exe` con el cwd en `ai/`.

## Variables de entorno

Copia `ai/.env.example` a `ai/.env` (no se sube al repositorio) o exporta las variables:

| Variable | Descripción | Por defecto |
| --- | --- | --- |
| `AI_SERVICE_TOKEN` | Secreto interno Express ↔ servicio IA (cabecera `X-AI-Service-Token`) | `betgo-ai-dev-token` |
| `AI_DB_PATH` | Ruta a `db/betgo.sqlite` (relativa a `ai/` o absoluta) | `../db/betgo.sqlite` |
| `AI_LLM_API_KEY` | Clave del proveedor compatible OpenAI (opcional) | *(vacío → `recuperacion_local`)* |
| `AI_LLM_BASE_URL` | Endpoint base del proveedor | `https://api.openai.com/v1` |
| `AI_LLM_MODEL` | Modelo de lenguaje | `gpt-4o-mini` |
| `AI_SERVICE_PORT` | Puerto del servicio | `8001` |

Si `AI_LLM_API_KEY` está vacío, el asistente **no** simula un LLM: responde con
`proveedor: "recuperacion_local"` y solo con el material real recuperado.

## Generar datasets

```powershell
ai\.venv\Scripts\python.exe -m ml.dataset
```

Crea en `ai/data/`:

- `dataset_partidos.csv` (~6000 partidos sintéticos, semilla 42)
- `dataset_cuotas.csv` (cuotas + implícitas + margen + EV)
- `dataset_ejercicios.csv` (derivado de preguntas/respuestas reales de la BD)
- `diccionario_datos.md`

La validación de tipos, dominios y unicidad aborta la generación si falla.

## Dataset de conversación orgánica

`ai/data/dataset_conversacion.csv` (UTF-8) alimenta la capa local
`assistant/conversacion.py`. **No es un LLM**: detecta intents conversacionales
y elige una variante de respuesta del dataset. El `proveedor` resultante es
`"conversacion_local"`.

| Columna | Descripción |
| --- | --- |
| `intent` | Intención conversacional |
| `ejemplo_usuario` | Mensaje de usuario representativo (con y sin tildes) |
| `variante_respuesta` | Respuesta orgánica en español cercano-profesional |
| `tono` | `cercano` / `profesional` / `entusiasta` / `honesto` |

Intents cubiertos:

| intent | Ejemplos típicos |
| --- | --- |
| `saludo` | hola, buenas, qué tal, holaaa, hey |
| `despedida` | adiós, nos vemos, hasta luego, chao |
| `agradecimiento` | gracias, muchas gracias, thx |
| `animo` | ánimo, vamos a por ello, tengo ganas de aprender |
| `capacidades` | qué puedes hacer, para qué sirves, ayuda |
| `identidad` | quién eres, cómo te llamas |
| `estado_animo` | cómo estás, qué tal estás |
| `broma` | cuéntame un chiste, hazme reír |
| `fuera_de_tema` | dime el clima, cuéntame las noticias |
| `navegacion` | dónde están las lecciones, cómo uso la app, dónde está el simulador |
| `xp_niveles` | cómo gano XP, para qué sirve la racha, cómo subo de nivel |

Detección: normalización (minúsculas, sin tildes, sin signos) + ejemplos del
dataset + patrones con prioridad (`gracias` gana sobre ambigüedades;
`hola que tal` → `saludo`). Solo frases cortas típicas; las preguntas de
contenido van al flujo educativo del retriever.

Rotación de variantes: `conversacion.responder(mensaje, seed=None)` usa
**aleatoriedad real** en cada llamada (sin semilla fija), de modo que dos
«hola» seguidos pueden recibir respuestas distintas. Con `seed` la elección es
determinista (hash de mensaje+seed) para tests.

Detalle en [`data/diccionario_conversacion.md`](data/diccionario_conversacion.md).

### Cómo ampliar la conversación / cargar CSVs

El loader de `assistant/conversacion.py` fusiona al arrancar (y con
`conversacion.recargar()`):

1. El **principal** `ai/data/dataset_conversacion.csv`.
2. Cualquier extra que coincida con `ai/data/conversacion_*.csv` (mismas
   columnas: `intent`, `ejemplo_usuario`, `variante_respuesta`, `tono`).

Para ampliar la conversación basta con soltar un archivo, por ejemplo
`ai/data/conversacion_saludos_extra.csv`:

```csv
intent,ejemplo_usuario,variante_respuesta,tono
saludo,holi,Si estás por aquí, empecemos por lo que más te cueste.,cercano
navegacion,dónde está Ranking,"Ranking está en la navegación principal, junto a Misiones y Logros.",profesional
```

Reglas:

- Encoding **UTF-8**, cabecera exacta de las 4 columnas.
- El `intent` puede ser uno existente (suma ejemplos/variantes) o uno nuevo.
- Variante sin emojis ni fórmulas repetidas; tono cercano-profesional.
- El servicio los fusiona al arrancar; tras soltar un CSV nuevo, reinicia el
  servicio (o llama a `conversacion.recargar()`) para recargar.
- Las filas añadidas con `POST /conversacion` se escriben **solo** en el CSV
  principal; los extras se leen pero no se modifican.

## Entrenar

```powershell
ai\.venv\Scripts\python.exe -m ml.train
```

Compara LogisticRegression, DecisionTree y RandomForest (CV estratificada 5-fold),
selecciona por F1-macro (desempate log-loss) y exporta:

- `ml/models/modelo_resultados.joblib` — pipeline completo (prepro + clasificador)
- `ml/models/metadatos.json` — features, distribución de clases, hash del dataset,
  métricas **reales** por modelo y del seleccionado
- `ml/models/reporte_evaluacion.json` — matriz de confusión, métricas por liga,
  calibración (reliability)

## Arrancar el servicio

```powershell
# opción A
ai\start.ps1

# opción B
ai\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8001
```

Comprobación:

```powershell
curl http://127.0.0.1:8001/health -H "X-AI-Service-Token: betgo-ai-dev-token"
```

```json
{"status":"ok","model_loaded":true,"model_version":"1.0.0","llm_provider":"recuperacion_local","dataset_version":"1.0.0"}
```

## Endpoints (todos exigen `X-AI-Service-Token`)

### GET `/health`

Estado del servicio y del modelo.

### GET `/ai/status`

Estado completo del módulo para el frontend. Métricas leídas de
`ml/models/metadatos.json` (nunca inventadas). Ejemplo:

```json
{
  "status": "ok",
  "model_loaded": true,
  "model_version": "1.0.0",
  "dataset_version": "1.0.0",
  "llm_provider": "recuperacion_local",
  "ganador": "logistic_regression",
  "metricas": {
    "accuracy": 0.4875,
    "f1_macro": 0.4775,
    "roc_auc_ovr_macro": 0.6701,
    "log_loss": 1.0122,
    "precision_macro": 0.48,
    "recall_macro": 0.48
  },
  "comparativa_modelos": [
    {"modelo": "logistic_regression", "f1_macro": 0.4775, "accuracy": 0.4875,
     "roc_auc_ovr_macro": 0.6701, "cv_f1_macro_mean": 0.4799}
  ],
  "datasets": [
    {"archivo": "dataset_partidos.csv", "filas": 6000, "columnas": 15, "fuente": "sintetico"}
  ],
  "conversacion": {
    "intents": 11,
    "ejemplos": 120,
    "variantes": 77,
    "archivos": ["dataset_conversacion.csv"]
  },
  "entrenamiento": {"fecha": "...", "features": ["..."], "clases": {}},
  "advertencia": "Estimación educativa; no garantiza resultados ni constituye asesoramiento financiero."
}
```

Campos faltantes → `null` (nunca datos inventados). `datasets` cuenta filas y
columnas de los `.csv` de `ai/data/`.

### POST `/ml/analyze-scenario`

```json
{
  "partido_id": 123,
  "equipo_local": "Real Madrid",
  "equipo_visitante": "Barcelona",
  "liga": "LaLiga",
  "features": {
    "es_local_bin": 1,
    "forma_puntos_5": 8.0,
    "prom_goles_favor": 2.1,
    "prom_goles_contra": 0.9,
    "prom_tiros_puerta": 15.0,
    "prom_posesion_pct": 56.0,
    "dias_descanso": 5.0,
    "racha_sin_ganar": 0.0,
    "rating_elo": 1750.0,
    "liga": "LaLiga"
  },
  "cuota_local": 1.85,
  "cuota_empate": 3.60,
  "cuota_visitante": 4.20,
  "resultado_elegido": "local",
  "stake": 50
}
```

Respuesta: `probabilidades`, `datos_suficientes`, `variables_influyentes`,
`comparativa_cuota` (prob_implicita, prob_modelo, margen_pct, valor_esperado_bg,
lectura), `explicacion`, `advertencia`, `modelo_version`.

Si `features` es `null`, se intentan derivar de la BD (estadísticas del partido).
Si no hay features mínimas → `datos_suficientes: false` **sin inventar**
probabilidades.

### POST `/ml/predict`

```json
{"features": {"es_local_bin": 1, "forma_puntos_5": 7, "prom_goles_favor": 1.5,
              "prom_goles_contra": 1.2, "rating_elo": 1600, "liga": "LaLiga"}}
```

Validación estricta (422 si el formato o los rangos son inválidos). Misma forma de
predicción que analyze-scenario.

### POST `/assistant`

```json
{
  "mensaje": "¿Qué es la probabilidad implícita?",
  "historial": [{"rol": "usuario", "texto": "hola"}]
}
```

```json
{"respuesta": "...", "fuentes": [{"tipo": "leccion", "id": 4, "titulo": "Probabilidad implícita"}], "proveedor": "recuperacion_local"}
```

Flujo:

1. **Intents conversacionales** (saludo, despedida, agradecimiento, capacidades…)
   → `assistant/conversacion.py` responde con variantes del dataset
   (`proveedor: "conversacion_local"`, `fuentes: []`). Si hay `AI_LLM_API_KEY`,
   el intent puede ir al LLM (`proveedor: "llm"`).
2. **Preguntas de contenido** → retriever sobre la BD real; si hay clave LLM,
   llamada HTTP real al proveedor; si no, respuesta **exclusivamente** con el
   material recuperado (`proveedor: "recuperacion_local"`).
3. Si el retriever no encuentra material → conducta honesta «no está en el
   material» (sin inventar lecciones).

`proveedor` ∈ `"llm" | "recuperacion_local" | "conversacion_local"`. Nunca se
finge un LLM.

### GET `/conversacion`

Agregado del dataset de conversación (CSV principal + extras `conversacion_*.csv`):

```json
{
  "intents": [
    {"intent": "saludo", "ejemplos": ["hola", "buenas"], "variantes": ["¡Hola! ...", "..."]}
  ],
  "total_filas": 158,
  "archivos": ["dataset_conversacion.csv"]
}
```

### POST `/conversacion`

Añade una fila al CSV principal y la registra en memoria (para integrar en el
panel admin):

```json
{
  "intent": "saludo",
  "ejemplo_usuario": "hola de nuevo",
  "variante_respuesta": "Otra vez por aquí. ¿Seguimos con el curso?",
  "tono": "cercano"
}
```

```json
{"ok": true, "fila": {"intent": "saludo", "...": "..."}, "total_filas": 159}
```

Validación: `intent`, `ejemplo_usuario` y `variante_respuesta` obligatorios,
longitud 1–300 (422 con detalle si es inválido). `tono` es opcional.

### POST `/recommendations`

```json
{"usuario_id": 8}
```

```json
{
  "temas_debiles": [{"tema": "probabilidad implícita", "tasa_acierto": 0.33, "intentos": 3}],
  "recomendaciones": [{"tipo": "leccion", "id": 4, "titulo": "...", "razon": "fallaste X de Y en Z"}],
  "explicacion": "..."
}
```

Lectura solo del usuario indicado en la BD real (respuestas, progreso,
simulaciones). Temas < 0.7 con ≥ 2 intentos = débiles. Con pocos datos → listas
vacías + explicación honesta.

## Ejemplos curl

```powershell
$T = "betgo-ai-dev-token"
$H = @{"X-AI-Service-Token" = $T}

curl.exe -s http://127.0.0.1:8001/health -H "X-AI-Service-Token: $T"

curl.exe -s http://127.0.0.1:8001/ai/status -H "X-AI-Service-Token: $T"

curl.exe -s -X POST http://127.0.0.1:8001/ml/analyze-scenario `
  -H "X-AI-Service-Token: $T" -H "Content-Type: application/json" `
  -d '{\"partido_id\":null,\"equipo_local\":\"Arsenal\",\"equipo_visitante\":\"Chelsea\",\"liga\":\"Premier League\",\"features\":{\"es_local_bin\":1,\"forma_puntos_5\":8,\"prom_goles_favor\":2,\"prom_goles_contra\":0.8,\"prom_tiros_puerta\":16,\"prom_posesion_pct\":58,\"dias_descanso\":6,\"racha_sin_ganar\":0,\"rating_elo\":1750,\"liga\":\"Premier League\"},\"cuota_local\":1.8,\"cuota_empate\":3.6,\"cuota_visitante\":4.2,\"resultado_elegido\":\"local\",\"stake\":50}'

curl.exe -s -X POST http://127.0.0.1:8001/assistant `
  -H "X-AI-Service-Token: $T" -H "Content-Type: application/json" `
  -d '{\"mensaje\":\"hola\"}'

curl.exe -s -X POST http://127.0.0.1:8001/assistant `
  -H "X-AI-Service-Token: $T" -H "Content-Type: application/json" `
  -d '{\"mensaje\":\"qué puedes hacer\"}'

curl.exe -s -X POST http://127.0.0.1:8001/assistant `
  -H "X-AI-Service-Token: $T" -H "Content-Type: application/json" `
  -d '{\"mensaje\":\"¿Qué es el valor esperado?\"}'

curl.exe -s -X POST http://127.0.0.1:8001/recommendations `
  -H "X-AI-Service-Token: $T" -H "Content-Type: application/json" `
  -d '{\"usuario_id\":8}'
```

## Pruebas

```powershell
ai\.venv\Scripts\python.exe -m pytest ai/tests -q
```

Cubren: auth 401, generación de datasets, pipeline de preparación/entrenamiento,
inferencia, analyze-scenario, asistente (incl. mock de proveedor y capa
conversacional), rotación de variantes, intents `navegacion`/`xp_niveles`,
`GET`/`POST /conversacion`, carga de CSVs extra, `/ai/status` y recomendaciones.

## Contrato con Express (referencia)

Express expone `/api/ai/*` y reenvía a este servicio con `X-AI-Service-Token`:

| Express | Servicio IA |
| --- | --- |
| `POST /api/ai/analyze-scenario` | `POST /ml/analyze-scenario` |
| `POST /api/ai/assistant` | `POST /assistant` |
| `POST /api/ai/recommendations` | `POST /recommendations` |
| `GET /api/ai/health` | `GET /health` |
| `GET /api/ai/status` | `GET /ai/status` |
| `GET /api/ai/conversacion` | `GET /conversacion` |
| `POST /api/ai/conversacion` | `POST /conversacion` |
| `POST /api/ai/predict` | `POST /ml/predict` |

La autenticación de usuarios y la validación de permisos se mantienen en Express.

## Limitaciones y uso responsable

- Datos de entrenamiento **sintéticos** declarados (`fuente = sintetico`).
- Sin garantías de resultado; no es asesoramiento financiero.
- El asistente solo cita contenido real de lecciones/cursos; si no hay material,
  lo dice explícitamente.
- El recomendador usa solo los datos del usuario indicado (privacidad).
- Las claves LLM permanecen en el servidor (`.env`), nunca en el frontend.
