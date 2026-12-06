"""Cliente minimo de la API de Intervals.icu."""

import base64
import json
import os
import sys
import urllib.error
import urllib.request

from .config import API, PREFIX

# Cloudflare delante de intervals.icu devuelve 403 (error 1010) al User-Agent
# por defecto de urllib, asi que hay que identificarse.
UA = "sn60k/0.2 (+https://github.com/ManuelProy/trail_planner)"

# --- Cliente Intervals.icu ---------------------------------------------------


def creds() -> tuple[str, str]:
    key = os.getenv("INTERVALS_API_KEY", "")
    ath = os.getenv("INTERVALS_ATHLETE_ID", "")
    if not key:
        try:
            from google.colab import userdata  # type: ignore

            key = userdata.get("INTERVALS_API_KEY") or ""
            ath = ath or (userdata.get("INTERVALS_ATHLETE_ID") or "")
        except Exception:
            pass
    if not key or not ath:
        sys.exit("Faltan INTERVALS_API_KEY / INTERVALS_ATHLETE_ID")
    return ath, key


def call(method: str, path: str, athlete: str, key: str, body=None):
    token = base64.b64encode(f"API_KEY:{key}".encode()).decode()
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(
        f"{API}/athlete/{athlete}{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": UA,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path} -> {e.code}: {e.read().decode()[:400]}")


def push(events: list[dict], keep: bool) -> None:
    athlete, key = creds()
    # La limpieza se limita a las fechas que se estan escribiendo: un push
    # parcial no debe borrar las semanas que ya estan en el calendario.
    oldest = min(e["start_date_local"][:10] for e in events)
    newest = max(e["start_date_local"][:10] for e in events)

    if not keep:
        existing = call("GET", f"/events?oldest={oldest}&newest={newest}", athlete, key) or []
        ours = {e["external_id"] for e in events}
        # incluye los eventos del script antiguo, que no tenian external_id
        doomed = [{"id": e["id"]} for e in existing
                  if (str(e.get("external_id", "")).startswith(PREFIX)
                      or str(e.get("name", "")).startswith("SN60K"))
                  and e.get("external_id") not in ours]
        if doomed:
            call("PUT", "/events/bulk-delete", athlete, key, doomed)
            print(f"Borrados {len(doomed)} eventos previos")

    created = call("POST", "/events/bulk", athlete, key, events)
    bad = [e for e in created or [] if e.get("push_errors")]
    print(f"Creados {len(created or [])} eventos, {len(bad)} con errores de push")
    for e in bad[:10]:
        print(f"  ! {e.get('start_date_local')} {e.get('name')}: "
              f"{[p.get('message') for p in e['push_errors']]}")
    if bad:
        sys.exit(1)
