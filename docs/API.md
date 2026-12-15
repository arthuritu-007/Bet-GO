# BetGO â€” Contrato de la API REST

Base: `http://127.0.0.1:3001/api` Â· JSON Â· AutenticaciÃ³n con cabecera `Authorization: Bearer <token>`

## Roles

| Rol | Permisos |
| --- | --- |
| `admin` | Todo lo de editor + gestiÃ³n de usuarios, mÃ©tricas y configuraciÃ³n |
| `editor` | CRUD de contenido educativo, partidos, misiones y logros |
| `usuario` | Aprendizaje, simulaciones, perfil, fantasy, chatbot |

## Cuentas iniciales (seed)

| Correo | ContraseÃ±a | Rol |
| --- | --- | --- |
| `admin@betgo.local` | `Admin123!` | admin |
| `editor@betgo.local` | `Editor123!` | editor |
| `alumno@betgo.local` | `Alumno123!` | usuario |

ContraseÃ±as con `scrypt` (node:crypto). Tokens HMAC-SHA256 con expiraciÃ³n de 12 h, revocables (tabla `sesiones`).

## Errores

`{ "error": "mensaje" }` con cÃ³digos: 400 validaciÃ³n, 401 no autenticado, 403 sin permiso, 404 no encontrado, 409 conflicto.

Toda entrada de usuario se valida en el servidor (tipos, longitudes, rangos, enums, unicidad de email).

---

## AutenticaciÃ³n

| MÃ©todo | Ruta | Auth | DescripciÃ³n |
| --- | --- | --- | --- |
| POST | `/auth/register` | â€” | `{nombre, email, password}` â†’ 201 `{token, user}` (rol `usuario`) |
| POST | `/auth/login` | â€” | `{email, password}` â†’ 200 `{token, user}` |
| POST | `/auth/logout` | sÃ­ | Revoca la sesiÃ³n â†’ 204 |

## Perfil

| MÃ©todo | Ruta | Auth | DescripciÃ³n |
| --- | --- | --- | --- |
| GET | `/me` | sÃ­ | Usuario actual (ver campos abajo) |
| PATCH | `/me` | sÃ­ | `{nombre?, tema?, tour_completado?, modo_inicio?}` â†’ usuario |
| PATCH | `/me/password` | sÃ­ | `{actual, nueva}` â†’ 204 |

Campos de usuario: `id, nombre, email, rol, xp, nivel, racha_dias, saldo_virtual, tema ('dark'\|'light'), tour_completado (0\|1), modo_inicio ('learn'\|'test'), estado ('activo'\|'suspendido'), ultima_actividad, creado_en`. Nunca se devuelve `password_hash`.

## Progreso y gamificaciÃ³n (XP calculado en el servidor)

| MÃ©todo | Ruta | DescripciÃ³n |
| --- | --- | --- |
| GET | `/progress` | `{xp, nivel, racha_dias, saldo_virtual, completedLessons, quizResults, missions, achievements, simulations, fantasyLineups}` |
| GET | `/ranking` | Top 20 por XP + posiciÃ³n propia: `[{id, nombre, nivel, xp, racha_dias, es_yo}]` |
| GET | `/missions` | Misiones con `progreso` y `reclamada` del usuario |
| POST | `/missions/:id/claim` | Reclama XP si `progreso >= objetivo` â†’ `{xp, nivel}` |
| GET | `/achievements` | Logros con `desbloqueado` (fecha o null) |
| POST | `/missions` Â· PATCH/DELETE `/missions/:id` | CRUD (admin/editor) |
| POST | `/achievements` Â· PATCH/DELETE `/achievements/:id` | CRUD (admin/editor) |

Reglas XP (aplicadas solo en servidor): lecciÃ³n completada primera vez +10; quiz +5 por acierto en primer envÃ­o, +15 extra si perfecto; misiÃ³n reclamada = `mision.xp`; simulaciÃ³n creada +20; actividad diaria +10 de racha (mÃ¡x. 1 por dÃ­a); plantilla fantasy publicada +12. Nivel derivado de XP: umbrales 0/300/800/1500/2500/4000/6000/9000/13000/18000 (Nivel 1â€“10). Logros desbloqueados automÃ¡ticamente por el servidor segÃºn condiciones.

## Aprendizaje

| MÃ©todo | Ruta | Auth | DescripciÃ³n |
| --- | --- | --- | --- |
| GET | `/courses` | sÃ­ | Rutas con nÂº de lecciones y completadas por el usuario |
| GET | `/courses/:id` | sÃ­ | Ruta + lecciones (con `completada`, `quiz_correct`, `quiz_total`) |
| GET | `/lessons/:id` | sÃ­ | LecciÃ³n + preguntas **sin** `correcta` + resultado previo |
| POST | `/lessons/:id/complete` | sÃ­ | `{respuestas: [int]}` (1 por pregunta, 0â€“3) â†’ corrige, otorga XP â†’ `{correct, total, xpGained, xp, nivel}` |
| POST | `/courses` Â· PATCH/DELETE `/courses/:id` | editor | CRUD rutas |
| POST | `/courses/:id/lessons` Â· PATCH/DELETE `/lessons/:id` | editor | CRUD lecciones |
| GET | `/lessons/:id/questions` | editor | Preguntas con `correcta` |
| POST | `/lessons/:id/questions` Â· PATCH/DELETE `/questions/:id` | editor | CRUD preguntas |

## Partidos y datos deportivos reales

Fuente real: **ESPN public site API** (`https://site.api.espn.com/apis/site/v2/sports/...`) sin clave, con cachÃ© en SQLite.

| MÃ©todo | Ruta | Auth | DescripciÃ³n |
| --- | --- | --- | --- |
| GET | `/matches` | sÃ­ | `?estado=en_vivo\|programado\|finalizado&liga=&q=` â€” partidos con cuotas decimales |
| GET | `/matches/:id` | sÃ­ | Detalle + estadÃ­sticas |
| POST | `/matches/sync` | editor | Sincroniza desde ESPN (LaLiga `soccer/esp.1`, Premier `soccer/eng.1`, Serie A `soccer/ita.1`, NFL `football/nfl`, NBA `basketball/nba`, NHL `hockey/nhl`) y **liquida simulaciones pendientes** con resultados reales â†’ `{sincronizados, liquidadas}` |
| POST | `/matches` Â· PATCH/DELETE `/matches/:id` | editor | CRUD manual |
| GET | `/sports/leagues` | sÃ­ | Ligas configuradas con estado de la Ãºltima sincronizaciÃ³n |

Mapeo de datos ESPN â†’ tabla `partidos`: equipos, logos, marcador, `estado` (`pre`â†’`programado`, `in`â†’`en_vivo`, `post`â†’`finalizado`), fecha, cuotas (moneyline americano â†’ decimal, si el evento las publica).

## Simulaciones (saldo virtual BG, sin dinero real)

| MÃ©todo | Ruta | Auth | DescripciÃ³n |
| --- | --- | --- | --- |
| GET | `/simulations` | sÃ­ | Propias (admin puede `?todas=1`) |
| POST | `/simulations` | sÃ­ | `{partido_id, resultado_elegido: 'local'\|'empate'\|'visitante', stake, motivo?, modo: 'instantanea'\|'seguimiento'}` |
| DELETE | `/simulations/:id` | sÃ­ | Propia o admin |

- `modo='instantanea'`: se liquida al instante con el modelo de probabilidad implÃ­cita (prÃ¡ctica de decisiÃ³n; el resultado se declara como estimaciÃ³n).
- `modo='seguimiento'`: queda `pendiente` hasta que `/matches/sync` trae el resultado **real** del partido y liquida con Ã©l.
- `stake` 10â€“500 BG, nunca supera el saldo. Se registra `motivo`, `cuota`, `probabilidad` y `delta_saldo`.

## Fantasy educativo

| MÃ©todo | Ruta | Auth | DescripciÃ³n |
| --- | --- | --- | --- |
| GET | `/fantasy/players` | sÃ­ | Jugadores (CRUD editor en `/fantasy/players/:id`) |
| GET | `/fantasy/lineups` | sÃ­ | Plantillas propias |
| POST | `/fantasy/lineups` | sÃ­ | `{jugador_ids: [int]}` (1â€“11, presupuesto 60M) â†’ +12 XP |

## Chatbot

| MÃ©todo | Ruta | Auth | DescripciÃ³n |
| --- | --- | --- | --- |
| GET | `/chat` | sÃ­ | Historial propio (mÃ¡x. 50) |
| POST | `/chat` | sÃ­ | `{mensaje}` â†’ `{respuesta}` (motor de reglas local, persistido) |

## AdministraciÃ³n

| MÃ©todo | Ruta | Rol | DescripciÃ³n |
| --- | --- | --- | --- |
| GET | `/admin/metrics` | admin | Usuarios, activos, XP medio, lecciones, simulaciones |
| GET | `/admin/users` | admin | Listado (sin hashes) con filtros |
| PATCH | `/admin/users/:id` | admin | `{nombre?, rol?, estado?, saldo_virtual?, xp?}` |
| DELETE | `/admin/users/:id` | admin | Baja lÃ³gica o fÃ­sica del usuario |
| GET | `/admin/simulations` | admin | Todas las simulaciones |
| GET | `/config` | auth | ConfiguraciÃ³n del sistema |
| PATCH | `/config` | admin | Pares clave/valor validados |

## Notas de implementaciÃ³n

- Backend `server/` en Node 26 + Express + `node:sqlite` (sin compilaciÃ³n nativa).
- El servidor es la Ãºnica fuente de verdad del XP, niveles y logros.
- CORS restringido a `http://localhost:5173` y `http://127.0.0.1:5173`.
- Endpoints pÃºblicos de deportes se cachean en SQLite (tabla `partidos`) y toleran fallo de red devolviendo la Ãºltima cachÃ©.
- Saldo virtual BG: sin depÃ³sitos ni retiros; plataforma 18+ estrictamente educativa.

---

## Módulo de IA (/api/ai/*)

Pasarela autenticada del backend hacia el servicio de IA (i/, FastAPI en http://127.0.0.1:8001). El backend valida entradas, protege el secreto interno (X-AI-Service-Token) y devuelve **503** {error} si el servicio no está disponible. Nunca se exponen credenciales del proveedor de lenguaje al frontend.

| Método | Ruta | Rol | Descripción |
| --- | --- | --- | --- |
| GET | /ai/health | usuario | Estado del servicio de IA, versión del modelo cargado y proveedor activo (llm \| ecuperacion_local) |
| POST | /ai/analyze-scenario | usuario | Análisis educativo de un escenario: {partido_id?, resultado_elegido?, stake?, features?, equipo_local?, equipo_visitante?} ? probabilidades del modelo, variables influyentes, comparación con la cuota (prob. implícita, margen, EV) y advertencia educativa. Con partido_id el backend enriquece el escenario desde la BD. |
| POST | /ai/assistant | usuario | {mensaje, historial?} ? {respuesta, fuentes[], proveedor}. Las fuentes son lecciones/cursos reales del contenido de BetGO. El historial se persiste en chatbot_sesiones. |
| GET | /ai/recommendations | usuario | Recomendaciones sobre el **progreso real** del usuario autenticado: {temas_debiles[], recomendaciones[{tipo,id,titulo,razon}], explicacion} |
| POST | /ai/predict | editor / admin | {features:{...numéricas}} ? predicción directa del modelo (uso de pruebas) |

### Notas de implementación del módulo

- Servicio de IA en i/ (Python, FastAPI + scikit-learn). Arranque: ver i/README.md.
- Variables de entorno del servicio (nunca en el cliente): AI_SERVICE_TOKEN, AI_LLM_API_KEY, AI_LLM_BASE_URL, AI_LLM_MODEL, AI_DB_PATH.
- El asistente usa el contenido real de lecciones; sin clave de proveedor de lenguaje responde con recuperación de contenido declarando proveedor: "recuperacion_local" (sin simular IA).
- El modelo se entrena por fuera (python -m ml.train) y se carga al arrancar el servicio; no se entrena por solicitud. Las métricas publicadas en i/ml/models/metadatos.json son las reales del entrenamiento.
- Datos de entrenamiento sintéticos, identificados como uente: "sintetico" en i/data/.

### Ampliación del módulo (conversación y diagnóstico)

| Método | Ruta | Rol | Descripción |
| --- | --- | --- | --- |
| GET | /ai/status | admin / editor | Diagnóstico completo: estado del modelo, métricas reales del entrenamiento, comparación de algoritmos, datasets (filas/columnas/fuente), estadísticas del dataset de conversación y **uso real** de la plataforma (interacciones de chat, usuarios, lecciones, partidos, simulaciones). |
| GET | /ai/recommendations?usuario_id= | admin / editor (opcional) | Con usuario_id se analiza el progreso de ese usuario; los usuarios normales solo pueden consultarse a sí mismos. |

- El asistente amplía su cobertura conversacional (saludos, despedidas, agradecimientos, ánimos, capacidades, identidad, fuera de tema) con un **dataset de conversación** (i/data/dataset_conversacion.csv) de variantes naturales. El campo proveedor puede ser \"llm\", \"recuperacion_local\" (contenido del curso) o \"conversacion_local\" (capa conversacional honesta, nunca un LLM simulado).
- El laboratorio de pruebas del módulo vive en **Administración ? IA** (estado, métricas, datasets, consola de pruebas del asistente, análisis de escenarios y recomendaciones).

---

## Verificación por SMS (Textbelt) — sistema de pruebas

Integración para **registro** y **recuperación de contraseña** con verificación por SMS.

| Método | Ruta | Auth | Descripción |
| --- | --- | --- | --- |
| POST | /auth/sms/send | — | {telefono} ? envía el código por SMS (Textbelt). Respuesta: {envio: 'real'\|'simulado', motivo?, telefono_normalizado, codigo_prueba, detalle}. |
| POST | /auth/sms/verify | — | {codigo} ? 200 {ok:true} o 400 si el código no coincide. |
| POST | /auth/register | — | Acepta 	elefono + codigo_sms: si viene teléfono, el código SMS es obligatorio y debe ser válido (400 si no). Sin teléfono, registro normal. |
| POST | /auth/recover | — | {email, telefono, codigo_sms, password_nueva} ? restablece la contraseña (400 código inválido, 404 correo inexistente) e invalida las sesiones abiertas del usuario. |

### Reglas del sistema de pruebas

- **Código fijo** 482910 (configurable con SMS_FIXED_CODE): el mismo para registro, recuperación y futuros registros.
- **Número de prueba** 2711732174 (precargado en el formulario; SMS_TEST_PHONE para cambiarlo). Se normaliza a E.164 (+52…).
- **1 SMS real al día** como máximo (cuota global): el primer envío exitoso del día es real; los siguientes se **simulan** y lo declaran (envio: 'simulado', motivo: 'cuota_diaria'). Si el proveedor rechaza el envío (sin saldo, país bloqueado, red), también se simula declarando el motivo — el flujo nunca se rompe.
- **Configuración**: SMS_API_KEY en server/sms.env (archivo local, excluido de git) o en variables de entorno. La clave gratuita 	extbelt tiene 1 SMS/día pero está bloqueada para México; para envíos reales se usa una API key con créditos (https://textbelt.com/purchase). La clave nunca llega al cliente.
