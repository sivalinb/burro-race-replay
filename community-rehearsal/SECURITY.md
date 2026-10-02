# Security scope

This is a single-user local rehearsal prototype. Use it on loopback with local files. Do not expose these services to the internet as a live event control system.

## Implemented controls

- Private exports, selected watch databases, exact route, biometrics, credentials and local service config are ignored by Git. The public artifact scan checks tracked/staged file names and credential patterns before publication.
- Watch queries use SQLite read-only connections; Grafana datasource provisioning uses `mode=ro` and disables database attach. These reduce accidental writes, not all host compromise risk.
- External model inputs use a positive allowlist of four public summary fields. The UI supplies no arbitrary URL fetch, model shell tool or file browser.
- Pydantic forbids extra fields and checks IDs, manifests and event clocks. The reducer rejects wrong team/animal identity and unauthorized declared role, and ignores duplicate event IDs.
- Model output must be explicitly simulated and require human review. No provider output is an action approval, animal diagnosis or real return confirmation.
- OpenTelemetry attributes use an allowlist. Public evidence contains model output and synthetic protocol results, not private watch readings, prompts containing private files or API keys.
- Streamlit, Grafana and the read-only API bind to `127.0.0.1`. Grafana uses anonymous Viewer for local demonstration, disables analytics, and stores a generated admin password in ignored local state.

The `BURRO_PUBLIC_MODE` flag is a recording aid, not an authentication boundary. Declared event roles are simulation labels, not verified real identities. Citation IDs and phrase checks are not complete prompt-injection or factuality defenses. Regex scanning can miss novel secret formats. Dependency versions are pinned for repeatability, not claimed to be vulnerability-free. The downloaded Grafana distribution was not subjected to a full supply-chain audit.

## Before deployment

Design actual identity, access control, consent, encryption, retention/deletion, audit trails, event procedures, escalation ownership and qualified handler/veterinary review with the community. Test offline operations and recovery on an agreed protocol. Review map tile egress and model provider retention settings. Treat model-generated plans as untrusted suggestions. This repository does not claim those production controls already exist.

If you identify a defect, report a minimal reproduction without private health data or credentials through the repository’s existing issue channel.
