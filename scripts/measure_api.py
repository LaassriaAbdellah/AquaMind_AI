"""V09-03: time local API calls and check the dashboard reads dams through it.

Starts a temporary API on 127.0.0.1 for each source, then stops it.
Run: python -X utf8 scripts/measure_api.py [files|db ...]
"""

import os
from pathlib import Path
import platform
import subprocess
import sys
import time
from urllib.request import Request, urlopen

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
PORT = 8541
BASE = f"http://127.0.0.1:{PORT}"
PATHS = ["sources", "zones", "indicators", "indicators?zone=cell_31.50N_8.125W", "dams",
         "forecasts", "status"]


def call(path):
    started = time.perf_counter()
    key = os.environ.get("AQUAMIND_API_KEY")
    request = Request(f"{BASE}/api/v1/{path}", headers={"X-API-Key": key} if key else {})
    with urlopen(request, timeout=60) as reply:
        reply.read()
    return time.perf_counter() - started


def run(source):
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "aquamind.api.app:app", "--host", "127.0.0.1",
         "--port", str(PORT)], cwd=ROOT, env={**os.environ, "AQUAMIND_API_SOURCE": source})
    try:
        for _ in range(100):
            try:
                call("zones")
                break
            except OSError:
                time.sleep(0.2)
        for path in PATHS:
            first, second = call(path), call(path)
            print(f"{source:5} {path:40} first {first:.3f}s  second {second:.3f}s")
        os.environ["AQUAMIND_API_URL"] = BASE
        app = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=60)
        app.session_state["page"] = "Barrages"
        app.run()
        print(source, "dashboard errors:", [e.value for e in app.error], "exceptions:",
              len(app.exception), "| api caption:",
              any("API locale" in c.value for c in app.caption))
    finally:
        server.terminate()
        server.wait(timeout=20)


if __name__ == "__main__":
    print(platform.system(), platform.release(), platform.python_version())
    for name in sys.argv[1:] or ["files", "db"]:
        run(name)
