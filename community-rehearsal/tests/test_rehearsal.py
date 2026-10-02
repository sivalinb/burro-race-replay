import pytest
from pydantic import ValidationError
from burro.engine import reconcile
from burro.evals import evaluate
from burro.guardrails import security_checks
from burro.models import Event, Kind
from burro.scenarios import flagship, rehearsal


def test_runner_return_does_not_close_animal_handoff():
    assert reconcile(flagship(), until_s=160).status == "OPEN"
    assert reconcile(flagship(), until_s=160, legacy=True).status == "RESOLVED"


def test_all_qualified_confirmations_close_incident():
    state = reconcile(flagship())
    assert state.status == "RESOLVED"
    assert not state.blocked_reasons


@pytest.mark.parametrize("variant", ["missing_burro_handoff", "wrong_identity", "capacity_conflict", "companion_conflict"])
def test_unsatisfied_requirements_stay_open(variant):
    assert reconcile(rehearsal(1407, variant=variant)).status == "OPEN"


def test_duplicate_id_is_idempotent():
    s = flagship()
    assert reconcile(s).duplicate_events == 1
    assert reconcile(s).status == reconcile(s.model_copy(update={"events": s.events[:5]+s.events[6:]})).status


def test_late_observation_does_not_revoke_return():
    assert reconcile(flagship(), 126).runner_returned


def test_wrong_source_cannot_confirm_burro():
    s = flagship()
    events = tuple(e.model_copy(update={"source": "planner"}) if e.kind == Kind.BURRO_RETURN else e for e in s.events)
    assert reconcile(s.model_copy(update={"events": events})).status == "OPEN"


def test_wrong_team_does_not_confirm_handoff():
    s = flagship()
    events = tuple(e.model_copy(update={"team_id": "other-team"}) if e.kind == Kind.BURRO_RETURN else e for e in s.events)
    assert reconcile(s.model_copy(update={"events": events})).status == "OPEN"


def test_reject_impossible_clock():
    with pytest.raises(ValidationError):
        Event(event_id="a", team_id="b", subject_id="c", kind=Kind.CHECKPOINT, source="checkpoint", occurred_s=20, received_s=10)


def test_guardrail_adversarial_cases():
    assert all(c["passed"] for c in security_checks())


def test_independent_oracle_on_unseen_seeds():
    result = evaluate(count=150, seed_start=970000, record=False)
    assert result["mismatches"] == 0


def test_baseline_counterexample_detected():
    result = evaluate(legacy=True, count=100, record=False)
    assert result["false_closures"] > 0
