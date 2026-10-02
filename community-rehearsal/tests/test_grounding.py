from burro.guardrails import grounding_review


def test_source_flags_do_not_claim_semantic_verification():
    output=grounding_review({"candidates":[{"explanation":"An official cutoff and GPS tag define a typical capacity."}]})
    assert len(output[0]["flags"])==3
    assert output[0]["requires_human_review"]


def test_ordinary_proposal_still_requires_human_review():
    output=grounding_review({"candidates":[{"explanation":"A hypothetical one-slot trailer cannot satisfy a configured two-animal manifest."}]})
    assert not output[0]["flags"]
    assert output[0]["requires_human_review"]
