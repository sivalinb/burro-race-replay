# Local setup and private data

Run the commands in the README from this directory. Python 3.12 is tested. The no-key public fixture is generated locally; no private export ships in Git.

## Import your own selected workout

```sh
python scripts/import_workout.py --help
python scripts/augment_watch.py --help
```

Use the export path and an exact workout start from your export. In this build the selected start was `2026-09-19 10:31:00 -0600`; do not substitute the latest workout. Import GPS/HR/splits into `private/workout.sqlite`, then augment that same database from the same Health export. The augment script selects the same start, the watch source name and only the numeric types appearing in that workout’s exported statistics. Missing sensor fields remain absent. Do not commit exports or generated databases. Review your own route privacy before sharing screenshots.

## Optional Grafana

Install a local Grafana distribution from [official downloads](https://grafana.com/grafana/download) and the signed **frser-sqlite-datasource** and **gapit-htmlgraphics-panel** plugins from the Grafana catalog. This build used Grafana 12.1.1, SQLite datasource 4.0.6 and HTML Graphics 2.2.3. Keep the plugins in a task-specific directory; do not alter another Grafana installation.

```sh
python scripts/build_community_dashboards.py
python scripts/run_local.py --public-preview \
  --grafana-home /absolute/path/to/grafana \
  --plugins /absolute/path/to/task-specific/plugins
```

The launcher provisions three dashboards and read-only datasource options. [Grafana](http://127.0.0.1:3047) binds to loopback with anonymous Viewer for this single-user demo. Its random local admin password and state are generated under ignored `runtime/`. The private watch dashboard exists only when a private workout exists. Dashboard defaults use the workout’s actual time range.

- `/d/burro-community-watch`: private full watch data, actual coordinates and illustration following timestamps.
- `/d/burro-community-public`: fictional course and sample readings for public recording.
- `/d/burro-community-ops`: measured protocol evals, sanitized spans and AI usage.

Grafana Geomap/HTML replay can load public OpenStreetMap tiles. The course points are served by the local datasource; ordinary tile requests can still reveal the approximate map area to the tile provider. The self-contained Streamlit canvas needs no external tiles. Neither map is an animal GPS record.

## Optional live AI

Set `BURRO_FIREWORKS_KEY_FILE` to a local secret file path, or `FIREWORKS_API_KEY` in the process environment. Optional adapters use `BURRO_OPENAI_KEY_FILE` / `OPENAI_API_KEY` and `BURRO_MISTRAL_KEY_FILE` / `MISTRAL_API_KEY`. The private `.streamlit/secrets.toml` can hold only these path settings. Never add credentials to code. Recorded proposals remain available if a provider rate-limits.

```sh
python scripts/run_ai.py --help
```

Only curated public summaries are sent to the configured external model. Provider billing and retention follow that account’s settings; a local egress allowlist does not establish a provider privacy guarantee.

## Build / verify

```sh
python -m pytest -q
python scripts/evaluate.py
python scripts/scan_public.py
python scripts/build_visuals.py
```

The last command writes editable SVG diagrams. PNG previews supplied in the repository were rendered from those SVGs with Sharp. Grafana, PNG rendering and video production are optional extras; the app and protocol evaluations require no Node installation.
