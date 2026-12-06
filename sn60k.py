#!/usr/bin/env python3
"""Planificador SN60K -> Intervals.icu -> Suunto.

Genera el macrociclo de 18 semanas como eventos estructurados en el calendario
de Intervals.icu, con carga objetivo por sesion, y proyecta CTL/ATL/TSB.

Uso:
    python sn60k.py                  # dry-run: tabla semanal + muestra de payload
    python sn60k.py --push           # borra y reescribe las 18 semanas
    python sn60k.py --push --keep    # solo crea lo que falta (no borra)
    python sn60k.py --zonas          # zonas de ritmo y FC derivadas del umbral

Credenciales (nunca en el codigo):
    INTERVALS_API_KEY, INTERVALS_ATHLETE_ID  (entorno o Colab userdata)
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

API = "https://intervals.icu/api/v1"
START = date(2026, 11, 30)  # lunes
PREFIX = "sn60k"
RACE_HALF = date(2027, 1, 31)
RACE_ULTRA = date(2027, 4, 4)

# --- Datos del atleta --------------------------------------------------------
# Ancla: media maraton real en 1:27:00. Es el dato con menos ruido.
HALF_TIME = 87 * 60       # s
HALF_DIST = 21.0975       # km
PACE_REF = 225            # 3:45/km aportado como "umbral"; ver --zonas


def _umbral_desde_media() -> int:
    """Ritmo sostenible 60' segun Riegel a partir de la media."""
    d60 = HALF_DIST * (3600 / HALF_TIME) ** (1 / 1.06)
    return round(3600 / d60)


UMBRAL = _umbral_desde_media()  # 4:02/km
FC_MAX, FC_REP = 185, 41
CTL_INICIAL, ATL_INICIAL = 58.0, 61.0

BANDAS = {"Z1": (0.65, 0.80), "Z2": (0.80, 0.89), "Z3": (0.89, 0.95),
          "Z4": (0.95, 1.00), "Z5": (1.00, 1.06)}
HR_BANDAS = {"Z1": (50, 60), "Z2": (60, 70), "Z3": (70, 80), "Z4": (80, 90), "Z5": (90, 100)}

IF_Z1 = UMBRAL / 345
IF_Z2 = UMBRAL / 290
IF_TRAIL = 0.80
IF_CUESTAS = 0.95
IF_UMBRAL = UMBRAL / 245
IF_TEMPO = UMBRAL / 265
IF_RECTAS = 0.82
IF_Z5 = 1.03

HORA = {
    "mon": time(18, 30),
    "tue": time(18, 30),
    "wed": time(19, 0),
    "thu": time(18, 30),
    "fri": time(18, 0),
    "sat": time(8, 30),
    "sun": time(9, 0),
}
OFFSET = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}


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


def fmt_pace(sec: float) -> str:
    sec = int(round(sec))
    return f"{sec // 60}:{sec % 60:02d}"


def avg_if(segs: list[tuple[float, float]]) -> float:
    total = sum(m for m, _ in segs)
    return (sum(m * i * i for m, i in segs) / total) ** 0.5


def fmt_time(sec: float) -> str:
    sec = int(round(sec))
    h, rest = divmod(sec, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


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
    return S(f"Umbral {reps}x{dur}' @ {fmt_pace(245)}/km", "Run",
             int(sum(m for m, _ in segs)), avg_if(segs), desc)


def tempo(reps: int, dur: int) -> S:
    desc = (
        "Calentamiento\n- 15m Z1 Pace\n\n"
        f"Principal {reps}x\n- {dur}m Z3 Pace\n- 3m Z1 Pace\n\n"
        "Enfriamiento\n- 10m Z1 Pace"
    )
    segs = [(15, IF_Z1), (reps * dur, IF_TEMPO), (reps * 3, IF_Z1), (10, IF_Z1)]
    return S(f"Tempo {reps}x{dur}' @ {fmt_pace(265)}/km", "Run",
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
    return S(f"Doble tirada {m}'", "TrailRun", m, UMBRAL / 310, desc, dplus=dplus)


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


# --- Macrociclo --------------------------------------------------------------
# Correcciones respecto al plan original: W11 3h/900 (era 3h30/1200),
# W13 4h15/1600 (era 4h30/1800), W15 4h30/1800 (era 5h/2000, demasiado tarde).

PLAN: list[dict] = [
    dict(w=1, phase="BASE", days={
        "mon": [z1(40), gym_a()],
        "tue": [umbral(4, 8)],
        "wed": [z2(60)],
        "thu": [cuestas(6, 3, "Z4", 10)],
        "sat": [trail(90, 300)],
    }),
    dict(w=2, phase="BASE", days={
        "mon": [z1(40), gym_a()],
        "tue": [umbral(5, 6)],
        "wed": [z2(70)],
        "thu": [cuestas(8, 3, "Z3", 12)],
        "sat": [trail(110, 400)],
    }),
    dict(w=3, phase="BASE", days={
        "mon": [z1(40), gym_a()],
        "tue": [umbral(3, 10, rest=3)],
        "wed": [z2(70)],
        "thu": [cuestas(4, 5, "Z4", 10)],
        "sat": [trail(130, 500)],
    }),
    dict(w=4, phase="DESCARGA", days={
        "mon": [z1(30), core()],
        "wed": [z2(45)],
        "thu": [cuestas(5, 3, "Z3", 8)],
        "sat": [trail(90, 200)],
    }),
    dict(w=5, phase="BASE", days={
        "mon": [z1(40), gym_a()],
        "tue": [cuestas(6, 4, "Z4", 12)],
        "wed": [z2(70)],
        "thu": [tempo(2, 15)],
        "sat": [trail(150, 600)],
    }),
    dict(w=6, phase="BASE", days={
        "mon": [z1(40), gym_a()],
        "tue": [cuestas(8, 3, "Z3-Z4", 15)],
        "wed": [z2(75)],
        "thu": [rectas(60)],
        "sat": [trail(180, 800)],
    }),
    dict(w=7, phase="BASE", days={
        "mon": [z1(40), gym_a()],
        "tue": [umbral(3, 12, rest=3, zone="Z3-Z4")],
        "wed": [z2(75)],
        "thu": [cuestas(5, 4, "Z4", 10)],
        "sat": [trail(150, 600)],
    }),
    dict(w=8, phase="DESCARGA", days={
        "mon": [z1(30), core()],
        "wed": [z2(45)],
        "thu": [umbral(4, 3)],
        "sat": [rectas(45, 4)],
    }),
    dict(w=9, phase="GETAFE", days={
        "tue": [activacion(30)],
        "wed": [z1(30)],
        "thu": [S("Activacion final", "Run", 22, 0.70, "- 20m Z1 Pace\n\n2x\n- 1m Z4 Pace\n- 2m Z1 Pace")],
        "sun": [race("MEDIA MARATON GETAFE", "RACE_B", 21.1, 85, 100,
                              "Objetivo 1:25 (4:02/km). El 1:27 ya esta hecho.")],
    }),
    dict(w=10, phase="POST-GETAFE", days={
        "tue": [z1(30)],
        "thu": [z1(40)],
        "fri": [z1(30)],
        "sat": [S("Trail suave", "TrailRun", 60, 0.68, "Terreno plano\n- 60m Z1 Pace")],
    }),
    dict(w=11, phase="ESPECIFICO", days={
        "mon": [z1(40), gym_b()],
        "tue": [cuestas(4, 8, "Z3", 10)],
        "wed": [z2(70)],
        "thu": [S("Rodaje con cuestas", "Run", 60, 0.76, "- 60m Z2 Pace\nBusca cuestas en zona quebrada")],
        "sat": [trail(180, 900)],
    }),
    dict(w=12, phase="ESPECIFICO", days={
        "mon": [z1(40), gym_a()],
        "tue": [cuestas(5, 6, "Z3", 12)],
        "wed": [z2(75)],
        "thu": [rectas(60)],
        "sat": [trail(210, 1200)],
    }),
    dict(w=13, phase="PICO", days={
        "mon": [z1(40), gym_b()],
        "tue": [cuestas(3, 12, "Z3", 10)],
        "wed": [z2(80)],
        "thu": [z2(60)],
        "sat": [trail(255, 1600, name="Tirada larga 4h15 - 1600 m D+")],
    }),
    dict(w=14, phase="DESCARGA", days={
        "mon": [z1(30), core()],
        "wed": [z2(50)],
        "thu": [cuestas(4, 4, "Z3", 8)],
        "sat": [trail(120, 400)],
    }),
    dict(w=15, phase="SIMULACION", days={
        "mon": [z1(40), gym_b()],
        "tue": [cuestas(3, 8, "Z3", 12)],
        "wed": [z2(60)],
        "thu": [z2(50)],
        "sat": [trail(270, 1800, name="Simulacion 4h30 - 1800 m D+")],
    }),
    dict(w=16, phase="TAPER", days={
        "tue": [cuestas(4, 4, "Z3", 10)],
        "thu": [z2(45)],
        "fri": [z1(40)],
        "sat": [trail(120, 600)],
    }),
    dict(w=17, phase="TAPER", days={
        "mon": [z1(30)],
        "wed": [z2(45)],
        "thu": [rectas(30, 4)],
        "sat": [trail(90, 400)],
    }),
    dict(w=18, phase="CARRERA", days={
        "tue": [activacion(30)],
        "wed": [z1(20)],
        "fri": [S("Activacion final", "Run", 18, 0.70, "- 15m Z1 Pace\n\n2x\n- 1m Z4 Pace\n- 2m Z1 Pace")],
        "sun": [race("SIERRA NEVADA 60K", "RACE_A", 60, 480, 4000,
                     "60 km y 4000 m D+. Gestion, nutricion y disfrute.")],
    }),
]


# Confirmado por el atleta: segunda fuerza los miercoles y doble tirada en las
# dos semanas de mas volumen. La fuerza cae en descarga, pico y taper.
FUERZA_MIERCOLES = {1, 2, 3, 5, 6, 7, 11, 12}
for _w in PLAN:
    if _w["w"] in FUERZA_MIERCOLES:
        _w["days"]["wed"].append(gym_c())
    if _w["w"] in (12, 13):
        # el B2B sustituye volumen, no lo suma: el miercoles baja a 45'
        _w["days"]["wed"] = [z2(45), gym_c()]
    if _w["w"] == 12:
        _w["days"]["sun"] = [b2b(70, 300)]
    if _w["w"] == 13:
        _w["days"]["sun"] = [b2b(75, 400)]


def slug(text: str) -> str:
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
        elif out and out[-1] != "-":
            out.append("-")
    return "".join(out).strip("-")


def _semanas(limit: int | None = None, from_week: int = 1) -> list[tuple[dict, date]]:
    sel = PLAN[from_week - 1:]
    if limit:
        sel = sel[:limit]
    return [(w, START + timedelta(weeks=w["w"] - 1)) for w in sel]


def build(limit: int | None = None, from_week: int = 1) -> list[dict]:
    events = []
    for week, monday in _semanas(limit, from_week):
        for day, sessions in week["days"].items():
            d = monday + timedelta(days=OFFSET[day])
            for s in sessions:
                start = datetime.combine(d, HORA[day])
                ev = {
                    "start_date_local": start.strftime("%Y-%m-%dT%H:%M:%S"),
                    "name": f"SN60K {week['w']:02d} - {s.name}",
                    "moving_time": s.minutes * 60,
                    "load_target": s.carga,
                    "external_id": f"{PREFIX}:{d.isoformat()}:{slug(s.name)}",
                    "tags": ["SN60K", f"W{week['w']:02d}", week["phase"]],
                }
                if s.race:
                    ev["category"] = s.race
                    ev["type"] = s.type
                    ev["sub_type"] = "RACE"
                    ev["description"] = s.desc
                    ev["distance"] = s.distance
                else:
                    ev["category"] = "WORKOUT"
                    ev["type"] = s.type
                    ev["description"] = s.desc
                    if s.distance:
                        ev["distance"] = s.distance
                    if s.type == "Run" or s.type == "TrailRun":
                        ev["target"] = "PACE"
                if s.dplus:
                    ev["tags"].append(f"D+{s.dplus}")
                events.append(ev)
    return events


# --- Analisis de carga -------------------------------------------------------


def tabla_zonas() -> None:
    p_half = HALF_TIME / HALF_DIST
    print(f"Ancla: media {fmt_time(HALF_TIME)} ({fmt_pace(p_half)}/km)")
    print(f"Umbral derivado: {fmt_pace(UMBRAL)}/km\n")
    print(f"{'Distancia':<12}{'Ritmo':<12}Marca")
    print("-" * 36)
    for nombre, km in (("5K", 5.0), ("10K", 10.0), ("Media", HALF_DIST)):
        t = HALF_TIME * (km / HALF_DIST) ** 1.06
        print(f"{nombre:<12}{fmt_pace(t / km) + '/km':<12}{fmt_time(t)}")
    print(f"\n3:45/km que diste como umbral = ritmo de 5K, no de 60'.")

    print(f"\nZonas con umbral {fmt_pace(UMBRAL)}/km (FC max {FC_MAX} / reposo {FC_REP})\n")
    print(f"{'Zona':<5}{'Ritmo/km':<15}{'%FCmax':<9}{'FC Karvonen':<13}Uso")
    print("-" * 62)
    uso = {"Z1": "recuperacion", "Z2": "base aerobica", "Z3": "tempo",
           "Z4": "umbral", "Z5": "VO2max"}
    for z, (lo, hi) in BANDAS.items():
        ritmo = f"{fmt_pace(UMBRAL / hi)}-{fmt_pace(UMBRAL / lo)}"
        p_lo, p_hi = HR_BANDAS[z]
        fc = (f"{round(FC_REP + p_lo / 100 * (FC_MAX - FC_REP))}-"
              f"{round(FC_REP + p_hi / 100 * (FC_MAX - FC_REP))}")
        print(f"{z:<5}{ritmo:<15}{f'{p_lo}-{p_hi}%':<9}{fc:<13}{uso[z]}")
    print(f"\nGetafe a 1:27 = {fmt_pace(p_half)}/km, dentro de Z4. Ya lo has hecho: "
          f"1:25 ({fmt_pace(p_half * 0.978)}/km) es el siguiente escalon.")


def daily_load(events: list[dict]) -> dict[date, int]:
    out: dict[date, int] = {}
    for ev in events:
        d = datetime.fromisoformat(ev["start_date_local"]).date()
        out[d] = out.get(d, 0) + ev["load_target"]
    return out


def project(events: list[dict], limit: int | None = None,
            from_week: int = 1) -> tuple[list[dict], dict[date, float]]:
    loads = daily_load(events)
    rows, prev_ctl = [], None
    start_day = START + timedelta(weeks=from_week - 1)
    end_day = max(loads) if loads else start_day
    tsb_before: dict[date, float] = {}
    ctl, atl = CTL_INICIAL, ATL_INICIAL
    d = start_day
    while d <= end_day:
        tsb_before[d] = ctl - atl
        load = loads.get(d, 0)
        ctl += (load - ctl) / 42
        atl += (load - atl) / 7
        d += timedelta(days=1)

    for week, monday in _semanas(limit, from_week):
        load = mins = dplus = 0
        for i in range(7):
            day = monday + timedelta(days=i)
            load += loads.get(day, 0)
            for s in week["days"].get(list(OFFSET)[i], []):
                mins += s.minutes
                dplus += s.dplus
        end_ctl = _ctl_at(loads, monday + timedelta(days=6), start_day)
        rows.append(
            dict(
                w=week["w"],
                phase=week["phase"],
                monday=monday,
                sunday=monday + timedelta(days=6),
                minutes=mins,
                dplus=dplus,
                load=load,
                ctl=end_ctl,
                ramp=None if prev_ctl is None else end_ctl - prev_ctl,
                tsb=tsb_before.get(monday, 0.0),
            )
        )
        prev_ctl = end_ctl
    return rows, tsb_before


def _walk(loads: dict[date, int], until: date, start: date = START) -> tuple[float, float]:
    ctl, atl = CTL_INICIAL, ATL_INICIAL
    d = start
    while d <= until:
        load = loads.get(d, 0)
        ctl += (load - ctl) / 42
        atl += (load - atl) / 7
        d += timedelta(days=1)
    return ctl, atl


def _ctl_at(loads: dict[date, int], d: date, start: date = START) -> float:
    return _walk(loads, d, start)[0]


def lint(events: list[dict]) -> list[str]:
    """Valida los pasos antes de empujar a Suunto.

    Intervals.icu devuelve 400 si un workout no genera al menos un step valido,
    y un bloque de repeticiones sin linea en blanco se ejecuta una sola vez.
    """
    duration = re.compile(r"(?:\d+h)?(?:\d+m)?(?:\d+s)?")
    repeat = re.compile(r"^\s*(?:[A-Za-zÁÉÍÓÚáéíóúñ ]+\s+)?(\d+)x\s*$")
    problems = []
    for ev in events:
        if ev["category"] != "WORKOUT" or ev["type"] not in ("Run", "TrailRun"):
            continue
        lines = ev["description"].split("\n")
        families = set()
        for i, line in enumerate(lines):
            if line.startswith("- "):
                tok = line[2:].split()[0] if line[2:].strip() else ""
                if not tok or not duration.fullmatch(tok):
                    problems.append(f"{ev['external_id']}: paso sin duracion -> {line!r}")
                if "Pace" in line:
                    families.add("pace")
                elif "HR" in line or "LTHR" in line:
                    families.add("hr")
            if repeat.match(line):
                if i and lines[i - 1].strip():
                    problems.append(f"{ev['external_id']}: falta linea en blanco antes de {line.strip()!r}")
                j = i + 1
                while j < len(lines) and lines[j].startswith("- "):
                    j += 1
                if j < len(lines) and lines[j].strip():
                    problems.append(f"{ev['external_id']}: falta linea en blanco tras el bloque {line.strip()!r}")
        if len(families) > 1:
            problems.append(f"{ev['external_id']}: mezcla metricas {sorted(families)} (carga a 0)")
    return problems


def report(rows: list[dict], events: list[dict], tsb_before: dict[date, float]) -> None:
    print(f"\n{'Sem':>3} {'Fechas':<15} {'Fase':<12} {'Tiempo':>7} {'D+':>6} {'Carga':>6} {'CTL':>5} {'Ramp':>6} {'TSB':>6}")
    print("-" * 76)
    warns = []
    for r in rows:
        h, m = divmod(r["minutes"], 60)
        ramp = "   -" if r["ramp"] is None else f"{r['ramp']:+.1f}"
        print(
            f"{r['w']:>3} {r['monday'].strftime('%d/%m')}-{r['sunday'].strftime('%d/%m')} "
            f"{r['phase']:<12} {h:>4}h{m:02d} {r['dplus']:>6} {r['load']:>6} "
            f"{r['ctl']:>5.0f} {ramp:>6} {r['tsb']:>+6.0f}"
        )
        if r["ramp"] is not None and r["ramp"] > 8:
            warns.append(f"W{r['w']}: ramp +{r['ramp']:.1f} CTL/semana (>8)")
        if r["ramp"] is not None and r["ramp"] < -8:
            warns.append(f"W{r['w']}: caida {r['ramp']:.1f} CTL (descarga agresiva)")

    training = [r for r in rows if r["w"] < 18] or rows
    peak = max(training, key=lambda r: r["load"])
    print("-" * 76)
    print(f"Partida: CTL {CTL_INICIAL:.0f} / ATL {ATL_INICIAL:.0f} | "
          f"Eventos: {len(events)} | Pico: W{peak['w']} ({peak['load']} carga, "
          f"{peak['minutes'] // 60}h{peak['minutes'] % 60:02d})")
    tsb_line = [f"TSB manana de {name}: {tsb_before[d]:+.0f}"
                for name, d in (("Getafe", RACE_HALF), ("Sierra Nevada", RACE_ULTRA))
                if d in tsb_before]
    if tsb_line:
        print(" | ".join(tsb_line))
    if warns:
        print("\nAvisos:")
        for w in warns:
            print(f"  ! {w}")


# --- Cliente Intervals.icu ---------------------------------------------------


def creds() -> tuple[str, str]:
    key = os.getenv("INTERVALS_API_KEY", "")
    ath = os.getenv("INTERVALS_ATHLETE_ID", "")
    if not key:
        try:
            from google.colab import userdata  # type: ignore

            key = userdata.get("INTERVALS_API_KEY") or ""
            ath = ath or (userdata.get("INTERVALS_ATHLETE_ID") or "")
        except Exception:
            pass
    if not key or not ath:
        sys.exit("Faltan INTERVALS_API_KEY / INTERVALS_ATHLETE_ID")
    return ath, key


def call(method: str, path: str, athlete: str, key: str, body=None):
    token = base64.b64encode(f"API_KEY:{key}".encode()).decode()
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(
        f"{API}/athlete/{athlete}{path}",
        data=data,
        method=method,
        headers={"Authorization": f"Basic {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path} -> {e.code}: {e.read().decode()[:400]}")


def push(events: list[dict], keep: bool) -> None:
    athlete, key = creds()
    oldest = START.isoformat()
    newest = (START + timedelta(weeks=18)).isoformat()

    if not keep:
        existing = call("GET", f"/events?oldest={oldest}&newest={newest}", athlete, key) or []
        # incluye los eventos del script antiguo, que no tenian external_id
        doomed = [{"id": e["id"]} for e in existing
                  if str(e.get("external_id", "")).startswith(PREFIX)
                  or str(e.get("name", "")).startswith("SN60K")]
        if doomed:
            call("PUT", "/events/bulk-delete", athlete, key, doomed)
            print(f"Borrados {len(doomed)} eventos previos")

    created = call("POST", "/events/bulk", athlete, key, events)
    bad = [e for e in created or [] if e.get("push_errors")]
    print(f"Creados {len(created or [])} eventos, {len(bad)} con errores de push")
    for e in bad[:10]:
        print(f"  ! {e.get('start_date_local')} {e.get('name')}: "
              f"{[p.get('message') for p in e['push_errors']]}")
    if bad:
        sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--push", action="store_true", help="enviar a Intervals.icu")
    ap.add_argument("--keep", action="store_true", help="no borrar eventos previos")
    ap.add_argument("--dump", action="store_true", help="imprimir el JSON completo")
    ap.add_argument("--weeks", type=int, help="limitar a las N primeras semanas (prueba)")
    ap.add_argument("--zonas", action="store_true", help="imprimir zonas y salir")
    ap.add_argument("--from-week", type=int, default=1,
                    help="empezar en la semana N (mantiene las fechas de carrera)")
    args = ap.parse_args()

    if args.zonas:
        tabla_zonas()
        return

    events = build(args.weeks, args.from_week)
    rows, tsb_before = project(events, args.weeks, args.from_week)
    report(rows, events, tsb_before)

    problems = lint(events)
    if problems:
        print(f"\nSintaxis: {len(problems)} problemas")
        for p in problems[:15]:
            print(f"  ! {p}")
        sys.exit(1)
    print("Sintaxis: OK (pasos y repeticiones validos para el push a Suunto)")

    if args.dump:
        print(json.dumps(events, indent=2, ensure_ascii=False))
    else:
        print("\nEjemplo de payload:")
        print(json.dumps(events[1], indent=2, ensure_ascii=False))

    if args.push:
        push(events, args.keep)
    else:
        print("\n(dry-run: usa --push para escribir en el calendario)")


if __name__ == "__main__":
    main()
