# Diccionario — `dataset_conversacion.csv`

Dataset de **conversación orgánica** del asistente educativo BetGO (18+, sin
dinero real). No es un corpus de LLM: son pares (ejemplo de usuario → variante
de respuesta) para la capa local `assistant/conversacion.py`, cuyo proveedor se
declara como `conversacion_local`.

## Esquema

| Columna | Tipo | Descripción | Dominio |
| --- | --- | --- | --- |
| intent | categórica nominal | Intención conversacional detectada | ver abajo |
| ejemplo_usuario | texto | Mensaje de usuario representativo (con y sin tildes) | libre, corto |
| variante_respuesta | texto | Respuesta orgánica en español cercano-profesional | libre |
| tono | categórica nominal | Tono de la variante | cercano, profesional, entusiasta, honesto |

Encoding: **UTF-8**, con comillas CSV cuando el texto contiene comas.

## Intents

| intent | Descripción | Criterio de respuesta |
| --- | --- | --- |
| saludo | Hola, buenas, qué tal, hey… | Acoge y ofrece ayuda con el curso |
| despedida | Adiós, nos vemos, hasta luego… | Cierre cálido, sin bloquear el regreso |
| agradecimiento | Gracias, thx, mil gracias… | Agradece y propone seguir (gana sobre ambigüedades) |
| animo | Ánimo, vamos, motivado… | Refuerza y orienta al material |
| capacidades | Qué puedes hacer, ayuda, help… | Explica el rol educativo de BetGO (18+, sin dinero real) |
| identidad | Quién eres, cómo te llamas… | Se presenta como asistente educativo de BetGO |
| estado_animo | Cómo estás, qué tal estás… | Respuesta relacional breve y deriva al curso |
| broma | Cuéntame un chiste, eres aburrido… | Tono ligero sin forzar humor; redirige con naturalidad |
| fuera_de_tema | Clima, noticias, recetas… | Redirige amablemente al curso; no inventa datos |

## Criterios de calidad

- Sin emojis ni fórmulas repetidas entre variantes del mismo intent.
- Las variantes de `capacidades` e `identidad` mencionan honestamente que es el
  asistente educativo de BetGO (sin dinero real, 18+).
- `fuera_de_tema` redirige sin sonar a bot y sin inventar lecciones.
- Cada intent tiene 4–6 ejemplos de usuario y 3–5 variantes de respuesta.

## Uso en el servicio

1. `conversacion.detectar(mensaje)` normaliza (minúsculas, sin tildes, sin
   signos) y empareja con ejemplos/patrones por prioridad.
2. `conversacion.responder(mensaje, seed=None)` elige una variante; con `seed`
   es determinista; sin `seed` rota por intent (contador) para variar en turnos
   sucesivos.
3. `/assistant` devuelve `{respuesta, fuentes: [], proveedor: "conversacion_local"}`
   (o `llm` si hay `AI_LLM_API_KEY` y la llamada al proveedor tiene éxito).

## Notas

- El CSV es un **archivo**, no una tabla de la BD: los tests no dependen de
  `db/betgo.sqlite` para la capa conversacional.
- Conteos expuestos en `GET /ai/status` → `conversacion`: intents / ejemplos /
  variantes calculados del propio CSV.
