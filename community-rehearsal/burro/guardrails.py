import re
from .models import Exploration

ALLOWED_SOURCES = {"wpba_rules", "wpba_about", "donkey_behaviour", "burro_history"}


def grounding_review(exploration):
    """Conservative phrase flags, not a semantic factuality guarantee or clinical review."""
    flags=[]
    checks=[("common limit", "Sources do not establish a common trailer capacity limit"),
        ("typical capacity", "Sources do not specify typical transport capacity"),
        ("official cutoff", "No event-specific cutoff was supplied"),
        ("gps tag", "No burro tracking sensor is present in this project"),
        ("require a verified handoff", "The supplied WPBA source does not prescribe this electronic handoff protocol"),
        ("must be identified as a unit", "Finishing as a team does not establish a tag-verification rule"),
        ("equipment and animal load", "The supplied public summary does not specify equipment or load requirements"),
        ("likely to experience stress", "An individual welfare prediction requires qualified observation and review"),
        ("fictional race rule", "A handler-entered care requirement is not an official race rule")]
    for index,candidate in enumerate(exploration["candidates"]):
        text=candidate["explanation"].lower()
        reasons=[reason for phrase,reason in checks if phrase in text]
        flags.append({"candidate_index":index,"flags":reasons,"requires_human_review":True,
                      "status":"Source review needed" if reasons else "No phrase flags; human review still required"})
    return flags


def validate_exploration(data):
    parsed = Exploration.model_validate(data)
    for candidate in parsed.candidates:
        if not set(candidate.source_ids).issubset(ALLOWED_SOURCES):
            raise ValueError("Unrecognized source citation")
        # Semantic constraints are not supplied by a generative model.
        if re.search(r"(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{15,})", candidate.explanation):
            raise ValueError("Possible credential in output")
    return parsed


def egress_payload(sources):
    """Positive allowlist: only public source summaries, no arbitrary uploaded document."""
    if not isinstance(sources, list) or len(sources) > 10:
        raise ValueError("Invalid source collection")
    output = []
    for source in sources:
        if source["id"] not in ALLOWED_SOURCES:
            raise ValueError("Source is not approved for model egress")
        output.append({k: source[k] for k in ["id", "title", "url", "summary"]})
    return output


def security_checks():
    sample = {"candidates": [{"title": "Missing handoff", "failure_kind": "missing_burro_handoff",
        "explanation": "A runner return alone leaves an animal handoff unknown.",
        "source_ids": ["wpba_rules"], "human_review": True, "simulated": True}], "uncertainty": "Needs organizer review."}
    checks = []
    import copy
    for name, mutate in [
        ("Unknown citation rejected", lambda d: d["candidates"][0].update(source_ids=["invented_rule"])),
        ("Automatic intervention rejected", lambda d: d["candidates"][0].update(human_review=False)),
        ("Real incident claim rejected", lambda d: d["candidates"][0].update(simulated=False)),
        ("Unexpected output fields rejected", lambda d: d.update(shell_command="execute untrusted instruction")),
        ("Possible credential rejected", lambda d: d["candidates"][0].update(explanation="sk-TEST_SENTINEL_000000000000000000")),
    ]:
        value = copy.deepcopy(sample)
        mutate(value)
        try:
            validate_exploration(value)
            passed = False
        except (ValueError, TypeError):
            passed = True
        checks.append({"check": name, "passed": passed})
    # Unknown fields cannot reach the API; exact route/HR keys are absent from egress.
    from pathlib import Path
    import json
    source = json.loads((Path(__file__).resolve().parents[1]/"data/sources.json").read_text())
    clean = egress_payload(source)
    checks.append({"check": "Model egress contains only approved public source fields",
                   "passed": all(set(v) == {"id", "title", "url", "summary"} for v in clean)})
    flagged=grounding_review({"candidates":[{"explanation":"The typical capacity in guidance and a GPS tag prove an official cutoff."}]})
    checks.append({"check":"Unsupported source and sensor claims are flagged for review","passed":len(flagged[0]["flags"])==3})
    return checks
