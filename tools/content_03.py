# -*- coding: utf-8 -*-
"""Contenido de los documentos 08 (Implementacion Tecnica), 09 (Seguridad)
y 10 (Plan de Pruebas)."""
from doc_engine import BUL, BOX, CAP, H2, H3, NOTE, NUM, P, PRE, TBL

SECCION_03 = "03 · Desarrollo e Implementación"

# ===========================================================================
# 08_Implementacion_Tecnica
# ===========================================================================
doc_08 = {
    "title": "08. Implementación Técnica",
    "subtitle": "Stack, estructura del repositorio, estado, motores de XP y despliegue",
    "section": SECCION_03,
    "toc": [
        "1. Stack tecnológico definitivo",
        "2. Estructura de carpetas del repositorio",
        "3. Convenciones de código",
        "4. Flujo de construcción y ejecución",
        "5. Módulo de estado (localStorage)",
        "6. Motores de XP y niveles",
        "7. Generación de contenido educativo",
        "8. Integración con API deportiva (mock)",
        "9. Despliegue y mantenimiento",
    ],
    "chapters": [
        ("1. Stack tecnológico definitivo", [
            *TBL(
                ["Área", "Tecnología", "Uso en BetGO"],
                [
                    ["Frontend", "React 18 + Vite", "Aplicación SPA con componentes funcionales y hooks."],
                    ["Estilos", "CSS3 (identidad propia)", "Tema oscuro verde/negro con acentos lima y menta; sin framework CSS externo."],
                    ["Persistencia (demo)", "localStorage", "Clave betgo-progress-v1: XP, nivel, racha, saldo, progreso."],
                    ["Backend (propuesto)", "Node.js + Express", "API REST para autenticación, progreso y simulaciones."],
                    ["Base de datos (propuesta)", "PostgreSQL", "Modelo relacional descrito en el documento 05."],
                    ["Datos deportivos", "Mock local / API externa", "Partidos y cuotas demo en la MVP; API real en producción."],
                    ["Chatbot", "Motor de respuestas / servicio IA", "Base local de preguntas frecuentes en la demo."],
                    ["Control de versiones", "Git", "Historial del proyecto y despliegue continuo."],
                    ["Despliegue", "GitHub Pages / Vercel", "Publicación estática del frontend."],
                    ["Pruebas", "Vitest + Testing Library", "Pruebas unitarias y de componentes (propuestas)."],
                ],
            ),
            P("La selección prioriza un arranque rápido, herramientas ampliamente documentadas y una "
              "superficie de aprendizaje adecuada al contexto escolar, sin renunciar a una arquitectura "
              "que pueda evolucionar hacia producción."),
        ]),
        ("2. Estructura de carpetas del repositorio", [
            *PRE("""
BetGO/
├── _src/BetGO_React_Actualizado/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx              # montaje de React
│       ├── App.jsx               # shell, navegación, estado global
│       ├── data.js               # rutas, lecciones, misiones, initialState
│       ├── styles.css            # identidad visual completa
│       └── components/           # (futuro) componentes reutilizables
├── BETGO_DOCUMENTACION/          # 17 documentos PDF formales
└── tools/                        # generadores y utilidades
    ├── doc_engine.py
    ├── content_01.py … content_05.py
    └── gen_docs.py
"""),
            P("El código fuente de la aplicación vive en _src/BetGO_React_Actualizado; la documentación "
              "formal en BETGO_DOCUMENTACION; y las utilidades de generación en tools. Esta separación "
              "evita mezclar artefactos de compilación con entregables académicos."),
        ]),
        ("3. Convenciones de código", [
            *BUL([
                "Componentes funcionales de React con hooks (useState, useEffect, useMemo).",
                "Nomenclatura: componentes en PascalCase, funciones y variables en camelCase, constantes globales en MAYÚSCULAS.",
                "Estado global simplificado en un único objeto serializable, sincronizado con localStorage en cada cambio.",
                "Estilos en CSS con variables globales para la paleta (colores, radios, sombras).",
                "Comentarios solo cuando la razón del código no es evidente; el contenido educativo se documenta en data.js con campos claros (objective, content, example, source).",
                "Funciones puras para cálculos (XP, niveles, retornos) de modo que sean verificables con pruebas unitarias.",
                "Manejo de errores de persistencia con try/catch y valores por defecto; nunca se rompe la interfaz por un estado corrupto.",
            ]),
        ]),
        ("4. Flujo de construcción y ejecución", [
            H2("4.1 Requisitos del entorno"),
            *BUL([
                "Node.js 18 o superior y npm 9 o superior.",
                "Navegador moderno (Chrome, Firefox, Edge o Safari).",
                "Git para el control de versiones.",
            ]),
            H2("4.2 Comandos principales"),
            *PRE("""
# instalar dependencias
npm install

# ejecutar en modo desarrollo (servidor local con recarga en caliente)
npm run dev

# generar la compilación de producción (carpeta dist/)
npm run build

# previsualizar la compilación de producción
npm run preview
"""),
            H2("4.3 Pipeline de calidad"),
            *NUM([
                "Linter (ESLint) con reglas de React Hooks y accesibilidad básica.",
                "Pruebas unitarias de los motores de XP, nivel, saldo y evaluación de quizzes.",
                "Pruebas de componentes con Testing Library para los flujos críticos.",
                "Auditoría Lighthouse (rendimiento, accesibilidad, mejores prácticas).",
                "Compilación de producción sin advertencias antes de desplegar.",
            ]),
        ]),
        ("5. Módulo de estado (localStorage)", [
            P("El estado de la aplicación se serializa en el navegador bajo la clave betgo-progress-v1. "
              "El esquema es estable y versionado: futuras migraciones pueden transformar estados "
              "antiguos al cargarlos."),
            H2("5.1 Esquema del estado"),
            *PRE("""
{
  "xp": 0,
  "completedMissions": [],
  "completedRoutes": [],
  "completedLessons": [],
  "simulationHistory": [],
  "balance": 1000,
  "displayName": "Estudiante",
  "streak": 1
}
"""),
            *TBL(
                ["Campo", "Tipo", "Significado"],
                [
                    ["xp", "número", "XP total acumulado. Base para derivar el nivel."],
                    ["completedMissions", "arreglo", "Identificadores de misiones completadas."],
                    ["completedRoutes", "arreglo", "Identificadores de rutas finalizadas."],
                    ["completedLessons", "arreglo", "Identificadores de lecciones completadas."],
                    ["simulationHistory", "arreglo", "Registro de simulaciones (partido, escenario, stake, resultado)."],
                    ["balance", "número", "Saldo virtual BG (inicio: 1000)."],
                    ["displayName", "texto", "Nombre visible del usuario."],
                    ["streak", "número", "Días consecutivos de actividad."],
                ],
            ),
            H2("5.2 Lectura y escritura"),
            *PRE("""
function loadState() {
  try {
    const saved = localStorage.getItem('betgo-progress-v1')
    return saved ? { ...initialState, ...JSON.parse(saved) } : initialState
  } catch {
    return initialState
  }
}

useEffect(() => {
  localStorage.setItem('betgo-progress-v1', JSON.stringify(appState))
}, [appState])
"""),
            P("La carga siempre fusiona el estado guardado con el estado inicial, de modo que la "
              "incorporación de nuevos campos en versiones futuras no invalide el progreso existente."),
        ]),
        ("6. Motores de XP y niveles", [
            H2("6.1 Fuentes de XP"),
            *TBL(
                ["Actividad", "XP otorgado", "Observaciones"],
                [
                    ["Lección completada", "+10 XP", "Se otorga una vez por lección; las repeticiones no duplican el XP."],
                    ["Respuesta correcta de quiz", "+5 XP", "Por cada pregunta respondida correctamente."],
                    ["Misión completada", "+15 XP", "Recompensa estándar; algunas misiones pueden ajustarse."],
                    ["Simulación registrada", "+20 XP", "Por cada simulación resuelta, con independencia del resultado."],
                    ["Racha diaria", "+10 XP", "Por día con al menos una actividad formativa."],
                ],
            ),
            H2("6.2 Umbrales de nivel (Nivel 1–Nivel 10)"),
            *TBL(
                ["Nivel", "XP mínimo", "Diferencia con el nivel anterior"],
                [
                    ["Nivel 1", "0", "—"],
                    ["Nivel 2", "300", "300"],
                    ["Nivel 3", "800", "500"],
                    ["Nivel 4", "1500", "700"],
                    ["Nivel 5", "2500", "1000"],
                    ["Nivel 6", "4000", "1500"],
                    ["Nivel 7", "6000", "2000"],
                    ["Nivel 8", "9000", "3000"],
                    ["Nivel 9", "13000", "4000"],
                    ["Nivel 10", "18000", "5000"],
                ],
                caption="Tabla 6.2 — Umbrales de nivel. El nivel se deriva del XP total; la interfaz muestra «Nivel X».",
            ),
            H2("6.3 Implementación del cálculo"),
            *PRE("""
const LEVEL_THRESHOLDS = [0, 300, 800, 1500, 2500, 4000, 6000, 9000, 13000, 18000]

function currentLevel(xp) {
  let level = 1
  for (let i = 0; i < LEVEL_THRESHOLDS.length; i++) {
    if (xp >= LEVEL_THRESHOLDS[i]) level = i + 1
  }
  return level
}

function progressToNext(xp) {
  const level = currentLevel(xp)
  if (level >= LEVEL_THRESHOLDS.length) return 1
  const current = LEVEL_THRESHOLDS[level - 1]
  const next = LEVEL_THRESHOLDS[level]
  return (xp - current) / (next - current)
}
"""),
            P("La barra de progreso usa progressToNext(xp) para mostrar el avance dentro del nivel "
              "actual. Al alcanzar el umbral siguiente, la interfaz anima la transición y actualiza el "
              "chip de nivel."),
        ]),
        ("7. Generación de contenido educativo", [
            P("El contenido educativo se declara en data.js como datos estructurados, no como código "
              "imperativo. Cada ruta contiene lecciones y misiones; cada lección incluye objetivo, "
              "contenido, ejemplo y fuente."),
            *PRE("""
{
  id: 1,
  title: 'Fundamentos',
  subtitle: 'Cuotas, probabilidades y retornos',
  lessons: [
    {
      id: '1.1',
      title: '¿Qué es una apuesta?',
      objective: 'Identificar los elementos de una apuesta ficticia.',
      content: 'Una apuesta es una predicción sobre un resultado incierto…',
      example: 'Evento: partido ficticio entre Aurora y Boreal…',
      source: 'Pinnacle — formatos de cuotas.'
    }
  ],
  missions: [
    {
      id: 'm1-1',
      title: 'El dado de seis caras',
      prompt: 'En un dado justo de seis caras, ¿cuál es la probabilidad de obtener un 4?',
      options: ['10%', '16.7% aproximadamente', '25%', '50%'],
      answer: 1,
      explanation: 'Hay un resultado favorable entre seis posibles: 1 ÷ 6 ≈ 16.7%.',
      xp: 20
    }
  ]
}
"""),
            H2("7.1 Cómo añadir una lección"),
            *NUM([
                "Localizar la ruta en data.js (routes).",
                "Agregar un objeto al arreglo lessons con id, title, objective, content, example y source.",
                "Agregar las preguntas del quiz en el arreglo missions de la ruta, con options, answer e explanation.",
                "Verificar que el prerrequisito y el orden respeten el desbloqueo progresivo.",
                "Ejecutar la aplicación y comprobar que la lección aparece, se completa y otorga XP.",
            ]),
        ]),
        ("8. Integración con API deportiva (mock)", [
            P("Durante la demostración, los partidos y las cuotas se sirven desde un conjunto local de "
              "prueba (mock) con la misma forma de datos que devolverá la API real. El adaptador de "
              "datos deportivos aísla esta fuente del resto de la aplicación."),
            *PRE("""
// adapters/sports.js (esquema del mock)
export async function getMatches(date, league) {
  // Producción: return fetch(`/api/matches?date=${date}&league=${league}`)
  return MOCK_MATCHES.filter(m =>
    (!date || m.fecha.startsWith(date)) &&
    (!league || m.liga === league)
  )
}
"""),
            *TBL(
                ["Campo del mock", "Tipo", "Ejemplo"],
                [
                    ["id", "string", "match-101"],
                    ["liga", "string", "Liga Demo"],
                    ["equipo_local / equipo_visitante", "string", "Aurora / Boreal"],
                    ["fecha", "ISO 8601", "2026-03-15T18:00:00Z"],
                    ["estado", "string", "proximo | en_vivo | finalizado"],
                    ["cuota_local / cuota_empate / cuota_visitante", "number", "2.10 / 3.40 / 3.25"],
                ],
            ),
            NOTE("Los datos del mock son ficticios y se identifican como demostrativos en la interfaz. No representan eventos ni cuotas reales."),
        ]),
        ("9. Despliegue y mantenimiento", [
            H2("9.1 Despliegue estático"),
            *NUM([
                "Ejecutar npm run build para generar la carpeta dist/.",
                "Publicar dist/ en GitHub Pages (rama gh-pages o GitHub Actions) o en Vercel/Netlify.",
                "Configurar la ruteación de la SPA (rewrite a index.html) si se añaden rutas con URL propia.",
                "Verificar la compilación publicada: carga inicial, persistencia del progreso y ausencia de recursos 404.",
            ]),
            H2("9.2 Mantenimiento"),
            *BUL([
                "Revisión periódica de dependencias (npm audit) y actualización de Vite y React.",
                "Respaldo del contenido educativo (data.js) en el repositorio con historial de cambios.",
                "Monitoreo de errores del navegador en la versión publicada (consola y reportes de usuarios).",
                "Regeneración de la documentación con tools/gen_docs.py cuando cambien requisitos o decisiones de producto.",
            ]),
            H2("9.3 Producción futura"),
            P("La evolución a backend propio implica desplegar la API de Node/Express, aprovisionar "
              "PostgreSQL, configurar variables de entorno (URL de base de datos, secreto JWT, claves de "
              "API deportiva) y automatizar migraciones. Estos pasos se describen en el documento 11 · "
              "Manual Técnico."),
        ]),
    ],
}

# ===========================================================================
# 09_Seguridad
# ===========================================================================
doc_09 = {
    "title": "09. Seguridad",
    "subtitle": "Autenticación, validación, protección de datos y juego responsable",
    "section": SECCION_03,
    "toc": [
        "1. Modelo de amenazas y principios",
        "2. Autenticación: demo y producción",
        "3. Validación de entradas",
        "4. Prevención de vulnerabilidades web",
        "5. Protección de datos personales",
        "6. Control de acceso por rol",
        "7. Contenido 18+ y juego responsable",
        "8. Comunicación segura y manejo de errores",
    ],
    "chapters": [
        ("1. Modelo de amenazas y principios", [
            P("BetGO maneja datos de cuenta limitados (nombre visible, correo electrónico, progreso "
              "educativo) y no procesa información financiera. Aun así, la plataforma aplica principios "
              "de seguridad desde el diseño: mínimo privilegio, validación en los límites del sistema, "
              "defensa en profundidad y manejo seguro de errores."),
            *TBL(
                ["Amenaza", "Impacto", "Mitigación principal"],
                [
                    ["Robo de sesión", "Acceso no autorizado al progreso.", "Sesiones con expiración, HTTPS, tokens firmados en producción."],
                    ["Inyección de scripts (XSS)", "Ejecución de código malicioso en el navegador.", "Renderizado seguro, sanitización de entradas, CSP."],
                    ["Inyección SQL", "Lectura o modificación de la base de datos.", "Consultas parametrizadas; nunca concatenación de cadenas."],
                    ["Suplantación de rol", "Acceso al panel de administración.", "Validación de rol en servidor y en cliente."],
                    ["Manipulación de XP/saldo", "Alteración del estado educativo.", "Cálculo en la capa de lógica; validación de rangos."],
                    ["Pérdida de datos", "Progresión perdida por el usuario.", "Persistencia consistente y exportación del estado."],
                ],
            ),
        ]),
        ("2. Autenticación: demo y producción", [
            H2("2.1 Versión demo (MVP actual)"),
            P("En la demostración, la autenticación es simulada en el navegador: no existe una cuenta "
              "real en servidor, no se almacenan contraseñas y no hay sincronización entre dispositivos. "
              "El objetivo es demostrar el flujo de usuario sin exponer superficies de ataque innecesarias "
              "en un entorno escolar."),
            *BUL([
                "El registro exige confirmación expresa de mayoría de edad (18+).",
                "La sesión se mantiene en memoria o en almacenamiento local y puede cerrarse en cualquier momento.",
                "Se informa al usuario que la cuenta es una cuenta de demostración.",
            ]),
            H2("2.2 Versión de producción (propuesta)"),
            *TBL(
                ["Control", "Implementación"],
                [
                    ["Hash de contraseñas", "bcrypt con factor de trabajo adecuado (≥ 10); nunca contraseñas en texto plano."],
                    ["Autenticación", "JWT de vida corta + token de refresco con rotación; revocación por inactividad."],
                    ["Registro", "Validación de mayoría de edad por fecha de nacimiento y confirmación explícita."],
                    ["Recuperación de contraseña", "Enlace de un solo uso con expiración, enviado por correo verificado."],
                    ["Protección de fuerza bruta", "Límite de intentos y bloqueo temporal por cuenta y por IP."],
                    ["Cierre de sesión", "Invalidación del token de refresco en el servidor."],
                ],
            ),
        ]),
        ("3. Validación de entradas", [
            *TBL(
                ["Entrada", "Regla de validación"],
                [
                    ["Correo electrónico", "Formato RFC simplificado, longitud máxima 255, unicidad en el registro."],
                    ["Contraseña", "Longitud mínima 8 caracteres; se recomienda combinación de tipos; se advierte sin imponer requisitos frágiles."],
                    ["Nombre visible", "Longitud 2–80 caracteres; sin etiquetas HTML."],
                    ["Stake virtual", "Numérico, mayor que cero y menor o igual que el saldo disponible."],
                    ["Respuestas de quiz", "Valores dentro del conjunto de alternativas permitidas."],
                    ["Consultas al chatbot", "Longitud máxima, sin ejecución de contenido insertado."],
                    ["Campos de administración", "Tipos y longitudes definidos por el modelo de datos; saneado antes de persistir."],
                ],
            ),
            P("La validación se aplica tanto en la interfaz (respuesta inmediata al usuario) como en la "
              "capa de lógica (autoridad definitiva). La validación del cliente nunca es el único control."),
        ]),
        ("4. Prevención de vulnerabilidades web", [
            H2("4.1 Cross-Site Scripting (XSS)"),
            *BUL([
                "React escapa por defecto el contenido interpolado; se evita el uso de HTML crudo (dangerouslySetInnerHTML) salvo sanitización explícita.",
                "Política de Seguridad de Contenido (Content-Security-Header) que restringe los orígenes de scripts y estilos.",
                "Codificación de salida en cualquier plantilla o exportación generada por el servidor.",
            ]),
            H2("4.2 Cross-Site Request Forgery (CSRF)"),
            *BUL([
                "Tokens anti-CSRF en formularios sensibles del backend propuesto.",
                "Cookies de sesión con atributos SameSite=Strict o Lax y Secure.",
                "Verificación del encabezado Origin/Referer en operaciones de escritura.",
            ]),
            H2("4.3 Inyección SQL"),
            *BUL([
                "Consultas parametrizadas o uso de ORM/consultas preparadas en PostgreSQL.",
                "Principio de mínimo privilegio para la cuenta de base de datos (sin permisos de DDL en la aplicación).",
                "Manejo de errores de base de datos sin revelar detalles internos al usuario.",
            ]),
            H2("4.4 Otras medidas"),
            *BUL([
                "Encabezados de seguridad: X-Content-Type-Options, X-Frame-Options, Referrer-Policy.",
                "Dependencias auditadas regularmente (npm audit) y versiones con soporte vigente.",
                "Registro de eventos de seguridad relevantes (intentos de acceso fallidos, cambios de rol).",
            ]),
        ]),
        ("5. Protección de datos personales", [
            *BUL([
                "Principio de minimización: solo se solicitan nombre visible, correo electrónico y fecha de nacimiento para validar la edad.",
                "No se solicitan datos bancarios, documentos de identidad ni información de pago.",
                "El saldo virtual BG es una unidad educativa sin valor monetario y no es convertible.",
                "El usuario puede reiniciar o eliminar su progreso desde Ajustes; en producción, podrá solicitar la eliminación de su cuenta.",
                "Los datos de demostración (partidos, cuotas) no contienen información personal.",
                "En producción: cifrado en tránsito (TLS), copias de seguridad controladas y acceso administrativo auditado.",
            ]),
        ]),
        ("6. Control de acceso por rol", [
            *TBL(
                ["Rol", "Permisos", "Restricciones"],
                [
                    ["Usuario", "Estudiar, simular, consultar su progreso, usar el chatbot, editar su perfil.", "Sin acceso al panel de administración ni a datos de otros usuarios salvo el ranking público (nombre visible, XP, nivel)."],
                    ["Administrador", "Todos los permisos de Usuario más la gestión de usuarios, contenido, partidos, misiones, logros y reportes.", "Sus acciones de gestión quedan registradas; no debe acceder a contraseñas ni a datos sensibles innecesarios."],
                ],
            ),
            P("El control se aplica en dos niveles: la interfaz oculta o deshabilita las acciones no "
              "permitidas, y la capa de lógica (API) vuelve a validar el rol en cada operación protegida. "
              "Ocultar un botón no constituye un control de seguridad."),
        ]),
        ("7. Contenido 18+ y juego responsable", [
            *BUL([
                "El registro exige confirmar tener 18 años o más; el sistema rechaza el alta sin esta confirmación.",
                "La pantalla de acceso y el módulo de simulación muestran advertencias permanentes de uso educativo.",
                "No existe dinero real: no hay depósitos, retiros, cobros ni conversiones de saldo virtual.",
                "El simulador se presenta como herramienta de aprendizaje de probabilidad y estadística, no como vía de ganancias.",
                "El contenido evita lenguaje que prometa resultados seguros o incentive el juego real.",
                "Se incluyen mensajes de juego responsable y referencias a recursos educativos generales en el documento de fuentes.",
                "Los datos de partidos y cuotas son demostrativos y se etiquetan como tales.",
            ]),
            H2("7.1 Muestras de advertencia"),
            P("«BetGO es una plataforma educativa. No acepta ni procesa dinero real. El saldo virtual "
               "BG carece de valor monetario y las simulaciones no constituyen predicciones de resultados "
               "reales. Contenido para mayores de 18 años.»"),
        ]),
        ("8. Comunicación segura y manejo de errores", [
            *BUL([
                "Todas las comunicaciones con el backend propuesto se realizan sobre HTTPS; se configura HSTS en producción.",
                "Las respuestas de error no revelan stack traces, consultas SQL ni detalles de infraestructura.",
                "Los errores del cliente se registran para diagnóstico y muestran al usuario mensajes comprensibles y accionables.",
                "Los fallos de persistencia degradan de forma controlada (por ejemplo, se avisa si el navegador bloquea el almacenamiento local).",
                "Los servicios externos (API deportiva, chatbot) se invocan con tiempos de espera y respuestas alternativas para no bloquear la experiencia educativa.",
            ]),
        ]),
    ],
}

# ===========================================================================
# 10_Plan_de_Pruebas
# ===========================================================================
doc_10 = {
    "title": "10. Plan de Pruebas",
    "subtitle": "Estrategia, casos de prueba, trazabilidad y criterios de salida",
    "section": SECCION_03,
    "toc": [
        "1. Estrategia de pruebas",
        "2. Tipos de prueba",
        "3. Casos de prueba",
        "4. Matriz de trazabilidad",
        "5. Criterios de salida",
        "6. Herramientas y entorno",
    ],
    "chapters": [
        ("1. Estrategia de pruebas", [
            P("El plan de pruebas de BetGO verifica que la plataforma cumpla los requisitos funcionales y "
              "no funcionales, con énfasis en el ciclo de aprendizaje, la gamificación y la simulación con "
              "saldo virtual. Las pruebas se organizan por niveles (unitarias, integración, sistema y "
              "usabilidad) y se ejecutan en cada iteración relevante del desarrollo."),
            *BUL([
                "Objetivo 1: comprobar que el usuario puede completar el ciclo APRENDE → RESPONDE → SIMULA → ANALIZA → PROGRESA sin bloqueos.",
                "Objetivo 2: validar el motor de XP y la derivación del nivel (Nivel 1–Nivel 10) con datos conocidos.",
                "Objetivo 3: asegurar que ninguna operación implique dinero real y que las advertencias educativas estén presentes.",
                "Objetivo 4: verificar la persistencia del progreso y el control de acceso por rol.",
            ]),
        ]),
        ("2. Tipos de prueba", [
            *TBL(
                ["Tipo", "Alcance", "Herramientas"],
                [
                    ["Unitarias", "Funciones puras: cálculo de XP, niveles, retorno, probabilidad implícita, evaluación de quizzes.", "Vitest"],
                    ["Componentes", "Renderizado e interacción de componentes clave (quiz, chips de XP, simulador).", "React Testing Library"],
                    ["Integración", "Flujos completos: lección → quiz → XP → nivel; simulación → saldo → historial.", "Testing Library + mocks"],
                    ["Sistema / funcional", "Recorridos manuales de extremo a extremo en la aplicación compilada.", "Guía de pruebas manuales"],
                    ["Usabilidad", "Claridad de navegación, comprensión de mensajes y satisfacción percibida.", "Sesiones moderadas"],
                    ["Accesibilidad", "Contraste, navegación por teclado, etiquetas accesibles.", "Lighthouse, axe"],
                    ["Rendimiento", "Tiempo de carga y fluidez de interacción.", "Lighthouse"],
                    ["Regresión", "Re-ejecución de la suite tras cambios de contenido o de motor.", "Vitest (CI)"],
                ],
            ),
        ]),
        ("3. Casos de prueba", [
            P("Cada caso se identifica con CP-nn e incluye pasos, resultado esperado y resultado "
              "observado (a completar durante la ejecución)."),
            *TBL(
                ["ID", "Caso", "Pasos", "Esperado"],
                [
                    ["CP-01", "Registro con mayoría de edad", "1. Abrir Login. 2. Completar registro. 3. Confirmar 18+.", "Cuenta creada; avanza al Onboarding paso 1/2."],
                    ["CP-02", "Registro sin confirmar edad", "1. Abrir registro. 2. Intentar continuar sin confirmar 18+.", "El sistema impide continuar y muestra la restricción."],
                    ["CP-03", "Inicio de sesión válido", "1. Ingresar credenciales correctas. 2. Confirmar.", "Acceso al Dashboard con XP, nivel, racha y saldo."],
                    ["CP-04", "Inicio de sesión inválido", "1. Ingresar contraseña incorrecta. 2. Confirmar.", "Mensaje de error genérico; sin acceso."],
                    ["CP-05", "Onboarding completo", "1. Nombre + punto de partida. 2. Preferencias. 3. Confirmar.", "Saldo 1000 BG asignado; acceso al Dashboard."],
                    ["CP-06", "Visualización de rutas", "1. Ir a Aprendizaje. 2. Revisar la lista de rutas.", "Se muestran 5 rutas con estado de desbloqueo."],
                    ["CP-07", "Completar lección", "1. Abrir lección. 2. Leer y marcar completada.", "La lección queda registrada; +10 XP."],
                    ["CP-08", "Quiz con respuesta correcta", "1. Iniciar quiz. 2. Responder correctamente. 3. Enviar.", "Retroalimentación correcta; +5 XP por respuesta."],
                    ["CP-09", "Quiz con respuesta incorrecta", "1. Responder incorrectamente. 2. Revisar explicación.", "Se muestra la explicación; se permite repetir."],
                    ["CP-10", "Desbloqueo progresivo", "1. Consultar ruta siguiente sin prerrequisitos.", "Contenido bloqueado con requisito visible."],
                    ["CP-11", "Subida de nivel", "1. Acumular XP hasta 300. 2. Revisar Dashboard.", "El nivel pasa de Nivel 1 a Nivel 2; barra actualizada."],
                    ["CP-12", "Racha diaria", "1. Actividad un día. 2. Actividad al día siguiente.", "Racha incrementada; +10 XP de racha."],
                    ["CP-13", "Saldo inicial de simulación", "1. Completar onboarding. 2. Revisar saldo.", "Saldo virtual = 1000 BG."],
                    ["CP-14", "Simulación válida", "1. Elegir partido y escenario. 2. Stake 100 BG. 3. Confirmar.", "Cálculo de retorno mostrado; resultado registrado; saldo ajustado."],
                    ["CP-15", "Stake mayor al saldo", "1. Ingresar stake > saldo. 2. Confirmar.", "Rechazo con mensaje de saldo insuficiente."],
                    ["CP-16", "Cálculo de probabilidad implícita", "1. Escenario con cuota 2.00. 2. Revisar panel.", "Probabilidad implícita = 50 %."],
                    ["CP-17", "Historial de simulaciones", "1. Realizar 2 simulaciones. 2. Abrir historial.", "Ambas filas con fecha, stake, cuota y resultado."],
                    ["CP-18", "Advertencia educativa", "1. Abrir módulo Simulación.", "Advertencia de sin dinero real / datos demo visible."],
                    ["CP-19", "Acceso admin autorizado", "1. Sesión con rol Administrador. 2. Abrir panel.", "Panel accesible con métricas y gestión."],
                    ["CP-20", "Acceso admin denegado", "1. Sesión con rol Usuario. 2. Intentar abrir panel.", "Acceso denegado."],
                    ["CP-21", "Gestión de lección", "1. Admin crea/edita lección. 2. Usuario abre Aprendizaje.", "Contenido actualizado visible."],
                    ["CP-22", "Persistencia del progreso", "1. Completar lección. 2. Recargar la página.", "XP, nivel y lecciones conservados."],
                    ["CP-23", "Estado corrupto de localStorage", "1. Escribir JSON inválido en betgo-progress-v1. 2. Recargar.", "La aplicación carga el estado inicial sin errores."],
                    ["CP-24", "Misión diaria", "1. Abrir Misiones. 2. Completar una misión.", "Misión marcada; +15 XP."],
                    ["CP-25", "Logro desbloqueado", "1. Completar la ruta Fundamentos.", "Logro correspondiente otorgado y visible."],
                    ["CP-26", "Ranking", "1. Abrir Ranking.", "Tabla ordenada por XP con la fila del usuario resaltada."],
                    ["CP-27", "Fantasy con presupuesto", "1. Seleccionar jugadores que excedan el presupuesto.", "El sistema impide superar el presupuesto."],
                    ["CP-28", "Chatbot contextual", "1. Abrir chatbot. 2. Preguntar por los niveles.", "Respuesta con la tabla de niveles 1–10."],
                    ["CP-29", "Responsive móvil", "1. Simular viewport de 360 px. 2. Navegar por los módulos.", "Navegación inferior visible; sin desbordes."],
                    ["CP-30", "Cierre de sesión", "1. Con sesión activa, cerrar sesión.", "Retorno al Login; estado protegido."],
                ],
                caption="Tabla 3.1 — Casos de prueba funcionales (CP-01 a CP-30).",
            ),
            P("Los resultados observados se documentan durante la ejecución (aprobado / rechazado, "
              "fecha, responsable y evidencia)."),
        ]),
        ("4. Matriz de trazabilidad", [
            P("La matriz relaciona requisitos funcionales con los casos de prueba que los verifican."),
            *TBL(
                ["Requisito", "Casos de prueba", "Cobertura"],
                [
                    ["RF-01 a RF-05 (acceso y onboarding)", "CP-01 a CP-05, CP-30", "Completa"],
                    ["RF-07 a RF-12 (aprendizaje)", "CP-06 a CP-10", "Completa"],
                    ["RF-13 a RF-17 (XP, niveles, rachas, misiones)", "CP-07, CP-08, CP-11, CP-12, CP-24", "Completa"],
                    ["RF-18 a RF-20 (logros, ranking, vidas)", "CP-25, CP-26", "Parcial (vidas: CP de usabilidad)"],
                    ["RF-21 a RF-26 (simulación)", "CP-13 a CP-18", "Completa"],
                    ["RF-27 a RF-30 (Fantasy)", "CP-27", "Parcial (análisis de rendimiento en pruebas manuales)"],
                    ["RF-31 a RF-33 (scores)", "Recorrido manual", "Parcial (mock local)"],
                    ["RF-34 a RF-36 (chatbot)", "CP-28", "Parcial (respuestas precargadas)"],
                    ["RF-37 a RF-40 (administración)", "CP-19 a CP-21", "Parcial (reportes: CP futuro)"],
                    ["RF-41 a RF-43 (pantallas, navegación, persistencia)", "CP-22, CP-23, CP-29", "Completa"],
                    ["RNF-02 a RNF-04 (rendimiento, responsive, accesibilidad)", "CP-29 + Lighthouse", "Parcial"],
                    ["RNF-05 a RNF-06 (seguridad, 18+)", "CP-02, CP-18, CP-20", "Completa"],
                ],
            ),
        ]),
        ("5. Criterios de salida", [
            *NUM([
                "El 100 % de los casos de prueba Must (CP-01 a CP-18, CP-19 a CP-22) se ejecuta y aprueba, o se documenta una desviación aceptada.",
                "Ningún defecto crítico o mayor permanece abierto (fallos de acceso, pérdida de progreso, cálculos de XP o saldo incorrectos).",
                "La cobertura de trazabilidad RF↔CP alcanza al menos el 90 % de los requisitos Must.",
                "El puntaje de accesibilidad de Lighthouse es igual o superior a 85 en las pantallas principales.",
                "La compilación de producción se genera sin errores y la carga inicial es inferior a 3 segundos en el entorno de referencia.",
                "Se completa la revisión de juego responsable: sin dinero real y con advertencias visibles.",
            ]),
        ]),
        ("6. Herramientas y entorno", [
            *TBL(
                ["Herramienta", "Uso"],
                [
                    ["Vitest", "Pruebas unitarias de motores (XP, nivel, saldo, evaluación)."],
                    ["React Testing Library", "Pruebas de componentes y flujos de interacción."],
                    ["Lighthouse", "Auditoría de rendimiento, accesibilidad y mejores prácticas."],
                    ["axe / eslint-plugin-jsx-a11y", "Detección temprana de problemas de accesibilidad."],
                    ["Navegadores Chrome, Firefox y Edge", "Pruebas cruzadas de compatibilidad."],
                    ["Hojas de cálculo", "Registro de resultados y matriz de trazabilidad."],
                ],
            ),
            NOTE("El entorno de pruebas reproduce las condiciones del usuario objetivo: navegador moderno, conexión doméstica y viewport de móvil y escritorio."),
        ]),
    ],
}

DOCS = [doc_08, doc_09, doc_10]
