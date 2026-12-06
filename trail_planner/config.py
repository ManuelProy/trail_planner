"""Datos del atleta, calendario y zonas."""

import os
from datetime import date, time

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


_umbral_env = os.getenv("SN60K_UMBRAL")
UMBRAL = int(_umbral_env) if _umbral_env else _umbral_desde_media()  # 4:02/km
FC_MAX = int(os.getenv("SN60K_FC_MAX", 185))
FC_REP = int(os.getenv("SN60K_FC_REP", 41))
CTL_INICIAL = float(os.getenv("SN60K_CTL_INICIAL", 58.0))
ATL_INICIAL = float(os.getenv("SN60K_ATL_INICIAL", 61.0))

BANDAS = {"Z1": (0.65, 0.80), "Z2": (0.80, 0.89), "Z3": (0.89, 0.95),
          "Z4": (0.95, 1.00), "Z5": (1.00, 1.06)}
HR_BANDAS = {"Z1": (50, 60), "Z2": (60, 70), "Z3": (70, 80), "Z4": (80, 90), "Z5": (90, 100)}

# Intensidades relativas de cada zona. No dependen del umbral absoluto: las
# sesiones se escriben por zona y el umbral solo cambia los ritmos mostrados.
IF_Z1 = 0.701
IF_Z2 = 0.834
IF_TRAIL = 0.80
IF_B2B = 0.78
IF_CUESTAS = 0.95
IF_UMBRAL = 0.988
IF_TEMPO = 0.913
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
