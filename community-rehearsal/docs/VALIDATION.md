# Validation and practical limits

The prototype deliberately introduces a runner-only closure fault. `legacy=True` resolves a support incident after the runner return. The repaired reducer additionally requires the right burro identity, any configured qualified review, and handler-approved feasible transport satisfying the fictional manifest and companion inputs.

The separate oracle uses direct predicates on evidence, rather than calling the reducer or its feasibility function. It was written against the same specification in this project. This makes an implementation comparison possible; it is not an external grader or a clinical evaluation.

## Reproduce

```sh
BURRO_TEST_LEGACY=1 python -m pytest tests/test_regression_before_after.py -q
python -m pytest tests/test_regression_before_after.py -q
python -m pytest -q
python scripts/evaluate.py
```

The first command must fail. It is an explicit exercise baseline. Recorded stdout and exit status are in `evidence/regression-before.txt`, `regression-after.txt` and `regression-replay.json`.

## Measured results

| Check | Observed result |
| --- | --- |
| Same 100 synthetic cases, faulty policy | 87 false closures / mismatches |
| Same 100 cases, repaired policy | 0 mismatches |
| 150 additional seeds, repaired policy | 0 mismatches |
| Output, egress and phrase checks | 7 / 7 pass |
| Eight public Streamlit pages | Rendered without app exceptions |
| Private local Watch replay | Real-data mode rendered |
| Grafana query verification | 61 queries returned frames without query errors |

Refer to evidence files for the exact most recent run. UI health and successful queries are not visual or operational guarantees.

Cases cover five bounded families: missing burro handoff, delayed report, wrong identity, capacity conflict and companion conflict. They vary handler inputs and evidence receipt cutoffs. The 150 additional seeds use the same grammar, rather than unseen natural-language domains. Duplicate delivery, unauthorized declared role, malformed clock, subject mismatch and infeasible manifests also have regression checks.

## Scope of model evaluation

Actual API usage and latency are recorded. Citation allowlisting verifies that an ID is recognized. Pydantic verifies shape and explicit hypothesis flags. Phrase checks can flag unsupported attributions but miss other factual errors. All AI proposals remain pending human factual review. Mapping a proposal to a failure family evaluates only that predefined executable case, not the model’s full story.

## Scope of animal and human claims

These results establish consistency with the configured software protocol. They do not establish welfare improvement, reduced distress, clinical accuracy, general reliability or safe live race operation. There is no animal biometric sensor. Event-specific procedures, authenticated roles, qualified review, consent and field validation are required before wider use. No organizer interviews, animal trials or real emergency response were performed for this prototype.
