#!/usr/bin/env python3
"""Punto de entrada del planificador SN60K.

    python3 sn60k.py --zonas
    python3 sn60k.py --from-week 2 --weeks 2
    python3 sn60k.py --from-week 2 --push
"""

from trail_planner.cli import main

if __name__ == "__main__":
    main()
