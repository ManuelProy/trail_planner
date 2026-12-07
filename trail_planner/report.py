"""Informe HTML autocontenido: graficas CTL/ATL/TSB, tablas y bibliografia."""

import html
from datetime import date

from trail_planner.analysis import (
    alertas,
    fmt as _f,
    resumen_forma,
    tsb as _tsb,
)

CATEGORIAS = [
    "Carga y fatiga",
    "Durabilidad",
    "Entrenamiento de resistencia",
    "Fuerza",
    "Trail y ultra",
    "Vídeos",
]

REFERENCIAS = [
    # --- Carga y fatiga -----------------------------------------------------
    {
        "categoria": "Carga y fatiga",
        "tipo": "Artículo",
        "titulo": "A systems model of training for athletic performance",
        "autores": "Banister, Calvert, Savage & Bach",
        "anyo": "1975",
        "descripcion": "El modelo original fitness-fatiga en el que se basan CTL, ATL y TSB. "
                       "La carga de entrenamiento produce una respuesta lenta (fitness) y otra rápida (fatiga).",
        "url": "https://athletica.ai/methodology-banister-training-load",
    },
    {
        "categoria": "Carga y fatiga",
        "tipo": "Artículo",
        "titulo": "Modeling human performance in running",
        "autores": "Morton, Fitz-Clarke & Banister",
        "anyo": "1990",
        "descripcion": "Aplicación del modelo al running: cómo la carga aguda y la crónica predicen "
                       "el rendimiento y cómo planificar el taper.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/2246166/",
    },
    {
        "categoria": "Carga y fatiga",
        "tipo": "Revisión",
        "titulo": "The training-injury prevention paradox: should athletes be training smarter and harder?",
        "autores": "Gabbett",
        "anyo": "2016",
        "descripcion": "Las cargas altas bien progresadas pueden proteger; el problema son los picos "
                       "rápidos y las progresiones sin base. Base del debate sobre carga aguda/crónica.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/26758673/",
    },
    {
        "categoria": "Carga y fatiga",
        "tipo": "Artículo",
        "titulo": "What role do chronic workloads play in the acute to chronic workload ratio? "
                  "Time to dismiss ACWR and its underlying theory",
        "autores": "Impellizzeri, Woodcock, Coutts, Fanchini, McCall & Vigotsky",
        "anyo": "2020",
        "descripcion": "Crítica metodológica al ACWR: sirve para recordar que un ratio no es una ley "
                       "y que hay que mirar la tendencia, no un número aislado.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/33332011/",
    },
    # --- Durabilidad --------------------------------------------------------
    {
        "categoria": "Durabilidad",
        "tipo": "Revisión",
        "titulo": "The importance of 'durability' in the physiological profiling of endurance athletes",
        "autores": "Maunder, Seiler, Mildenhall, Kilding & Plews",
        "anyo": "2021",
        "descripcion": "Define la durabilidad como el cuarto pilar del rendimiento, junto a VO2max, "
                       "umbral y economía: cuánto y cuándo se deterioran tus parámetros en esfuerzos largos.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/33886100/",
    },
    {
        "categoria": "Durabilidad",
        "tipo": "Artículo",
        "titulo": "Durability as an index of endurance exercise performance: Methodological considerations",
        "autores": "Hunter, Maunder, Jones, Gallo & Muniz-Pumares",
        "anyo": "2025",
        "descripcion": "Cómo medir la durabilidad (decoupling, pérdida de umbral, economía) y qué "
                       "cuidar para no confundir fatiga con falta de datos.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12576026/",
    },
    {
        "categoria": "Durabilidad",
        "tipo": "Revisión",
        "titulo": "Can neuromuscular fatigue explain running strategies and performance in "
                  "ultra-marathons? The flush model",
        "autores": "Millet",
        "anyo": "2011",
        "descripcion": "Modelo de fatiga neuromuscular en ultras: por qué el ritmo se cae al final "
                       "y por qué no basta con llegar con buen VO2max.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/21615190/",
    },
    # --- Entrenamiento de resistencia --------------------------------------
    {
        "categoria": "Entrenamiento de resistencia",
        "tipo": "Revisión",
        "titulo": "What is best practice for training intensity and duration distribution in "
                  "endurance athletes?",
        "autores": "Seiler",
        "anyo": "2010",
        "descripcion": "La base del 80/20: mucho volumen fácil, poco volumen muy duro y casi nada "
                       "en la zona media. El artículo que ordenó el debate de la distribución de intensidad.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/20861519/",
    },
    {
        "categoria": "Entrenamiento de resistencia",
        "tipo": "Artículo",
        "titulo": "Intervals, thresholds, and long slow distance: the role of intensity and "
                  "duration in endurance training",
        "autores": "Seiler & Tønnessen",
        "anyo": "2009",
        "descripcion": "Revisión práctica de intervalos, umbral y LSD, con ejemplos reales de "
                       "atletas de élite y de cómo manipular la intensidad.",
        "url": "https://sportsci.org/2009/ss.htm",
    },
    {
        "categoria": "Entrenamiento de resistencia",
        "tipo": "Artículo",
        "titulo": "Polarized training has greater impact on key endurance variables than threshold, "
                  "high intensity, or high volume training",
        "autores": "Stöggl & Sperlich",
        "anyo": "2014",
        "descripcion": "Comparación experimental de cuatro distribuciones de intensidad. El "
                       "polarizado mejoró más variables clave que el umbral o el volumen alto.",
        "url": "https://doi.org/10.3389/fphys.2014.00033",
    },
    # --- Fuerza -------------------------------------------------------------
    {
        "categoria": "Fuerza",
        "tipo": "Revisión",
        "titulo": "Optimizing strength training for running and cycling endurance performance: A review",
        "autores": "Rønnestad & Mujika",
        "anyo": "2014",
        "descripcion": "Fuerza pesada y explosiva para mejorar economía, umbral y rendimiento. "
                       "La referencia clásica para combinar fuerza y resistencia.",
        "url": "https://onlinelibrary.wiley.com/doi/10.1111/sms.12104",
    },
    {
        "categoria": "Fuerza",
        "tipo": "Revisión sistemática",
        "titulo": "The effect of strength training on performance in endurance athletes",
        "autores": "Beattie, Kenny, Lyons & Carson",
        "anyo": "2014",
        "descripcion": "La fuerza mejora economía, potencia y tiempo de prueba en atletas de "
                       "resistencia entrenados. Qué ejercicios y cargas tienen más transferencia.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/24532151/",
    },
    {
        "categoria": "Fuerza",
        "tipo": "Revisión sistemática",
        "titulo": "Effects of strength training on the physiological determinants of middle- and "
                  "long-distance running performance",
        "autores": "Blagrove, Howatson & Hayes",
        "anyo": "2018",
        "descripcion": "2-3 sesiones de fuerza por semana mejoran economía de carrera (2-8%) sin "
                       "empeorar la composición corporal. Guía práctica para corredores.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5889786/",
    },
    {
        "categoria": "Fuerza",
        "tipo": "Meta-análisis",
        "titulo": "Strength training for middle- and long-distance performance: A meta-analysis",
        "autores": "Berryman, Mujika, Arvisais, Roubeix, Binet & Bosquet",
        "anyo": "2018",
        "descripcion": "Síntesis cuantitativa del efecto de la fuerza en el rendimiento de fondo: "
                       "tamaño del efecto y límites de la evidencia.",
        "url": "https://doi.org/10.1123/ijspp.2017-0032",
    },
    # --- Trail y ultra ------------------------------------------------------
    {
        "categoria": "Trail y ultra",
        "tipo": "Revisión",
        "titulo": "Physiology and pathophysiology in ultra-marathon running",
        "autores": "Knechtle & Nikolaidis",
        "anyo": "2018",
        "descripcion": "Qué pasa en el cuerpo en un ultra: fatiga, daño muscular, hidratación, "
                       "riñón y salud. Útil para no confundir rendimiento con resistencia al daño.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5992463/",
    },
    {
        "categoria": "Trail y ultra",
        "tipo": "Artículo",
        "titulo": "Sacrificing economy to improve running performance—A reality in the ultramarathon?",
        "autores": "Millet, Hoffman & Morin",
        "anyo": "2012",
        "descripcion": "En ultras, la economía de carrera cambia y no siempre ganar eficiencia es "
                       "la prioridad. Introduce el papel de la durabilidad y la estrategia.",
        "url": "https://doi.org/10.1152/japplphysiol.00016.2012",
    },
    {
        "categoria": "Trail y ultra",
        "tipo": "Libro",
        "titulo": "Training Essentials for Ultrarunning",
        "autores": "Jason Koop",
        "anyo": "2021",
        "descripcion": "Referencia práctica de planificación y entrenamiento para trail y ultra, "
                       "con capítulos sobre carga, intensidad y especificidad.",
        "url": "https://www.jasonkoop.com/",
    },
]

VIDEOS = [
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "Durability in endurance sports with Ed Maunder, PhD and Stephen Seiler, PhD",
        "autores": "Scientific Triathlon · EP#295",
        "anyo": "2021",
        "descripcion": "Qué es la durabilidad, cómo se mide y cómo se entrena. La conversación de "
                       "referencia para entender el concepto.",
        "url": "https://www.youtube.com/watch?v=mqQEfngPoRI",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "Durability in Ultrarunning with Ed Maunder PhD",
        "autores": "Koopcast · EP#160",
        "anyo": "2021",
        "descripcion": "Durabilidad aplicada al ultra: decoupling, fatiga y cómo estructurar las "
                       "tiradas largas para entrenarla.",
        "url": "https://www.youtube.com/watch?v=JvVXrTSBVqc",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "Most of Your Training Should Be EASY! Polarized Training With Dr. Stephen Seiler",
        "autores": "Dylan Johnson",
        "anyo": "2021",
        "descripcion": "Explicación práctica del 80/20 y de los errores típicos de intensidad.",
        "url": "https://www.youtube.com/watch?v=Ju3McjlSoAg",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "Polarized Training 101: Dr. Stephen Seiler's Deep Dive into 80/20 Endurance Training",
        "autores": "Fast Talk Laboratories",
        "anyo": "2021",
        "descripcion": "Las tres zonas fisiológicas y por qué el 80/20 funciona en deportes de "
                       "resistencia.",
        "url": "https://www.youtube.com/watch?v=bxEaAbcO64s",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "STEPHEN SEILER: Claves para Entrenar como un PROFESIONAL",
        "autores": "YouTube (español)",
        "anyo": "2023",
        "descripcion": "Resumen en español del modelo polarizado y de la pirámide de Seiler.",
        "url": "https://www.youtube.com/watch?v=lVP0oxmT5Kw",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "Kiroleskola | VI. Rendimiento deportivo 2019 | Stephen Seiler",
        "autores": "Kiroleskola (español)",
        "anyo": "2019",
        "descripcion": "Conferencia de Seiler con traducción simultánea al castellano: historia y "
                       "futuro del entrenamiento polarizado.",
        "url": "https://www.youtube.com/watch?v=k5nHybbqQ2I",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "Fitness - The MASTERCLASS - TSS, CTL, ATL, TSB and Performance Management Charts EXPLAINED!",
        "autores": "YouTube",
        "anyo": "2021",
        "descripcion": "Cómo leer el PMC y usar CTL/ATL/TSB sin mitos.",
        "url": "https://www.youtube.com/watch?v=erRufY93050",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "TrainingPeaks For Dummies // CTL ATL TSB??",
        "autores": "YouTube",
        "anyo": "2021",
        "descripcion": "Explicación sencilla de las métricas de TrainingPeaks.",
        "url": "https://www.youtube.com/watch?v=tlKqeQtxoEU",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "T4ll Podcast: TrainingPeaks Metrics CTL, ATL and TSB",
        "autores": "YouTube (español)",
        "anyo": "2023",
        "descripcion": "CTL, ATL y TSB explicados en español, con interpretación práctica.",
        "url": "https://www.youtube.com/watch?v=v2sd4L0q5U4",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "BEST Exercises for Runners (Strength Training | Plyometrics | Power Exercises)",
        "autores": "E3 Rehab",
        "anyo": "2023",
        "descripcion": "Ejercicios de fuerza y pliometría basados en las demandas musculares de la carrera.",
        "url": "https://www.youtube.com/watch?v=GcZJhNi2yOM",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "Training Running Economy: How to Drive Up Efficiency",
        "autores": "Strength Running",
        "anyo": "2023",
        "descripcion": "Cómo mejorar la economía de carrera con fuerza, pliometría y cuestas.",
        "url": "https://www.youtube.com/watch?v=Bf16o6vu-Qs",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "Does Strength Training Improve Running Performance?",
        "autores": "YouTube",
        "anyo": "2024",
        "descripcion": "Revisión de un estudio reciente sobre fuerza y rendimiento en corredores.",
        "url": "https://www.youtube.com/watch?v=CHNWbUsE7NY",
    },
    {
        "categoria": "Vídeos",
        "tipo": "Vídeo",
        "titulo": "Training Essentials for Ultrarunning 2nd Edition - Chapter 1 | Koopcast Episode 109",
        "autores": "Koopcast",
        "anyo": "2021",
        "descripcion": "Qué ha cambiado en el entrenamiento de ultra y cómo aplicarlo.",
        "url": "https://www.youtube.com/watch?v=CJtGnC2qm_E",
    },
]


def _esc(value) -> str:
    return html.escape(str(value), quote=True)


def _x(i: int, n: int, left: float, right: float) -> float:
    return left + (right - left) * (i / max(n - 1, 1))


def _y(value: float, vmin: float, vmax: float, top: float, bottom: float) -> float:
    if vmax <= vmin:
        return (top + bottom) / 2
    return bottom - (value - vmin) / (vmax - vmin) * (bottom - top)


def _poly(points: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def _ticks(vmin: float, vmax: float, n: int = 4) -> list[float]:
    return [vmin + (vmax - vmin) * i / n for i in range(n + 1)]


def _sleep(secs) -> str:
    return "-" if secs is None else f"{secs / 3600:.1f}h"


def svg_pmc(rows: list[dict], width: int = 960, height: int = 470) -> str:
    data = [r for r in rows if r.get("ctl") is not None and r.get("atl") is not None]
    if len(data) < 2:
        return '<p class="muted">No hay suficientes datos de CTL/ATL para dibujar el modelo.</p>'

    n = len(data)
    left, right = 58, 92
    top, bottom = 30, 34
    gap = 30
    h1, h2 = 240, 110
    max_load = max(max(r["ctl"], r["atl"]) for r in data) * 1.12 or 10
    tsbs = [r["ctl"] - r["atl"] for r in data]
    min_tsb = min(min(tsbs), -30) - 6
    max_tsb = max(max(tsbs), 25) + 6
    xs = [_x(i, n, left, width - right) for i in range(n)]
    ctl = [(xs[i], _y(r["ctl"], 0, max_load, top, top + h1)) for i, r in enumerate(data)]
    atl = [(xs[i], _y(r["atl"], 0, max_load, top, top + h1)) for i, r in enumerate(data)]
    tsb_top = top + h1 + gap
    tsb_pts = [(xs[i], _y(tsbs[i], min_tsb, max_tsb, tsb_top, tsb_top + h2)) for i in range(n)]

    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" '
             f'aria-label="Modelo carga-fatiga CTL ATL TSB">']
    parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>')

    for v in _ticks(0, max_load, 4):
        y = _y(v, 0, max_load, top, top + h1)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" '
                     f'stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" '
                     f'font-size="11" fill="#64748b">{v:.0f}</text>')

    zonas = [
        (min_tsb, -30, "#fee2e2"),
        (-30, -10, "#fef3c7"),
        (-10, 5, "#dcfce7"),
        (5, 15, "#dbeafe"),
        (15, max_tsb, "#f1f5f9"),
    ]
    for lo, hi, color in zonas:
        y1 = _y(hi, min_tsb, max_tsb, tsb_top, tsb_top + h2)
        y2 = _y(lo, min_tsb, max_tsb, tsb_top, tsb_top + h2)
        parts.append(f'<rect x="{left}" y="{min(y1, y2):.1f}" '
                     f'width="{width - left - right}" height="{abs(y2 - y1):.1f}" fill="{color}"/>')

    for v in (-30, -10, 0, 5, 15):
        if min_tsb <= v <= max_tsb:
            y = _y(v, min_tsb, max_tsb, tsb_top, tsb_top + h2)
            dash = "4 4" if v == 0 else "0"
            parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" '
                         f'stroke="#94a3b8" stroke-width="1" stroke-dasharray="{dash}"/>')
            parts.append(f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" '
                         f'font-size="11" fill="#64748b">{v:+d}</text>')

    for lo, hi, label in (
        (min_tsb, -30, "riesgo"),
        (-30, -10, "sobrecarga"),
        (-10, 5, "optimo"),
        (5, 15, "fresco"),
    ):
        y = _y((lo + hi) / 2, min_tsb, max_tsb, tsb_top, tsb_top + h2)
        parts.append(f'<text x="{width - right + 8}" y="{y + 4:.1f}" '
                     f'font-size="10" fill="#475569">{label}</text>')

    step = max(1, n // 6)
    for i in range(0, n, step):
        parts.append(f'<text x="{xs[i]:.1f}" y="{tsb_top + h2 + 20}" text-anchor="middle" '
                     f'font-size="10" fill="#64748b">{_esc(str(data[i]["id"])[5:10])}</text>')

    parts.append(f'<text x="{left}" y="{top - 10}" font-size="12" font-weight="600" '
                 f'fill="#334155">CTL / ATL</text>')
    parts.append(f'<text x="{left}" y="{tsb_top - 8}" font-size="12" font-weight="600" '
                 f'fill="#334155">TSB (forma)</text>')

    parts.append(f'<polyline points="{_poly(ctl)}" fill="none" stroke="#2563eb" '
                 f'stroke-width="2.2" stroke-linejoin="round"/>')
    parts.append(f'<polyline points="{_poly(atl)}" fill="none" stroke="#f97316" '
                 f'stroke-width="2.2" stroke-linejoin="round"/>')
    parts.append(f'<polyline points="{_poly(tsb_pts)}" fill="none" stroke="#16a34a" '
                 f'stroke-width="2.2" stroke-linejoin="round"/>')

    lx = width - right - 250
    for i, (color, label) in enumerate((("#2563eb", "CTL"), ("#f97316", "ATL"),
                                        ("#16a34a", "TSB"))):
        x = lx + i * 80
        parts.append(f'<line x1="{x}" y1="{top - 14}" x2="{x + 18}" y2="{top - 14}" '
                     f'stroke="{color}" stroke-width="3"/>')
        parts.append(f'<text x="{x + 23}" y="{top - 10}" font-size="11" fill="#334155">{label}</text>')

    for i in range(0, n, max(1, n // 12)):
        r = data[i]
        t = _tsb(r)
        parts.append(f'<circle cx="{xs[i]:.1f}" cy="{ctl[i][1]:.1f}" r="2.5" fill="#2563eb">'
                     f'<title>{_esc(r["id"])} · CTL {r["ctl"]:.1f} · ATL {r["atl"]:.1f} · '
                     f'TSB {t:+.1f}</title></circle>')

    parts.append("</svg>")
    return "".join(parts)


def svg_weekly(weeks: list[dict], width: int = 960, height: int = 250) -> str:
    if not weeks:
        return '<p class="muted">No hay semanas para dibujar.</p>'

    n = len(weeks)
    left, right, top, bottom = 58, 74, 24, 42
    max_load = max(w["load"] for w in weeks) * 1.15 or 10
    inner_w = width - left - right
    slot = inner_w / n
    bar_w = slot * 0.62

    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Carga semanal">']
    parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>')

    for v in _ticks(0, max_load, 4):
        y = _y(v, 0, max_load, top, height - bottom)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" '
                     f'stroke="#e2e8f0"/>')
        parts.append(f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" '
                     f'font-size="11" fill="#64748b">{v:.0f}</text>')

    for i, w in enumerate(weeks):
        x = left + (i + 0.5) * slot
        h = (w["load"] / max_load) * (height - top - bottom)
        y = height - bottom - h
        color = "#93c5fd" if i == n - 1 else "#2563eb"
        parts.append(f'<rect x="{x - bar_w / 2:.1f}" y="{y:.1f}" width="{bar_w:.1f}" '
                     f'height="{h:.1f}" rx="3" fill="{color}">'
                     f'<title>Semana {w["monday"].strftime("%d/%m")}-'
                     f'{w["sunday"].strftime("%d/%m")}: {w["load"]:.0f}</title></rect>')
        if i % 2 == 0 or i == n - 1:
            parts.append(f'<text x="{x:.1f}" y="{height - bottom + 16}" text-anchor="middle" '
                         f'font-size="10" fill="#64748b">{w["monday"].strftime("%d/%m")}</text>')

    pts = []
    for i in range(n):
        start = max(0, i - 3)
        avg = sum(w["load"] for w in weeks[start:i + 1]) / (i - start + 1)
        pts.append((left + (i + 0.5) * slot, _y(avg, 0, max_load, top, height - bottom)))
    parts.append(f'<polyline points="{_poly(pts)}" fill="none" stroke="#f97316" '
                 f'stroke-width="2" stroke-dasharray="5 4"/>')

    parts.append(f'<text x="{left}" y="{top - 8}" font-size="12" font-weight="600" '
                 f'fill="#334155">Carga semanal</text>')
    parts.append(f'<text x="{width - right}" y="{top - 8}" text-anchor="end" '
                 f'font-size="10" fill="#64748b">naranja = media movil 4 semanas</text>')
    parts.append("</svg>")
    return "".join(parts)


def _tabla_semanal(weeks: list[dict]) -> str:
    filas = []
    for w in weeks:
        filas.append(
            "<tr>"
            f"<td>{w['monday'].strftime('%d/%m')}–{w['sunday'].strftime('%d/%m')}</td>"
            f"<td>{w['days']}</td><td>{w['load']:.0f}</td>"
            f"<td>{_f(w['ctl'], '.1f')}</td><td>{_f(w['atl'], '.1f')}</td>"
            f"<td>{_f(w['tsb'], '+.1f')}</td><td>{_f(w['ramp'], '+.1f')}</td>"
            f"<td>{_f(w['rhr'], '.0f')}</td><td>{_sleep(w['sleep'])}</td>"
            "</tr>"
        )
    return (
        "<table><thead><tr><th>Semana</th><th>Días</th><th>Carga</th><th>CTL</th>"
        "<th>ATL</th><th>TSB</th><th>Ramp</th><th>RHR</th><th>Sueño</th></tr></thead>"
        "<tbody>" + "".join(filas) + "</tbody></table>"
    )


def _tabla_diaria(rows: list[dict], last: int = 28) -> str:
    filas = []
    for r in rows[-last:]:
        filas.append(
            "<tr>"
            f"<td>{_esc(str(r['id'])[:10])}</td>"
            f"<td>{_f(r.get('ctlLoad') or r.get('atlLoad'), '.0f')}</td>"
            f"<td>{_f(r.get('ctl'), '.1f')}</td><td>{_f(r.get('atl'), '.1f')}</td>"
            f"<td>{_f(_tsb(r), '+.1f')}</td><td>{_f(r.get('restingHR'), '.0f')}</td>"
            f"<td>{_sleep(r.get('sleepSecs'))}</td>"
            f"<td>{_f(r.get('fatigue'), '.0f')}</td><td>{_f(r.get('soreness'), '.0f')}</td>"
            "</tr>"
        )
    return (
        "<table><thead><tr><th>Fecha</th><th>Carga</th><th>CTL</th><th>ATL</th><th>TSB</th>"
        "<th>RHR</th><th>Sueño</th><th>Fatiga</th><th>Dolor</th></tr></thead>"
        "<tbody>" + "".join(filas) + "</tbody></table>"
    )


def _bibliografia_html() -> str:
    bloques = []
    for categoria in CATEGORIAS:
        refs = [r for r in REFERENCIAS + VIDEOS if r["categoria"] == categoria]
        if not refs:
            continue
        items = []
        for r in refs:
            items.append(
                '<article class="ref">'
                f'<span class="badge">{_esc(r["tipo"])}</span>'
                f'<h4><a href="{_esc(r["url"])}" target="_blank" rel="noopener">'
                f'{_esc(r["titulo"])}</a></h4>'
                f'<p class="meta">{_esc(r["autores"])} · {_esc(r["anyo"])}</p>'
                f'<p>{_esc(r["descripcion"])}</p>'
                "</article>"
            )
        bloques.append(
            f'<h3>{_esc(categoria)}</h3>' + "".join(items)
        )
    return "".join(bloques)


CSS = """
:root{--bg:#f8fafc;--card:#fff;--ink:#0f172a;--muted:#64748b;--line:#e2e8f0;
--blue:#2563eb;--orange:#f97316;--green:#16a34a}
*{box-sizing:border-box}
body{margin:0;font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
background:var(--bg);color:var(--ink);line-height:1.55}
.wrap{max-width:1100px;margin:0 auto;padding:32px 20px 64px}
header{margin-bottom:18px}
h1{font-size:1.8rem;margin:0 0 4px}
h2{font-size:1.15rem;margin:0 0 10px}
h3{font-size:1rem;margin:22px 0 6px;color:#334155}
.sub{color:var(--muted);font-size:.92rem;margin:0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;
padding:20px 22px;margin:18px 0;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}
.metric{background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.metric .k{font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.metric .v{font-size:1.35rem;font-weight:700}
.metric .s{font-size:.8rem;color:var(--muted)}
.reco{margin-top:14px;padding:12px 14px;border-left:4px solid var(--green);
background:#f0fdf4;border-radius:8px;font-size:.95rem}
.alerts{border-left:4px solid #f59e0b;background:#fffbeb;padding:12px 16px;border-radius:8px}
.alerts ul{margin:6px 0 0;padding-left:18px}
table{width:100%;border-collapse:collapse;font-size:.88rem}
th,td{padding:7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}
thead th{color:var(--muted);font-weight:600;font-size:.74rem;text-transform:uppercase;
letter-spacing:.04em}
.chart{overflow-x:auto}
.chart svg{width:100%;height:auto;display:block}
.muted{color:var(--muted)}
.note{font-size:.85rem;color:var(--muted)}
.ref{border-top:1px solid var(--line);padding:14px 0}
.ref:first-of-type{border-top:0}
.ref h4{margin:6px 0 2px;font-size:1rem;line-height:1.35}
.ref a{color:var(--ink);text-decoration:none;border-bottom:1px solid #cbd5e1}
.ref a:hover{border-color:var(--blue);color:var(--blue)}
.ref .meta{color:var(--muted);font-size:.8rem;margin:0 0 4px}
.ref p{margin:0;font-size:.92rem}
.badge{display:inline-block;font-size:.68rem;font-weight:700;letter-spacing:.04em;
text-transform:uppercase;padding:2px 7px;border-radius:999px;background:#eef2ff;color:#3730a3}
footer{color:var(--muted);font-size:.82rem;margin-top:28px}
@media print{body{background:#fff}.card{box-shadow:none;break-inside:avoid}}
"""


def html_report(rows: list[dict], weeks: list[dict]) -> str:
    a = resumen_forma(rows, weeks)
    avisos = alertas(rows, weeks)
    inicio = _esc(str(rows[0]["id"])[:10]) if rows else "-"
    fin = _esc(str(rows[-1]["id"])[:10]) if rows else "-"
    generado = date.today().isoformat()
    carga_ultima = f"{a['ultima']['load']:.0f}" if a["ultima"] else "-"

    avisos_html = ""
    if avisos:
        avisos_html = (
            '<section class="card alerts"><h2>Avisos</h2><ul>'
            + "".join(f"<li>{_esc(x)}</li>" for x in avisos)
            + "</ul></section>"
        )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SN60K · Informe de carga y forma</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>SN60K · Informe de carga y forma</h1>
  <p class="sub">Datos de Intervals.icu del {inicio} al {fin} · generado el {generado}</p>
</header>

<section class="card">
  <h2>Análisis de forma actual</h2>
  <div class="grid">
    <div class="metric"><div class="k">Estado</div><div class="v">{_esc(a["estado"])}</div>
      <div class="s">TSB {_f(a["tsb"], "+.1f")}</div></div>
    <div class="metric"><div class="k">CTL · crónica 42 d</div><div class="v">{_f(a["ctl"], ".1f")}</div>
      <div class="s">{_f(a["ctl_28"], "+.1f")} en 28 d · {_esc(a["tendencia_ctl"])}</div></div>
    <div class="metric"><div class="k">ATL · aguda 7 d</div><div class="v">{_f(a["atl"], ".1f")}</div>
      <div class="s">{_f(a["atl_7"], "+.1f")} en 7 d · {_esc(a["tendencia_atl"])}</div></div>
    <div class="metric"><div class="k">Carga reciente</div>
      <div class="v">{carga_ultima}</div>
      <div class="s">media 4 sem {_f(a["media4"], ".0f")} · {_esc(a["tendencia_carga"])}</div></div>
  </div>
  <div class="reco"><strong>Recomendación:</strong> {_esc(a["recomendacion"])}</div>
</section>

<section class="card">
  <h2>Modelo carga-fatiga (CTL / ATL / TSB)</h2>
  <p class="note">CTL es la carga crónica (42 días), ATL la aguda (7 días) y TSB la diferencia
  (forma). La banda verde del panel inferior es el rango -10 a +5, donde se entrena de forma
  productiva. Por debajo de -30 hay riesgo alto; por encima de +25, riesgo de desentrenar.</p>
  <div class="chart">{svg_pmc(rows)}</div>
</section>

<section class="card">
  <h2>Carga semanal</h2>
  <p class="note">La barra clara es la semana en curso. La línea naranja es la media móvil de
  4 semanas: sirve para ver la tendencia sin que un pico aislado engañe.</p>
  <div class="chart">{svg_weekly(weeks)}</div>
</section>

<section class="card">
  <h2>Resumen semanal</h2>
  <div class="chart">{_tabla_semanal(weeks)}</div>
</section>

<section class="card">
  <h2>Últimos 28 días</h2>
  <div class="chart">{_tabla_diaria(rows)}</div>
</section>

{avisos_html}

<section class="card">
  <h2>Bibliografía y recursos</h2>
  <p class="note">Papers y vídeos seleccionados sobre carga, durabilidad, resistencia, fuerza
  y trail. Los enlaces abren en una pestaña nueva. No es una lista exhaustiva: es una puerta
  de entrada con las referencias que más se usan en la práctica.</p>
  {_bibliografia_html()}
</section>

<footer>
  Generado por <code>python3 -m trail_planner.monitor --html</code>. Los datos vienen de Intervals.icu y dependen de
  tus umbrales y del modelo de carga configurado. Esto no es consejo médico: si aparecen
  síntomas de sobrecarga, consulta con un profesional.
</footer>
</div>
</body>
</html>
"""


def write_report(rows: list[dict], weeks: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(html_report(rows, weeks))
