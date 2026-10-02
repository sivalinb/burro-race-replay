# Siva & Miles: Keeping a Living Tradition Alive

Five-minute film with the approved spoken script, male Deepgram Orpheus narration, and a six-part opening agenda. The video shows Siva’s real Apple Watch route and measurements; support scenarios are labeled as rehearsals. Raw watch files are not published.

Opening agenda: tradition, partnership, problem, demo, evidence, community vision.

## 00:00–00:20 · Meet the team

Meet Siva, the runner, and Miles, his burro. Together, they represent a tradition built on endurance, history, and partnership. Siva's project asks how Codex and AI can help more people understand that tradition, respect its animals, and carry its values forward.

Visual: Open with the existing Siva-and-Miles illustration. Label the human Siva — runner and the animal Miles — burro. Title: Keeping a Living Tradition Alive. Label illustrations and narration as AI generated. Show the six-part agenda alongside the illustration for the first 20 seconds.

## 00:20–00:55 · What is burro racing, and where did it begin?

In pack burro racing, a person runs on foot alongside a donkey, connected by a lead rope. The team finishes together. Fairplay's race began in 1949, with competitors traveling from Leadville to Fairplay. It celebrates burros' role in Colorado's mining history, remembered through the pack saddle, pick, shovel, and gold pan. Recognized as Colorado's summer heritage sport in 2012, the tradition now reaches communities in Arizona, New Mexico, California, Tennessee, and Idaho.

Visual: Illustrated mining scene, clearly labeled illustration. Timeline: 1949, Leadville to Fairplay; 2012, Colorado summer heritage sport. Highlight Colorado, Arizona, New Mexico, California, Tennessee and Idaho as examples from the association's calendar. Small source caption with Fairplay history and WPBA links. Do not suggest that Siva's recorded route is the historic Fairplay course.

## 00:55–01:20 · What is worth preserving?

For athletes, the challenge includes endurance, patience, and communication. For the community, it carries local history and shared celebration. For Miles and other burros, individual needs and humane treatment matter. Siva's vision of wellness makes room for rest, care, and choosing to stop. Fairplay describes nearly one hundred racers and burros at its event: a small community with a story worth sharing.

Visual: Show the team illustration beside three simple labels: athletic effort, animal care, living culture. Caption: Fairplay organizer describes nearly 100 racers and burros at its event; this is not a national count. Rules vary by event.

## 01:20–01:50 · The concrete problem

The project starts with a practical question: when a team stops racing, how do we keep both teammates accounted for? Fairplay's guidance makes runners responsible for arranging transportation off the course. Imagine the runner has returned, but the burro's handoff is still unconfirmed. A single completed checkbox hides that uncertainty. This prototype rehearses the return process with separate human and animal records, transport checks, and explicit confirmations.

Visual: Show Fairplay's guidance that runners organize transport off the course. Transition to the prototype's two separate return records. Clearly label the scenario Rehearsal — what if a team withdraws? Do not depict this as a real incident involving Siva and Miles.

## 01:50–02:25 · The real run and the demo

Here is where Siva actually ran, reconstructed from his Apple Watch GPS. His selected workout recorded nine point seven seven kilometers over one hour, forty minutes, and eighteen seconds. The illustrated Siva-and-Miles marker moves along that real route. Streamlit provides the interactive replay; Grafana shows the map and ten exported metric types, including heart rate, power, stride, speed, and energy. These measurements describe Siva's effort. Miles did not wear a tracking or biometric sensor.

Visual: Capture local real-data Streamlit mode and Grafana burro-community-watch. Show the actual geographic route and surrounding map context with the illustrated Siva-and-Miles marker moving along it. Label Real Apple Watch route — Siva's recorded run and Illustrated replay. Show distance, elapsed time, HR and other actual exported workout metrics. Miles was not independently tracked.

## 02:25–03:05 · What Codex and AI actually did

Codex helped research the domain, import the watch data, build the application and dashboards, and implement and test the return logic. The design turns a broad concern into something software can check: what evidence is still missing for each teammate? OpenAI's gpt-oss model, hosted on Fireworks, proposed five scenarios within predefined failure categories, using public source summaries. Python and Pydantic validate their structure. Each proposal still requires factual review. ImageGen created the illustrations; Deepgram supplies the narration.

Visual: Animate the existing architecture diagram: Watch export → Python/SQLite → Streamlit/Grafana; public source summaries → gpt-oss on Fireworks → structured proposals → review → bounded rehearsal. Technology chips: Codex — build and tests; gpt-oss-120b/Fireworks — five proposals; ImageGen — illustrations; Deepgram — male narration in this revision. Separate API adapters and future options must not be presented as successful live calls.

## 03:05–03:45 · Demonstrate the repair and the evaluations

Now move through the rehearsal. We deliberately introduced a faulty version that closes the case when the runner returns. The repaired version stays open while the burro's handoff or required review is missing. It also checks delayed reports, incorrect identities, and transport constraints. In one hundred generated test cases, the faulty version closed eighty-seven cases incorrectly. After the repair, that count fell to zero. One hundred fifty additional generated cases also passed. These results test the software's defined behavior; field validation remains ahead.

Visual: Move the rehearsal slider to 160 seconds. Show the intentionally faulty baseline marked resolved beside the repaired version showing missing evidence. Move to 240 seconds only after the simulated confirmations arrive. Then show evaluation chart: 100 generated cases, 87 false closures before, 0 after; 150 additional same-grammar cases, 0 mismatches. Caption: Seeded educational fault; synthetic protocol tests; not an observed race incident or field safety study.

## 03:45–04:20 · Observability, guardrails, and security

Observability makes the process inspectable. Grafana displays evaluation outcomes, OpenTelemetry traces, and the measured model call's latency and token usage. Prometheus-format metrics expose application counters. Guardrails reject malformed proposals, unknown source identifiers, and requests for automatic intervention. Unsupported claims are flagged for review. The scenario model receives only approved public source summaries; no GPS or heart-rate samples are sent to it. Raw watch files and credentials remain outside the public repository.

Visual: Show Grafana operations dashboard, sanitized OpenTelemetry trace table, model token/latency panel and the guardrail results. Put 1,206 input tokens, 1,226 output tokens and 6.89 seconds on screen rather than reciting every number. Show public source allowlist, schema checks, claim-review flags, local raw watch files and excluded credentials. Role labels are simulation inputs, not authenticated permissions.

## 04:20–05:00 · Ethical AI and the future of the tradition

Ethical AI here supports learning and preparation. The watch cannot tell us how Miles feels, and the model has no authority to approve care decisions. Handlers, race officials, and veterinarians retain judgment. The next step is community collaboration: preserving verified local stories, helping newcomers understand the sport, and teaching respect for animals, with consent and community ownership. The prototype needs authenticated permissions and field evaluation before operational use. Codex helped turn Siva's experience into a working foundation for that vision: keeping a living tradition alive through understanding, partnership, and care.

Visual: Return to the team illustration and community scene. Separate Built today — replay, rehearsal, evaluations from Community vision — locally reviewed history, newcomer education, participant-controlled stories. Display qualified human review, consent, community ownership and event-specific rules. Finish with public repository link. Do not imply measured welfare benefits, community adoption, clinical assessment, or already implemented history-archive features.

## Participation research

No defensible nationwide percentage of U.S. athletes who participate in pack burro racing was found in the reviewed public sources. SFIA's published list of 92 single-sport reports has no burro-racing category. Fairplay's organizer describes nearly 100 racers and burros at its event, which is not a count of unique nationwide participants. A valid percentage would require a same-year, deduplicated nationwide participant count and an explicitly defined comparable athlete denominator. Do not claim <0.1%, 0.01%, or any other guessed percentage.

## Sources

- [Fairplay Burro Days history](https://burrodays.org/history/)
- [WPBA history and Colorado heritage recognition](https://www.packburroracing.org/about)
- [WPBA recommended rules; individual event rules can differ](https://www.packburroracing.org/programs/rules)
- [WPBA calendar; examples of current race communities](https://www.packburroracing.org/races)
- [Fairplay participation context and return transportation guidance](https://burrodays.org/races/burro-race/)
- [SFIA published 2026 single-sport report categories](https://sfia.org/resources/list-of-2026-single-sport-reports-available/)
- [Donkey behaviour, individual variation and companion bonds](https://www.ivis.org/library/clinical-companion-of-donkey-2nd-edition/behaviour)
- [Deepgram Orpheus male narration voice](https://developers.deepgram.com/docs/tts-models)
