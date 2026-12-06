"""Tests sin red: plan, carga y sintaxis de los workouts."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from trail_planner.config import UMBRAL  # noqa: E402
from trail_planner.load import lint, project  # noqa: E402
from trail_planner.plan import build  # noqa: E402


def test_numero_de_eventos():
    assert len(build()) == 106


def test_cada_evento_lleva_carga_y_duracion():
    for ev in build():
        assert ev["moving_time"] > 0, ev["name"]
        assert ev["load_target"] > 0, ev["name"]
        assert ev["external_id"].startswith("sn60k:"), ev["name"]


def test_sintaxis_parseable_por_intervals():
    assert lint(build()) == []


def test_carreras_bien_categorizadas():
    races = [e for e in build() if e["category"].startswith("RACE")]
    assert {e["category"] for e in races} == {"RACE_A", "RACE_B"}
    for ev in build():
        if ev["category"] != "WORKOUT":
            assert "sub_type" not in ev, ev["name"]


def test_proyeccion_de_18_semanas():
    rows, tsb_before = project(build())
    assert len(rows) == 18
    assert rows[-1]["load"] > 0
    assert tsb_before, "la proyeccion debe devolver TSB por fecha"


def test_umbral_coherente_con_la_media_de_1_27():
    assert 238 <= UMBRAL <= 245


if __name__ == "__main__":
    for nombre, fn in sorted(globals().items()):
        if nombre.startswith("test_") and callable(fn):
            fn()
            print(f"ok  {nombre}")
