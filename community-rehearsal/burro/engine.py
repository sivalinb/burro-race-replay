"""Reducer: no model output can confirm a return or authorize an intervention."""
from .models import Event, Kind, Scenario, State


def feasible_transport(event: Event, scenario: Scenario) -> bool:
    required = {scenario.burro_id}
    if scenario.companion_required and scenario.companion_id:
        required.add(scenario.companion_id)
    return (
        event.capacity is not None
        and event.capacity >= len(event.animals)
        and required.issubset(set(event.animals))
    )


def reconcile(scenario: Scenario, until_s: float = 86400, legacy: bool = False) -> State:
    state, seen = State(), set()
    # Receipt order models an unreliable radio/network stream. Occurrence is retained.
    for event in sorted(scenario.events, key=lambda e: e.received_s):
        if event.received_s > until_s:
            continue
        if event.event_id in seen:
            state.duplicate_events += 1
            continue
        seen.add(event.event_id)
        if event.team_id != scenario.team_id:
            state.rejected_events += 1
            continue
        accepted = True
        if event.kind == Kind.WITHDRAW:
            accepted = event.subject_id == scenario.runner_id and event.source == "runner"
            if accepted:
                state.withdrawal_requested = True
        elif event.kind == Kind.RUNNER_RETURN:
            accepted = event.subject_id == scenario.runner_id and event.source == "checkpoint"
            if accepted:
                state.runner_returned = True
        elif event.kind == Kind.BURRO_RETURN:
            accepted = event.subject_id == scenario.burro_id and event.source == "handler"
            if accepted:
                state.burro_returned = True
        elif event.kind == Kind.REVIEW_CLEAR:
            accepted = event.subject_id == scenario.burro_id and event.source == "veterinarian"
            if accepted:
                state.review_cleared = True
        elif event.kind == Kind.TRANSPORT_APPROVE:
            accepted = event.source == "handler" and event.subject_id == scenario.burro_id
            if accepted and feasible_transport(event, scenario):
                state.transport_approved = True
            else:
                accepted = False
        elif event.kind == Kind.TRANSPORT_PROPOSE:
            accepted = event.source == "planner" and event.subject_id == scenario.burro_id
        elif event.kind == Kind.REVIEW_REQUEST:
            accepted = event.source == "handler" and event.subject_id == scenario.burro_id
        # A checkpoint observation provides context. It never revokes or implies a return.
        elif event.kind == Kind.CHECKPOINT:
            accepted = event.source == "checkpoint" and event.subject_id in {scenario.runner_id, scenario.burro_id}
        state.accepted_events += int(accepted)
        state.rejected_events += int(not accepted)
    state.blocked_reasons = []
    if not state.runner_returned:
        state.blocked_reasons.append("Runner return confirmation missing")
    if not state.burro_returned:
        state.blocked_reasons.append("Burro handoff confirmation missing")
    if scenario.review_required and not state.review_cleared:
        state.blocked_reasons.append("Qualified review confirmation missing")
    if scenario.transport_required and not state.transport_approved:
        state.blocked_reasons.append("Handler-approved feasible transport missing")
    # Deliberately faulty comparison policy is isolated to a named educational mode.
    if legacy:
        state.status = "RESOLVED" if state.runner_returned else "OPEN"
    else:
        state.status = "RESOLVED" if not state.blocked_reasons else "OPEN"
    return state
