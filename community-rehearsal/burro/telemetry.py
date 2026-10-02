import json
import os
import sqlite3
import time
from pathlib import Path
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "runtime/observatory.sqlite"


def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB, timeout=15)
    conn.execute("pragma journal_mode=WAL")
    conn.executescript('''
      CREATE TABLE IF NOT EXISTS spans (trace_id TEXT, span_id TEXT, name TEXT, started_ms REAL,
        duration_ms REAL, attributes_json TEXT, status TEXT);
      CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, policy TEXT, cases INTEGER,
        mismatches INTEGER, false_closures INTEGER, duration_ms REAL, created_ms REAL);
      CREATE TABLE IF NOT EXISTS ai_runs (run_id TEXT PRIMARY KEY, provider TEXT, model TEXT,
        input_tokens INTEGER, output_tokens INTEGER, duration_ms REAL, accepted INTEGER,
        created_ms REAL, payload_json TEXT);
    ''')
    return conn


class SQLiteExporter(SpanExporter):
    def export(self, spans):
        with connect() as conn:
            for span in spans:
                # No free text, identities, GPS, HR, credential or prompt attributes accepted.
                attrs = {k: v for k, v in (span.attributes or {}).items()
                         if k in {"policy", "variant", "cases", "mismatches", "source", "event_kind", "accepted", "provider"}}
                conn.execute("INSERT INTO spans VALUES (?,?,?,?,?,?,?)", (
                    format(span.context.trace_id, "032x"), format(span.context.span_id, "016x"),
                    span.name, span.start_time / 1e6, (span.end_time - span.start_time) / 1e6,
                    json.dumps(attrs), span.status.status_code.name))
        return SpanExportResult.SUCCESS


provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(SQLiteExporter()))
tracer = provider.get_tracer("burro.rehearsal", "1.0.0")


def rows(table):
    if table not in {"spans", "runs", "ai_runs"}:
        raise ValueError("Unsupported telemetry table")
    with connect() as conn:
        conn.row_factory = sqlite3.Row
        return [dict(r) for r in conn.execute(f"SELECT * FROM {table} ORDER BY rowid DESC LIMIT 1000")]


def record_run(result):
    import uuid
    with connect() as conn:
        conn.execute("INSERT INTO runs VALUES (?,?,?,?,?,?,?)", (uuid.uuid4().hex, result["policy"],
            result["cases"], result["mismatches"], result["false_closures"], result["duration_ms"], time.time()*1000))


def record_ai(result):
    with connect() as conn:
        conn.execute("INSERT INTO ai_runs VALUES (?,?,?,?,?,?,?,?,?)", (result["run_id"], result["provider"],
            result["model"], result["input_tokens"], result["output_tokens"], result["duration_ms"],
            result["accepted"], time.time()*1000, json.dumps(result["exploration"])))
