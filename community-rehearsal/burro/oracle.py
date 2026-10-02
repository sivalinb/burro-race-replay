"""Independent test specification. It does not call the reducer or its transport helper."""
from .models import Scenario


def expected_resolved(scenario: Scenario, until_s=86400):
    # Check evidence predicates directly rather than reproducing the mutable state machine.
    records = [e for e in scenario.events if e.received_s <= until_s and e.team_id == scenario.team_id]
    human = any(e.kind.value == "runner_return_confirmed" and e.subject_id == scenario.runner_id
                and e.source == "checkpoint" for e in records)
    animal = any(e.kind.value == "burro_return_confirmed" and e.subject_id == scenario.burro_id
                 and e.source == "handler" for e in records)
    review = not scenario.review_required or any(e.kind.value == "review_confirmed"
        and e.subject_id == scenario.burro_id and e.source == "veterinarian" for e in records)
    transport = not scenario.transport_required
    for e in records:
        if e.kind.value != "transport_approved" or e.source != "handler" or e.subject_id != scenario.burro_id:
            continue
        if e.capacity is None or len(e.animals) > e.capacity or scenario.burro_id not in e.animals:
            continue
        if scenario.companion_required and scenario.companion_id and scenario.companion_id not in e.animals:
            continue
        transport = True
    return human and animal and review and transport
