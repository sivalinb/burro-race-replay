import random
from .models import Event, Kind, Scenario


def rehearsal(seed=1407, complete=True, variant="missing_burro_handoff") -> Scenario:
    """All care events, companion needs and confirmations are explicitly fictional."""
    rng = random.Random(seed)
    companion = rng.choice([True, False]) if seed != 1407 else True
    review = rng.choice([True, False]) if seed != 1407 else True
    runner, burro, friend, team = "runner-1407", "burro-miles-fictional", "burro-pip-fictional", "team-1407"

    def e(n, kind, subject, source, occurred, received=None, **kwargs):
        return Event(event_id=f"event-{seed}-{n}", team_id=team, subject_id=subject, kind=kind,
                     source=source, occurred_s=occurred, received_s=received or occurred, **kwargs)

    events = [
        e(1, Kind.WITHDRAW, runner, "runner", 10),
        e(2, Kind.REVIEW_REQUEST, burro, "handler", 20),
        e(3, Kind.TRANSPORT_PROPOSE, burro, "planner", 55, capacity=1, animals=(burro,)),
        e(4, Kind.RUNNER_RETURN, runner, "checkpoint", 90),
        e(5, Kind.CHECKPOINT, runner, "checkpoint", 25, 125),
    ]
    events.append(events[3].model_copy(update={"received_s": 108}))
    # The wrong animal cannot close Miles's handoff, even when names look similar.
    if variant == "wrong_identity":
        events.append(e(6, Kind.BURRO_RETURN, "burro-miles-other", "handler", 140))
    if complete:
        animals = (burro, friend) if companion else (burro,)
        capacity = len(animals)
        if variant == "capacity_conflict":
            capacity = max(0, len(animals) - 1)
        elif variant == "companion_conflict":
            companion = True
            animals = (burro,)
        events += [
            e(7, Kind.TRANSPORT_APPROVE, burro, "handler", 175, capacity=capacity, animals=animals),
            e(8, Kind.REVIEW_CLEAR, burro, "veterinarian", 205),
        ]
        if variant not in {"missing_burro_handoff", "wrong_identity"}:
            events.append(e(9, Kind.BURRO_RETURN, burro, "handler", 240))
    return Scenario(scenario_id=f"sim-{seed}-{variant}", title="Two teammates, one unfinished handoff",
                    seed=seed, companion_required=companion, review_required=review, events=tuple(events))


def flagship() -> Scenario:
    return rehearsal(seed=1407, complete=True, variant="late_report")
