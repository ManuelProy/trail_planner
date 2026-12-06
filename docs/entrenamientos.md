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

```
4x6  sentadilla trasera @40 kg
4x8  peso muerto rumano a 1 pie
3x10 sentadilla búlgara
3x12 gemelo sóleo
```

Fuerza máxima relativa y rigidez tendinosa. Es la sesión que hace que la zancada no se
descomponga en la hora 5. RPE 7-8 son 2-3 repeticiones en recámara: no es al fallo.

Semanas: 1, 2, 3, 5, 6, 7, 12.

### Fuerza B — excéntrica

45 min, RPE 6-7, carga 35.

```
3x8   sentadilla tempo 3-1-3
4x10  step-down excéntrico
3x12  gemelo excéntrico
3x30s core antirrotación
```

Prepara el cuádriceps y el tendón rotuliano para el daño de las bajadas. Sustituye a la A
en el bloque específico, justo cuando el desnivel manda.

Semanas: 11, 13, 15. La última fuerza de la temporada es la del 15, antes del taper.

### Fuerza C — unilateral

Miércoles. 30 min, RPE 6, carga 25.

```
3x8   step-down
3x10  split squat
3x10  pallof press
3x40s plancha lateral
```

Estabilidad de cadera y rodilla, prevención de lesión, y cuesta poca fatiga. Por eso es la
única que aguanta hasta el pico.

Semanas: 1, 2, 3, 5, 6, 7, 11, 12 y 13.

### Core + movilidad

25 min, RPE 4-5, carga 15. Tres rondas de plancha, dead bug y movilidad de cadera. Solo en
las descargas (4, 8, 14): mantiene el hábito sin cargar nada.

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
