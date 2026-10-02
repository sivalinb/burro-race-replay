"""Read-only local observability API. It exposes no watch records or file reader."""
from fastapi import FastAPI
from fastapi.responses import Response
from prometheus_client import CollectorRegistry, Gauge, generate_latest, CONTENT_TYPE_LATEST
from .telemetry import rows

app = FastAPI(title="Burro Rehearsal Observability", docs_url=None, redoc_url=None)


@app.get("/health")
def health():
    return {"ok": True, "scope": "local rehearsal telemetry"}


@app.get("/metrics")
def metrics():
    registry = CollectorRegistry()
    cases = Gauge("burro_rehearsal_evaluated_cases", "Cases in the latest evaluation", ["policy"], registry=registry)
    failures = Gauge("burro_rehearsal_false_closures", "False closures in the latest evaluation", ["policy"], registry=registry)
    latest = {}
    for row in rows("runs"):
        latest.setdefault(row["policy"], row)
    for policy, row in latest.items():
        cases.labels(policy).set(row["cases"])
        failures.labels(policy).set(row["false_closures"])
    tokens = Gauge("burro_ai_output_tokens", "Tokens in the latest AI exploration", registry=registry)
    runs = rows("ai_runs")
    tokens.set(runs[0]["output_tokens"] if runs else 0)
    return Response(generate_latest(registry), media_type=CONTENT_TYPE_LATEST)


@app.get("/evals")
def evals():
    return rows("runs")


@app.get("/traces")
def traces():
    return rows("spans")[:100]
