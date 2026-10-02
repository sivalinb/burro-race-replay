# Siva & Miles: Burro Race Rehearsal

**Two teammates. One return plan.** A runner returning can hide an unfinished animal handoff. This prototype makes that broken assumption visible and lets organizers rehearse the coordination before trusting the software.

![Siva and Miles, an illustrated reconstruction](assets/siva-and-miles.png)

My original Apple Watch replay became the foundation for an unusual Codex project: a race-support simulator that keeps separate evidence for the runner, the burro, qualified review and feasible transport. It combines my recorded effort with explicitly fictional care incidents. The incident is a design exercise; it is not an allegation about a real event or a failure found in the original replay application.

[Five-minute film](https://drive.google.com/file/d/18jezVCzsCnh6iv7E_mOolzl-FNVlQxzZ/view) · [Illustrated Google Doc](https://docs.google.com/document/d/1mOBDcrNaLblxCMaE1zvC-aZIFczav-zIV4z5xgSdvmU/edit) · [Passing CI](https://github.com/sivalinb/burro-race-replay/actions/runs/36962754695)

Drive viewer access remains private pending the owner’s approval for link sharing.

## Try it

Requires Python 3.12. No API key is required for replay, the simulator, recorded AI results or evaluations.

```sh
cd community-rehearsal
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/bootstrap.py
python scripts/run_local.py --public-preview
```

Open [the local demo](http://127.0.0.1:8517) or [the isolated public recording view](http://127.0.0.1:8518). Stop these processes with Ctrl+C in the launching terminal. All services bind to loopback. The public recording flag hides private replay controls; it is not a multiuser security boundary.

The story follows eight pages: **Start → Watch replay → Rehearse → Evals → Guardrails → Architecture → AI lab → Vision**. At simulated second 160, the seeded faulty policy says resolved while the repaired policy keeps the incident open. At second 240, the configured confirmations are complete.

## Real evidence and fictional rehearsal

| Evidence | What it means |
| --- | --- |
| 9.77 km; 1h 40m 18s; 5,975 GPS observations; 1,201 HR samples | Aggregate counts from my selected real Apple Watch workout |
| Ten exported numeric metric types | Local import includes power, speed, stride, ground contact, vertical oscillation, steps, distance, HR and two energy measures |
| Public course, sensor charts and care events | Fictional preview fixtures, clearly labeled |
| Siva and Miles illustration following timestamps | An animated reconstruction, not footage or an animal sensor |
| Companion requirement | Fictional handler-entered input, not an official race rule or an assertion about Miles |

Raw Health exports, exact real course, biometrics, local databases and credentials are excluded from this repository. The importer selects a single specified workout and matching numeric Watch samples. It does not retain unrelated health records. See [private import instructions](docs/QUICKSTART.md).

## What Codex made possible

Codex connected a personal race replay to a systems problem: runner-only resolution is insufficient for a team with different care needs. It implemented a typed event reducer, separate oracle, deliberate faulty baseline, repair, reproducible tests, Grafana provisioning, UI, illustrated diagrams and submission media. The recorded regression commands actually fail before the repair and pass afterward.

A live **OpenAI gpt-oss-120b model on Fireworks** proposed five structured fictional failure families using only public source summaries. The final call used 1,206 input tokens, 1,226 output tokens and 6.89 seconds. Source review exposed unsupported attributions even in valid JSON. Phrase checks flag examples; all proposals still require human factual review. The simulator tests a predefined failure family, not the entire generated narrative.

Separate OpenAI Responses and Mistral adapters are implemented; their live generation attempts returned HTTP 429. Their presence is not counted as successful use. Deepgram Aura provides disclosed synthetic video narration; ImageGen created the illustrations. The [technology map](docs/TECHNOLOGIES.md) names where each component was used and what remains a future option.

## Measured software result

| Same protocol evaluation | Seeded faulty policy | Repaired policy |
| --- | ---: | ---: |
| Cases | 100 | 100 |
| False closures / oracle mismatches | 87 | 0 |
| Pass rate | 13% | 100% |

An additional 150 seeds from the same scenario grammar produced zero mismatches. These are synthetic coordination checks, not evidence of improved animal welfare, clinical accuracy or event safety. The oracle is a separate implementation of the same specification, written in this project; it is not an external or protected grader.

```sh
python -m pytest -q
python scripts/evaluate.py
BURRO_TEST_LEGACY=1 python -m pytest tests/test_regression_before_after.py -q
# The last command is expected to fail: it demonstrates the intentionally faulty baseline.
```

See [validation and limitations](docs/VALIDATION.md), [measured evaluation](evidence/evaluation.json), [actual regression logs](evidence/regression-replay.json) and [recorded AI output](evidence/ai-exploration.json).

## Observable from data to decisions

![Illustrated architecture](assets/architecture.png)

Streamlit provides the story. SQLite retains selected local watch evidence and sanitized operational records. OpenTelemetry spans use a custom SQLite exporter. A local FastAPI service exposes Prometheus metrics and read-only trace/evaluation summaries. Grafana shows all selected metric types, a geographic map, the illustrated moving team, evaluation outcomes, AI token usage and latency. [Grafana setup](docs/QUICKSTART.md) explains the optional local dashboards.

## Care and community

Fairplay’s organized burro racing began in 1949 and recalls mining heritage. WPBA recommendations describe a runner and burro finishing as a team, prohibit riding, and emphasize humane treatment. Published race examples extend beyond Colorado to Arizona, California, New Mexico and Tennessee; this is not an exhaustive or current calendar. Local event procedures vary. The mining claim-race origin is a legend, not a verified founding event. [Primary source notes](docs/SOURCES.md) distinguish history, recommendations and our hypotheses.

Animal concerns require direct observation and qualified review. A human support request is voluntary and is not a diagnosis. HR, pace and stops cannot tell this prototype how Miles or the runner feels. The community vision includes practice before racing, separate return evidence during support, and a private, voluntary debrief afterward. Organizer, handler, runner and veterinary interviews have not yet validated these needs.

![Illustrated community vision](assets/community.png)

Read [ethics and animal care boundaries](docs/ETHICS.md) and [security scope](SECURITY.md). Submission links appear in `data/submission-links.json` when the video and Google Doc have been published.

The repository contains AI-generated illustrations and synthetic narration. Saved [image prompts](docs/IMAGE_PROMPTS.md) explain the reconstruction. The actual code repair and test evidence are reproducible; no footage, field incident, user testimonial or agent reasoning trace has been invented.
