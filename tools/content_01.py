# -*- coding: utf-8 -*-
"""Contenido de los documentos 01 (Requisitos), 02 (Analisis del Sistema) y
03 (Historias de Usuario) de la documentacion BetGO."""
from doc_engine import BUL, BOX, CAP, H2, H3, NOTE, NUM, P, PRE, TBL

SECCION_01 = "01 · Análisis y Planeación"

# ===========================================================================
# 01_Requisitos
# ===========================================================================
doc_01 = {
    "title": "01. Especificación de Requisitos",
    "subtitle": "Requisitos funcionales y no funcionales del sistema BetGO",
    "section": SECCION_01,
    "toc": [
        "1. Introducción",
        "2. Objetivos del sistema",
        "3. Alcance",
        "4. Requisitos funcionales por módulo",
        "5. Requisitos no funcionales",
        "6. Reglas de negocio",
        "7. Supuestos y restricciones",
        "8. Criterios de aceptación",
    ],
    "chapters": [
        ("1. Introducción", [
            P("BetGO es una plataforma web educativa y gamificada dirigida a personas mayores de 18 años, "
              "cuyo propósito es enseñar conceptos de probabilidad, estadística y análisis deportivo mediante "
              "lecciones interactivas, cuestionarios, misiones diarias y simulaciones con saldo virtual. "
              "La plataforma no admite depósitos, retiros ni apuestas con dinero real: todas las prácticas se "
              "realizan con una moneda interna denominada saldo virtual BG."),
            P("El presente documento establece la especificación de requisitos del sistema, organizada por "
              "módulos, e incluye requisitos funcionales numerados (RF), requisitos no funcionales (RNF), "
              "reglas de negocio, supuestos, restricciones y criterios de aceptación. Sirve como referencia "
              "para el diseño, la implementación, las pruebas y la evaluación académica del proyecto."),
            P("El ciclo de aprendizaje que estructura la experiencia del usuario se resume en el siguiente "
              "flujo continuo: APRENDE → RESPONDE → SIMULA → ANALIZA → PROGRESA."),
        ]),
        ("2. Objetivos del sistema", [
            H2("2.1 Objetivo general"),
            P("Diseñar y desarrollar una plataforma web responsiva que permita aprender conceptos de "
              "probabilidad, estadística y análisis deportivo mediante lecciones, cuestionarios, gamificación "
              "y simulaciones con saldo virtual, sin operar dinero real en ningún momento del flujo."),
            H2("2.2 Objetivos específicos"),
            *NUM([
                "Ofrecer rutas de aprendizaje progresivas organizadas en cinco niveles educativos: Fundamentos, Probabilidad, Estadística deportiva, Análisis y Simulación.",
                "Evaluar el aprendizaje mediante cuestionarios por lección con retroalimentación inmediata y asignación de puntos de experiencia (XP).",
                "Motivar la continuidad de estudio mediante un sistema de gamificación compuesto por niveles de XP numéricos (Nivel 1 a Nivel 10), rachas diarias, misiones, logros y ranking.",
                "Permitir la práctica de escenarios deportivos con un simulador que opera exclusivamente con saldo virtual BG, iniciado en 1000 BG.",
                "Proporcionar un módulo Fantasy educativo de armado de equipos y análisis de rendimiento con puntos virtuales.",
                "Integrar un asistente conversacional (Chatbot BetGo) que responda dudas de navegación, contenido, XP y simulación.",
                "Incluir un panel de administración para la gestión de usuarios, contenido educativo, partidos, misiones y reportes.",
                "Garantizar una interfaz oscura, moderna y responsiva, accesible en escritorio y dispositivos móviles.",
            ]),
        ]),
        ("3. Alcance", [
            H2("3.1 Alcance funcional (MVP académico)"),
            P("El alcance de la versión académicastrable abarca la experiencia completa de aprendizaje en el "
              "frontend: acceso simulado, onboarding, rutas de aprendizaje con lecciones y cuestionarios, "
              "motor de XP y niveles, misiones diarias, logros, simulador con saldo virtual, módulo Fantasy, "
              "ranking local, chatbot con respuestas precargadas y panel administrativo básico. La "
              "persistencia del MVP se realiza en el almacenamiento local del navegador (localStorage) bajo "
              "la clave la API REST del sistema."),
            H2("3.2 Alcance de producción (propuesto)"),
            P("En la evolución prevista, la plataforma incorpora un backend con API REST (Node.js/Express), "
              "base de datos PostgreSQL, autenticación robusta (JWT y bcrypt), integración con una API "
              "deportiva para partidos y resultados reales, y un servicio de asistencia basado en modelos "
              "de lenguaje. Estos elementos quedan descritos en los documentos de arquitectura e "
              "implementación, pero no son requisito de la demostración escolar."),
            H2("3.3 Fuera de alcance"),
            *BUL([
                "Cualquier operación con dinero real: depósitos, retiros, transferencias o cobros.",
                "Apuestas reales, casas de juego o servicios de pago de terceros.",
                "Garantías de predicción de resultados deportivos; el sistema es educativo y utiliza datos demo.",
                "Aplicaciones móviles nativas (iOS/Android) en la primera versión; la interfaz web es responsiva.",
                "Traducción multilingüe completa; el idioma de la versión actual es español.",
            ]),
        ]),
        ("4. Requisitos funcionales por módulo", [
            P("Los requisitos funcionales se identifican con el prefijo RF y se agrupan por módulo. "
              "Cada requisito describe una capacidad verificable del sistema."),
            H2("4.1 Módulo de acceso y cuenta"),
            *TBL(
                ["ID", "Requisito", "Prioridad"],
                [
                    ["RF-01", "El sistema debe permitir el registro de un usuario mayor de 18 años mediante nombre, correo electrónico y contraseña, con confirmación expresa de mayoría de edad.", "Alta"],
                    ["RF-02", "El sistema debe permitir el inicio de sesión con credenciales válidas y mostrar el panel personalizado del usuario.", "Alta"],
                    ["RF-03", "El sistema debe permitir el cierre de sesión y el retorno a la pantalla de acceso.", "Alta"],
                    ["RF-04", "El sistema debe ofrecer recuperación de contraseña mediante correo electrónico (simulada en la demo).", "Media"],
                    ["RF-05", "El sistema debe ejecutar un onboarding en dos pasos: paso 1 (nombre y punto de partida: «Aprender desde el inicio» o «Comprobar mis conocimientos») y paso 2 (preferencias y confirmación).", "Alta"],
                    ["RF-06", "El sistema debe permitir la edición del perfil (nombre visible, preferencias y reinicio de progreso).", "Media"],
                ],
            ),
            H2("4.2 Módulo de aprendizaje"),
            *TBL(
                ["ID", "Requisito", "Prioridad"],
                [
                    ["RF-07", "El sistema debe mostrar cinco rutas de aprendizaje: 1 Fundamentos, 2 Probabilidad, 3 Estadística deportiva, 4 Análisis y 5 Simulación.", "Alta"],
                    ["RF-08", "Cada ruta debe contener lecciones con objetivo, contenido, ejemplo y fuente referencial.", "Alta"],
                    ["RF-09", "Al finalizar cada lección, el sistema debe presentar un cuestionario con alternativas y retroalimentación inmediata (respuesta correcta, explicación).", "Alta"],
                    ["RF-10", "El sistema debe registrar el progreso de lecciones completadas y desbloquear el contenido siguiente de forma progresiva.", "Alta"],
                    ["RF-11", "El sistema debe permitir repetir una lección o cuestionario sin penalización de saldo virtual.", "Media"],
                    ["RF-12", "El sistema debe incorporar un caso final o ejercicio de reflexión por ruta, evaluado por palabras clave o rúbrica simple.", "Media"],
                ],
            ),
            H2("4.3 Módulo de gamificación"),
            *TBL(
                ["ID", "Requisito", "Prioridad"],
                [
                    ["RF-13", "El sistema debe otorgar XP por actividad: lección completada +10 XP, respuesta correcta de quiz +5 XP, misión completada +15 XP, simulación registrada +20 XP y racha diaria +10 XP.", "Alta"],
                    ["RF-14", "El sistema debe calcular el nivel del usuario a partir del XP total usando los umbrales numéricos del Nivel 1 al Nivel 10.", "Alta"],
                    ["RF-15", "La interfaz debe mostrar «Nivel X», el XP total, una barra de progreso hacia el siguiente nivel, la racha diaria y el saldo virtual BG.", "Alta"],
                    ["RF-16", "El sistema debe mantener un contador de racha diaria que se incrementa al realizar al menos una actividad formativa por día y se restablece tras 48 horas de inactividad.", "Media"],
                    ["RF-17", "El sistema debe ofrecer misiones diarias (entre 3 y 5) con recompensa de XP y estado de completado.", "Alta"],
                    ["RF-18", "El sistema debe gestionar un catálogo de logros desbloqueables con condición de obtención y fecha de otorgamiento.", "Media"],
                    ["RF-19", "El sistema debe publicar un ranking de usuarios ordenado por XP total, con posición, nombre visible, nivel y racha.", "Media"],
                    ["RF-20", "El sistema debe administrar vidas o intentos en los cuestionarios; el agotamiento de vidas sugiere repetir la lección antes de reintentar.", "Baja"],
                ],
            ),
            H2("4.4 Módulo de simulación"),
            *TBL(
                ["ID", "Requisito", "Prioridad"],
                [
                    ["RF-21", "El sistema debe otorgar un saldo virtual inicial de 1000 BG, sin valor monetario y no transferible.", "Alta"],
                    ["RF-22", "El sistema debe permitir seleccionar un partido de demostración, un escenario y un monto virtual (stake) dentro del saldo disponible.", "Alta"],
                    ["RF-23", "El sistema debe calcular el retorno total potencial (stake × cuota decimal) y la ganancia neta, y mostrar ambos valores antes de confirmar.", "Alta"],
                    ["RF-24", "El sistema debe resolver el escenario de forma determinista o pseudoaleatoria educativa y registrar el resultado en el historial.", "Alta"],
                    ["RF-25", "El sistema debe mantener un historial de simulaciones con fecha, partido, escenario, stake, cuota, resultado y saldo resultante.", "Alta"],
                    ["RF-26", "El sistema debe mostrar advertencias permanentes de que los resultados son demostrativos y no constituyen predicción real.", "Alta"],
                ],
            ),
            H2("4.5 Módulo Fantasy"),
            *TBL(
                ["ID", "Requisito", "Prioridad"],
                [
                    ["RF-27", "El sistema debe permitir armar un equipo virtual seleccionando jugadores de una lista demo, con presupuesto de puntos virtuales.", "Alta"],
                    ["RF-28", "El sistema debe calcular puntos de rendimiento del equipo en función de estadísticas demo (goles, asistencias, rendimiento).", "Alta"],
                    ["RF-29", "El sistema debe mostrar análisis comparativo del equipo armado y sugerencias educativas de mejora.", "Media"],
                    ["RF-30", "El módulo Fantasy no debe implicar dinero real ni premios monetarios; los puntos son exclusivamente educativos.", "Alta"],
                ],
            ),
            H2("4.6 Módulo de scores y partidos"),
            *TBL(
                ["ID", "Requisito", "Prioridad"],
                [
                    ["RF-31", "El sistema debe mostrar una lista de partidos demo con marcador, estado (en vivo, finalizado, próximo) y liga.", "Alta"],
                    ["RF-32", "El sistema debe permitir filtrar partidos por fecha, liga y estado.", "Media"],
                    ["RF-33", "En producción, el sistema debe consumir datos de una API deportiva externa; en la demo, los datos se sirven desde un conjunto local de prueba.", "Media"],
                ],
            ),
            H2("4.7 Módulo de chatbot"),
            *TBL(
                ["ID", "Requisito", "Prioridad"],
                [
                    ["RF-34", "El sistema debe ofrecer un chatbot accesible desde cualquier pantalla principal, con historial de conversación por sesión.", "Alta"],
                    ["RF-35", "El chatbot debe responder consultas sobre navegación, lecciones, XP, niveles, misiones, saldo virtual y simulaciones.", "Alta"],
                    ["RF-36", "El chatbot debe funcionar como componente independiente y reutilizable, sin acoplarse a la lógica de negocio de otros módulos.", "Media"],
                ],
            ),
            H2("4.8 Módulo de administración"),
            *TBL(
                ["ID", "Requisito", "Prioridad"],
                [
                    ["RF-37", "El sistema debe restringir el panel de administración a usuarios con rol Administrador.", "Alta"],
                    ["RF-38", "El panel debe mostrar métricas generales: usuarios activos, lecciones completadas, simulaciones y distribución de niveles.", "Media"],
                    ["RF-39", "El panel debe permitir gestionar usuarios (estado de cuenta, rol), cursos y lecciones, partidos, misiones y logros.", "Alta"],
                    ["RF-40", "El panel debe generar reportes de actividad exportables en formato tabular o CSV.", "Baja"],
                ],
            ),
            H2("4.9 Módulos transversales"),
            *TBL(
                ["ID", "Requisito", "Prioridad"],
                [
                    ["RF-41", "El sistema debe exponer las pantallas: Login, Onboarding (paso 1/2 y 2/2), Dashboard/Inicio, Scores, Fantasy, Aprendizaje, Simulación, Análisis, Ranking, Misiones, Logros, Perfil, Ajustes, Chatbot y Administración.", "Alta"],
                    ["RF-42", "La navegación principal debe presentar los módulos Inicio, Scores, Fantasy, Aprendizaje, Simulación, Ranking, Misiones, Logros, Perfil y Ajustes, además del acceso al Chatbot BetGo y al Panel de Administración.", "Alta"],
                    ["RF-43", "El sistema debe persistir el progreso del usuario (XP, nivel, racha, saldo, lecciones, misiones, logros, simulaciones) en la base de datos SQLite a través de la API REST del sistema.", "Alta"],
                ],
            ),
        ]),
        ("5. Requisitos no funcionales", [
            P("Los requisitos no funcionales (RNF) definen la calidad y las restricciones técnicas del sistema."),
            *TBL(
                ["ID", "Categoría", "Descripción"],
                [
                    ["RNF-01", "Usabilidad", "La interfaz debe ser comprensible sin capacitación previa: navegación lateral en escritorio, barra inferior en móvil, etiquetas claras y retroalimentación visible de cada acción."],
                    ["RNF-02", "Rendimiento", "El tiempo de carga inicial de la aplicación debe ser inferior a 3 segundos en una conexión doméstica típica; las transiciones entre pantallas deben percibirse inmediatas (< 300 ms)."],
                    ["RNF-03", "Responsividad", "La interfaz debe adaptarse a anchos desde 320 px (móvil) hasta 1920 px (escritorio) sin pérdida de funcionalidad."],
                    ["RNF-04", "Accesibilidad", "Contraste suficiente entre texto y fondo, navegación por teclado en formularios, textos alternativos en elementos significativos y semántica HTML adecuada."],
                    ["RNF-05", "Seguridad", "Validación de entradas en formularios, prevención de inyección de scripts (XSS), consultas parametrizadas en la capa de datos y control de acceso por rol."],
                    ["RNF-06", "Contenido 18+", "El acceso está dirigido a personas mayores de 18 años. El registro exige confirmación de mayoría de edad y la interfaz muestra advertencias de juego responsable."],
                    ["RNF-07", "Integridad de datos", "El progreso del usuario debe persistirse de forma consistente; una interrupción del navegador no debe corromper el estado guardado."],
                    ["RNF-08", "Mantenibilidad", "Código modular por módulos de la aplicación, componentes reutilizables y convenciones de nomenclatura consistentes."],
                    ["RNF-09", "Portabilidad", "Compatibilidad con las versiones actuales de Chrome, Firefox, Edge y Safari."],
                    ["RNF-10", "Privacidad", "No se solicitan datos bancarios ni documentos de identidad. Los datos personales se limitan a nombre visible y correo electrónico."],
                ],
            ),
        ]),
        ("6. Reglas de negocio", [
            P("Las reglas de negocio definen restricciones invariantes del dominio BetGO."),
            *NUM([
                "Sin dinero real: el sistema no procesa pagos, depósitos, retiros ni conversiones de saldo virtual a moneda real.",
                "Saldo virtual BG: toda simulación se ejecuta con saldo virtual. El saldo inicial es 1000 BG y no es transferible entre usuarios.",
                "XP y niveles: el XP solo se obtiene por actividades educativas. El nivel se deriva exclusivamente del XP total acumulado según la tabla de umbrales Nivel 1–Nivel 10.",
                "Desbloqueo progresivo: una ruta o lección se habilita cuando el usuario completa los prerrequisitos definidos en la estructura curricular.",
                "Racha diaria: una actividad formativa válida por día (lección, quiz, misión o simulación) incrementa la racha en uno.",
                "Fantasy educativo: los puntos Fantasy son virtuales y no generan recompensas económicas.",
                "Datos demo: los partidos, cuotas y estadísticas mostrados son datos de demostración y no constituyen asesoría ni predicción real.",
                "Edad mínima: el registro requiere confirmación expresa de tener 18 años o más.",
            ]),
            H2("6.1 Tabla de niveles de XP (criterio de producto vigente)"),
            P("El sistema de niveles utiliza identificadores numéricos. No se emplean rangos denominativos "
              "tipo «Aprendiz» o «Amateur». La interfaz muestra «Nivel X», el XP total y la barra de "
              "progreso hacia el siguiente nivel."),
            *TBL(
                ["Nivel", "XP mínimo", "XP para el siguiente nivel", "Contenido / reconocimiento asociado"],
                [
                    ["Nivel 1", "0", "300", "Acceso completo a la ruta Fundamentos; presentación del ciclo de aprendizaje."],
                    ["Nivel 2", "300", "500", "Se habilita la ruta Probabilidad; insignia de inicio."],
                    ["Nivel 3", "800", "700", "Se habilita Estadística deportiva; misiones diarias avanzadas."],
                    ["Nivel 4", "1500", "1000", "Se habilita la ruta Análisis; desafíos comparativos."],
                    ["Nivel 5", "2500", "1500", "Se habilita la ruta Simulación completa; saldo virtual extendido en modo práctica."],
                    ["Nivel 6", "4000", "2000", "Acceso a casos integradores y a simulaciones multi-escenario."],
                    ["Nivel 7", "6000", "3000", "Reconocimiento de progreso avanzado; retos de reflexión."],
                    ["Nivel 8", "9000", "4000", "Bloque de análisis avanzado y modo revisión de errores."],
                    ["Nivel 9", "13000", "5000", "Proyectos guiados de Fantasy y simulación comparada."],
                    ["Nivel 10", "18000", "—", "Nivel máximo; perfil destacado en el ranking y dominio del ciclo completo."],
                ],
                caption="Tabla 6.1 — Umbrales de nivel por XP total. El nivel se deriva del XP y no se almacena como valor independiente.",
            ),
        ]),
        ("7. Supuestos y restricciones", [
            H2("7.1 Supuestos"),
            *BUL([
                "El usuario cuenta con un navegador web moderno y conexión a internet para cargar la aplicación.",
                "En la versión académica, el usuario acepta que su progreso se guarde únicamente en el navegador utilizado.",
                "Los datos deportivos de la demostración son ficticios o de muestra y no requieren licencia de terceros.",
                "El proyecto se desarrolla con fines académicos y de demostración, no como servicio comercial de juego.",
            ]),
            H2("7.2 Restricciones"),
            *BUL([
                "Prohibición absoluta de operar dinero real en cualquier funcionalidad.",
                "Limitación de recursos del entorno escolar: sin infraestructura de producción garantizada durante el desarrollo.",
                "El simulador no debe presentarse como herramienta de pronóstico ni generar expectativas de ganancia real.",
                "El contenido educativo debe revisarse con fuentes verificables antes de su publicación definitiva.",
            ]),
        ]),
        ("8. Criterios de aceptación", [
            P("Un requisito se considera satisfecho cuando se verifican los siguientes criterios generales, "
              "además de los criterios particulares de cada módulo."),
            *TBL(
                ["ID", "Criterio de aceptación", "Medio de verificación"],
                [
                    ["CA-01", "Un usuario mayor de 18 años puede registrarse, completar el onboarding de dos pasos y acceder al Dashboard.", "Prueba funcional manual / casos de prueba CP-01 a CP-05."],
                    ["CA-02", "Al completar una lección y su quiz, el usuario recibe XP, avanza la barra de nivel y ve actualizado su progreso.", "Prueba funcional CP-06 a CP-12."],
                    ["CA-03", "El nivel mostrado corresponde al XP acumulado según la Tabla 6.1.", "Prueba unitaria del motor de niveles."],
                    ["CA-04", "Una simulación descuenta o suma saldo virtual, registra el resultado y muestra el historial.", "Prueba funcional CP-13 a CP-18."],
                    ["CA-05", "En ningún punto del flujo se solicita dinero real ni datos de pago.", "Revisión de interfaz y de código."],
                    ["CA-06", "El panel de administración no es accesible con rol Usuario.", "Prueba de control de acceso CP-19 a CP-21."],
                    ["CA-07", "La interfaz se adapta correctamente a móvil y escritorio.", "Inspección responsiva y Lighthouse."],
                    ["CA-08", "El progreso persiste tras recargar la página (API REST → SQLite).", "Prueba funcional CP-22 a CP-25."],
                ],
            ),
            NOTE("Los identificadores CP remiten al documento 10 · Plan de Pruebas, que define la matriz de trazabilidad requisito–caso."),
        ]),
    ],
}

# ===========================================================================
# 02_Analisis_del_Sistema
# ===========================================================================
doc_02 = {
    "title": "02. Análisis del Sistema",
    "subtitle": "Problemática, actores, módulos, flujos y dependencias externas",
    "section": SECCION_01,
    "toc": [
        "1. Problemática",
        "2. Actores del sistema",
        "3. Diagrama de contexto",
        "4. Módulos y subsistemas",
        "5. Flujos principales",
        "6. Diagramas de flujo de datos y diccionario de datos",
        "7. Dependencias externas",
    ],
    "chapters": [
        ("1. Problemática", [
            P("Existe información abundante sobre deportes, cuotas, probabilidades y estadísticas, pero para "
              "un usuario principiante puede resultar difícil comprender cómo interpretar esos datos y "
              "relacionarlos entre sí. La mayoría de los materiales disponibles asume conocimientos previos "
              "de probabilidad o se presenta en formatos fragmentados (tablas, artículos, videos) sin un "
              "camino de aprendizaje estructurado."),
            P("Además, las plataformas de simulación de apuestas suelen enfocarse en el resultado "
              "económico y no en la comprensión de los conceptos subyacentes: probabilidad implícita, "
              "margen de la casa, valor esperado y lectura crítica de estadísticas. Esto genera una brecha "
              "entre el uso de la herramienta y el aprendizaje real del usuario."),
            P("BetGO plantea una experiencia educativa estructurada donde estos conceptos se presentan de "
              "forma gradual, con actividades y simulaciones que permiten practicar sin utilizar dinero "
              "real. La gamificación aporta motivación y continuidad, y el ciclo APRENDE → RESPONDE → "
              "SIMULA → ANALIZA → PROGRESA asegura que cada concepto se aprenda, se evalúe, se aplique y "
              "se reflexione antes de avanzar."),
        ]),
        ("2. Actores del sistema", [
            P("Se identifican tres actores principales. El Usuario es el actor humano primario; el "
              "Administrador es un rol con privilegios ampliados; el Sistema engloba los procesos "
              "automatizados de la plataforma."),
            *TBL(
                ["Actor", "Descripción", "Interacciones principales"],
                [
                    ["Usuario (18+)", "Persona mayor de 18 años que aprende, responde actividades, simula escenarios y consulta su progreso.", "Registrarse, iniciar sesión, estudiar lecciones, responder quizzes, realizar simulaciones, consultar ranking y usar el chatbot."],
                    ["Administrador", "Usuario con rol privilegiado que gestiona el contenido y la operación de la plataforma.", "Gestionar usuarios, cursos, lecciones, partidos, misiones, logros, reportes y configuración general."],
                    ["Sistema", "Conjunto de procesos que calculan XP, niveles, rachas, saldo virtual, desbloqueos y estadísticas.", "Persistir estado, validar reglas de negocio, calcular recompensas, resolver simulaciones y servir contenido."],
                ],
            ),
            H2("2.1 Responsabilidades del Sistema"),
            *BUL([
                "Calcular el XP total y derivar el Nivel (1–10) según la tabla de umbrales.",
                "Mantener el saldo virtual BG y el historial de simulaciones.",
                "Evaluar respuestas de cuestionarios y aplicar retroalimentación.",
                "Gestionar el desbloqueo progresivo de rutas y lecciones.",
                "Registrar rachas diarias y estados de misiones y logros.",
                "Aplicar control de acceso por rol (Usuario / Administrador).",
            ]),
        ]),
        ("3. Diagrama de contexto", [
            P("El diagrama de contexto describe las fronteras del sistema y sus intercambios con actores y "
              "entidades externas. En la versión de producción, el Backend/API orquesta la persistencia y "
              "los servicios externos; en el MVP académico, el frontend concentra la lógica y la persistencia "
              "local."),
            *BOX([
                "                    ┌──────────────────────────────────────────────┐",
                "   Usuario 18+ ───►│                                              │───► Respuestas,",
                "                    │          SISTEMA BETGO                        │    progreso, XP,",
                "   Administrador ─►│   Frontend React  →  API (propuesta)          │    saldo virtual BG",
                "                    │        │                 │                     │",
                "                    │        ▼                 ▼                     │",
                "                    │  localStorage     Base de datos                │",
                "                    │  (MVP académico)       PostgreSQL (propuesta)       │",
                "                    └───────┬─────────────────┬──────────────────────┘",
                "                            │                 │",
                "                            ▼                 ▼",
                "                     API deportiva      Servicio de chatbot",
                "                     (externa, futura)  (asistencia IA)",
            ]),
            CAP("Figura 3.1 — Diagrama de contexto del sistema BetGO."),
            P("Los flujos de entrada incluyen credenciales y datos de perfil, selecciones de lecciones y "
              "escenarios, respuestas de cuestionarios y consultas al chatbot. Los flujos de salida "
              "incluyen contenido educativo, resultados de evaluación, indicadores de progreso (XP, nivel, "
              "racha, saldo), marcadores deportivos y respuestas del asistente."),
        ]),
        ("4. Módulos y subsistemas", [
            P("La plataforma se organiza en módulos funcionales expuestos en la interfaz lateral (escritorio) "
              "o en la barra inferior (móvil), más dos módulos de apoyo: el Chatbot BetGo y el Panel de "
              "Administración."),
            *TBL(
                ["Módulo", "Función principal", "Subsistemas asociados"],
                [
                    ["Inicio (Dashboard)", "Resumen de actividad: XP, nivel, racha, saldo virtual, partidos, desafíos y accesos rápidos.", "Motor de XP, persistencia, scores."],
                    ["Scores", "Consulta de partidos y marcadores en vivo (datos demo).", "Adaptador de datos deportivos."],
                    ["Fantasy", "Armado de equipos virtuales y análisis de rendimiento con puntos educativos.", "Motor de puntos Fantasy."],
                    ["Aprendizaje", "Rutas, lecciones, cuestionarios y casos finales.", "Catálogo curricular, evaluador de quizzes."],
                    ["Simulación", "Práctica de escenarios con saldo virtual BG.", "Motor de simulación, historial."],
                    ["Ranking", "Posición del usuario frente a la comunidad (XP).", "Servicio de clasificación."],
                    ["Misiones", "Misiones diarias y recompensas de XP.", "Planificador de misiones."],
                    ["Logros", "Catálogo de logros y progreso hacia cada uno.", "Motor de logros."],
                    ["Perfil", "Datos del usuario, estadísticas y edición de perfil.", "Gestión de cuenta."],
                    ["Ajustes", "Preferencias de interfaz, sonido, notificaciones y reinicio de progreso.", "Configuración."],
                    ["Chatbot BetGo", "Asistencia contextual reutilizable desde cualquier pantalla.", "Motor de respuestas / servicio IA."],
                    ["Panel de Administración", "Gestión de usuarios, contenido, partidos, gamificación y reportes.", "Backoffice, control de acceso por rol."],
                ],
            ),
            H2("4.1 Modularidad del chatbot"),
            P("El chatbot se diseña como un componente independiente y reutilizable. Aprendizaje administra "
              "el contenido educativo, Simulación administra las prácticas y el Chatbot concentra la "
              "interacción de ayuda. Esta separación de responsabilidades permite que el asistente evolucione "
              "desde preguntas frecuentes hasta asistencia contextual avanzada sin rediseñar los módulos "
              "principales."),
        ]),
        ("5. Flujos principales", [
            H2("5.1 Flujo de acceso y onboarding"),
            *NUM([
                "El usuario ingresa a la pantalla Login (diseño de panel dividido: identidad visual a la izquierda, formulario a la derecha).",
                "Registra su cuenta confirmando la mayoría de edad (18+) o inicia sesión con credenciales existentes.",
                "El sistema ejecuta el Onboarding paso 1/2: solicita el nombre visible y el punto de partida («Aprender desde el inicio» o «Comprobar mis conocimientos»).",
                "El paso 2/2 completa preferencias (intereses deportivos, horario de estudio) y confirma la creación del perfil.",
                "El sistema otorga el saldo virtual inicial de 1000 BG y dirige al Dashboard.",
            ]),
            H2("5.2 Flujo lección → quiz → XP"),
            *NUM([
                "El usuario entra al módulo Aprendizaje y selecciona una ruta disponible.",
                "Abre una lección: lee el objetivo, el contenido y el ejemplo (p. ej., cuota decimal 2.00 y su probabilidad implícita de 50 %).",
                "Completa la lección y responde el cuestionario de alternativas.",
                "El sistema califica cada respuesta, muestra la explicación y acumula XP (lección +10 XP; cada respuesta correcta de quiz +5 XP).",
                "El sistema actualiza la barra de progreso, verifica el desbloqueo del siguiente contenido y, si corresponde, incrementa la racha diaria.",
            ]),
            H2("5.3 Flujo de simulación"),
            *NUM([
                "El usuario entra al módulo Simulación y consulta los partidos demo disponibles.",
                "Selecciona un partido y un escenario (por ejemplo, victoria local, empate o victoria visitante).",
                "Indica el stake virtual; el sistema muestra cuota decimal, probabilidad implícita, retorno total potencial y ganancia neta.",
                "Confirma la simulación; el sistema resuelve el escenario, ajusta el saldo virtual BG y registra el resultado en el historial.",
                "El usuario analiza el resultado: se enfatiza la calidad del razonamiento y no solo el resultado puntual.",
            ]),
            H2("5.4 Flujo de interacción con el chatbot"),
            *NUM([
                "El usuario abre el Chatbot BetGo desde cualquier pantalla.",
                "Escribe una consulta (p. ej., «¿Cómo se calcula la probabilidad implícita?» o «¿Por qué no sube mi nivel?»).",
                "El asistente responde con información contextual del sistema o del contenido educativo.",
                "El usuario continúa en la aplicación sin perder el contexto de la pantalla de origen.",
            ]),
            H2("5.5 Flujo de administración"),
            *NUM([
                "El administrador inicia sesión y accede al Panel de Administración.",
                "Consulta el dashboard de métricas generales.",
                "Gestiona usuarios, cursos, lecciones, partidos, misiones, logros o reportes según la tarea.",
                "Los cambios se reflejan en la experiencia del usuario final en el siguiente acceso al contenido.",
            ]),
        ]),
        ("6. Diagramas de flujo de datos y diccionario de datos", [
            H2("6.1 DFD de nivel 1 (texto estructurado)"),
            *TBL(
                ["Proceso", "Entradas", "Salidas", "Almacén"],
                [
                    ["1.0 Gestionar acceso", "Credenciales, datos de registro, confirmación 18+", "Sesión activa, perfil", "usuarios"],
                    ["2.0 Gestionar aprendizaje", "Selección de ruta/lección, respuestas de quiz", "Contenido, calificación, XP", "cursos, lecciones, preguntas, progreso_lecciones, respuestas_usuario"],
                    ["3.0 Gestionar gamificación", "Eventos de actividad (lección, quiz, misión, simulación, racha)", "XP, nivel, logros, posición de ranking", "usuarios, misiones, usuario_misiones, logros, usuario_logros"],
                    ["4.0 Gestionar simulación", "Partido, escenario, stake virtual", "Resultado, saldo ajustado, historial", "partidos, simulaciones, usuarios"],
                    ["5.0 Asistir al usuario", "Consulta de texto", "Respuesta contextual", "Sesión de chatbot (efímera)"],
                    ["6.0 Administrar", "Operaciones CRUD del administrador", "Contenido y configuración actualizados", "Todas las tablas de contenido"],
                ],
            ),
            H2("6.2 Diccionario de datos (resumen)"),
            *TBL(
                ["Dato", "Tipo", "Descripción"],
                [
                    ["usuario_id", "Entero / UUID", "Identificador único del usuario."],
                    ["email", "Texto (único)", "Correo electrónico de acceso; formato validado."],
                    ["rol", "Enumerado", "Valores: usuario | administrador."],
                    ["xp_total", "Entero ≥ 0", "Experiencia acumulada; base para derivar el nivel."],
                    ["nivel", "Entero derivado", "Nivel 1–10 calculado a partir de xp_total."],
                    ["racha_dias", "Entero ≥ 0", "Días consecutivos con actividad formativa."],
                    ["saldo_virtual", "Decimal ≥ 0", "Saldo en unidades BG; sin valor monetario."],
                    ["leccion_id", "Entero / UUID", "Identificador de la lección dentro de un curso."],
                    ["completada", "Booleano", "Indica si el usuario finalizó la lección."],
                    ["pregunta_id", "Entero / UUID", "Pregunta asociada a una lección."],
                    ["respuesta_correcta", "Booleano", "Resultado de la respuesta del usuario."],
                    ["cuota_decimal", "Decimal", "Cuota de demostración del escenario (p. ej., 2.00)."],
                    ["probabilidad_implícita", "Decimal", "Calculada como 1 / cuota_decimal."],
                    ["stake_virtual", "Decimal", "Monto virtual comprometido en la simulación."],
                    ["mision_id", "Entero / UUID", "Misión diaria disponible."],
                    ["xp_recompensa", "Entero", "XP otorgado al completar la misión (p. ej., 15)."],
                    ["logro_id", "Entero / UUID", "Logro del catálogo con su condición."],
                    ["fecha_otorgamiento", "Fecha", "Fecha en que se desbloqueó el logro."],
                ],
            ),
        ]),
        ("7. Dependencias externas", [
            *TBL(
                ["Dependencia", "Uso", "Estado", "Impacto si falla"],
                [
                    ["API deportiva (futura)", "Partidos, resultados y estadísticas reales.", "Mock local en la demo", "El módulo Scores opera con datos demo; sin impacto en el aprendizaje."],
                    ["Servicio de chatbot (IA)", "Respuestas naturales del asistente BetGo.", "Respuestas precargadas en la demo", "El chatbot responde con una base local de preguntas frecuentes."],
                    ["Almacenamiento del navegador", "Persistencia del progreso (localStorage, clave la API REST del sistema).", "Activo en el MVP", "El progreso no persiste si el usuario borra los datos del navegador."],
                    ["API Backend (propuesta)", "Autenticación, reglas de negocio y persistencia centralizada.", "Diseñada; no implementada en la demo", "La demo funciona de forma autónoma en el navegador."],
                ],
            ),
            P("El diseño modular garantiza que cada dependencia externa se comunique a través de "
              "adaptadores, de modo que su sustitución (por ejemplo, cambiar el mock de partidos por una "
              "API real) no afecte la lógica educativa ni el motor de gamificación."),
        ]),
    ],
}

# ===========================================================================
# 03_Historias_de_Usuario
# ===========================================================================
def _hu(hid, epica, texto, prioridad, criterios):
    filas = [[hid, epica, texto, prioridad]]
    cuerpo = [
        *TBL(["ID", "Épica", "Historia de usuario", "Prioridad"], filas),
        H3("Criterios de aceptación"),
    ]
    for i, (g, w, t) in enumerate(criterios, 1):
        cuerpo.append(P(f"<b>CA{i}.</b> <i>Dado que</i> {g}, <i>cuando</i> {w}, <i>entonces</i> {t}."))
    return cuerpo


doc_03_chapters = []
doc_03_chapters.append((
    "1. Introducción y metodología",
    [
        P("Las historias de usuario (HU) describen las funcionalidades de BetGO desde la perspectiva del "
          "usuario, en formato «Como <rol>, quiero <objetivo> para <beneficio>». Cada historia incluye "
          "criterios de aceptación expresados en la sintaxis Given/When/Then (Dado que / Cuando / Entonces) "
          "y una prioridad según la escala MoSCoW: Must (debe), Should (debería), Could (podría) y "
          "Won't (no en esta versión)."),
        P("Las historias se agrupan en épicas por módulo: Acceso, Aprendizaje, Gamificación, Simulación, "
          "Fantasy, Chatbot y Administración. El conjunto cubre el ciclo completo "
          "APRENDE → RESPONDE → SIMULA → ANALIZA → PROGRESA."),
        H2("1.1 Escala de prioridad MoSCoW aplicada"),
        *TBL(
            ["Nivel", "Significado", "Aplicación en BetGO"],
            [
                ["Must (M)", "Imprescindible para la versión académica.", "Acceso, lecciones, quiz, XP, niveles, simulación con saldo virtual, persistencia."],
                ["Should (S)", "Importante; se implementa si el tiempo lo permite.", "Rachas, misiones diarias, logros, ranking, chatbot contextual."],
                ["Could (C)", "Deseable; aporta valor adicional.", "Reportes exportables, preferencias avanzadas, modo revisión de errores."],
                ["Won't (W)", "No se implementa en esta iteración.", "Dinero real, apps nativas, predicciones reales, multilenguaje completo."],
            ],
        ),
    ],
))

hist = [
    ("HU-01", "Acceso", "Como usuario mayor de 18 años, quiero registrarme con mi correo y una contraseña, para crear mi cuenta y comenzar a aprender.", "Must (M)", [
        ("no tengo una cuenta registrada", "completo el formulario con nombre, correo, contraseña y confirmo tener 18 años o más", "el sistema crea la cuenta y me dirige al Onboarding paso 1/2."),
        ("el correo ya existe en el sistema", "intento registrarme con el mismo correo", "el sistema muestra un mensaje de error y no duplica la cuenta."),
        ("no confirmo la mayoría de edad", "intento completar el registro", "el sistema impide continuar y muestra la restricción de edad 18+."),
    ]),
    ("HU-02", "Acceso", "Como usuario registrado, quiero iniciar sesión con mis credenciales, para acceder a mi panel y continuar mi progreso.", "Must (M)", [
        ("existe una cuenta con mis credenciales", "ingreso correo y contraseña y confirmo el acceso", "el sistema abre el Dashboard con mi XP, nivel, racha y saldo virtual."),
        ("la contraseña es incorrecta", "intento iniciar sesión", "el sistema muestra un error genérico sin revelar si el correo existe."),
    ]),
    ("HU-03", "Acceso", "Como usuario, quiero cerrar sesión, para proteger mi cuenta en equipos compartidos.", "Must (M)", [
        ("tengo una sesión activa", "selecciono cerrar sesión", "el sistema finaliza la sesión y muestra la pantalla Login."),
    ]),
    ("HU-04", "Acceso", "Como usuario, quiero recuperar mi contraseña, para volver a acceder si la olvido.", "Should (S)", [
        ("olvidé mi contraseña", "solicito la recuperación con mi correo", "el sistema muestra la confirmación de envío (simulada en la demo) y permite restablecer con un código."),
    ]),
    ("HU-05", "Acceso", "Como usuario nuevo, quiero completar un onboarding en dos pasos, para personalizar mi punto de partida.", "Must (M)", [
        ("acabo de registrarme", "completo el paso 1/2 con mi nombre y elijo «Aprender desde el inicio» o «Comprobar mis conocimientos»", "el sistema guarda la preferencia y muestra el paso 2/2."),
        ("estoy en el paso 2/2", "confirmo mis preferencias de estudio", "el sistema otorga 1000 BG de saldo virtual inicial y me lleva al Dashboard."),
    ]),
    ("HU-06", "Aprendizaje", "Como estudiante, quiero explorar las cinco rutas de aprendizaje, para ver el plan completo de formación.", "Must (M)", [
        ("estoy en el módulo Aprendizaje", "consulto la lista de rutas", "el sistema muestra Fundamentos, Probabilidad, Estadística deportiva, Análisis y Simulación, con su estado de desbloqueo."),
    ]),
    ("HU-07", "Aprendizaje", "Como estudiante, quiero abrir una lección, para conocer un concepto con objetivo, contenido y ejemplo.", "Must (M)", [
        ("selecciono una lección desbloqueada", "abro la lección", "el sistema muestra el objetivo, el contenido explicativo, un ejemplo (p. ej., cuota decimal 2.00) y la fuente referencial."),
    ]),
    ("HU-08", "Aprendizaje", "Como estudiante, quiero responder un cuestionario al final de la lección, para comprobar mi comprensión.", "Must (M)", [
        ("completé la lectura de la lección", "inicio el quiz y selecciono mis respuestas", "el sistema califica cada pregunta y muestra la explicación de la respuesta correcta."),
        ("respondo incorrectamente", "reviso la retroalimentación", "el sistema explica el error y me permite reintentar la lección."),
    ]),
    ("HU-09", "Aprendizaje", "Como estudiante, quiero recibir XP al completar una lección y sus quizzes, para registrar mi avance.", "Must (M)", [
        ("completo una lección", "el sistema procesa la actividad", "recibo +10 XP por la lección y +5 XP por cada respuesta correcta del quiz."),
    ]),
    ("HU-10", "Aprendizaje", "Como estudiante, quiero que el contenido se desbloquee de forma progresiva, para aprender siguiendo una secuencia lógica.", "Must (M)", [
        ("no he completado los prerrequisitos de una ruta", "consulto la ruta siguiente", "el sistema muestra el contenido bloqueado y el requisito para habilitarlo."),
        ("completo los prerrequisitos", "vuelvo a consultar la ruta", "el sistema desbloquea el contenido siguiente automáticamente."),
    ]),
    ("HU-11", "Aprendizaje", "Como estudiante, quiero repetir una lección o quiz sin penalización, para reforzar lo aprendido.", "Should (S)", [
        ("ya completé una lección", "decido repetirla", "el sistema permite repitirla sin descontar saldo virtual y sin reducir mi XP acumulado."),
    ]),
    ("HU-12", "Aprendizaje", "Como estudiante, quiero resolver un caso final por ruta, para aplicar los conceptos en una reflexión escrita.", "Should (S)", [
        ("completé las lecciones de una ruta", "presento el caso final con una respuesta argumentada", "el sistema evalúa palabras clave o rúbrica simple y otorga XP de cierre de ruta."),
    ]),
    ("HU-13", "Gamificación", "Como estudiante, quiero ver mi nivel numérico, XP total y barra de progreso, para saber cuánto me falta para el siguiente nivel.", "Must (M)", [
        ("estoy en el Dashboard o en mi Perfil", "consulto mis indicadores", "el sistema muestra «Nivel X», el XP total, la barra de progreso hacia el siguiente nivel, la racha diaria y el saldo virtual BG."),
        ("mi XP alcanza el umbral del siguiente nivel", "actualizo mi vista", "el nivel se recalcula según la tabla de umbrales (Nivel 1: 0 XP, Nivel 2: 300 XP, …, Nivel 10: 18000 XP)."),
    ]),
    ("HU-14", "Gamificación", "Como estudiante, quiero mantener una racha diaria, para incentivar el estudio constante.", "Should (S)", [
        ("realizo al menos una actividad formativa en el día", "el sistema registra la actividad", "la racha se incrementa en uno y se otorgan +10 XP de racha diaria."),
        ("pasan más de 48 horas sin actividad", "vuelvo a iniciar sesión", "el sistema restablece la racha y lo informa en el Dashboard."),
    ]),
    ("HU-15", "Gamificación", "Como estudiante, quiero recibir misiones diarias, para tener objetivos concretos y recompensas de XP.", "Should (S)", [
        ("consulto el módulo Misiones", "reviso las misiones del día", "el sistema muestra entre 3 y 5 misiones con su descripción y la recompensa (+15 XP al completar)."),
        ("completo una misión", "el sistema valida el cumplimiento", "la misión se marca como completada y se otorga el XP correspondiente."),
    ]),
    ("HU-16", "Gamificación", "Como estudiante, quiero desbloquear logros, para reconocer hitos de mi aprendizaje.", "Should (S)", [
        ("cumplo la condición de un logro (p. ej., completar la ruta Fundamentos)", "el sistema evalúa el evento", "el logro se marca como obtenido, se registra la fecha y se muestra en el módulo Logros."),
    ]),
    ("HU-17", "Gamificación", "Como estudiante, quiero consultar el ranking, para comparar mi progreso con el de la comunidad.", "Should (S)", [
        ("abro el módulo Ranking", "consulto la tabla de posiciones", "el sistema muestra la posición ordenada por XP total, con nombre visible, nivel y racha."),
    ]),
    ("HU-18", "Gamificación", "Como estudiante, quiero que el sistema administre vidas en los cuestionarios, para valorar el intento y el aprendizaje.", "Could (C)", [
        ("agoto mis vidas en un quiz", "intento reintentar de inmediato", "el sistema sugiere repasar la lección antes de volver a intentarlo."),
    ]),
    ("HU-19", "Simulación", "Como estudiante, quiero recibir 1000 BG de saldo virtual al iniciar, para practicar sin dinero real.", "Must (M)", [
        ("completo el onboarding", "el sistema inicializa mi cuenta", "mi saldo virtual es 1000 BG y se muestra en el Dashboard."),
    ]),
    ("HU-20", "Simulación", "Como estudiante, quiero elegir un partido demo y un escenario, para practicar el análisis de probabilidades.", "Must (M)", [
        ("estoy en el módulo Simulación", "selecciono un partido y un escenario (victoria local, empate o victoria visitante)", "el sistema muestra la cuota decimal y la probabilidad implícita del escenario."),
    ]),
    ("HU-21", "Simulación", "Como estudiante, quiero indicar un stake virtual y ver el cálculo del retorno antes de confirmar, para comprender los cálculos.", "Must (M)", [
        ("ingreso un stake virtual válido", "reviso el resumen", "el sistema muestra retorno total potencial (stake × cuota) y ganancia neta (retorno − stake)."),
        ("el stake supera mi saldo disponible", "intento confirmar", "el sistema rechaza la operación y muestra un mensaje de saldo insuficiente."),
    ]),
    ("HU-22", "Simulación", "Como estudiante, quiero que la simulación se resuelva y registre en mi historial, para analizar mis decisiones.", "Must (M)", [
        ("confirmo la simulación", "el sistema resuelve el escenario", "se ajusta el saldo virtual BG y se registra la fila en el historial con fecha, partido, escenario, stake, cuota, resultado y saldo resultante."),
    ]),
    ("HU-23", "Simulación", "Como estudiante, quiero ver advertencias de uso educativo, para no confundir la simulación con apuestas reales.", "Must (M)", [
        ("utilizo el módulo Simulación", "observo la interfaz", "el sistema muestra de forma permanente la advertencia de que los resultados son demostrativos y no hay dinero real."),
    ]),
    ("HU-24", "Simulación", "Como estudiante, quiero analizar mi historial de simulaciones, para aprender de mis decisiones.", "Should (S)", [
        ("consulto mi historial", "reviso resultados anteriores", "el sistema presenta el detalle y una guía de reflexión centrada en el razonamiento y no solo en el resultado."),
    ]),
    ("HU-25", "Fantasy", "Como estudiante, quiero armar un equipo virtual con un presupuesto de puntos, para practicar la construcción de escenarios.", "Must (M)", [
        ("estoy en el módulo Fantasy", "selecciono jugadores de la lista demo", "el sistema descuenta el costo en puntos virtuales y valida que no se supere el presupuesto."),
    ]),
    ("HU-26", "Fantasy", "Como estudiante, quiero ver el análisis de rendimiento de mi equipo, para interpretar estadísticas.", "Must (M)", [
        ("tengo un equipo armado", "consulto el análisis", "el sistema calcula puntos por rendimiento (goles, asistencias, rendimiento) y muestra comparativas y sugerencias educativas."),
    ]),
    ("HU-27", "Fantasy", "Como estudiante, quiero que Fantasy opere solo con puntos virtuales, para mantener el enfoque educativo.", "Must (M)", [
        ("utilizo el módulo Fantasy", "reviso las condiciones", "el sistema no ofrece pagos, premios monetarios ni conversiones; los puntos son exclusivamente educativos."),
    ]),
    ("HU-28", "Chatbot", "Como estudiante, quiero abrir el Chatbot BetGo desde cualquier pantalla, para resolver dudas sin perder mi avance.", "Should (S)", [
        ("estoy en cualquier módulo principal", "abro el asistente", "el chatbot se despliega como panel lateral y mantiene mi pantalla de origen."),
    ]),
    ("HU-29", "Chatbot", "Como estudiante, quiero preguntar sobre XP, niveles, lecciones o simulaciones, para entender el funcionamiento de la plataforma.", "Should (S)", [
        ("escribo una consulta sobre el sistema", "el chatbot procesa el mensaje", "recibo una respuesta contextual y puedo continuar en la aplicación."),
    ]),
    ("HU-30", "Chatbot", "Como desarrollador del sistema, quiero que el chatbot sea un componente independiente, para reutilizarlo y mantenerlo sin afectar otros módulos.", "Should (S)", [
        ("se modifica el módulo de chatbot", "se despliega el cambio", "los módulos de Aprendizaje y Simulación no requieren modificaciones."),
    ]),
    ("HU-31", "Administración", "Como administrador, quiero un panel exclusivo, para gestionar la operación de la plataforma.", "Must (M)", [
        ("inicio sesión con rol Administrador", "accedo al panel", "veo el dashboard de métricas y la navegación de gestión."),
        ("inicio sesión con rol Usuario", "intento abrir el panel de administración", "el sistema deniega el acceso."),
    ]),
    ("HU-32", "Administración", "Como administrador, quiero gestionar cursos y lecciones, para mantener actualizado el contenido educativo.", "Must (M)", [
        ("estoy en el panel de administración", "creo, edito o desactivo una lección", "los cambios se reflejan en el módulo Aprendizaje de los usuarios."),
    ]),
    ("HU-33", "Administración", "Como administrador, quiero gestionar usuarios y sus estados de cuenta, para moderar la comunidad.", "Should (S)", [
        ("estoy en la gestión de usuarios", "cambio el estado de una cuenta o su rol", "el sistema aplica el cambio y lo registra en el log de administración."),
    ]),
    ("HU-34", "Administración", "Como administrador, quiero consultar reportes de actividad, para evaluar el uso de la plataforma.", "Could (C)", [
        ("solicito un reporte", "selecciono el periodo y el métrico", "el sistema genera una vista tabular exportable en CSV."),
    ]),
    ("HU-35", "Administración", "Como administrador, quiero administrar partidos, misiones y logros, para controlar el catálogo de la gamificación.", "Should (S)", [
        ("estoy en la gestión de gamificación", "edito una misión o un logro", "las reglas actualizadas se aplican en el siguiente ciclo del usuario."),
    ]),
]

doc_03_chapters.append((
    "2. Épica: Acceso y cuenta",
    sum((_hu(*h) for h in hist if h[1] == "Acceso"), []),
))
doc_03_chapters.append((
    "3. Épica: Aprendizaje",
    sum((_hu(*h) for h in hist if h[1] == "Aprendizaje"), []),
))
doc_03_chapters.append((
    "4. Épica: Gamificación",
    sum((_hu(*h) for h in hist if h[1] == "Gamificación"), []),
))
doc_03_chapters.append((
    "5. Épica: Simulación",
    sum((_hu(*h) for h in hist if h[1] == "Simulación"), []),
))
doc_03_chapters.append((
    "6. Épica: Fantasy",
    sum((_hu(*h) for h in hist if h[1] == "Fantasy"), []),
))
doc_03_chapters.append((
    "7. Épica: Chatbot",
    sum((_hu(*h) for h in hist if h[1] == "Chatbot"), []),
))
doc_03_chapters.append((
    "8. Épica: Administración",
    sum((_hu(*h) for h in hist if h[1] == "Administración"), []),
))
doc_03_chapters.append((
    "9. Resumen de prioridades",
    [
        P("La siguiente tabla consolida el conteo de historias por prioridad, útil para planificar las "
          "iteraciones del desarrollo."),
        *TBL(
            ["Prioridad", "N.º de historias", "Identificadores"],
            [
                ["Must (M)", "20", "HU-01, 02, 03, 05, 06, 07, 08, 09, 10, 13, 19, 20, 21, 22, 23, 25, 26, 27, 31, 32"],
                ["Should (S)", "13", "HU-04, 11, 12, 14, 15, 16, 17, 24, 28, 29, 30, 33, 35"],
                ["Could (C)", "2", "HU-18, 34"],
                ["Won't (W)", "0", "Funcionalidad de dinero real, apps nativas y predicciones reales: excluidas por regla de negocio."],
            ],
        ),
        NOTE("Conteo orientativo; la priorización definitiva se ajusta con el criterio del docente y el equipo de desarrollo."),
    ],
))

doc_03 = {
    "title": "03. Historias de Usuario",
    "subtitle": "Historias por épicas con criterios de aceptación y prioridad MoSCoW",
    "section": SECCION_01,
    "toc": [
        "1. Introducción y metodología",
        "2. Épica: Acceso y cuenta",
        "3. Épica: Aprendizaje",
        "4. Épica: Gamificación",
        "5. Épica: Simulación",
        "6. Épica: Fantasy",
        "7. Épica: Chatbot",
        "8. Épica: Administración",
        "9. Resumen de prioridades",
    ],
    "chapters": doc_03_chapters,
}

DOCS = [doc_01, doc_02, doc_03]
