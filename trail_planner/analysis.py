"""Agregados y lectura de la carga: CTL, ATL, TSB y tendencias."""

from collections import defaultdict
from datetime import date, datetime, timedelta


def fecha(row: dict) -> date:
    return datetime.fromisoformat(str(row["id"])[:10]).date()


def fmt(value, spec: str) -> str:
    return "-" if value is None else format(value, spec)


def media(values: list) -> float | None:
    vals = [v for v in values if v is not None]
    return sum(vals) / len(vals) if vals else None


def tsb(row: dict) -> float | None:
    if row.get("ctl") is None or row.get("atl") is None:
        return None
    return row["ctl"] - row["atl"]


def carga(row: dict) -> float:
    for campo in ("ctlLoad", "atlLoad"):
        if row.get(campo):
            return float(row[campo])
    return 0.0


def estado_tsb(value: float | None) -> str:
    if value is None:
        return "-"
    if value > 25:
        return "transicion (riesgo de desentrenar si se mantiene)"
    if value >= 15:
        return "fresco (listo para competir o taper)"
    if value >= 5:
        return "zona gris (frescura moderada)"
    if value >= -10:
        return "entrenamiento optimo"
    if value >= -30:
        return "sobreentrenamiento funcional (vigila recuperacion)"
    return "riesgo alto (lesion o enfermedad)"


def estado_ramp(ramp: float | None) -> str:
    if ramp is None:
        return "-"
    if ramp < 3:
        return "mantenimiento o desentrenamiento"
    if ramp <= 5:
        return "construccion conservadora"
    if ramp <= 7:
        return "construccion agresiva (vigilar)"
    return "riesgo alto"


def weekly(rows: list[dict]) -> list[dict]:
    weeks: dict[date, list[dict]] = defaultdict(list)
    for r in rows:
        d = fecha(r)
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
            "load": sum(carga(r) for r in rs),
            "ctl": ctl,
            "atl": atl,
            "tsb": None if ctl is None or atl is None else ctl - atl,
            "ramp": None if ctl is None or prev_ctl is None else ctl - prev_ctl,
            "rhr": media([r.get("restingHR") for r in rs]),
            "sleep": media([r.get("sleepSecs") for r in rs]),
        })
        if ctl is not None:
            prev_ctl = ctl
    return out


def delta(rows: list[dict], days: int, field: str) -> float | None:
    if not rows:
        return None
    last = rows[-1]
    target = fecha(last) - timedelta(days=days)
    prev = None
    for r in rows:
        if fecha(r) <= target:
            prev = r
        else:
            break
    if prev is None or prev.get(field) is None or last.get(field) is None:
        return None
    return last[field] - prev[field]


def tendencia_ctl(value: float | None) -> str:
    if value is None:
        return "sin datos"
    if value > 1.5:
        return "construyendo"
    if value < -1.5:
        return "descargando"
    return "mantenimiento"


def tendencia_atl(value: float | None) -> str:
    if value is None:
        return "sin datos"
    if value > 3:
        return "al alza"
    if value < -3:
        return "bajando"
    return "estable"


def semanas_completas(weeks: list[dict]) -> list[dict]:
    hoy = date.today()
    completas = [w for w in weeks if w["sunday"] < hoy]
    return completas or weeks


def tendencia_carga(weeks: list[dict]) -> str:
    completas = semanas_completas(weeks)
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


def alertas(rows: list[dict], weeks: list[dict]) -> list[str]:
    if not rows:
        return []
    last = rows[-1]
    ctl, atl, value = last.get("ctl"), last.get("atl"), tsb(last)
    out = []

    if value is not None and value < -30:
        out.append(f"TSB {value:+.0f}: fatiga acumulada alta. Baja carga o descansa.")
    if value is not None and value > 25:
        out.append(f"TSB {value:+.0f}: transicion; si se mantiene, riesgo de perder forma.")
    ramp = last.get("rampRate")
    if ramp is not None and ramp > 7:
        out.append(f"Ramp rate {ramp:+.1f}: subida semanal de riesgo alto.")
    elif ramp is not None and ramp >= 5:
        out.append(f"Ramp rate {ramp:+.1f}: construccion agresiva; vigila la recuperacion.")
    if ctl and atl and atl / ctl > 1.3:
        out.append(f"ATL/CTL {atl / ctl:.2f}: fatiga aguda muy por encima de la cronica.")

    rhr = media([r.get("restingHR") for r in rows[-28:]])
    if last.get("restingHR") is not None and rhr and last["restingHR"] > rhr + 5:
        out.append(f"FC en reposo {last['restingHR']:.0f} vs media 28 d {rhr:.0f}: "
                   "posible fatiga o enfermedad.")

    sueno = media([r.get("sleepSecs") for r in rows[-14:]])
    if sueno is not None and sueno < 7 * 3600:
        out.append(f"Sueño medio {sueno / 3600:.1f} h: por debajo de 7 h.")

    if weeks and weeks[-1]["ramp"] is not None and weeks[-1]["ramp"] < -8:
        out.append(f"CTL cae {weeks[-1]['ramp']:+.1f} esta semana: descarga fuerte.")
    return out


def resumen_forma(rows: list[dict], weeks: list[dict]) -> dict:
    last = rows[-1]
    ctl, atl, value = last.get("ctl"), last.get("atl"), tsb(last)
    ctl_28 = delta(rows, 28, "ctl")
    atl_7 = delta(rows, 7, "atl")
    ratio = atl / ctl if ctl and atl else None
    completas = semanas_completas(weeks)
    ultima = completas[-1] if completas else None
    media4 = media([w["load"] for w in completas[-4:]]) if completas else None

    if value is None:
        reco = "Faltan datos para calcular la forma."
    elif value < -30:
        reco = "Reduce carga y prioriza recuperacion."
    elif value < -10:
        reco = ("Sobrecarga funcional: mantén la carga si el plan lo pide, "
                "pero vigila sueno, FC en reposo y molestias.")
    elif value < 5:
        reco = "Zona optima: puedes entrenar y construir carga de forma progresiva."
    elif value < 15:
        reco = "Frescura moderada: buen momento para calidad o un test."
    elif value < 25:
        reco = "Muy fresco: valido para taper o carrera."
    else:
        reco = "Transicion: si se mantiene, añade carga para no perder forma."

    return {
        "ctl": ctl,
        "atl": atl,
        "tsb": value,
        "estado": estado_tsb(value),
        "ctl_28": ctl_28,
        "atl_7": atl_7,
        "ratio": ratio,
        "tendencia_ctl": tendencia_ctl(ctl_28),
        "tendencia_atl": tendencia_atl(atl_7),
        "ultima": ultima,
        "media4": media4,
        "tendencia_carga": tendencia_carga(weeks),
        "recomendacion": reco,
    }
