# AI and technology map

| Technology | Where used | Evidence / status |
| --- | --- | --- |
| Codex | Domain analysis; code; seeded-fault repair; tests; app, dashboard and artifact construction | Used throughout this build; code and regression commands are inspectable |
| OpenAI gpt-oss-120b on Fireworks | JSON-schema fictional scenario proposals from allowlisted public summaries | Successful final call: 1,206 input / 1,226 output tokens, 6.89 s, five schema-valid proposals; no raw Health/GPS/HR sent |
| OpenAI Responses API | Optional structured exploration adapter, `store=False` | Implemented; live attempt HTTP 429, no successful API generation claimed |
| Mistral chat API | Optional alternate exploration adapter | Implemented; live attempt HTTP 429 |
| ImageGen | Illustrated Siva/Miles marker and three community scenes | Used; generated assets and saved prompts |
| Deepgram Aura 2 Orpheus | Disclosed male synthetic narration for the current five-minute film | Used live; the owner explicitly authorized the script, including distance/duration totals, to be sent. No raw GPS or HR samples, radio audio or voice cloning |
| Pydantic | Strict events, scenario inputs, model output and extra-field rejection | Running; `burro/models.py` and adversarial checks |
| Python / SQLite | Selected workout import; deterministic event reconciliation; read-only watch analysis; local observability storage | Running; ten exported metric types plus GPS/HR/splits |
| Streamlit / Plotly / canvas | Eight-page demo, interactive chart and timestamp animation | Running; public UI screenshots and smoke evidence |
| OpenTelemetry SDK | AI/evaluation spans → custom SQLite exporter | Running; trace attribute allowlist excludes prompts and biometrics |
| Prometheus client / FastAPI | Read-only loopback `/metrics`, `/evals`, `/traces`, `/health` | Running; Grafana uses SQLite operational storage, not a Prometheus server |
| Grafana / SQLite datasource / HTML Graphics / Geomap | Complete watch dashboards, map, moving illustration and operational outcomes | Running locally; query verification evidence |
| GitHub Actions | Tests, deterministic protocol evals and public artifact scan | [Published checks passed](https://github.com/sivalinb/burro-race-replay/actions/runs/36964434529); code validation and current documentation changes have distinct commit histories |
| Pinecone / Neo4j | Possible future versioned public-rule retrieval and larger relationship graphs | Not invoked; unnecessary for this small prototype |
| Deepgram radio transcription / LangSmith | Possible opt-in volunteer radio transcription; hosted sanitized evaluation traces | Not invoked; distinct from the TTS actually used |
| Gemini / Nebius / You.com / Cloudflare | Possible alternative models, critique, discovery or hosting after validation | Not invoked; having credentials does not establish use |

## Boundaries between AI and executable authority

1. Curated public summaries enter an allowlisted request. Watch measurements do not.
2. The model returns structured hypotheses with recognized citation IDs and explicit simulation/human-review flags.
3. Pydantic validates shape. Conservative phrase checks flag some unsupported source or sensor claims. Neither proves factual grounding.
4. A candidate can map only to a predefined failure family. Its complete natural-language story is not evaluated.
5. The deterministic reducer and separate oracle execute typed synthetic events. No AI output authorizes transport, clears review or confirms a real return.

The first successful generation demonstrates why structured output is insufficient: four of five proposals triggered the original source phrase checks. The final generation also needs review; extended checks flag electronic handoff rules, tag rules, equipment claims or individual welfare predictions absent from the supplied summaries. Both sets of outputs are retained as model output, not validated race procedures.

Source links: [Fireworks structured responses](https://docs.fireworks.ai/structured-responses/structured-response-formatting), [gpt-oss-120b model](https://fireworks.ai/models/fireworks/gpt-oss-120b), [OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs), [Deepgram TTS](https://developers.deepgram.com/docs/text-to-speech).
