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


def test_eventos_llevan_uid_para_upsert():
    for ev in build():
        assert ev["uid"] == ev["external_id"], ev["name"]


def _push_con(events, existing, created, keep=False):
    """Ejecuta push contra un cliente falso y devuelve las llamadas hechas."""
    from trail_planner import client as icu

    calls = []
    deleted = []

    def fake_call(method, path, athlete, key, body=None):
        calls.append((method, path, body))
        if method == "GET":
            return existing
        if method == "POST":
            return created
        if method == "PUT" and path == "/events/bulk-delete":
            deleted.extend(body)
            return len(body)
        raise AssertionError((method, path))

    orig_creds, orig_call = icu.creds, icu.call
    icu.creds = lambda: ("i1", "key")
    icu.call = fake_call
    try:
        icu.push(events, keep=keep)
    finally:
        icu.creds, icu.call = orig_creds, orig_call
    return calls, deleted


def test_push_usa_uid_y_borra_duplicados_y_huerfanos():
    events = [{
        "start_date_local": "2026-11-30T18:30:00",
        "name": "SN60K 01 - Trote",
        "external_id": "sn60k:2026-11-30:trote",
        "uid": "sn60k:2026-11-30:trote",
    }]
    existing = [
        {"id": 10, "external_id": "sn60k:2026-11-30:trote", "name": "SN60K 01 - Trote"},
        {"id": 11, "external_id": "sn60k:2026-11-30:trote", "name": "SN60K 01 - Trote"},
        {"id": 12, "external_id": "sn60k:2026-11-29:viejo", "name": "SN60K 01 - Viejo"},
        {"id": 13, "external_id": "otro", "name": "Otra cosa"},
    ]
    calls, deleted = _push_con(
        events, existing,
        created=[{"id": 10, "external_id": "sn60k:2026-11-30:trote"}],
    )

    post = [c for c in calls if c[0] == "POST"][0]
    assert "upsertOnUid=true" in post[1], post[1]
    assert post[2][0]["uid"] == "sn60k:2026-11-30:trote"
    assert post[2][0]["id"] == 10, "debe reutilizar el id del evento existente"
    assert deleted == [{"id": 11}, {"id": 12}]


def test_push_reemplaza_eventos_viejos_sin_uid():
    events = [{
        "start_date_local": "2026-11-30T18:30:00",
        "name": "SN60K 01 - Trote",
        "external_id": "sn60k:2026-11-30:trote",
        "uid": "sn60k:2026-11-30:trote",
    }]
    # El evento antiguo no tiene uid, asi que upsertOnUid crea uno nuevo.
    existing = [{"id": 10, "external_id": "sn60k:2026-11-30:trote",
                 "name": "SN60K 01 - Trote"}]
    _, deleted = _push_con(
        events, existing,
        created=[{"id": 20, "external_id": "sn60k:2026-11-30:trote"}],
    )
    assert deleted == [{"id": 10}]


def test_push_keep_no_borra_nada():
    events = [{
        "start_date_local": "2026-11-30T18:30:00",
        "name": "SN60K 01 - Trote",
        "external_id": "sn60k:2026-11-30:trote",
        "uid": "sn60k:2026-11-30:trote",
    }]
    existing = [{"id": 10, "external_id": "sn60k:2026-11-30:trote",
                 "name": "SN60K 01 - Trote"}]
    calls, deleted = _push_con(events, existing, created=[{"id": 10}], keep=True)
    assert deleted == []
    assert not any(c[0] == "PUT" for c in calls)


def test_si_falla_el_push_no_borra():
    from trail_planner import client as icu

    events = [{
        "start_date_local": "2026-11-30T18:30:00",
        "name": "SN60K 01 - Trote",
        "external_id": "sn60k:2026-11-30:trote",
        "uid": "sn60k:2026-11-30:trote",
    }]
    calls = []

    def fake_call(method, path, athlete, key, body=None):
        calls.append((method, path))
        if method == "GET":
            return [{"id": 10, "external_id": "sn60k:2026-11-30:trote",
                     "name": "SN60K 01 - Trote"}]
        raise SystemExit("fallo simulado")

    orig_creds, orig_call = icu.creds, icu.call
    icu.creds = lambda: ("i1", "key")
    icu.call = fake_call
    try:
        try:
            icu.push(events, keep=False)
        except SystemExit:
            pass
        else:
            raise AssertionError("push debio fallar")
    finally:
        icu.creds, icu.call = orig_creds, orig_call

    assert not any(method == "PUT" for method, _ in calls)


def test_monitor_resume_carga_semanal():
    from trail_planner import monitor

    rows = [
        {"id": "2026-11-30", "ctl": 58.0, "atl": 61.0, "ctlLoad": 100, "atlLoad": 100},
        {"id": "2026-12-06", "ctl": 60.0, "atl": 62.0, "ctlLoad": 50, "atlLoad": 50},
        {"id": "2026-12-07", "ctl": 61.0, "atl": 63.0, "ctlLoad": 80, "atlLoad": 80},
        {"id": "2026-12-13", "ctl": 63.0, "atl": 64.0, "ctlLoad": 40, "atlLoad": 40},
    ]
    weeks = monitor.weekly(rows)
    assert len(weeks) == 2
    assert weeks[0]["load"] == 150
    assert weeks[0]["tsb"] == -2.0
    assert weeks[1]["load"] == 120
    assert weeks[1]["tsb"] == -1.0
    assert weeks[1]["ramp"] == 3.0


def test_monitor_analisis_de_forma():
    from trail_planner import monitor

    rows = [
        {"id": "2026-11-01", "ctl": 20.0, "atl": 22.0},
        {"id": "2026-11-15", "ctl": 22.0, "atl": 24.0},
        {"id": "2026-11-29", "ctl": 26.0, "atl": 28.0},
    ]
    assert monitor._delta(rows, 14, "ctl") == 4.0
    assert monitor._tendencia_ctl(4.0) == "construyendo"
    assert monitor._tendencia_ctl(0.0) == "mantenimiento"
    assert monitor._estado_tsb(-3.6) == "entrenamiento optimo"
    assert monitor._estado_tsb(-35.0) == "riesgo alto (lesion o enfermedad)"
    assert monitor._estado_ramp(6.0) == "construccion agresiva (vigilar)"


def test_reporte_genera_graficas_y_bibliografia():
    from datetime import date, timedelta

    from trail_planner import analysis, report

    rows = []
    start = date(2026, 10, 1)
    ctl, atl = 10.0, 20.0
    for i in range(45):
        d = start + timedelta(days=i)
        load = 40.0 if i % 7 < 5 else 10.0
        ctl += (load - ctl) / 42
        atl += (load - atl) / 7
        rows.append({
            "id": d.isoformat(), "ctl": ctl, "atl": atl,
            "ctlLoad": load, "atlLoad": load,
            "restingHR": 45, "sleepSecs": 7.5 * 3600,
        })
    weeks = analysis.weekly(rows)
    html = report.html_report(rows, weeks)
    assert html.count("<svg") >= 2
    assert "CTL" in html and "ATL" in html and "TSB" in html
    assert "youtube.com" in html
    assert "pubmed.ncbi.nlm.nih.gov" in html
    assert "Durabilidad" in html and "Fuerza" in html
    assert 'target="_blank"' in html


def test_calibra_convierte_ritmo_y_resume_carga():
    from trail_planner import calibrate

    assert abs(calibrate._mps_a_sec_km(3.7) - 270.27) < 0.1
    assert calibrate._pace(270) == "4:30/km"
    assert calibrate._num(None) == "-"

    items = [
        {"type": "Run", "moving_time": 3600, "icu_training_load": 60},
        {"type": "Run", "moving_time": 1800, "icu_training_load": 20},
    ]
    resumen = calibrate._resumen(items, "type", "moving_time", "icu_training_load")
    assert resumen["Run"]["n"] == 2
    assert resumen["Run"]["horas"] == 1.5
    assert resumen["Run"]["load"] == 80
    assert resumen["Run"]["load_h"] == 80 / 1.5


if __name__ == "__main__":
    for nombre, fn in sorted(globals().items()):
        if nombre.startswith("test_") and callable(fn):
            fn()
            print(f"ok  {nombre}")
