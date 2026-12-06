"""Macrociclo de 18 semanas y generacion de eventos."""

from datetime import date, datetime, timedelta

from .config import HORA, OFFSET, PREFIX, START
from .sessions import (
    S, activacion, b2b, core, cuestas, gym_a, gym_b, gym_c, race, rectas, tempo,
    trail, umbral, z1, z2,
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
                key = f"{PREFIX}:{d.isoformat()}:{slug(s.name)}"
                ev = {
                    "start_date_local": start.strftime("%Y-%m-%dT%H:%M:%S"),
                    "name": f"SN60K {week['w']:02d} - {s.name}",
                    "moving_time": s.minutes * 60,
                    "load_target": s.carga,
                    # uid es la clave que Intervals.icu usa con upsertOnUid;
                    # external_id se conserva para borrar y reconciliar.
                    "uid": key,
                    "external_id": key,
                    "tags": ["SN60K", f"W{week['w']:02d}", week["phase"]],
                }
                if s.race:
                    ev["category"] = s.race
                    ev["type"] = s.type
                    # sub_type solo es valido en category=WORKOUT; Intervals
                    # rechaza el bulk entero si se envia en RACE_A/RACE_B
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
