# Between Hoofbeats | Siva & Miles

*Four hooves. Two feet. One team.*

## Meet Siva and Miles

I'm Siva, a Colorado-based software engineer who works in observability and enjoys endurance sports. Miles is my burro (donkey) and race partner. In Colorado's pack burro races, a runner travels on foot alongside a burro, carrying forward a tradition rooted in the state's mining-town history.

## Why I built this

I wanted a way to revisit our time on the trail, understand what my watch recorded, and share the story of a sport many people have never heard of. Grafana lets me bring the route, measurements and moments of a race together in one interactive journal.

The finish line belongs to both of us. Miles is more than a metric.

## What the dashboard does

- Replays a selected workout on a map, with playback and an interactive timeline. The public example is fictional; a recorded outing can be opened locally.
- Explores pace, distance, elevation, runner heart rate and kilometer splits.
- Distinguishes watch pauses and GPS gaps from actual movement, without inventing missing measurements.
- Introduces pack burro racing and keeps care decisions with people. Miles’s actual pace, heart rate and hydration were not measured; the example signals are fictional.

## See it in action

![Between Hoofbeats Grafana replay: animated team, real Colorado topography and synchronized trail stats](docs/images/award-replay.jpg)

*Fictional replay on real, credited USGS topography. The route and telemetry in these screenshots are generated examples, not my recorded route.*

![Native Grafana stats, pace, elevation, heart rate and split analysis](docs/images/award-analysis.jpg)

## How it works

`Apple Watch export → Python importer → local SQLite → Grafana → interactive race journal`

- **Ingestion:** Python imports one selected workout from an Apple Health export or GPX file and validates timestamps, units and GPS segments.
- **Storage:** SQLite keeps the selected workout local. The Grafana data source is read-only.
- **Visualization:** Grafana native Stat, Time series, Bar chart, Table and Geomap panels, plus HTML Graphics, Business Text and Business Charts.
- **Replay:** A shared elapsed-time cursor synchronizes the map and readouts. Null values remain unavailable rather than becoming zero.
- **Privacy:** The separately hosted Grafana Cloud demo uses generated replay data and a route-free outing summary via Infinity; exact workout routes and individual health readings stay local. The watch summary does not establish Miles’s presence or explain why a runner slowed. This repository documents the reproducible local SQLite implementation, not the exact hosted dashboard JSON.

## Explore the project

- [Detailed project handbook](docs/project-handbook.md) — full architecture, original dashboard and setup
- [Run the Grafana edition](docs/golden-grot.md) — local quickstart and fictional demo
- [Design and story](docs/award-story.md) — decisions, data provenance and reproducibility
- [Community rehearsal](community-rehearsal/README.md) — culture, care and software experiments
- [Automated checks](https://github.com/sivalinb/burro-race-replay/actions/workflows/award-dashboard.yml)

