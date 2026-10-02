# Siva & Miles: keeping a living tradition alive

I am Siva, the runner. **Miles is the name of my burro.** Our real Apple Watch replay became the starting point for Burro Race Rehearsal, a working Codex project that connects a distinctive sporting tradition with a practical software question: when the runner returns, is the whole team accounted for?

![The runner and Miles, an AI-generated illustration](../assets/siva-and-miles.png)

## A sport shaped by partnership

Pack burro racing pairs a runner on foot with a donkey, joined by a lead rope and finishing as a team. Fairplay’s organized race began in 1949 with a Leadville-to-Fairplay challenge. Pack saddles, picks, shovels and gold pans recall mining-town heritage. Colorado recognized the sport as its summer heritage sport in 2012. Published race examples also reach Arizona, New Mexico, California, Tennessee and Idaho. [Burro Days history](https://burrodays.org/history/), [WPBA history](https://www.packburroracing.org/about), [race examples](https://www.packburroracing.org/races).

For athletes, the sport asks for endurance, patience and communication. For burros, humane treatment and attention to individual needs matter. For communities, it carries local stories and pride. My wellness vision includes a bond outdoors, room to rest and voluntary withdrawal. Technology could help people already sustaining this tradition share knowledge and prepare together.

## The problem and the working solution

Fairplay’s participant guidance makes runners responsible for arranging transport off the course. That prompted a design hypothesis: support software that closes a record on the runner’s return alone could hide an unconfirmed burro handoff. This is a software rehearsal, not an allegation about an event. [Participant guidance](https://burrodays.org/races/burro-race/).

The prototype keeps separate evidence for the runner and burro, any configured review and feasible transport. A typed event reducer checks identities and declared roles, ignores duplicate event IDs and handles delayed reports without inventing confirmations. Missing evidence stays visible until the agreed confirmations are present. All care incidents and companion/transport constraints are staged inputs; a companion requirement is not an official universal race rule.

## Grounded in my real run

The selected export records **9.77 km in 1h 40m 18s**, with 5,975 GPS observations, 1,201 heart-rate samples and ten numeric metric types: steps, distance, active and basal energy, heart rate, running power, speed, stride length, ground contact time and vertical oscillation.

The current film and Google Doc show the **real Frederick, Colorado course**. Streamlit and Grafana replay the run, with an illustrated runner and Miles moving by my Watch timestamps. Miles has no separate tracking sensor. The video is an illustrated replay and actual application capture, not recorded race footage. Raw Watch files stay local; the public repository provides labelled aggregates and fictional fixtures for reproducible setup.

## What Codex and AI made possible

Codex connected domain research to executable software: the importer, typed simulator, separate oracle, seeded baseline and repair, interface, dashboards, regression checks and illustrated materials. The unusual contribution is a rehearsal for a participant team with two different care needs, grounded in a personal run.

OpenAI’s open-weight **gpt-oss-120b on Fireworks** proposed five structured fictional cases from allowlisted public summaries. The bounded families cover a missing burro handoff, delayed report, wrong identity, capacity conflict and companion conflict. Pydantic checks structure and recognized citation IDs. Source flags prompt human review; the simulator evaluates the predefined family rather than the full generated narrative.

ImageGen created the illustrations. Deepgram Aura 2 Orpheus created the current film’s disclosed male synthetic voice without cloning. The owner explicitly authorized its narration script, including workout totals, to be sent to Deepgram. OpenAI Responses and Mistral adapters were implemented, but their live attempts returned HTTP 429. [Detailed technology map](TECHNOLOGIES.md).

![Illustrated architecture](../assets/architecture.png)

## Inspectable evidence and observability

The same 100 synthetic protocol cases produced **87 false closures with the intentionally faulty baseline and zero with the repair**. Another 150 seeds from the same grammar passed. Saved regression logs and a separately implemented oracle make the comparison reproducible. These checks measure the specified software protocol; welfare benefits and field safety have not been established. [Evaluation evidence](../evidence/evaluation.json), [validation scope](VALIDATION.md).

OpenTelemetry records sanitized spans through a custom SQLite exporter. Prometheus client metrics and read-only FastAPI summaries expose the work. Grafana displays evaluation results, AI usage and latency alongside the workout dashboards. The measured AI call used 1,206 input tokens, 1,226 output tokens and 6.89 seconds. Across the dashboards, 61 queries returned without errors and marker movement was verified. There is no Prometheus server in this prototype.

## Ethical AI that supports the community

Miles is an individual teammate. My Watch cannot tell the software how he feels. Direct observation, experienced handlers and qualified veterinary judgment guide animal care. Human requests for rest or a return are heard without blame or inferred mental-health labels.

AI organizes questions and evidence. It cannot confirm a real return, approve transport or clear a care review. Source checks flagged unsupported claims in four of five proposals, and every proposal remains pending human factual review. Seven output and data-boundary checks pass. Raw Watch files and credentials stay outside public Git. Local services and read-only analysis limit the prototype’s scope; shared deployment still needs authenticated roles, agreed access, consent, retention and a manual fallback. [Ethical care](ETHICS.md), [security scope](../SECURITY.md).

## A community-led future

The next step is co-design with organizers, runners, handlers and veterinary professionals, followed by an agreed rehearsal pilot. Longer term, Codex could help small clubs maintain event-specific preparation tools, source-checked newcomer guides and permission-based collections of local stories and photographs. Communities would choose what to share and how their traditions are represented.

The aim is clearer preparation, easier volunteer coordination and more people learning to respect burros while the sport’s culture remains in the hands of its community. These are goals to evaluate, not outcomes already measured.

![Illustrated community vision](../assets/community.png)

[Public project and code](../README.md) · [Current five-minute film](https://drive.google.com/file/d/18jezVCzsCnh6iv7E_mOolzl-FNVlQxzZ/view) · [Illustrated Google Doc](https://docs.google.com/document/d/1mOBDcrNaLblxCMaE1zvC-aZIFczav-zIV4z5xgSdvmU/edit) · [Primary source notes](SOURCES.md).

The repository is public. The Google Doc and video currently require owner-granted Drive access.
