"""Linea de comandos."""

import argparse
import json
import sys

from .client import push
from .load import lint, project, report, tabla_zonas
from .plan import build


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
