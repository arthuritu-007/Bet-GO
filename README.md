# BetGO

Plataforma digital de **aprendizaje y simulación** sobre probabilidad, estadística y análisis deportivo, dirigida a personas **mayores de 18 años**.

> **Aviso importante:** BetGO es un proyecto **educativo**. No contempla depósitos, retiros ni apuestas con dinero real. Todas las prácticas se realizan con **saldo virtual (BG)**. El contenido enseña conceptos matemáticos y estadísticos; no constituye asesoramiento financiero ni predicción de resultados reales.

## Ciclo de aprendizaje

**Aprende → Responde → Simula → Analiza → Progresa**

## Características principales

- **Acceso y onboarding** — login de demostración y onboarding en dos pasos (nombre + punto de partida).
- **Scores** — partidos destacados, partidos en vivo, agenda y lectura de cuotas con probabilidad implícita y margen.
- **Fantasy educativo** — armado de un once virtual con presupuesto y análisis de forma.
- **Aprendizaje** — 5 rutas progresivas (Fundamentos → Probabilidad → Estadística deportiva → Análisis → Simulación) con lecciones y cuestionarios.
- **Simulación** — escenarios con saldo virtual BG, registro de decisiones e historial.
- **Gamificación por XP** — niveles numéricos (Nivel 1–10) derivados del XP acumulado, rachas, misiones diarias, logros y ranking.
- **Chatbot BetGo** — asistente contextual modular.
- **Perfil y ajustes** — progreso, estadísticas y configuración local.
- **Panel de administración** — métricas, usuarios, contenido, partidos, gamificación y configuración.

## Sistema de niveles (XP)

| Nivel | XP requerido |
| ----- | ------------ |
| 1     | 0            |
| 2     | 300          |
| 3     | 800          |
| 4     | 1.500        |
| 5     | 2.500        |
| 6     | 4.000        |
| 7     | 6.000        |
| 8     | 9.000        |
| 9     | 13.000       |
| 10    | 18.000       |

Fuentes de XP: lección completada +10, acierto de quiz +5, quiz perfecto +15, misión +15, simulación +20, racha diaria +10, plantilla fantasy +12.

## Requisitos técnicos

- Node.js 22 o superior (probado con Node 26)
- npm 9 o superior

## Instalación y ejecución

```bash
npm install
npm run server    # API REST + base de datos en http://127.0.0.1:3001
npm run dev       # Frontend en http://127.0.0.1:5173
npm test          # Pruebas automatizadas del servidor
npm run build     # Compilación de producción
```

## Cuentas de acceso

| Correo | Contraseña | Rol |
| --- | --- | --- |
| `admin@betgo.local` | `Admin123!` | Administrador |
| `editor@betgo.local` | `Editor123!` | Editor de contenido |
| `alumno@betgo.local` | `Alumno123!` | Estudiante |

También puedes crear tu propia cuenta desde la pantalla de acceso.

## Estructura del proyecto

```
Bet-GO/
├── BETGO_DOCUMENTACION/       # 17 documentos PDF del proyecto
├── db/                        # Base de datos SQLite (db/betgo.sqlite)
├── db-viewer/                 # Visor web de tablas y datos de la BD
├── docs/                      # API.md, diagramas y criterios de evaluación
├── server/                    # Backend Express + node:sqlite
│   ├── routes/                # Endpoints REST por dominio
│   ├── sports/espn.js         # Integración con datos deportivos reales (ESPN)
│   └── tests/                 # Pruebas automatizadas (node:test)
├── src/                       # Frontend React
│   ├── api/                   # Cliente HTTP
│   ├── components/            # UI compartida (ventanas, layout, tour, chatbot)
│   ├── data/                  # Niveles XP y catálogos
│   ├── hooks/                 # Autenticación y acceso a datos
│   ├── pages/                 # Pantallas (inicio, scores, aprendizaje, admin…)
│   └── styles/                # Tokens de diseño y temas claro/oscuro
├── tools/                     # Generadores (PDFs, BD, visor)
└── index.html
```

## Persistencia y datos reales

- Los datos viven en `db/betgo.sqlite` (API REST con CRUD completo y roles).
- Los partidos provienen de la API pública de ESPN (LaLiga, Premier, Serie A, NFL, NBA, NHL), cacheados en la base de datos. Las simulaciones pueden liquidarse con el **resultado real** del partido.
- El progreso (XP, niveles, rachas, misiones, logros) se calcula en el servidor.

## Tecnologías

- **Frontend:** React 18 + Vite + CSS (temas claro/oscuro, ventanas de detalle, menú retráctil)
- **Backend:** Node + Express + `node:sqlite` (sin compilación nativa)
- **Datos deportivos:** ESPN site API (pública, sin clave)
- **Pruebas:** `node:test` (37 pruebas)
- **Documentación:** 17 PDFs regenerables con `tools/gen_docs.py`
