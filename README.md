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

- Node.js 18 o superior
- npm 9 o superior

## Instalación y ejecución

```bash
npm install
npm run dev      # servidor de desarrollo
npm run build    # compilación de producción
npm run preview  # vista previa del build
```

## Estructura del proyecto

```
Bet-GO/
├── BETGO_DOCUMENTACION/       # 17 documentos PDF del proyecto
├── docs/                      # diagramas (mermaid)
├── public/
├── src/
│   ├── components/            # UI compartida (layout, tarjetas, chatbot, quiz)
│   ├── data/                  # niveles, contenido educativo, deportes, gamificación
│   ├── hooks/                 # estado de la aplicación (localStorage)
│   ├── pages/                 # pantallas (login, onboarding, home, scores, ...)
│   ├── styles/                # tokens de diseño y estilos
│   └── utils/                 # formatos y cálculos (probabilidad implícita, EV)
├── index.html
├── package.json
└── vite.config.js
```

## Persistencia

El prototipo guarda el progreso en `localStorage` bajo la clave `betgo-progress-v1`. No existen cuentas reales ni se envían datos a servidores.

## Documentación del proyecto

La carpeta `BETGO_DOCUMENTACION/` contiene 17 documentos PDF organizados en cinco secciones (análisis, arquitectura y diseño, desarrollo, manuales y documentación educativa). Pueden regenerarse de forma reproducible con:

```bash
python tools/gen_docs.py
```

## Tecnologías

- **Frontend:** React 18 + Vite + CSS (identidad oscura verde/negro con acentos lima/menta)
- **Iconografía:** lucide-react
- **Arquitectura propuesta (documentación):** Frontend → Backend/API (Node/Express) → PostgreSQL → API deportiva + servicio de chatbot
