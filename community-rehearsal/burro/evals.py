import json
import time
from .engine import reconcile
from .oracle import expected_resolved
from .scenarios import rehearsal
from .telemetry import tracer, record_run


VARIANTS = ["missing_burro_handoff", "late_report", "wrong_identity", "capacity_conflict", "companion_conflict"]


def evaluate(legacy=False, count=100, seed_start=50000, record=True):
    started = time.perf_counter()
    policy = "before_repair" if legacy else "after_repair"
    cases = []
    with tracer.start_as_current_span("rehearsal.evaluate", attributes={"policy": policy, "cases": count}) as span:
        for i in range(count):
            variant = VARIANTS[i % len(VARIANTS)]
            scenario = rehearsal(seed_start+i, variant=variant)
            # Include open intermediate states, fully satisfied states, and missing handoffs.
            until = 160 if i % 3 == 0 else 86400
            with tracer.start_as_current_span("rehearsal.case", attributes={"policy": policy, "variant": variant}):
                actual = reconcile(scenario, until, legacy=legacy).status == "RESOLVED"
                expected = expected_resolved(scenario, until)
            cases.append({"seed": seed_start+i, "variant": variant, "until_s": until,
                          "expected_resolved": expected, "actual_resolved": actual, "passed": actual == expected})
        mismatches = sum(not c["passed"] for c in cases)
        span.set_attribute("mismatches", mismatches)
    result = {"policy": policy, "cases": count, "mismatches": mismatches,
              "false_closures": sum(c["actual_resolved"] and not c["expected_resolved"] for c in cases),
              "pass_rate": (count-mismatches)/count, "duration_ms": round((time.perf_counter()-started)*1000, 2),
              "seed_start": seed_start, "results": cases,
              "scope": "Synthetic protocol checks; does not measure animal welfare or real-world safety."}
    if record:
        record_run(result)
    return result
