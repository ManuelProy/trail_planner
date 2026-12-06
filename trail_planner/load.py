"""Proyeccion de carga (CTL/ATL/TSB) y validacion de sintaxis."""

import re
from datetime import date, datetime, timedelta

from .config import (
    ATL_INICIAL, BANDAS, CTL_INICIAL, FC_MAX, FC_REP, HALF_DIST, HALF_TIME,
    HR_BANDAS, PACE_REF,
    OFFSET, RACE_HALF, RACE_ULTRA, START, UMBRAL,
)
from .format import fmt_pace, fmt_time
from .plan import PLAN, _semanas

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
