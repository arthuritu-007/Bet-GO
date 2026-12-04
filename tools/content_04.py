# -*- coding: utf-8 -*-
"""Contenido de los documentos 11 (Manual Tecnico) y 12 (Manual de Usuario)."""
from doc_engine import BUL, BOX, CAP, H2, H3, NOTE, NUM, P, PRE, TBL

SECCION_04 = "04 · Manuales"

# ===========================================================================
# 11_Manual_Tecnico
# ===========================================================================
doc_11 = {
    "title": "11. Manual Técnico",
    "subtitle": "Instalación, configuración, mantenimiento y solución de problemas",
    "section": SECCION_04,
    "toc": [
        "1. Requisitos previos",
        "2. Instalación y ejecución",
        "3. Variables de entorno",
        "4. Arquitectura de código",
        "5. Cómo añadir contenido educativo",
        "6. Cómo modificar los umbrales de nivel XP",
        "7. Despliegue y mantenimiento",
        "8. Solución de problemas (FAQ técnica)",
    ],
    "chapters": [
        ("1. Requisitos previos", [
            *TBL(
                ["Componente", "Versión mínima", "Observaciones"],
                [
                    ["Node.js", "18.x", "Recomendado: versión LTS vigente."],
                    ["npm", "9.x", "Se incluye con Node.js."],
                    ["Git", "2.30+", "Control de versiones del repositorio."],
                    ["Navegador", "Chrome 110 / Firefox 110 / Edge 110 / Safari 16", "Cualquier versión moderna equivalente."],
                    ["Editor de código", "VS Code u otro", "Opcional; se recomienda soporte de ESLint."],
                    ["Python 3.10+", "Solo para regenerar la documentación PDF", "Dependencias: reportlab, pypdf."],
                ],
            ),
        ]),
        ("2. Instalación y ejecución", [
            H2("2.1 Obtener el código"),
            *PRE("""
git clone <URL_DEL_REPOSITORIO>
cd BetGO/_src/BetGO_React_Actualizado
"""),
            H2("2.2 Instalar dependencias"),
            *PRE("""
npm install
"""),
            H2("2.3 Ejecutar en modo desarrollo"),
            *PRE("""
npm run dev
# la consola muestra una URL local, por ejemplo http://localhost:5173
"""),
            H2("2.4 Compilar para producción"),
            *PRE("""
npm run build     # genera la carpeta dist/
npm run preview   # sirve la compilación de forma local
"""),
            H2("2.5 Regenerar la documentación"),
            *PRE("""
# desde la raíz del proyecto
$env:MIMO_PYTHON tools/gen_docs.py     # PowerShell
# o: python tools/gen_docs.py
"""),
            P("El script gen_docs.py reescribe los 17 PDFs de BETGO_DOCUMENTACION de forma "
              "reproducible. Debe ejecutarse tras cada cambio relevante en requisitos, diseño o "
              "decisiones de producto."),
        ]),
        ("3. Variables de entorno", [
            P("El MVP académico no requiere variables de entorno: la aplicación funciona íntegramente en el "
              "navegador. Para la arquitectura de producción se prevén las siguientes variables."),
            *TBL(
                ["Variable", "Entorno", "Descripción"],
                [
                    ["NODE_ENV", "API", "development | production."],
                    ["PORT", "API", "Puerto del servidor Express (por defecto 3000)."],
                    ["DATABASE_URL", "API", "Cadena de conexión a PostgreSQL."],
                    ["JWT_SECRET", "API", "Secreto para firmar tokens de acceso; valor aleatorio fuerte."],
                    ["JWT_REFRESH_SECRET", "API", "Secreto para tokens de refresco."],
                    ["SPORTS_API_KEY", "API", "Clave del proveedor de datos deportivos (opcional en demo)."],
                    ["ASSISTANT_ENDPOINT", "API", "URL del servicio de chatbot / IA."],
                    ["CORS_ORIGIN", "API", "Origen permitido del frontend."],
                ],
            ),
            NOTE("Nunca se versionan archivos .env con secretos reales; se provee un archivo .env.example con valores vacíos."),
        ]),
        ("4. Arquitectura de código", [
            H2("4.1 Puntos de entrada"),
            *TBL(
                ["Archivo", "Responsabilidad"],
                [
                    ["src/main.jsx", "Montaje de la aplicación React en el DOM."],
                    ["src/App.jsx", "Shell de la aplicación: navegación, estado global, carga/guardado en localStorage, rutas de pantalla."],
                    ["src/data.js", "Catálogo educativo: rutas, lecciones, misiones, estado inicial (initialState) y utilidades de nivel."],
                    ["src/styles.css", "Identidad visual completa: paleta, tipografía, componentes, responsive."],
                ],
            ),
            H2("4.2 Flujo de estado"),
            *NUM([
                "Al cargar, loadState() lee la API REST del sistema y lo fusiona con initialState.",
                "Cada interacción relevante (lección, quiz, misión, simulación) actualiza el estado inmutable.",
                "Un efecto sincroniza el estado con localStorage en cada cambio.",
                "Los indicadores derivados (nivel, barra de progreso) se calculan a partir de xp en tiempo de render.",
            ]),
            H2("4.3 Dependencias principales"),
            *PRE("""
{
  "dependencies": {
    "react": "^18.x",
    "react-dom": "^18.x"
  },
  "devDependencies": {
    "vite": "^5.x",
    "@vitejs/plugin-react": "^4.x"
  }
}
"""),
        ]),
        ("5. Cómo añadir contenido educativo", [
            H2("5.1 Añadir una lección"),
            *NUM([
                "Abrir src/data.js y localizar la ruta correspondiente en el arreglo routes.",
                "Agregar un objeto al arreglo lessons con los campos id, title, objective, content, example y source.",
                "Asignar un id único (por ejemplo '1.5' para una quinta lección de la ruta 1).",
                "Guardar y comprobar en la aplicación que la lección aparece y se puede completar.",
            ]),
            H2("5.2 Añadir una misión o pregunta de quiz"),
            *NUM([
                "Localizar el arreglo missions de la ruta.",
                "Agregar un objeto con id, title, prompt, options (arreglo de 4 alternativas), answer (índice correcto), explanation y xp.",
                "Marcar essential: true si la misión es obligatoria para completar la ruta.",
                "Verificar que la explicación sea correcta y que el XP sea coherente con la tabla de fuentes de XP.",
            ]),
            H2("5.3 Añadir una ruta completa"),
            *NUM([
                "Crear un nuevo objeto en routes con id, title, subtitle, description, icon, color y duration.",
                "Poblar lessons y missions siguiendo la estructura de las rutas existentes.",
                "Actualizar el orden de desbloqueo (prerrequisitos) y el estado inicial si la ruta cambia los umbrales.",
                "Regenerar la documentación si el cambio afecta a los documentos 13 (rutas) o 14 (gamificación).",
            ]),
            H2("5.4 Añadir una misión diaria o un logro"),
            P("Las misiones diarias se definen en el catálogo de misiones con su tipo (leccion, quiz, "
              "simulacion, racha, fantasia) y su recompensa de XP (por defecto +15). Los logros se "
              "registran con un código estable, una condición evaluable y un xp_bonus opcional."),
        ]),
        ("6. Cómo modificar los umbrales de nivel XP", [
            P("Los umbrales viven en la constante LEVEL_THRESHOLDS (o en la tabla equivalente de "
              "data.js). Cada posición corresponde al XP mínimo del nivel Nivel 1 a Nivel 10."),
            *PRE("""
// valores vigentes
const LEVEL_THRESHOLDS = [0, 300, 800, 1500, 2500, 4000, 6000, 9000, 13000, 18000]
"""),
            *NUM([
                "Modificar el valor deseado manteniendo el arreglo ordenado de forma creciente.",
                "Actualizar la documentación (documentos 01, 05, 08 y 14) para conservar la coherencia.",
                "Ejecutar las pruebas unitarias del motor de niveles.",
                "Verificar en la interfaz que el chip «Nivel X» y la barra de progreso reflejan el nuevo umbral.",
            ]),
            NOTE("Los niveles son numéricos (Nivel 1 … Nivel 10). No se utilizan nombres de rango como «Aprendiz» o «Amateur»."),
        ]),
        ("7. Despliegue y mantenimiento", [
            H2("7.1 GitHub Pages"),
            *NUM([
                "Ejecutar npm run build.",
                "Publicar la carpeta dist/ en la rama gh-pages o mediante GitHub Actions.",
                "Si la aplicación usa rutas con URL, configurar un archivo 404.html que redirija a index.html.",
                "Verificar la URL publicada en móvil y escritorio.",
            ]),
            H2("7.2 Vercel / Netlify"),
            *NUM([
                "Conectar el repositorio en la plataforma.",
                "Configurar el comando de build (npm run build) y la carpeta de salida (dist).",
                "Definir variables de entorno si se integra el backend.",
                "Publicar y verificar el dominio asignado.",
            ]),
            H2("7.3 Mantenimiento periódico"),
            *BUL([
                "Revisar dependencias con npm audit y actualizar parches de seguridad.",
                "Respaldar data.js y los cambios de contenido educativo en el repositorio.",
                "Regenerar la documentación con tools/gen_docs.py al cerrar cada iteración.",
                "Supervisar errores en consola en la versión publicada y atender reportes de usuarios.",
            ]),
        ]),
        ("8. Solución de problemas (FAQ técnica)", [
            *TBL(
                ["Síntoma", "Causa probable", "Solución"],
                [
                    ["npm install falla por versión de Node", "Node.js anterior a la versión 18.", "Actualizar Node.js a la versión LTS vigente y repetir npm install."],
                    ["npm run dev no inicia el servidor", "Puerto ocupado o dependencias corruptas.", "Cerrar el proceso que usa el puerto o eliminar node_modules y reinstalar."],
                    ["El progreso no persiste tras recargar", "Navegador en modo incógnito o almacenamiento local bloqueado.", "Usar una ventana normal; revisar que el navegador permita localStorage."],
                    ["Se pierde el progreso al cambiar de navegador", "Comportamiento esperado del MVP: el estado vive en el navegador.", "Informar al usuario; en producción, la cuenta sincronizará con la API."],
                    ["El nivel no se actualiza al ganar XP", "Caché del estado o umbral no alcanzado.", "Recalcular xp_total y verificar el umbral en LEVEL_THRESHOLDS."],
                    ["Los estilos no se aplican", "styles.css no se importa o error de compilación.", "Verificar la importación en main.jsx/App.jsx y la consola del navegador."],
                    ["La documentación no se regenera", "reportlab no disponible o ruta incorrecta.", "Ejecutar con el intérprete MIMO_PYTHON o instalar reportlab/pypdf en el entorno Python."],
                    ["Error de CORS al integrar el backend", "Origen del frontend no permitido.", "Configurar CORS_ORIGIN en la API con el origen del frontend."],
                ],
            ),
            H2("8.1 Recolección de información ante un fallo"),
            *NUM([
                "Capturar el mensaje de error de la consola del navegador.",
                "Indicar navegador y versión, sistema operativo y pasos para reproducir.",
                "Exportar el progreso del usuario (sin datos sensibles) si el problema involucra el progreso.",
                "Registrar el incidente en el repositorio o en el sistema de seguimiento del equipo.",
            ]),
        ]),
    ],
}

# ===========================================================================
# 12_Manual_de_Usuario
# ===========================================================================
doc_12 = {
    "title": "12. Manual de Usuario",
    "subtitle": "Guía de uso de la plataforma para estudiantes",
    "section": SECCION_04,
    "toc": [
        "1. Qué es BetGO",
        "2. Requisitos y acceso",
        "3. Crear cuenta y onboarding",
        "4. Recorrido por las pantallas",
        "5. Cómo ganar XP y subir de nivel",
        "6. Rachas diarias",
        "7. Saldo virtual BG",
        "8. Preguntas frecuentes",
        "9. Juego responsable",
    ],
    "chapters": [
        ("1. Qué es BetGO", [
            P("BetGO es una plataforma educativa gamificada dirigida a personas mayores de 18 años que "
              "permite aprender sobre probabilidad, estadística y análisis deportivo mediante lecciones, "
              "retos y simulaciones con saldo virtual, tomando como referencia la experiencia de "
              "aprendizaje progresiva de aplicaciones como Duolingo."),
            P("El sistema no admite dinero real: no hay depósitos, retiros ni apuestas reales. Todo el "
              "progreso se mide en puntos de experiencia (XP), niveles y un saldo virtual denominado BG."),
            H2("1.1 El ciclo de aprendizaje"),
            *BOX([
                "  APRENDE  →  RESPONDE  →  SIMULA  →  ANALIZA  →  PROGRESA",
                "  (lección)   (quiz)      (saldo BG)  (resultados)  (XP/nivel)",
            ]),
            H2("1.2 Las cinco rutas de aprendizaje"),
            *TBL(
                ["Ruta", "Tema central"],
                [
                    ["1. Fundamentos", "Qué son las apuestas deportivas, cuotas decimales y probabilidad básica."],
                    ["2. Probabilidad", "Probabilidad implícita, probabilidad matemática, riesgo y valor esperado."],
                    ["3. Estadística deportiva", "Promedios, tendencias, rendimiento de equipos e interpretación de estadísticas."],
                    ["4. Análisis", "Comparación de equipos, interpretación de datos y análisis de escenarios."],
                    ["5. Simulación", "Aplicación de lo aprendido en escenarios con saldo virtual."],
                ],
            ),
        ]),
        ("2. Requisitos y acceso", [
            *BUL([
                "Tener 18 años o más. El registro exige confirmar la mayoría de edad.",
                "Disponer de un navegador moderno (Chrome, Firefox, Edge o Safari) y conexión a internet.",
                "En la versión académica, el progreso se guarda en el navegador utilizado; si borra los datos del navegador, se pierde el avance.",
            ]),
            P("Al abrir la aplicación se muestra la pantalla de acceso con un panel dividido: a la "
              "izquierda, la identidad de BetGO y las advertencias de uso educativo; a la derecha, el "
              "formulario de inicio de sesión o de registro."),
        ]),
        ("3. Crear cuenta y onboarding", [
            H2("3.1 Registro"),
            *NUM([
                "Pulsar «Crear cuenta» en la pantalla de acceso.",
                "Completar nombre, correo electrónico y contraseña.",
                "Confirmar que tiene 18 años o más.",
                "Aceptar los términos de uso educativo y crear la cuenta.",
            ]),
            H2("3.2 Onboarding paso 1/2"),
            *NUM([
                "Escribir el nombre visible que se mostrará en la interfaz y en el ranking.",
                "Elegir el punto de partida: «Aprender desde el inicio» (recorrido guiado completo) o «Comprobar mis conocimientos» (diagnóstico inicial).",
            ]),
            H2("3.3 Onboarding paso 2/2"),
            *NUM([
                "Seleccionar preferencias de estudio (intereses deportivos y horario sugerido).",
                "Confirmar la configuración inicial.",
                "Recibir el saldo virtual inicial de 1000 BG y entrar al Dashboard.",
            ]),
        ]),
        ("4. Recorrido por las pantallas", [
            H2("4.1 Inicio (Dashboard)"),
            P("Resumen de su actividad: nivel actual, XP total, barra de progreso hacia el siguiente "
              "nivel, racha diaria y saldo virtual BG. Incluye accesos rápidos a la siguiente lección, "
              "las misiones del día, los partidos en vivo y los logros recientes."),
            H2("4.2 Scores"),
            P("Lista de partidos con marcador y estado (próximo, en vivo, finalizado). Los encuentros en "
              "curso se identifican con el indicador «en vivo» en color menta. Los datos son de "
              "demostración."),
            H2("4.3 Fantasy"),
            P("Módulo educativo de armado de equipos: seleccione jugadores dentro de un presupuesto de "
              "puntos virtuales, consulte el análisis de rendimiento del equipo y las sugerencias de "
              "mejora. No hay dinero real ni premios monetarios."),
            H2("4.4 Aprendizaje"),
            P("Aquí se encuentran las cinco rutas. Al abrir una ruta, verá las lecciones con su objetivo "
              "y estado. Cada lección muestra el contenido, un ejemplo (por ejemplo, una cuota decimal "
              "de 2.00 y su probabilidad implícita del 50 %) y un cuestionario al final. Al completar "
              "la lección y el quiz obtiene XP y desbloquea el contenido siguiente."),
            H2("4.5 Simulación"),
            P("Practique escenarios deportivos con saldo virtual: elija un partido, un escenario y un "
              "monto (stake) virtual; el sistema calculará la cuota, la probabilidad implícita, el "
              "retorno total potencial y la ganancia neta antes de confirmar. Después del resultado, "
              "revise el historial y analice su razonamiento. Recuerde: los resultados son "
              "demostrativos y no hay dinero real."),
            H2("4.6 Análisis"),
            P("Espacio de reflexión sobre sus decisiones: qué datos usó, qué supuso, qué limitaciones "
              "existían y qué mejoraría. El objetivo es evaluar la calidad del razonamiento y no solo el "
              "resultado puntual."),
            H2("4.7 Ranking"),
            P("Tabla de posiciones ordenada por XP total, con nombre visible, nivel y racha. Su fila se "
              "resalta para ubicar rápidamente su posición."),
            H2("4.8 Misiones"),
            P("Objetivos diarios (entre 3 y 5) con su recompensa de XP. Al completar una misión (+15 XP "
              "por regla general), esta se marca como cumplida."),
            H2("4.9 Logros"),
            P("Cuadrícula de logros desbloqueables. Cada logro indica su condición y el estado actual "
              "(obtenido o pendiente)."),
            H2("4.10 Perfil y Ajustes"),
            P("Perfil: estadísticas, nivel, racha, saldo y edición de su nombre visible. Ajustes: "
              "preferencias de la aplicación y reinicio de progreso (con confirmación doble)."),
            H2("4.11 Chatbot BetGo"),
            P("Asistente disponible desde cualquier pantalla principal. Puede preguntar sobre "
              "navegación, lecciones, XP, niveles, misiones, saldo virtual y simulaciones."),
            H2("4.12 Panel de Administración"),
            P("Exclusivo para usuarios con rol Administrador. El usuario general no tiene acceso a esta "
              "sección."),
        ]),
        ("5. Cómo ganar XP y subir de nivel", [
            H2("5.1 Fuentes de XP"),
            *TBL(
                ["Actividad", "XP"],
                [
                    ["Completar una lección", "+10 XP"],
                    ["Cada respuesta correcta en un quiz", "+5 XP"],
                    ["Completar una misión", "+15 XP"],
                    ["Registrar una simulación", "+20 XP"],
                    ["Racha diaria (una actividad por día)", "+10 XP"],
                ],
            ),
            H2("5.2 Niveles"),
            P("Su nivel se deriva del XP total acumulado. La interfaz muestra «Nivel X», el XP total y "
              "una barra de progreso hacia el siguiente nivel."),
            *TBL(
                ["Nivel", "XP necesario", "Nivel", "XP necesario"],
                [
                    ["Nivel 1", "0", "Nivel 6", "4000"],
                    ["Nivel 2", "300", "Nivel 7", "6000"],
                    ["Nivel 3", "800", "Nivel 8", "9000"],
                    ["Nivel 4", "1500", "Nivel 9", "13000"],
                    ["Nivel 5", "2500", "Nivel 10", "18000"],
                ],
            ),
            P("A medida que sube de nivel se desbloquean rutas, misiones avanzadas y reconocimientos. "
              "No existen rangos con nombre: el sistema utiliza exclusivamente la numeración de nivel."),
        ]),
        ("6. Rachas diarias", [
            P("La racha se incrementa en uno cada día en que realice al menos una actividad formativa "
              "(completar una lección, responder un quiz, cumplir una misión o registrar una simulación). "
              "Si transcurren más de 48 horas sin actividad, la racha se restablece. La racha se muestra "
              "en el Dashboard junto al XP y al saldo."),
            *BUL([
                "Consejo: una sesión breve y diaria es más eficaz que sesiones largas y esporádicas.",
                "La racha diaria también otorga +10 XP, además de mantener la constancia.",
            ]),
        ]),
        ("7. Saldo virtual BG", [
            P("El saldo virtual BG es la moneda educativa de BetGO. Se recibe 1000 BG al crear la cuenta "
              "y se utiliza en el módulo de Simulación para practicar escenarios. No tiene valor "
              "monetario, no se puede transferir ni convertir en dinero real."),
            *TBL(
                ["Concepto", "Explicación"],
                [
                    ["Stake virtual", "Cantidad de BG que decide comprometer en un escenario."],
                    ["Cuota decimal", "Retorno total potencial por cada BG utilizado (por ejemplo, 2.00 devuelve 2 BG por cada 1 BG)."],
                    ["Probabilidad implícita", "Se calcula como 1 ÷ cuota. Para una cuota de 2.00, la probabilidad implícita es 50 %."],
                    ["Retorno total", "stake × cuota. Incluye la cantidad inicial."],
                    ["Ganancia neta", "retorno total − stake."],
                ],
            ),
            H2("7.1 Ejemplo numérico"),
            P("Si utiliza 100 BG en un escenario con cuota decimal 2.00 y el resultado se cumple, el "
              "retorno total sería 200 BG (100 × 2.00) y la ganancia neta 100 BG. Si el resultado no se "
              "cumple, pierde el stake virtual de 100 BG. En cualquier caso, no hay dinero real "
              "involucrado."),
        ]),
        ("8. Preguntas frecuentes", [
            *TBL(
                ["Pregunta", "Respuesta"],
                [
                    ["¿Puedo ganar dinero real con BetGO?", "No. BetGO es una plataforma educativa. No acepta depósitos ni realiza pagos; el saldo BG es virtual."],
                    ["¿Por qué no veo mis datos en otro dispositivo?", "En la versión académica el progreso se guarda en el navegador del dispositivo utilizado."],
                    ["¿Cómo subo de nivel?", "Acumulando XP al completar lecciones, quizzes, misiones, simulaciones y manteniendo su racha diaria."],
                    ["¿Qué significa «Nivel X»?", "Es el nivel numérico derivado de su XP total. No se usan nombres de rango."],
                    ["¿Puedo repetir una lección?", "Sí. Puede repetir lecciones y quizzes sin penalización de saldo."],
                    ["¿Los partidos y las cuotas son reales?", "No. Son datos de demostración con fines educativos."],
                    ["¿Qué es la probabilidad implícita?", "Es la probabilidad que se deduce de una cuota: 1 ÷ cuota. Por ejemplo, cuota 2.00 implica 50 %."],
                    ["¿Cómo contacto al soporte?", "Utilice el Chatbot BetGo para dudas de uso; para incidencias técnicas, consulte a su docente o equipo de desarrollo."],
                ],
            ),
        ]),
        ("9. Juego responsable", [
            *BUL([
                "BetGO es una herramienta de aprendizaje de probabilidad y estadística, no una casa de apuestas.",
                "No utilice dinero real en ninguna actividad relacionada con la simulación deportiva.",
                "Las cuotas y probabilidades que estudia son conceptos matemáticos; no constituyen consejos ni predicciones.",
                "El contenido está dirigido a mayores de 18 años por la temática tratada.",
                "Si desea profundizar en probabilidad y estadística, consulte las fuentes académicas incluidas en el documento 17 · Fuentes y Referencias.",
                "Ante cualquier situación relacionada con dificultades por el juego, busque recursos de ayuda profesional en su comunidad.",
            ]),
        ]),
    ],
}

DOCS = [doc_11, doc_12]
