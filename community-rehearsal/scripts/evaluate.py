import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from burro.evals import evaluate
from burro.guardrails import security_checks

root = Path(__file__).resolve().parents[1]
results = {"before": evaluate(legacy=True), "after": evaluate(), "held_out": evaluate(count=150, seed_start=970000),
           "security": security_checks(), "limitations": "Deterministic synthetic protocol evaluation, not field validation or welfare efficacy."}
(root/"evidence/evaluation.json").write_text(json.dumps(results, indent=2))
print(json.dumps({k: {f: v for f, v in r.items() if f != "results"} if isinstance(r, dict) else r for k, r in results.items()}, indent=2))
