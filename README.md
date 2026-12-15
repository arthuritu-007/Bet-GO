# BetGO

[![Node.js](https://img.shields.io/badge/Node.js-26-339933?logo=node.js&logoColor=white)](https://nodejs.org)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![Tests](https://img.shields.io/badge/tests-37%20passing-2ea44f)](server/tests)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-Bet--GO-181717?logo=github)](https://github.com/arthuritu-007/Bet-GO)

Plataforma educativa gamificada de **probabilidad, estadística y análisis deportivo** para mayores de 18 años. Combina rutas de aprendizaje con cuestionarios, gamificación por XP, simulaciones con saldo virtual y datos deportivos reales.

> **Aviso:** BetGO es una plataforma estrictamente educativa. No admite depósitos ni retiros y **no ofrece apuestas con dinero real**. El saldo virtual BG carece de valor monetario y las cuotas se usan con fines didácticos.

---

## Índice

1. [Características](#características)
2. [Cuentas de acceso](#cuentas-de-acceso)
3. [Puesta en marcha](#puesta-en-marcha)
4. [Arquitectura](#arquitectura)
5. [Datos deportivos](#datos-deportivos)
6. [Gamificación](#gamificación)
7. [Estructura del proyecto](#estructura-del-proyecto)
8. [Estructura de ramas](#estructura-de-ramas)
9. [Pruebas](#pruebas)
10. [Documentación](#documentación)
11. [Licencia](#licencia)

## Características

- **Acceso y roles** — autenticación real con contraseñas encriptadas y roles `admin`, `editor` y `usuario`; el menú se adapta al rol.
- **Aprendizaje por ventanas** — 5 rutas progresivas (Fundamentos → Simulación); al seleccionar una ruta se abre su contenido, lecciones y cuestionarios en ventanas de detalle con XP inmediato.
- **Scores con datos reales** — partidos de LaLiga, Premier League, Serie A, Bundesliga, NFL, NBA y NHL con resultados, cuotas decimales y probabilidad implícita.
- **Simulador virtual** — prácticas con saldo BG en modo *instantánea* o *seguimiento* (se liquida con el resultado real del partido).
- **Gamificación** — niveles por XP (Nivel 1–10), rachas, misiones diarias, logros y ranking.
- **Fantasy educativo** — armado de un once con presupuesto y análisis de forma.
- **Chatbot BetGo** — asistente contextual persistido.
- **Panel de administración** — CRUD completo de usuarios, contenido, partidos, misiones y logros.
- **Interfaz** — tema claro/oscuro, menú lateral retráctil, recorrido de bienvenida único por usuario y diseño responsive.

## Cuentas de acceso

| Correo | Contraseña | Rol | Permisos |
| --- | --- | --- | --- |
| `admin@betgo.local` | `Admin123!` | admin | Todo + gestión de usuarios y configuración |
| `editor@betgo.local` | `Editor123!` | editor | CRUD de contenido, partidos y gamificación |
| `alumno@betgo.local` | `Alumno123!` | usuario | Aprendizaje, simulaciones, perfil y fantasy |

También puedes crear tu propia cuenta desde la pantalla de acceso.

## Puesta en marcha

Requisitos: **Node.js 22+** (probado con Node 26) y npm.

```bash
npm install

# Terminal 1 — API REST + base de datos
npm run server

# Terminal 2 — aplicación web
npm run dev
```

| Servicio | URL |
| --- | --- |
| Aplicación | http://127.0.0.1:5173 |
| API REST | http://127.0.0.1:3001/api |
| Visor de base de datos | `python -m http.server 8080 --directory db-viewer` |

## Arquitectura

```
Frontend (React SPA)  →  API REST (Express)  →  SQLite (db/betgo.sqlite)
                                  ↓
                     Servicios externos (ESPN · OpenLigaDB)
```

- **Frontend** — React 18 + Vite; componentes de ventana, tema claro/oscuro y cliente HTTP con timeout.
- **Backend** — Node + Express + `node:sqlite`; autenticación con tokens revocables (HMAC + scrypt), autorización por rol y validación estricta de entradas.
- **Datos** — 17 tablas relacionales (usuarios, sesiones, cursos, lecciones, preguntas, partidos, simulaciones, misiones, logros, fantasy…); el XP y los niveles se calculan siempre en el servidor.

## Datos deportivos

La sincronización usa una **cadena de proveedores** con caché local; la app nunca se bloquea si una fuente no responde:

| Orden | Fuente | Cobertura | Clave |
| --- | --- | --- | --- |
| 1 | ESPN (site API) | LaLiga, Premier, Serie A, NFL, NBA, NHL | No requiere |
| 2 | OpenLigaDB | Bundesliga (partidos y resultados) | No requiere |
| 3 | Caché SQLite | Últimos datos descargados | — |

- Sincronización con ventana de **dos meses** (mes actual + siguiente) para traer todos los partidos próximos.
- Los partidos caducados se reclasifican automáticamente: los «en vivo» de fechas pasadas y los «programados» vencidos pasan a `finalizado`.
- El simulador solo ofrece **partidos próximos**, nunca resultados desactualizados.

## Gamificación

| Fuente | XP |
| --- | --- |
| Lección completada | +10 |
| Respuesta correcta de quiz | +5 |
| Quiz perfecto | +15 extra |
| Misión reclamada | +10 a +25 |
| Simulación registrada | +20 |
| Racha diaria | +10 |
| Plantilla Fantasy | +12 |

Niveles por XP acumulado: **Nivel 1** (0) · 2 (300) · 3 (800) · 4 (1.500) · 5 (2.500) · 6 (4.000) · 7 (6.000) · 8 (9.000) · 9 (13.000) · **Nivel 10** (18.000).

## Estructura del proyecto

```
Bet-GO/
├── BETGO_DOCUMENTACION/   # 17 PDFs del proyecto (5 carpetas)
├── db/                    # Base de datos SQLite
├── db-viewer/             # Visor web de tablas y datos
├── docs/                  # Contrato API, criterios de evaluación, diagramas
├── server/                # Backend Express + node:sqlite
│   ├── routes/            #   Endpoints REST por dominio
│   ├── sports/            #   ESPN, OpenLigaDB y estados de partidos
│   └── tests/             #   37 pruebas automatizadas
├── src/                   # Frontend React
│   ├── api/ · components/ · data/ · hooks/ · pages/ · styles/
└── tools/                 # Generadores (PDFs, BD, visor)
```

## Estructura de ramas

```
main                        ← versión estable consolidada
└── develop                 ← integración continua
    ├── feature/database    ← BD SQLite + visor
    ├── feature/backend-api ← API REST, auth, roles y tests
    ├── feature/frontend-v3 ← interfaz (ventanas, tema, tour, admin)
    ├── fix/datos-deportivos← estados de partidos y proveedores de datos
    └── docs/presentacion   ← README, licencia y presentación del repo
```

Los commits siguen **Conventional Commits** (`feat:`, `fix:`, `test:`, `docs:`, `chore:`).

## Módulo de IA

BetGO incluye un módulo de inteligencia artificial integrado (propuesta: `BETGO_DOCUMENTACION/06_Modulo_IA/`):

- **Análisis de escenarios** — modelo de ML (Regresión Logística seleccionada sobre Árbol y Random Forest) que estima probabilidades de resultado, las compara con la probabilidad implícita de la cuota y explica las variables influyentes. Con datos insuficientes lo declara en lugar de inventar.
- **Asistente educativo** — responde sobre probabilidad, cuotas y lecciones citando el contenido real del curso. Con clave de proveedor LLM configurada usa el modelo de lenguaje; sin ella responde con recuperación de material (declarado en la respuesta, nunca simulado).
- **Aprendizaje personalizado** — detecta temas débiles y recomienda lecciones con la razón concreta, calculado sobre el progreso real del usuario.

### Puesta en marcha del servicio de IA

```bash
cd ai
python -m venv .venv              # o el python del sistema
.venv/Scripts/pip install -r requirements.txt   # (Linux/Mac: .venv/bin/pip)
cp .env.example .env              # configurar AI_LLM_API_KEY si se desea el asistente LLM
.venv/Scripts/python -m uvicorn app:app --host 127.0.0.1 --port 8001
```

Después, `npm run server` (Express hace de pasarela autenticada bajo `/api/ai/*`). Ver `ai/README.md` para datasets, entrenamiento (`python -m ml.dataset` / `python -m ml.train`) y ejemplos curl.

### Métricas reales del modelo (entrenamiento ejecutado)

| Modelo | F1-macro (test) | Accuracy | ROC-AUC OvR | log-loss |
| --- | --- | --- | --- | --- |
| **Regresión Logística (seleccionado)** | **0,4775** | **0,4875** | **0,6701** | 1,0122 |
| Árbol de Decisión | 0,3973 | 0,3983 | 0,5481 | 21,6863 |
| Random Forest | 0,4593 | 0,4667 | 0,6524 | 1,0308 |

Dataset de entrenamiento sintético (6.000 registros, identificados como `fuente: sintetico`); métricas completas en `ai/ml/models/metadatos.json`.

## Pruebas

```bash
npm test
```

37 pruebas automatizadas (`node --test`) sobre una base de datos temporal: autenticación, validación de entradas, motor de XP y niveles, simulaciones (liquidación instantánea y con resultado real), CRUD por rol, misiones y fantasy.

## Documentación

- **[docs/criterios-evaluacion.md](docs/criterios-evaluacion.md)** — trazabilidad de los criterios de evaluación con sus evidencias.
- **[docs/API.md](docs/API.md)** — contrato completo de la API REST.
- **BETGO_DOCUMENTACION/** — 17 PDFs (análisis, arquitectura, desarrollo, manuales y documentación educativa), regenerables con `python tools/gen_docs.py`.

## Licencia

Distribuido bajo la licencia [MIT](LICENSE).

## Verificaci�n por SMS (pruebas)

El registro y la recuperaci�n de contrase�a incluyen verificaci�n por SMS (Textbelt):

- **N�mero de prueba precargado**: 2711732174 (se normaliza a +522711732174).
- **C�digo fijo de pruebas**: 482910 (igual para registro, recuperaci�n y futuros registros).
- **1 SMS real al d�a** como m�ximo: el primer env�o exitoso del d�a es real y el resto se simula declar�ndolo en pantalla. Si el proveedor no permite el env�o (pa�s bloqueado o sin cr�ditos), el sistema simula el env�o y el flujo contin�a.
- **Configuraci�n**: pon tu API key de Textbelt en server/sms.env (no se sube a git):

`
SMS_API_KEY=tu_clave_textbelt
SMS_FIXED_CODE=482910
SMS_TEST_PHONE=2711732174
`

Nota: la clave gratuita 	extbelt (1 SMS/d�a) est� deshabilitada para M�xico; para env�os reales hace falta una key con cr�ditos (https://textbelt.com/purchase).
