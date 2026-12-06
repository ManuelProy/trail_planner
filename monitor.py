#!/usr/bin/env python3
"""Resumen de carga aguda (ATL), cronica (CTL) y forma (TSB) desde Intervals.icu.

    python3 monitor.py                  # ultimos 90 dias
    python3 monitor.py --days 180
    python3 monitor.py --last 14        # tabla diaria de los ultimos 14 dias

Necesita las mismas variables que el planificador:

    export INTERVALS_API_KEY="tu-key"
    export INTERVALS_ATHLETE_ID="iXXXXXX"
"""

import argparse
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta

from trail_planner.client import call, creds

CAMPOS = ("id,ctl,atl,rampRate,ctlLoad,atlLoad,restingHR,hrv,sleepSecs,"
          "soreness,fatigue,stress,mood,weight")


def _fecha(row: dict) -> date:
    return datetime.fromisoformat(str(row["id"])[:10]).date()


def _f(value, spec: str) -> str:
    return "-" if value is None else format(value, spec)


def _media(values: list) -> float | None:
    vals = [v for v in values if v is not None]
    return sum(vals) / len(vals) if vals else None


def _tsb(row: dict) -> float | None:
    if row.get("ctl") is None or row.get("atl") is None:
        return None
    return row["ctl"] - row["atl"]


def _carga(row: dict) -> float:
    for campo in ("ctlLoad", "atlLoad"):
        if row.get(campo):
            return float(row[campo])
    return 0.0


def _estado_tsb(tsb: float | None) -> str:
    if tsb is None:
        return "-"
    if tsb > 25:
        return "transicion (riesgo de desentrenar si se mantiene)"
    if tsb >= 15:
        return "fresco (listo para competir o taper)"
    if tsb >= 5:
        return "zona gris (frescura moderada)"
    if tsb >= -10:
        return "entrenamiento optimo"
    if tsb >= -30:
        return "sobreentrenamiento funcional (vigila recuperacion)"
    return "riesgo alto (lesion o enfermedad)"


def _estado_ramp(ramp: float | None) -> str:
    if ramp is None:
        return "-"
    if ramp < 3:
        return "mantenimiento o desentrenamiento"
    if ramp <= 5:
        return "construccion conservadora"
    if ramp <= 7:
        return "construccion agresiva (vigilar)"
    return "riesgo alto"


def fetch_wellness(days: int) -> list[dict]:
    athlete, key = creds()
    newest = date.today()
    oldest = newest - timedelta(days=days - 1)
    rows = call(
        "GET",
        f"/wellness?oldest={oldest}&newest={newest}&fields={CAMPOS}",
        athlete,
        key,
    ) or []
    rows = [r for r in rows if r.get("id")]
    rows.sort(key=lambda r: str(r["id"]))
    return rows


def weekly(rows: list[dict]) -> list[dict]:
    weeks: dict[date, list[dict]] = defaultdict(list)
    for r in rows:
        d = _fecha(r)
        weeks[d - timedelta(days=d.weekday())].append(r)

    out = []
    prev_ctl = None
    for monday in sorted(weeks):
        rs = sorted(weeks[monday], key=lambda r: str(r["id"]))
        last = rs[-1]
        ctl, atl = last.get("ctl"), last.get("atl")
        out.append({
            "monday": monday,
            "sunday": monday + timedelta(days=6),
            "days": len(rs),
            "load": sum(_carga(r) for r in rs),
            "ctl": ctl,
            "atl": atl,
            "tsb": None if ctl is None or atl is None else ctl - atl,
            "ramp": None if ctl is None or prev_ctl is None else ctl - prev_ctl,
            "rhr": _media([r.get("restingHR") for r in rs]),
            "sleep": _media([r.get("sleepSecs") for r in rs]),
        })
        if ctl is not None:
            prev_ctl = ctl
    return out


def print_daily(rows: list[dict], last: int) -> None:
    print(f"\nUltimos {last} dias")
    print(f"{'Fecha':<12}{'Carga':>6}{'CTL':>7}{'ATL':>7}{'TSB':>7}"
          f"{'RHR':>6}{'Sueno':>8}{'Fatiga':>8}{'Dolor':>7}")
    print("-" * 68)
    for r in rows[-last:]:
        sueno = r.get("sleepSecs")
        sueno = "-" if sueno is None else f"{sueno / 3600:.1f}h"
        print(f"{str(r['id'])[:10]:<12}{_carga(r):>6.0f}"
              f"{_f(r.get('ctl'), '.1f'):>7}"
              f"{_f(r.get('atl'), '.1f'):>7}"
              f"{_f(_tsb(r), '+.1f'):>7}"
              f"{_f(r.get('restingHR'), '.0f'):>6}"
              f"{sueno:>8}"
              f"{_f(r.get('fatigue'), '.0f'):>8}"
              f"{_f(r.get('soreness'), '.0f'):>7}")


def print_weekly(weeks: list[dict]) -> None:
    print("\nResumen semanal")
    print(f"{'Semana':<16}{'Dias':>5}{'Carga':>7}{'CTL':>7}{'ATL':>7}"
          f"{'TSB':>7}{'Ramp':>7}{'RHR':>6}{'Sueno':>8}")
    print("-" * 70)
    for w in weeks:
        sueno = w["sleep"]
        sueno = "-" if sueno is None else f"{sueno / 3600:.1f}h"
        print(f"{w['monday'].strftime('%d/%m')}-{w['sunday'].strftime('%d/%m'):<10}"
              f"{w['days']:>5}{w['load']:>7.0f}"
              f"{_f(w['ctl'], '.1f'):>7}"
              f"{_f(w['atl'], '.1f'):>7}"
              f"{_f(w['tsb'], '+.1f'):>7}"
              f"{_f(w['ramp'], '+.1f'):>7}"
              f"{_f(w['rhr'], '.0f'):>6}"
              f"{sueno:>8}")


def _delta(rows: list[dict], days: int, field: str) -> float | None:
    if not rows:
        return None
    last = rows[-1]
    target = _fecha(last) - timedelta(days=days)
    prev = None
    for r in rows:
        if _fecha(r) <= target:
            prev = r
        else:
            break
    if prev is None or prev.get(field) is None or last.get(field) is None:
        return None
    return last[field] - prev[field]


def _tendencia_ctl(delta: float | None) -> str:
    if delta is None:
        return "sin datos"
    if delta > 1.5:
        return "construyendo"
    if delta < -1.5:
        return "descargando"
    return "mantenimiento"


def _tendencia_atl(delta: float | None) -> str:
    if delta is None:
        return "sin datos"
    if delta > 3:
        return "al alza"
    if delta < -3:
        return "bajando"
    return "estable"


def _semanas_completas(weeks: list[dict]) -> list[dict]:
    hoy = date.today()
    completas = [w for w in weeks if w["sunday"] < hoy]
    return completas or weeks


def _tendencia_carga(weeks: list[dict]) -> str:
    completas = _semanas_completas(weeks)
    if len(completas) < 4:
        return "sin datos suficientes"
    ultimas = [w["load"] for w in completas[-3:]]
    previas = [w["load"] for w in completas[-6:-3]] or [w["load"] for w in completas[:-3]]
    if not previas:
        return "sin datos suficientes"
    ahora = sum(ultimas) / len(ultimas)
    antes = sum(previas) / len(previas)
    if antes == 0:
        return "sin datos suficientes"
    pct = (ahora - antes) / antes * 100
    if pct > 10:
        return f"subiendo ({pct:+.0f}%)"
    if pct < -10:
        return f"bajando ({pct:+.0f}%)"
    return f"estable ({pct:+.0f}%)"


def print_analisis(rows: list[dict], weeks: list[dict]) -> None:
    last = rows[-1]
    ctl, atl, tsb = last.get("ctl"), last.get("atl"), _tsb(last)
    ctl_28 = _delta(rows, 28, "ctl")
    atl_7 = _delta(rows, 7, "atl")
    ratio = atl / ctl if ctl and atl else None
    completas = _semanas_completas(weeks)
    ultima = completas[-1] if completas else None
    media4 = _media([w["load"] for w in completas[-4:]]) if completas else None

    print("\nAnalisis de forma actual")
    print(f"Estado: {_estado_tsb(tsb).capitalize()} (TSB {_f(tsb, '+.1f')})")
    print(f"Fitness: CTL {_f(ctl, '.1f')} | {_f(ctl_28, '+.1f')} en 28 d "
          f"-> {_tendencia_ctl(ctl_28)}")
    print(f"Fatiga: ATL {_f(atl, '.1f')} | {_f(atl_7, '+.1f')} en 7 d "
          f"-> {_tendencia_atl(atl_7)}"
          + (f" | ATL/CTL {ratio:.2f}" if ratio is not None else ""))
    if ultima is not None:
        print(f"Carga: ultima semana completa {ultima['load']:.0f} | "
              f"media 4 sem {_f(media4, '.0f')} | {_tendencia_carga(weeks)}")

    if tsb is None:
        reco = "Faltan datos para calcular la forma."
    elif tsb < -30:
        reco = "Reduce carga y prioriza recuperacion."
    elif tsb < -10:
        reco = ("Sobrecarga funcional: mantén la carga si el plan lo pide, "
                "pero vigila sueno, FC en reposo y molestias.")
    elif tsb < 5:
        reco = "Zona optima: puedes entrenar y construir carga de forma progresiva."
    elif tsb < 15:
        reco = "Frescura moderada: buen momento para calidad o un test."
    elif tsb < 25:
        reco = "Muy fresco: valido para taper o carrera."
    else:
        reco = "Transicion: si se mantiene, añade carga para no perder forma."
    print(f"Recomendacion: {reco}")


def print_alerts(rows: list[dict], weeks: list[dict]) -> None:
    if not rows:
        return
    last = rows[-1]
    ctl, atl, tsb = last.get("ctl"), last.get("atl"), _tsb(last)
    alerts = []

    if tsb is not None and tsb < -30:
        alerts.append(f"TSB {tsb:+.0f}: fatiga acumulada alta. Baja carga o descansa.")
    if tsb is not None and tsb > 25:
        alerts.append(f"TSB {tsb:+.0f}: transicion; si se mantiene, riesgo de perder forma.")
    ramp = last.get("rampRate")
    if ramp is not None and ramp > 7:
        alerts.append(f"Ramp rate {ramp:+.1f}: subida semanal de riesgo alto.")
    elif ramp is not None and ramp >= 5:
        alerts.append(f"Ramp rate {ramp:+.1f}: construccion agresiva; vigila la recuperacion.")
    if ctl and atl and atl / ctl > 1.3:
        alerts.append(f"ATL/CTL {atl / ctl:.2f}: fatiga aguda muy por encima de la cronica.")

    rhr = _media([r.get("restingHR") for r in rows[-28:]])
    if last.get("restingHR") is not None and rhr and last["restingHR"] > rhr + 5:
        alerts.append(f"FC en reposo {last['restingHR']:.0f} vs media 28 d {rhr:.0f}: "
                      "posible fatiga o enfermedad.")

    sueno = _media([r.get("sleepSecs") for r in rows[-14:]])
    if sueno is not None and sueno < 7 * 3600:
        alerts.append(f"Sueño medio {sueno / 3600:.1f} h: por debajo de 7 h.")

    if weeks and weeks[-1]["ramp"] is not None and weeks[-1]["ramp"] < -8:
        alerts.append(f"CTL cae {weeks[-1]['ramp']:+.1f} esta semana: descarga fuerte.")

    if alerts:
        print("\nAvisos")
        for a in alerts:
            print(f"  ! {a}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Resumen de carga desde Intervals.icu")
    ap.add_argument("--days", type=int, default=90, help="dias hacia atras (por defecto 90)")
    ap.add_argument("--last", type=int, default=14, help="dias en la tabla diaria (por defecto 14)")
    args = ap.parse_args()

    rows = fetch_wellness(args.days)
    if not rows:
        sys.exit("No hay datos de wellness. Revisa INTERVALS_API_KEY / INTERVALS_ATHLETE_ID.")

    last = rows[-1]
    tsb = _tsb(last)
    ramp = last.get("rampRate")
    print(f"Ultimo dia con datos: {last['id']}")
    print(f"CTL (cronica, 42 d): {_f(last.get('ctl'), '.1f')}")
    print(f"ATL (aguda, 7 d):    {_f(last.get('atl'), '.1f')}")
    print(f"TSB (forma):         {_f(tsb, '+.1f')}  ({_estado_tsb(tsb)})")
    print(f"Ramp rate:           {_f(ramp, '+.1f')} CTL/semana  ({_estado_ramp(ramp)})")

    weeks = weekly(rows)
    print_analisis(rows, weeks)
    print_weekly(weeks)
    print_daily(rows, args.last)
    print_alerts(rows, weeks)


if __name__ == "__main__":
    main()
