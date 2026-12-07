#!/usr/bin/env python3
"""Compara los umbrales del plan con los de Intervals.icu y orienta la calibracion.

    python3 -m trail_planner.calibrate
    python3 -m trail_planner.calibrate --days 180

No escribe nada. Imprime los ajustes, la carga real por hora frente a la del plan
y las variables de entorno sugeridas para `python3 -m trail_planner`.
"""

import argparse
from collections import defaultdict
from datetime import date, timedelta

from trail_planner.client import call, creds
from trail_planner.config import ATL_INICIAL, CTL_INICIAL, FC_MAX, FC_REP, UMBRAL
from trail_planner.plan import build

CAMPOS_ACT = "id,type,start_date_local,moving_time,icu_training_load,icu_intensity"


def _pace(sec_km: float | None) -> str:
    if not sec_km:
        return "-"
    m, s = divmod(round(sec_km), 60)
    return f"{m}:{s:02d}/km"


def _mps_a_sec_km(mps: float | None) -> float | None:
    return 1000 / mps if mps else None


def _num(value: float | None, dec: int = 1) -> str:
    return "-" if value is None else f"{value:.{dec}f}"


def _get(path: str, athlete: str, key: str, default=None):
    try:
        return call("GET", path, athlete, key, exit_on_error=False)
    except RuntimeError:
        return default


def fetch_settings() -> dict:
    athlete, key = creds()
    out = {
        "profile": _get("/profile", athlete, key, {}),
        "wellness": _get("/wellness?oldest="
                         f"{date.today() - timedelta(days=14)}&newest={date.today()}"
                         "&fields=id,ctl,atl", athlete, key, []),
    }
    for sport in ("Run", "TrailRun", "WeightTraining"):
        out[sport] = _get(f"/sport-settings/{sport}", athlete, key, {})
    return out


def fetch_activities(days: int) -> list[dict]:
    athlete, key = creds()
    newest = date.today()
    oldest = newest - timedelta(days=days - 1)
    return call(
        "GET",
        f"/activities?oldest={oldest}&newest={newest}&fields={CAMPOS_ACT}",
        athlete,
        key,
    ) or []


def _resumen(items, tipo_key: str, secs_key: str, load_key: str) -> dict:
    grupos = defaultdict(lambda: {"n": 0, "secs": 0.0, "load": 0.0})
    for item in items:
        tipo = item.get(tipo_key) or "Otro"
        g = grupos[tipo]
        g["n"] += 1
        g["secs"] += item.get(secs_key) or 0
        g["load"] += item.get(load_key) or 0
    out = {}
    for tipo, g in grupos.items():
        horas = g["secs"] / 3600
        out[tipo] = {
            "n": g["n"],
            "horas": horas,
            "load": g["load"],
            "load_h": g["load"] / horas if horas else None,
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Calibra la carga del plan con Intervals.icu")
    ap.add_argument("--days", type=int, default=120, help="dias de actividades a comparar")
    args = ap.parse_args()

    settings = fetch_settings()
    print("Ajustes del plan")
    print(f"  UMBRAL: {_pace(UMBRAL)} ({UMBRAL} s/km)")
    print(f"  FC_MAX: {FC_MAX} | FC_REP: {FC_REP}")
    print(f"  Partida: CTL {CTL_INICIAL:.1f} / ATL {ATL_INICIAL:.1f}")

    print("\nAjustes en Intervals.icu")
    for sport in ("Run", "TrailRun", "WeightTraining"):
        s = settings.get(sport) or {}
        if not s:
            print(f"  {sport}: sin datos")
            continue
        tp = _mps_a_sec_km(s.get("threshold_pace"))
        print(f"  {sport}: threshold_pace {_pace(tp)}"
              + (f" ({tp:.0f} s/km)" if tp else ""))
        print(f"    LTHR {s.get('lthr', '-')} | max_hr {s.get('max_hr', '-')} | "
              f"load_order {s.get('load_order', '-')} | "
              f"hr_load_type {s.get('hr_load_type', '-')}")
    prof = settings.get("profile") or {}
    athlete = prof.get("athlete") or prof
    print(f"  Perfil: resting HR {athlete.get('icu_resting_hr', '-')} | "
          f"peso {athlete.get('weight', '-')}")

    acts = fetch_activities(args.days)
    real = _resumen(acts, "type", "moving_time", "icu_training_load")
    plan = _resumen(build(), "type", "moving_time", "load_target")
    print(f"\nCarga real vs plan (ultimos {args.days} dias)")
    print(f"{'Tipo':<16}{'Act':>4}{'Horas':>8}{'Carga/h real':>14}"
          f"{'Carga/h plan':>14}{'Factor':>8}")
    print("-" * 64)
    for tipo in sorted(set(real) | set(plan)):
        r, p = real.get(tipo, {}), plan.get(tipo, {})
        rh, ph = r.get("load_h"), p.get("load_h")
        factor = rh / ph if rh and ph else None
        print(f"{tipo:<16}{r.get('n', 0):>4}{r.get('horas', 0):>8.1f}"
              f"{_num(rh):>14}{_num(ph):>14}{_num(factor, 2):>8}")

    run = settings.get("Run") or {}
    trail = settings.get("TrailRun") or {}
    tp = _mps_a_sec_km(run.get("threshold_pace") or trail.get("threshold_pace"))
    max_hr = run.get("max_hr") or trail.get("max_hr")
    resting = athlete.get("icu_resting_hr")
    wellness = settings.get("wellness") or []
    last_w = wellness[-1] if wellness else {}

    print("\nVariables sugeridas")
    if tp:
        print(f'  export SN60K_UMBRAL="{round(tp)}"')
    if max_hr:
        print(f'  export SN60K_FC_MAX="{max_hr}"')
    if resting:
        print(f'  export SN60K_FC_REP="{resting}"')
    if last_w.get("ctl") is not None and last_w.get("atl") is not None:
        print(f'  export SN60K_CTL_INICIAL="{last_w["ctl"]:.1f}"')
        print(f'  export SN60K_ATL_INICIAL="{last_w["atl"]:.1f}"')

    print("\nNota: las sesiones del plan son por zona. SN60K_UMBRAL cambia los")
    print("ritmos mostrados, no la carga relativa. La diferencia de carga/h suele")
    print("venir de la fuerza (cargas manuales) y del modelo de carga de Intervals")
    print("(HR o potencia segun load_order). Compara tendencias, no valores absolutos.")


if __name__ == "__main__":
    main()
