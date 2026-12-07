# SN60K — planificador de 18 semanas

[![Tests](https://github.com/ManuelProy/trail_planner/actions/workflows/ci.yml/badge.svg)](https://github.com/ManuelProy/trail_planner/actions/workflows/ci.yml)

Genera un macrociclo completo para la **Sierra Nevada 60K del 4 de abril de 2027**, con la
**media de Getafe del 31 de enero** como test de paso, y lo escribe en el calendario de
[Intervals.icu](https://intervals.icu). Desde ahí se sincroniza al **Suunto Race S**.

No es un plan genérico: las zonas salen de tu media real de 1:27:00, la carga parte de tu
CTL actual y cada sesión se emite como un workout estructurado con pasos y repeticiones que
el reloj sabe interpretar.

## Por qué Intervals.icu y no la API de Suunto

La API de Suunto Cloud es **solo para partners**. No hay acceso personal para escribir
entrenamientos en el reloj. El camino que funciona es:

```
python3 -m trail_planner  --HTTPS-->  Intervals.icu  --sync-->  Suunto app  -->  Race S
```

Intervals.icu sí tiene API abierta, guarda el calendario, calcula CTL/ATL/TSB y es la fuente
de verdad. El reloj solo consume.

## Requisitos

- Python **3.10+**. Solo biblioteca estándar: no hay dependencias obligatorias.
- Una API key de Intervals.icu (Settings → Developer) y tu athlete id (`iXXXXXX`).

## Instalación

```bash
git clone https://github.com/ManuelProy/trail_planner.git
cd trail_planner

# Opcional: instala los comandos sn60k, sn60k-monitor y sn60k-calibrate
python3 -m pip install -e .

export INTERVALS_API_KEY="tu-key"
export INTERVALS_ATHLETE_ID="iXXXXXX"
```

También funciona sin instalar nada, desde la raíz del repo:

```bash
python3 -m trail_planner --zonas
```

`sn60k.py` es un atajo equivalente: `python3 sn60k.py --zonas`.

## Uso

Por defecto **no escribe nada**: imprime la tabla y sale.

```bash
python3 -m trail_planner                          # las 18 semanas, en seco
python3 -m trail_planner --zonas                  # de dónde salen los ritmos
python3 -m trail_planner --weeks 2                # solo las 2 primeras
python3 -m trail_planner --from-week 5 --weeks 3  # semanas 5, 6 y 7
```

Para escribir en el calendario:

```bash
python3 -m trail_planner --from-week 2 --weeks 2 --push
```

El push es **idempotente**: cada evento lleva un `uid` y un `external_id`
(`sn60k:fecha:slug`) y se envía con `upsertOnUid=true`. Relanzarlo actualiza en vez de
duplicar. Los eventos viejos con prefijo `sn60k` que ya no están en el plan, y las copias
duplicadas que hayan quedado, se borran, salvo que pases `--keep`.

| Flag | Efecto |
|---|---|
| `--zonas` | Tabla de ritmos y pulso, y de dónde sale el umbral |
| `--weeks N` | Limita el número de semanas generadas |
| `--from-week N` | Empieza en la semana N (1-18) |
| `--push` | Escribe en Intervals.icu. Sin esto, dry-run |
| `--keep` | No borra los eventos `sn60k` huérfanos |

## Comandos rápidos

Con `make`:

```bash
make plan        # plan completo en seco
make zonas       # tabla de zonas
make monitor     # CTL/ATL/TSB en terminal
make calibrate   # umbrales y carga real vs plan
make report      # informe HTML en informe.html
make test        # tests sin red
```

## Monitorizar la carga

`python3 -m trail_planner.monitor` lee el wellness de Intervals.icu y resume la carga aguda
(ATL), la crónica (CTL), la forma (TSB = CTL - ATL), el ramp rate y el descanso:

```bash
python3 -m trail_planner.monitor                  # últimos 90 días
python3 -m trail_planner.monitor --days 180
python3 -m trail_planner.monitor --last 14        # tabla diaria de los últimos 14 días
python3 -m trail_planner.monitor --html informe.html
```

Muestra un análisis de forma actual (estado, tendencia de CTL/ATL, carga y recomendación),
el último CTL/ATL/TSB, una tabla semanal con carga, CTL, ATL, TSB, ramp rate, FC en reposo
y sueño, una tabla diaria y avisos cuando el TSB, el ramp rate, la FC en reposo o el sueño
se salen de rango.

Con `--html` genera un informe autocontenido (sin dependencias) con dos gráficas SVG: el
modelo carga-fatiga (CTL/ATL/TSB, con las bandas de forma) y la carga semanal con media
móvil de 4 semanas. Incluye las tablas y una bibliografía comentada con enlaces a papers
y vídeos. La lista completa está en **[docs/bibliografia.md](docs/bibliografia.md)**.

## Calibrar umbrales y carga

`python3 -m trail_planner.calibrate` compara los umbrales del plan con los de Intervals.icu
y muestra la carga real por hora frente a la del plan:

```bash
python3 -m trail_planner.calibrate
python3 -m trail_planner.calibrate --days 180
```

No escribe nada. Imprime tu `threshold_pace` real (convertido de m/s a min/km), LTHR, FC
máxima, el modelo de carga (`load_order`) y un factor orientativo de carga real vs plan
para carrera, trail y fuerza.

Para que el plan use tus ritmos, exporta los valores que sugiere:

```bash
export SN60K_UMBRAL="270"      # 4:30/km
export SN60K_FC_MAX="190"
export SN60K_FC_REP="42"
export SN60K_CTL_INICIAL="26.6"
export SN60K_ATL_INICIAL="30.2"
```

Las sesiones son por zona: `SN60K_UMBRAL` cambia los ritmos que se muestran y la tabla de
`--zonas`, no la carga relativa. La diferencia de carga frente a Intervals suele venir de
las cargas manuales de fuerza y del modelo de carga (HR o potencia).

## Qué se envía

Cada evento es un workout estructurado, no una nota de texto:

| Campo | Ejemplo | Para qué |
|---|---|---|
| `category` | `WORKOUT` / `RACE_A` / `RACE_B` | Tipo de evento |
| `type` | `Run` / `WeightTraining` | Deporte |
| `moving_time` | `3000` | Segundos, para que el reloj sepa la duración |
| `load_target` | `40` | Carga objetivo, la que mueve CTL/ATL |
| `uid` / `external_id` | `sn60k:2026-11-30:fuerza-a-pesada` | Clave de idempotencia |
| `tags` | `["SN60K","W01","BASE"]` | Filtro por semana y fase |
| `description` | `4x6 sentadilla @40 kg` | Pasos estructurados o detalle de fuerza |

## Cómo se calcula la carga

Cada sesión declara sus segmentos como `(minutos, intensidad)`. La carga es el TSS clásico:

```
IF  = sqrt( Σ(min · IF²) / Σmin )
TSS = horas · IF² · 100
```

Con eso se simula día a día el CTL (42 d), el ATL (7 d) y el TSB, partiendo de CTL 58 /
ATL 61. La tabla del dry-run muestra el resultado: pico en la semana 13 con 643 de carga y
10h17, y TSB de +28 antes de Getafe y +27 antes de Sierra Nevada.

## Zonas

Ancladas en la media de 1:27:00 (4:07/km). El umbral derivado es **4:02/km**; el 3:45/km
que se usó en un principio era ritmo de 5K, no de hora.

| Zona | Ritmo | %FCmax | Uso |
|---|---|---|---|
| Z1 | 5:02–6:12 | 50–60% | recuperación |
| Z2 | 4:32–5:02 | 60–70% | base aeróbica |
| Z3 | 4:15–4:32 | 70–80% | tempo |
| Z4 | 4:02–4:15 | 80–90% | umbral |
| Z5 | 3:48–4:02 | 90–100% | VO2max |

Qué es cada sesión, a qué IF va y cómo se reparte la fuerza en cada mesociclo:
**[docs/entrenamientos.md](docs/entrenamientos.md)**.

## Estructura

```text
.
├── README.md
├── pyproject.toml
├── Makefile
├── .editorconfig
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── informe.yml
├── docs/
│   ├── entrenamientos.md
│   └── bibliografia.md
├── trail_planner/
│   ├── __init__.py
│   ├── __main__.py
│   ├── analysis.py
│   ├── calibrate.py
│   ├── cli.py
│   ├── client.py
│   ├── config.py
│   ├── format.py
│   ├── load.py
│   ├── monitor.py
│   ├── plan.py
│   ├── report.py
│   ├── sessions.py
│   └── py.typed
├── tests/
│   └── test_plan.py
└── sn60k.py
```

El plan se edita en `trail_planner/plan.py`: cada semana es un diccionario con `fase`,
`dias` y los bloques de cada día. Cambiar un volumen es cambiar un número ahí.

## Tests

```bash
make test
# o
python3 tests/test_plan.py
python3 -m pytest -q
```

Verifican el número de eventos, que todos lleven carga y duración, que las carreras estén
categorizadas como `RACE_A`/`RACE_B`, que la sintaxis de los pasos sea válida, que la
proyección dé 18 semanas, que el resumen semanal de `trail_planner.monitor` cuadre, que
`trail_planner.calibrate` convierta bien el ritmo y agregue la carga y que el informe HTML
genere las dos gráficas y la bibliografía.

## CI

`.github/workflows/ci.yml` ejecuta `make test` y un smoke test del CLI en Python 3.10–3.13
en cada push y PR a `main`. También se puede lanzar a mano desde **Actions → Tests →
Run workflow**. No necesita secretos.

## Bibliografía

La lista comentada de papers y vídeos sobre carga, durabilidad, resistencia, fuerza y trail
está en **[docs/bibliografia.md](docs/bibliografia.md)**. El informe HTML
(`python3 -m trail_planner.monitor --html`) incluye la misma selección con enlaces.

## Publicar el informe en GitHub Pages

El workflow `.github/workflows/informe.yml` genera el informe y lo publica en GitHub Pages
(los lunes a las 07:00 UTC y a mano desde **Actions → Informe de carga → Run workflow**).

1. Añade los secretos en **Settings → Secrets and variables → Actions**:
   `INTERVALS_API_KEY` e `INTERVALS_ATHLETE_ID`.
2. En **Settings → Pages**, elige **Source: GitHub Actions**.
3. Lanza el workflow. La página queda en `https://<usuario>.github.io/trail_planner/`.
   Cada ejecución también deja el HTML como artefacto descargable en la pestaña **Actions**.

**Privacidad:** el informe incluye CTL/ATL/TSB, FC en reposo, sueño, fatiga y dolor. Si el
repo es público, la página de Pages también es pública. Si no quieres esos datos públicos,
usa un repo privado o descarga el artefacto en vez de publicar Pages.

## Ramas

- `main`: versión estable. Es la que se publica y la que usa GitHub Pages.
- `fix-duplicate-workouts`: rama de trabajo del PR #1. **No es una carpeta**: es una línea
  paralela de commits. Cuando el PR esté mergeado, se borra.
- `legacy-v1`: versión anterior. Se conserva como archivo histórico; si no la necesitas,
  bórrala.

Para ver las ramas:

```bash
git branch -a
```

Para mergear el PR y limpiar la rama desde la terminal:

```bash
git checkout main
git pull
git merge --no-ff fix-duplicate-workouts
git push
git branch -d fix-duplicate-workouts
git push origin --delete fix-duplicate-workouts
```

También puedes mergear desde GitHub con **Merge pull request** y luego borrar la rama con
**Delete branch**.

## Seguridad

La API key **nunca** va en el repo. Va por variable de entorno. `.gitignore` cubre `.env`,
`secrets.*` y `__pycache__`. Si alguna vez se pega una key en un chat o un commit, se rota.

## Pendiente

- Push real a Intervals.icu y verificación de que el reloj pinta los pasos.
- Autorregulación: ajustar la semana siguiente con HRV o sensación si el ATL se desvía.
- Revisar `legacy-v1`: contiene el `trail_planner_parametrized.py` anterior, por si hay
  lógica pendiente de portar.

## Licencia

MIT. Consulta [LICENSE](LICENSE).
