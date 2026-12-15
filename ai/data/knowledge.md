# Apuntes de apoyo del asistente BetGO (knowledge.md)

Este archivo NO sustituye a las lecciones de la base de datos: solo aporta
definiciones compactas de apoyo al retriever. Todo el contenido procede de los
conceptos que BetGO enseña en sus cursos reales (Fundamentos, Probabilidad,
Estadística deportiva, Análisis y Simulación). Uso educativo 18+, sin dinero real.

## Cuotas decimales

Una cuota decimal indica el retorno total por cada unidad apostada en el saldo
virtual BG. Ganancia neta = stake × (cuota − 1). Con cuota 2.00 y 100 BG, el
retorno total es 200 BG (ganancia neta 100 BG). Fuente habitual: lección
«Cuotas decimales» del curso Fundamentos.

## Probabilidad implícita

Probabilidad implícita = 1 / cuota. Si la cuota es 2.00, la probabilidad
implícita es 0.50 (50%). Es la probabilidad que el mercado «descuenta».
Fuente: lección «Probabilidad implícita» del curso Probabilidad.

## Margen del mercado

La suma de las probabilidades implícitas de todos los resultados supera el
100 %: ese exceso es el margen del libro. Ejemplo: si las implícitas suman
1.08, el margen es del 8 %. Detectarlo ayuda a entender por qué no basta
acertar mucho para ser rentable.

## Valor esperado (EV)

EV = P(acierto) × ganancia neta − P(fallo) × stake. Un EV negativo indica que,
en media, el escenario es desfavorable aunque se acierte a veces. En BetGO el
EV se expresa en saldo virtual BG y con fines educativos. Fuente: lección
«Riesgo y valor esperado» del curso Probabilidad.

## Promedios y tendencias

El promedio (media) resume el rendimiento pero esconde la variabilidad: una
media de goles alta puede venir de pocos partidos extremos. Conviene mirar
también la mediana, las rachas y el tamaño de la muestra. Fuente: lección
«Promedios y tendencias» del curso Estadística deportiva.

## Enfrentamientos directos (H2H)

El historial entre dos equipos aporta contexto, pero los equipos cambian
(jugadores, entrenador, forma). El H2H es una señal más, no una garantía.

## Localía

Jugar en casa suele asociarse a mejor forma, más posesión y más tiros. El
modelo de BetGO usa `es_local_bin` para reflejar ese efecto de forma educativa.

## Gestión de bankroll virtual

Trata el saldo BG como una banca: define unidades, limita la exposición y
respeta la disciplina. Decidir bien incluye no decidir: si los datos no
justifican un escenario, abstenerse es la mejor práctica.

## Variables del modelo de resultados

El modelo educativo de BetGO estima local/empate/visitante a partir de
features pre-partido: forma de los últimos 5, promedios de goles a favor y en
contra, tiros a puerta, posesión, días de descanso, racha sin ganar, rating
Elo y liga. Nunca incluye datos posteriores al inicio del partido.
