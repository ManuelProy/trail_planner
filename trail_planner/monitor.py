#!/usr/bin/env python3
"""Resumen de carga aguda (ATL), cronica (CTL) y forma (TSB) desde Intervals.icu.

    python3 -m trail_planner.monitor                  # ultimos 90 dias
    python3 -m trail_planner.monitor --days 180
    python3 -m trail_planner.monitor --last 14        # tabla diaria de los ultimos 14 dias
    python3 -m trail_planner.monitor --html informe.html

Necesita las mismas variables que el planificador:

    export INTERVALS_API_KEY="tu-key"
    export INTERVALS_ATHLETE_ID="iXXXXXX"
"""

import argparse
import sys
from datetime import date, timedelta

from trail_planner.analysis import (
    alertas,
    carga as _carga,
    delta as _delta,
    estado_ramp as _estado_ramp,
    estado_tsb as _estado_tsb,
    fmt as _f,
    resumen_forma,
    tendencia_atl as _tendencia_atl,
    tendencia_carga as _tendencia_carga,
    tendencia_ctl as _tendencia_ctl,
    tsb as _tsb,
    weekly,
)
from trail_planner.client import call, creds

CAMPOS = ("id,ctl,atl,rampRate,ctlLoad,atlLoad,restingHR,hrv,sleepSecs,"
          "soreness,fatigue,stress,mood,weight")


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


def print_analisis(rows: list[dict], weeks: list[dict]) -> None:
    a = resumen_forma(rows, weeks)
    print("\nAnalisis de forma actual")
    print(f"Estado: {a['estado'].capitalize()} (TSB {_f(a['tsb'], '+.1f')})")
    print(f"Fitness: CTL {_f(a['ctl'], '.1f')} | {_f(a['ctl_28'], '+.1f')} en 28 d "
          f"-> {a['tendencia_ctl']}")
    print(f"Fatiga: ATL {_f(a['atl'], '.1f')} | {_f(a['atl_7'], '+.1f')} en 7 d "
          f"-> {a['tendencia_atl']}"
          + (f" | ATL/CTL {a['ratio']:.2f}" if a["ratio"] is not None else ""))
    if a["ultima"] is not None:
        print(f"Carga: ultima semana completa {a['ultima']['load']:.0f} | "
              f"media 4 sem {_f(a['media4'], '.0f')} | {a['tendencia_carga']}")
    print(f"Recomendacion: {a['recomendacion']}")


def print_alerts(rows: list[dict], weeks: list[dict]) -> None:
    avisos = alertas(rows, weeks)
    if avisos:
        print("\nAvisos")
        for a in avisos:
            print(f"  ! {a}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Resumen de carga desde Intervals.icu")
    ap.add_argument("--days", type=int, default=90, help="dias hacia atras (por defecto 90)")
    ap.add_argument("--last", type=int, default=14, help="dias en la tabla diaria (por defecto 14)")
    ap.add_argument("--html", metavar="FILE",
                    help="genera un informe HTML con graficas y bibliografia")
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

    if args.html:
        from trail_planner.report import write_report
        write_report(rows, weeks, args.html)
        print(f"\nInforme HTML: {args.html}")


if __name__ == "__main__":
    main()
