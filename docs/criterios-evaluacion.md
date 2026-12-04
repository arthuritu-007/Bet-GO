# BetGO — Criterios de evaluación y evidencias

Documento de consolidación para la evaluación del proyecto (fecha objetivo: 15). Cada criterio del listado de evaluación se vincula con su evidencia concreta en el repositorio.

## Aspectos

| Criterio | Evidencia en el proyecto |
| --- | --- |
| **Identificación de riesgos del sistema** | `BETGO_DOCUMENTACION/03_Desarrollo_e_Implementacion/09_Seguridad.pdf` (amenazas, superficie de ataque, mitigaciones). Endpoints con rate-limit de login (10 intentos/min → 429), tokens con expiración de 12 h revocables por sesión, validación estricta de entrada y consultas 100 % parametrizadas (`server/validate.js`, `server/auth.js`). |
| **Protección de datos del sistema** | Contraseñas con `scrypt` + salt por usuario y comparación con `timingSafeEqual`; el hash nunca sale de la API; sesiones almacenadas como hash de token (`sesiones.token_hash`); CORS restringido a los orígenes de la app; cabecera `X-Content-Type-Options: nosniff`; límite de cuerpo JSON 1 MB; errores uniformes sin stack traces. |
| **Autenticación y autorización de usuarios** | Autenticación real con JWT-equivalente HMAC-SHA256 (`Authorization: Bearer`), logout con revocación de sesión y rotación al cambiar contraseña. Autorización por rol en cada ruta: `usuario`, `editor`, `admin` (`requireRole`); el menú lateral muestra el panel de administración solo a roles con permiso; el frontend bloquea rutas según rol. |
| **Validación de entrada de datos** | `server/validate.js`: tipos, longitudes máximas, rangos numéricos (stake 10–500 BG), enums (`estado`, `rol`, `resultado_elegido`, `modo`), formato de email, unicidad de correo; todas las consultas SQL parametrizadas (sin interpolación). Tests: `server/tests/auth.test.js`, `simulations.test.js` (casos 400). |
| **Buenas prácticas de prueba y convencional commits** | Suite `npm test` → `node --test server/tests/` con **37 pruebas en verde** (auth, validación, XP/niveles, simulaciones con liquidación real, CRUD por rol, misiones, fantasy). Historial con **Conventional Commits** (`feat:`, `test:`, `docs:`, `fix:`). |
| **Pruebas de software** | `server/tests/` (5 suites): `auth.test.js`, `learning.test.js`, `simulations.test.js`, `admin.test.js`, `gamification.test.js`. Cada test usa una BD SQLite temporal y arranca el servidor en un puerto aleatorio (aislamiento). Verificación manual de UI documentada en la sesión (login, tour, ventanas, tema, sidebar, quiz, admin CRUD). |

## Construcción

| Criterio | Evidencia en el proyecto |
| --- | --- |
| **Arquitectura de software** | Arquitectura en capas: Frontend (React SPA) → API REST (Express) → Base de datos (SQLite) + servicios externos (ESPN). Véase `docs/API.md` (contrato), `BETGO_DOCUMENTACION/02_Arquitectura_y_Diseno/04_Arquitectura_del_Software.pdf` y `07_Diagramas_UML.pdf`. Backend modular: `server/routes/*` por dominio, `server/xp.js` (motor de gamificación), `server/sports/espn.js` (integración externa aislada), `server/db.js` (persistencia y migraciones). |
| **Tecnologías usadas** | React 18 + Vite 6 + CSS (design tokens con tema claro/oscuro); Node 26 + Express 5 + `node:sqlite` (sin dependencias nativas); lucide-react (iconografía); `node:test` (pruebas); Git (control de versiones). |
| **Stack tecnológico / gestión de los datos** | Datos persistentes en `db/betgo.sqlite` (17 tablas: usuarios, sesiones, cursos, lecciones, preguntas, progreso, partidos, simulaciones, misiones, logros, fantasy, chatbot, configuración…). CRUD completo desde la API y panel admin. Migraciones idempotentes al arrancar (`server/db.js`). Datos deportivos reales de ESPN cacheados en la tabla `partidos` (38 partidos sincronizados de 6 ligas). |
| **Control de versiones** | Repositorio Git con historial de commits convencionales y estructura de ramas: `main` (versión estable) ← `develop` (integración) ← `feature/database`, `feature/backend-api`, `feature/frontend-v3`. Cada rama contiene un entregable coherente y se integra con merge. |
| **Documentación técnica y presentación** | `BETGO_DOCUMENTACION/` con **17 PDFs** en 5 carpetas (análisis, arquitectura/diseño, desarrollo, manuales, documentación educativa), regenerables con `tools/gen_docs.py`. `docs/API.md` (contrato REST), `docs/estructura-carpetas.mmd` y `docs/flujo-aprendizaje.mmd` (diagramas), `README.md` (instalación y uso). Visor de BD `db-viewer/` para presentar tablas y datos en vivo. |
| **Estructura de ramas del proyecto** | ```main``` ← versión consolidada; ```develop``` ← integración continua de features; ```feature/database``` → datos y visor; ```feature/backend-api``` → servidor, auth, CRUD y tests; ```feature/frontend-v3``` → interfaz (ventanas, tema, tour, roles). Flujo documentado en el apartado anterior. |

## Cuentas de acceso del sistema

| Correo | Contraseña | Rol | Permisos |
| --- | --- | --- | --- |
| `admin@betgo.local` | `Admin123!` | admin | Todo + gestión de usuarios y configuración |
| `editor@betgo.local` | `Editor123!` | editor | CRUD de contenido, partidos, misiones y logros |
| `alumno@betgo.local` | `Alumno123!` | usuario | Aprendizaje, simulaciones, perfil, fantasy, chatbot |

## Puesta en marcha

```bash
npm install
npm run server    # API REST en http://127.0.0.1:3001
npm run dev       # Frontend en http://127.0.0.1:5173
npm test          # 37 pruebas automatizadas
python tools/gen_docs.py        # Regenera los 17 PDFs
python tools/init_db.py         # (Re)crea la base de datos
python tools/export_db_viewer.py  # Regenera el visor de BD
```

## Nota de producto

BetGO es una plataforma **educativa para mayores de 18 años**: no admite depósitos ni retiros y no ofrece apuestas con dinero real. El saldo virtual BG se usa exclusivamente para practicar decisiones y disciplina de proceso. Los datos deportivos son reales (ESPN); las cuotas se convierten a decimal con fines didácticos.
