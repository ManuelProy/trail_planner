# Tipos de entrenamiento

Qué es cada sesión, a qué intensidad va y por qué está colocada donde está. Es la
referencia de `trail_planner/sessions.py`: si cambias un ejercicio o una carga allí, esta
página se queda vieja.

## Cómo se nombra

Cada evento en el calendario se llama `SN60K <semana> - <sesión>`, por ejemplo
`SN60K 13 - Fuerza B - excéntrica`. Los tags llevan `SN60K`, la semana (`W13`) y el
mesociclo (`PICO`), así que puedes filtrar en Intervals por cualquiera de los tres.

## Carrera

| Sesión | Ritmo | IF | Dónde | Para qué |
|---|---|---|---|---|
| Trote | 5:45/km (Z1) | 0.70 | Lunes | Regenerar, sumar minutos sin coste |
| Rodaje | 4:50/km (Z2) | 0.83 | Miércoles | Base aeróbica, el grueso del volumen |
| Tirada | Z2 en terreno | 0.80 | Sábado | Tiempo en pie y desnivel |
| Cuestas | Z4 en subida | 0.95 | Jueves | Fuerza específica sin gimnasio |
| Umbral | 4:05/km (Z4) | 0.99 | Martes | Subir el techo, ritmo de 60' |
| Tempo | 4:25/km (Z3) | 0.91 | Jueves | Sostener ritmo, menos coste que umbral |
| Rectas | 20" a tope | 0.82 | Dentro de un rodaje | Neuromuscular, sin fatiga |
| Activación | Z1 + 4 rectas | — | Vísperas | Despertar sin cargar |

Estructura de las sesiones de calidad (dosis de la semana 1 como ejemplo):

| Sesión | Calentamiento | Principal | Recuperación | Enfriamiento |
|---|---|---|---|---|
| Umbral | 15' Z1 | 4 × 8' Z4 | 2' Z1 entre series | 10' Z1 |
| Cuestas | 15' Z1 | 6 × 3' Z4 al 10% | 2' Z1 bajando | 10' Z1 |
| Tempo | 15' Z1 | 2 × 15' Z3 | 3' Z1 | 10' Z1 |
| Rectas | — | 6 × 20" Z5 | 60" Z1 | — |
| Activación | 30' Z1 | 4 × 20" Z5 | 60" Z1 | — |

Las dosis cambian por semana: la tabla muestra la forma de la sesión, no un valor fijo.
La dosis exacta de cada semana va en el nombre del evento
(`SN60K 03 - Umbral 3x10' @ 4:05/km`), así que en el reloj la ves sin abrir nada.

Detalles que no se ven en la tabla:

- **Cuestas.** El desnivel no se inventa: se estima a 167 m/min de recorrido y se aplica
  el porcentaje de pendiente. `6x3' al 10%` son 300 m de D+.
- **Umbral.** Siempre con 15' de calentamiento y 10' de enfriamiento. Los 4:05/km salen
  del umbral de 4:02 derivado de tu media de 1:27.
- **Doble tirada (B2B).** Solo en las semanas 12 y 13, sábado y domingo. El miércoles de
  esa semana baja a 45' porque el volumen se resta, no se suma.
- **Simulación.** Semana 15, 4h30 con 1800 m de D+, a ritmo de carrera. Es el ensayo
  general: material, geles, ritmo.

## Fuerza

### Principios

1. **Dos sesiones por semana mientras hay base**: pesada el lunes, unilateral el
   miércoles.
2. **Nunca el día antes de la calidad.** El martes es umbral y el jueves cuestas; la
   fuerza va a 24-48 h de distancia.
3. **La fuerza cae a cero en descarga, pico y taper.** En descarga queda solo core.
   Entrenar fuerza en la semana del pico resta más de lo que suma.
4. **Progresión A → B.** La pesada construye; la excéntrica protege cuando empiezan las
   bajadas largas.

### Fuerza A — pesada

Lunes. 50 min, RPE 7-8, carga 40.

| # | Ejercicio | Series × reps | Carga | Descanso | Qué entrena |
|---|---|---|---|---|---|
| 1 | Sentadilla trasera | 4 × 6 | 40 kg | 2'30" | Cuádriceps, glúteo, rigidez de rodilla |
| 2 | Peso muerto rumano a una pierna | 4 × 8 por lado | RPE 7 | 90" | Isquios, glúteo, equilibrio |
https://youtube.com/shorts/Ee1eEIRZE44?is=pGgGDQtMLs6zxVzv
| 3 | Sentadilla búlgara | 3 × 10 por lado | RPE 7 | 90" | Cuádriceps unilateral, cadera |
| 4 | Gemelo sóleo | 3 × 12 | RPE 8 | 60" | Sóleo y tendón de Aquiles |

Técnica:

- **Sentadilla.** Baja hasta el muslo paralelo o algo por debajo. Rodilla en línea con el
  pie, peso repartido en todo el pie, subida sin rebote.
- **Peso muerto a una pierna.** Cadera hacia atrás, espalda neutra, la pierna libre atrás
  como contrapeso. Si pierdes el equilibrio, apoya una mano.
- **Búlgara.** Pie trasero en un banco, torso ligeramente adelantado, carga en el talón de
  la pierna delantera.
- **Sóleo.** Rodilla flexionada (sentado o en un step), recorrido completo y una pausa de
  un segundo arriba. De pie con la rodilla recta trabajas el gastrocnemio, no el sóleo.

Fuerza máxima relativa y rigidez tendinosa. Es la sesión que hace que la zancada no se
descomponga en la hora 5. RPE 7-8 son 2-3 repeticiones en recámara: no es al fallo.

Semanas: 1, 2, 3, 5, 6, 7, 12.

### Fuerza B — excéntrica

45 min, RPE 6-7, carga 35.

| # | Ejercicio | Series × reps | Tempo | Descanso | Qué entrena |
|---|---|---|---|---|---|
| 1 | Sentadilla tempo | 3 × 8 | 3-1-3 | 2' | Control excéntrico, tendón rotuliano |
| 2 | Step-down excéntrico | 4 × 10 por lado | 3" de bajada | 90" | Cuádriceps en frenada, control de rodilla |
| 3 | Gemelo excéntrico | 3 × 12 | 3" de bajada | 60" | Aquiles y sóleo |
| 4 | Core antirrotación | 3 × 30 s por lado | — | 45" | Oblicuos, estabilidad del tronco |

Técnica:

- **Tempo 3-1-3.** Tres segundos bajando, uno de pausa abajo, tres subiendo. Si no
  controlas la bajada, baja la carga antes que las series.
- **Step-down.** Baja de un cajón de 20-30 cm a una pierna, muy lento, sin dejar caer la
  cadera. Toca el suelo con el talón y vuelve a subir.
- **Gemelo excéntrico.** Sube con las dos piernas, baja con una sola en tres segundos.
- **Antirrotación.** Pallof press o banda lateral; el objetivo es no girar el tronco.

Prepara el cuádriceps y el tendón rotuliano para el daño de las bajadas. Sustituye a la A
en el bloque específico, justo cuando el desnivel manda.

Semanas: 11, 13, 15. La última fuerza de la temporada es la del 15, antes del taper.

### Fuerza C — unilateral

Miércoles. 30 min, RPE 6, carga 25.

| # | Ejercicio | Series × reps | Carga | Descanso | Qué entrena |
|---|---|---|---|---|---|
| 1 | Step-down | 3 × 8 por lado | peso corporal | 60" | Control de rodilla en frenada |
| 2 | Split squat | 3 × 10 por lado | RPE 6 | 60" | Cuádriceps y glúteo unilateral |
| 3 | Pallof press | 3 × 10 por lado | banda o polea | 45" | Antirrotación, core |
| 4 | Plancha lateral | 3 × 40 s por lado | — | 30" | Oblicuos y glúteo medio |

Estabilidad de cadera y rodilla, prevención de lesión, y cuesta poca fatiga. Por eso es la
única que aguanta hasta el pico. Es una sesión de control, no de fuerza: si acabas
reventado, has ido demasiado fuerte.

Semanas: 1, 2, 3, 5, 6, 7, 11, 12 y 13.

### Core + movilidad

25 min, RPE 4-5, carga 15. Tres rondas de:

| Ejercicio | Dosis |
|---|---|
| Plancha frontal | 30-40 s |
| Dead bug | 10 por lado |
| Movilidad de cadera | 5 por lado (90/90 o zancada con rotación) |

Solo en las descargas (4, 8, 14): mantiene el hábito sin cargar nada.

### Cómo progresa la carga

El esquema de series y repeticiones no cambia dentro de cada bloque: lo que sube es el
peso. La regla es simple:

- Si completas todas las series con RPE ≤ 7 y la técnica aguanta, **+2,5 kg** la semana
  siguiente.
- Si no llegas a las repeticiones con técnica limpia, **-2,5 kg** y repites.
- En la semana de descarga no hay fuerza, así que al volver repites la carga de la semana
  anterior, no la subes.

El paso de A a B no es una progresión de carga: es un cambio de estímulo. La B se hace más
ligera a propósito, porque llega cuando el volumen de carrera es el más alto de la
temporada.

Ojo: el script envía hoy la misma carga (40 kg) en la semana 1 y en la 12. Si quieres que
el peso progrese semana a semana en el calendario, hay que parametrizar `gym_a()` con los
kilos por semana. Se hace, pero es un cambio de código, no de documento.

## Por mesociclo

| Semanas | Mesociclo | Fuerza | Lógica |
|---|---|---|---|
| 1-3 | BASE | A + C | Construir fuerza antes de que suba el volumen |
| 4 | DESCARGA | Core | Descarga de verdad |
| 5-7 | BASE | A + C | Mantener mientras la tirada llega a 3 h |
| 8 | DESCARGA | Core | |
| 9 | GETAFE | — | Semana de carrera |
| 10 | POST-GETAFE | — | Recuperación |
| 11 | ESPECÍFICO | B + C | Cambio a excéntrica, empieza el desnivel |
| 12 | ESPECÍFICO | A + C | Última pesada, con B2B el fin de semana |
| 13 | PICO | B + C | Máximo volumen: 10h17 |
| 14 | DESCARGA | Core | |
| 15 | SIMULACIÓN | B | Última fuerza antes del taper |
| 16-18 | TAPER / CARRERA | — | Nada que estorbe |

## Cómo cambiarlo

- **Ejercicios y cargas**: `gym_a()`, `gym_b()`, `gym_c()` y `core()` en
  `trail_planner/sessions.py`. El `load=40` es lo que mueve el CTL proyectado, así que si
  cambias la carga, cambia el número.
- **Qué semanas llevan unilateral**: `FUERZA_MIERCOLES` en `trail_planner/plan.py`.
- **Volumen de carrera**: cada semana es un diccionario en `PLAN`, en `plan.py`.

## Notas de ejecución

- Si el umbral del martes sale mal, quita la fuerza del lunes siguiente. No toques el
  umbral.
- En la B, el `3-1-3` es excéntrica de 3 segundos. Si no controlas la bajada, baja la
  carga antes que el número de series.
- El gemelo sóleo se hace con la rodilla flexionada; si lo haces de pie recto, trabajas el
  gastrocnemio y no el que te interesa para el trail.
