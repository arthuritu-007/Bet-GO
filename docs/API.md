# BetGO — Contrato de la API REST

Base: `http://127.0.0.1:3001/api` · JSON · Autenticación con cabecera `Authorization: Bearer <token>`

## Roles

| Rol | Permisos |
| --- | --- |
| `admin` | Todo lo de editor + gestión de usuarios, métricas y configuración |
| `editor` | CRUD de contenido educativo, partidos, misiones y logros |
| `usuario` | Aprendizaje, simulaciones, perfil, fantasy, chatbot |

## Cuentas iniciales (seed)

| Correo | Contraseña | Rol |
| --- | --- | --- |
| `admin@betgo.local` | `Admin123!` | admin |
| `editor@betgo.local` | `Editor123!` | editor |
| `alumno@betgo.local` | `Alumno123!` | usuario |

Contraseñas con `scrypt` (node:crypto). Tokens HMAC-SHA256 con expiración de 12 h, revocables (tabla `sesiones`).

## Errores

`{ "error": "mensaje" }` con códigos: 400 validación, 401 no autenticado, 403 sin permiso, 404 no encontrado, 409 conflicto.

Toda entrada de usuario se valida en el servidor (tipos, longitudes, rangos, enums, unicidad de email).

---

## Autenticación

| Método | Ruta | Auth | Descripción |
| --- | --- | --- | --- |
| POST | `/auth/register` | — | `{nombre, email, password}` → 201 `{token, user}` (rol `usuario`) |
| POST | `/auth/login` | — | `{email, password}` → 200 `{token, user}` |
| POST | `/auth/logout` | sí | Revoca la sesión → 204 |

## Perfil

| Método | Ruta | Auth | Descripción |
| --- | --- | --- | --- |
| GET | `/me` | sí | Usuario actual (ver campos abajo) |
| PATCH | `/me` | sí | `{nombre?, tema?, tour_completado?, modo_inicio?}` → usuario |
| PATCH | `/me/password` | sí | `{actual, nueva}` → 204 |

Campos de usuario: `id, nombre, email, rol, xp, nivel, racha_dias, saldo_virtual, tema ('dark'\|'light'), tour_completado (0\|1), modo_inicio ('learn'\|'test'), estado ('activo'\|'suspendido'), ultima_actividad, creado_en`. Nunca se devuelve `password_hash`.

## Progreso y gamificación (XP calculado en el servidor)

| Método | Ruta | Descripción |
| --- | --- | --- |
| GET | `/progress` | `{xp, nivel, racha_dias, saldo_virtual, completedLessons, quizResults, missions, achievements, simulations, fantasyLineups}` |
| GET | `/ranking` | Top 20 por XP + posición propia: `[{id, nombre, nivel, xp, racha_dias, es_yo}]` |
| GET | `/missions` | Misiones con `progreso` y `reclamada` del usuario |
| POST | `/missions/:id/claim` | Reclama XP si `progreso >= objetivo` → `{xp, nivel}` |
| GET | `/achievements` | Logros con `desbloqueado` (fecha o null) |
| POST | `/missions` · PATCH/DELETE `/missions/:id` | CRUD (admin/editor) |
| POST | `/achievements` · PATCH/DELETE `/achievements/:id` | CRUD (admin/editor) |

Reglas XP (aplicadas solo en servidor): lección completada primera vez +10; quiz +5 por acierto en primer envío, +15 extra si perfecto; misión reclamada = `mision.xp`; simulación creada +20; actividad diaria +10 de racha (máx. 1 por día); plantilla fantasy publicada +12. Nivel derivado de XP: umbrales 0/300/800/1500/2500/4000/6000/9000/13000/18000 (Nivel 1–10). Logros desbloqueados automáticamente por el servidor según condiciones.

## Aprendizaje

| Método | Ruta | Auth | Descripción |
| --- | --- | --- | --- |
| GET | `/courses` | sí | Rutas con nº de lecciones y completadas por el usuario |
| GET | `/courses/:id` | sí | Ruta + lecciones (con `completada`, `quiz_correct`, `quiz_total`) |
| GET | `/lessons/:id` | sí | Lección + preguntas **sin** `correcta` + resultado previo |
| POST | `/lessons/:id/complete` | sí | `{respuestas: [int]}` (1 por pregunta, 0–3) → corrige, otorga XP → `{correct, total, xpGained, xp, nivel}` |
| POST | `/courses` · PATCH/DELETE `/courses/:id` | editor | CRUD rutas |
| POST | `/courses/:id/lessons` · PATCH/DELETE `/lessons/:id` | editor | CRUD lecciones |
| GET | `/lessons/:id/questions` | editor | Preguntas con `correcta` |
| POST | `/lessons/:id/questions` · PATCH/DELETE `/questions/:id` | editor | CRUD preguntas |

## Partidos y datos deportivos reales

Fuente real: **ESPN public site API** (`https://site.api.espn.com/apis/site/v2/sports/...`) sin clave, con caché en SQLite.

| Método | Ruta | Auth | Descripción |
| --- | --- | --- | --- |
| GET | `/matches` | sí | `?estado=en_vivo\|programado\|finalizado&liga=&q=` — partidos con cuotas decimales |
| GET | `/matches/:id` | sí | Detalle + estadísticas |
| POST | `/matches/sync` | editor | Sincroniza desde ESPN (LaLiga `soccer/esp.1`, Premier `soccer/eng.1`, Serie A `soccer/ita.1`, NFL `football/nfl`, NBA `basketball/nba`, NHL `hockey/nhl`) y **liquida simulaciones pendientes** con resultados reales → `{sincronizados, liquidadas}` |
| POST | `/matches` · PATCH/DELETE `/matches/:id` | editor | CRUD manual |
| GET | `/sports/leagues` | sí | Ligas configuradas con estado de la última sincronización |

Mapeo de datos ESPN → tabla `partidos`: equipos, logos, marcador, `estado` (`pre`→`programado`, `in`→`en_vivo`, `post`→`finalizado`), fecha, cuotas (moneyline americano → decimal, si el evento las publica).

## Simulaciones (saldo virtual BG, sin dinero real)

| Método | Ruta | Auth | Descripción |
| --- | --- | --- | --- |
| GET | `/simulations` | sí | Propias (admin puede `?todas=1`) |
| POST | `/simulations` | sí | `{partido_id, resultado_elegido: 'local'\|'empate'\|'visitante', stake, motivo?, modo: 'instantanea'\|'seguimiento'}` |
| DELETE | `/simulations/:id` | sí | Propia o admin |

- `modo='instantanea'`: se liquida al instante con el modelo de probabilidad implícita (práctica de decisión; el resultado se declara como estimación).
- `modo='seguimiento'`: queda `pendiente` hasta que `/matches/sync` trae el resultado **real** del partido y liquida con él.
- `stake` 10–500 BG, nunca supera el saldo. Se registra `motivo`, `cuota`, `probabilidad` y `delta_saldo`.

## Fantasy educativo

| Método | Ruta | Auth | Descripción |
| --- | --- | --- | --- |
| GET | `/fantasy/players` | sí | Jugadores (CRUD editor en `/fantasy/players/:id`) |
| GET | `/fantasy/lineups` | sí | Plantillas propias |
| POST | `/fantasy/lineups` | sí | `{jugador_ids: [int]}` (1–11, presupuesto 60M) → +12 XP |

## Chatbot

| Método | Ruta | Auth | Descripción |
| --- | --- | --- | --- |
| GET | `/chat` | sí | Historial propio (máx. 50) |
| POST | `/chat` | sí | `{mensaje}` → `{respuesta}` (motor de reglas local, persistido) |

## Administración

| Método | Ruta | Rol | Descripción |
| --- | --- | --- | --- |
| GET | `/admin/metrics` | admin | Usuarios, activos, XP medio, lecciones, simulaciones |
| GET | `/admin/users` | admin | Listado (sin hashes) con filtros |
| PATCH | `/admin/users/:id` | admin | `{nombre?, rol?, estado?, saldo_virtual?, xp?}` |
| DELETE | `/admin/users/:id` | admin | Baja lógica o física del usuario |
| GET | `/admin/simulations` | admin | Todas las simulaciones |
| GET | `/config` | auth | Configuración del sistema |
| PATCH | `/config` | admin | Pares clave/valor validados |

## Notas de implementación

- Backend `server/` en Node 26 + Express + `node:sqlite` (sin compilación nativa).
- El servidor es la única fuente de verdad del XP, niveles y logros.
- CORS restringido a `http://localhost:5173` y `http://127.0.0.1:5173`.
- Endpoints públicos de deportes se cachean en SQLite (tabla `partidos`) y toleran fallo de red devolviendo la última caché.
- Saldo virtual BG: sin depósitos ni retiros; plataforma 18+ estrictamente educativa.

---

## M�dulo de IA (/api/ai/*)

Pasarela autenticada del backend hacia el servicio de IA (i/, FastAPI en http://127.0.0.1:8001). El backend valida entradas, protege el secreto interno (X-AI-Service-Token) y devuelve **503** {error} si el servicio no est� disponible. Nunca se exponen credenciales del proveedor de lenguaje al frontend.

| M�todo | Ruta | Rol | Descripci�n |
| --- | --- | --- | --- |
| GET | /ai/health | usuario | Estado del servicio de IA, versi�n del modelo cargado y proveedor activo (llm \| ecuperacion_local) |
| POST | /ai/analyze-scenario | usuario | An�lisis educativo de un escenario: {partido_id?, resultado_elegido?, stake?, features?, equipo_local?, equipo_visitante?} ? probabilidades del modelo, variables influyentes, comparaci�n con la cuota (prob. impl�cita, margen, EV) y advertencia educativa. Con partido_id el backend enriquece el escenario desde la BD. |
| POST | /ai/assistant | usuario | {mensaje, historial?} ? {respuesta, fuentes[], proveedor}. Las fuentes son lecciones/cursos reales del contenido de BetGO. El historial se persiste en chatbot_sesiones. |
| GET | /ai/recommendations | usuario | Recomendaciones sobre el **progreso real** del usuario autenticado: {temas_debiles[], recomendaciones[{tipo,id,titulo,razon}], explicacion} |
| POST | /ai/predict | editor / admin | {features:{...num�ricas}} ? predicci�n directa del modelo (uso de pruebas) |

### Notas de implementaci�n del m�dulo

- Servicio de IA en i/ (Python, FastAPI + scikit-learn). Arranque: ver i/README.md.
- Variables de entorno del servicio (nunca en el cliente): AI_SERVICE_TOKEN, AI_LLM_API_KEY, AI_LLM_BASE_URL, AI_LLM_MODEL, AI_DB_PATH.
- El asistente usa el contenido real de lecciones; sin clave de proveedor de lenguaje responde con recuperaci�n de contenido declarando proveedor: "recuperacion_local" (sin simular IA).
- El modelo se entrena por fuera (python -m ml.train) y se carga al arrancar el servicio; no se entrena por solicitud. Las m�tricas publicadas en i/ml/models/metadatos.json son las reales del entrenamiento.
- Datos de entrenamiento sint�ticos, identificados como uente: "sintetico" en i/data/.

### Ampliaci�n del m�dulo (conversaci�n y diagn�stico)

| M�todo | Ruta | Rol | Descripci�n |
| --- | --- | --- | --- |
| GET | /ai/status | admin / editor | Diagn�stico completo: estado del modelo, m�tricas reales del entrenamiento, comparaci�n de algoritmos, datasets (filas/columnas/fuente), estad�sticas del dataset de conversaci�n y **uso real** de la plataforma (interacciones de chat, usuarios, lecciones, partidos, simulaciones). |
| GET | /ai/recommendations?usuario_id= | admin / editor (opcional) | Con usuario_id se analiza el progreso de ese usuario; los usuarios normales solo pueden consultarse a s� mismos. |

- El asistente ampl�a su cobertura conversacional (saludos, despedidas, agradecimientos, �nimos, capacidades, identidad, fuera de tema) con un **dataset de conversaci�n** (i/data/dataset_conversacion.csv) de variantes naturales. El campo proveedor puede ser \"llm\", \"recuperacion_local\" (contenido del curso) o \"conversacion_local\" (capa conversacional honesta, nunca un LLM simulado).
- El laboratorio de pruebas del m�dulo vive en **Administraci�n ? IA** (estado, m�tricas, datasets, consola de pruebas del asistente, an�lisis de escenarios y recomendaciones).
