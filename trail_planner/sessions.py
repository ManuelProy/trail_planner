"""Constructor de sesiones y plantillas de entrenamiento."""

from dataclasses import dataclass

from .config import (
    IF_B2B, IF_CUESTAS, IF_RECTAS, IF_TEMPO, IF_TRAIL, IF_UMBRAL, IF_Z1, IF_Z2, IF_Z5, UMBRAL,
)
from .format import avg_if, fmt_pace

@dataclass
class S:
    name: str
    type: str
    minutes: int
    if_: float
    desc: str
    dplus: int = 0
    load: int | None = None
    distance: float | None = None
    race: str | None = None

    @property
    def carga(self) -> int:
        if self.load is not None:
            return self.load
        return round(self.minutes / 60 * self.if_**2 * 100)


# --- Constructores de sesion -------------------------------------------------
# Las descripciones usan la sintaxis nativa de Intervals.icu: linea "- <dur> <obj>",
# cabeceras sin guion y bloque de repeticiones rodeado de lineas en blanco.


def z1(m: int) -> S:
    return S(f"Trote {m}'", "Run", m, IF_Z1, f"- {m}m Z1 Pace")


def z2(m: int, name: str | None = None) -> S:
    return S(name or f"Rodaje {m}'", "Run", m, IF_Z2, f"- {m}m Z2 Pace")


def trail(m: int, dplus: int, name: str | None = None) -> S:
    desc = f"Terreno quebrado - {dplus} m D+\n- {m}m Z2 Pace"
    return S(name or f"Tirada {m // 60}h{m % 60:02d}", "TrailRun", m, IF_TRAIL, desc, dplus)


def cuestas(reps: int, dur: int, zone: str, pct: int) -> S:
    desc = (
        "Calentamiento\n- 15m Z1 Pace\n\n"
        f"Principal {reps}x\n- {dur}m {zone} Pace\n- 2m Z1 Pace\n\n"
        "Enfriamiento\n- 10m Z1 Pace"
    )
    segs = [(15, IF_Z1), (reps * dur, IF_CUESTAS), (reps * 2, IF_Z1), (10, IF_Z1)]
    # ~10 km/h de subida: 167 m/min de recorrido, el D+ es el porcentaje de esa distancia
    dplus = round(reps * dur * 167 * pct / 100)
    return S(f"Cuestas {reps}x{dur}' al {pct}%", "Run", int(sum(m for m, _ in segs)),
             avg_if(segs), desc, dplus=dplus)


def umbral(reps: int, dur: int, rest: int = 2, zone: str = "Z4") -> S:
    desc = (
        "Calentamiento\n- 15m Z1 Pace\n\n"
        f"Principal {reps}x\n- {dur}m {zone} Pace\n- {rest}m Z1 Pace\n\n"
        "Enfriamiento\n- 10m Z1 Pace"
    )
    segs = [(15, IF_Z1), (reps * dur, IF_UMBRAL), (reps * rest, IF_Z1), (10, IF_Z1)]
    return S(f"Umbral {reps}x{dur}' @ {fmt_pace(UMBRAL)}/km", "Run",
             int(sum(m for m, _ in segs)), avg_if(segs), desc)


def tempo(reps: int, dur: int) -> S:
    desc = (
        "Calentamiento\n- 15m Z1 Pace\n\n"
        f"Principal {reps}x\n- {dur}m Z3 Pace\n- 3m Z1 Pace\n\n"
        "Enfriamiento\n- 10m Z1 Pace"
    )
    segs = [(15, IF_Z1), (reps * dur, IF_TEMPO), (reps * 3, IF_Z1), (10, IF_Z1)]
    return S(f"Tempo {reps}x{dur}' @ {fmt_pace(round(UMBRAL * 265 / 242))}/km", "Run",
             int(sum(m for m, _ in segs)), avg_if(segs), desc)


def rectas(base: int, n: int = 6) -> S:
    desc = (
        f"- {base}m Z2 Pace\n\n"
        f"Rectas {n}x\n- 20s Z5 Pace\n- 60s Z1 Pace"
    )
    segs = [(base, IF_Z2), (n * 20 / 60, IF_Z5), (n * 60 / 60, IF_Z1)]
    return S(f"Rodaje {base}' + {n}x20\"", "Run", int(sum(m for m, _ in segs)), avg_if(segs), desc)


def activacion(m: int, n: int = 4) -> S:
    desc = f"- {m}m Z1 Pace\n\nRectas {n}x\n- 20s Z5 Pace\n- 60s Z1 Pace"
    segs = [(m, IF_Z1), (n * 20 / 60, IF_Z5), (n * 60 / 60, IF_Z1)]
    return S(f"Activacion {m}' + rectas", "Run", int(sum(m for m, _ in segs)), avg_if(segs), desc)


def gym_a() -> S:
    desc = (
        "Fuerza pesada (RPE 7-8)\n"
        "4x6 sentadilla trasera @40 kg\n"
        "4x8 peso muerto rumano a 1 pie\n"
        "3x10 sentadilla bulgara\n"
        "3x12 gemelo soleo"
    )
    return S("Fuerza A - pesada", "WeightTraining", 50, 0.0, desc, load=40)


def gym_b() -> S:
    desc = (
        "Fuerza excentrica (RPE 6-7)\n"
        "3x8 sentadilla tempo 3-1-3\n"
        "4x10 step-down excentrico\n"
        "3x12 gemelo excentrico\n"
        "3x30s core antirrotacion"
    )
    return S("Fuerza B - excentrica", "WeightTraining", 45, 0.0, desc, load=35)


def gym_c() -> S:
    desc = (
        "Fuerza unilateral (RPE 6)\n"
        "3x8 step-down\n3x10 split squat\n"
        "3x10 pallof press\n3x40s plancha lateral"
    )
    return S("Fuerza C - unilateral", "WeightTraining", 30, 0.0, desc, load=25)


def b2b(m: int, dplus: int) -> S:
    desc = f"Terreno quebrado - {dplus} m D+\n- {m}m Z1 Pace"
    return S(f"Doble tirada {m}'", "TrailRun", m, IF_B2B, desc, dplus=dplus)


def core() -> S:
    desc = "Core y movilidad (RPE 4-5)\n3 rondas: plancha, dead bug, movilidad cadera"
    return S("Core + movilidad", "WeightTraining", 25, 0.0, desc, load=15)


def race(name: str, kind: str, km: float, mins: int, dplus: int, note: str) -> S:
    return S(
        name,
        "TrailRun" if km > 25 else "Run",
        mins,
        0.80 if km > 25 else 0.95,
        note,
        dplus=dplus,
        distance=km * 1000,
        race=kind,
    )
