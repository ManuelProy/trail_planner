"""Formato de ritmos y tiempos."""


def fmt_pace(sec: float) -> str:
    sec = int(round(sec))
    return f"{sec // 60}:{sec % 60:02d}"


def avg_if(segs: list[tuple[float, float]]) -> float:
    total = sum(m for m, _ in segs)
    return (sum(m * i * i for m, i in segs) / total) ** 0.5


def fmt_time(sec: float) -> str:
    sec = int(round(sec))
    h, rest = divmod(sec, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
