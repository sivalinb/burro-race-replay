"""Retain every numeric statistic and matching Watch sample for ONE selected workout."""
import argparse
import json
import math
import re
import sqlite3
from pathlib import Path
from import_workout import HealthInput, list_workouts, health_entities, local_name, timestamp


def label(kind):
    value = kind.replace("HKQuantityTypeIdentifier", "")
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", value)


def number(value):
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (ValueError, TypeError):
        return None


def augment(archive, db):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    race = dict(conn.execute("SELECT * FROM race").fetchone())
    source = HealthInput(archive)
    try:
        matches = [w for w in list_workouts(source) if w.attributes.get("startDate") == race["recorded_start_time"]]
        if len(matches) != 1:
            raise ValueError("Expected exactly one workout matching the previously selected start")
        workout = matches[0]
        kinds = {s["type"] for s in workout.statistics}
        conn.executescript('''
          CREATE TABLE IF NOT EXISTS workout_statistics (metric_type TEXT PRIMARY KEY, label TEXT,
            unit TEXT, average REAL, minimum REAL, maximum REAL, total REAL, provenance TEXT);
          CREATE TABLE IF NOT EXISTS sensor_samples (metric_type TEXT, elapsed_s REAL, end_elapsed_s REAL,
            value REAL, unit TEXT, source TEXT);
          CREATE TABLE IF NOT EXISTS workout_metadata (name TEXT PRIMARY KEY, value TEXT);
        ''')
        conn.execute("DELETE FROM workout_statistics")
        conn.execute("DELETE FROM sensor_samples")
        for stat in workout.statistics:
            conn.execute("INSERT INTO workout_statistics VALUES (?,?,?,?,?,?,?,?)", (
                stat["type"], label(stat["type"]), stat.get("unit"), number(stat.get("average")),
                number(stat.get("minimum")), number(stat.get("maximum")), number(stat.get("sum")), "Apple WorkoutStatistics"))
        counts = {}
        with source.xml() as stream:
            for element in health_entities(stream):
                if local_name(element.tag) != "Record" or element.get("type") not in kinds:
                    continue
                if element.get("sourceName") != workout.attributes.get("sourceName"):
                    continue
                start, end = timestamp(element.get("startDate")), timestamp(element.get("endDate"))
                value = number(element.get("value"))
                # Sample intervals must fit completely inside this one selected workout.
                if start is None or end is None or value is None or not (workout.start <= start <= end <= workout.end):
                    continue
                kind = element.get("type")
                conn.execute("INSERT INTO sensor_samples VALUES (?,?,?,?,?,?)", (
                    kind, start-workout.start, end-workout.start, value, element.get("unit"), "Selected Apple Watch source"))
                counts[kind] = counts.get(kind, 0)+1
        conn.commit()
        Path(db).chmod(0o600)
        return {"statistics": len(workout.statistics), "samples_by_metric": {label(k): v for k, v in counts.items()},
                "scope": "Selected workout only; unrelated records and unique device identifiers discarded."}
    finally:
        source.close()
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive")
    parser.add_argument("--db", required=True)
    args = parser.parse_args()
    print(json.dumps(augment(args.archive, args.db), indent=2))
