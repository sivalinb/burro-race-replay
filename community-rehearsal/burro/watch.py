import json
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def watch_path(real=False):
    path = ROOT/"private/workout.sqlite" if real else ROOT/"runtime/demo-workout.sqlite"
    if not path.exists() and not real:
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, str(ROOT/"scripts/make_demo.py"), "--db", str(path)], check=True, capture_output=True)
    return path


def load(real=False):
    path = watch_path(real)
    if not path.exists():
        raise FileNotFoundError("Import a private workout locally to enable real replay")
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as conn:
        conn.row_factory = sqlite3.Row
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        def read(table, order):
            if table not in tables:
                return []
            return [dict(r) for r in conn.execute(f"SELECT * FROM {table} ORDER BY {order}")]
        result = {"race": read("race", "id")[0], "route": read("route_points", "seq"),
                  "hr": read("heart_rate", "elapsed_s"), "splits": read("splits", "km"),
                  "statistics": read("workout_statistics", "label"), "samples": read("sensor_samples", "elapsed_s")}
    return result


def public_summary():
    return json.loads((ROOT/"data/real_summary.json").read_text())
