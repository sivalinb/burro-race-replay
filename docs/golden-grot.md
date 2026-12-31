# Golden Grot edition: Siva & Miles

**Status:** Separate native-dark Colorado field journal and read-only datasource; fictional-only preview.
The original dashboard UID, default build, default demo and install behavior are retained.
No private workout data was needed or used to create the award examples.

## What changes

- A short newcomer introduction explains that Miles is a burro (donkey), with links to the sport and Colorado races. Equal-height care and companion panels use Grafana’s native dark canvas; the custom panels have transparent backgrounds. The introduction and toolbar link directly to the public GitHub project.
- The introduction links to the previously published real workout summary (9.77 km, 1:40:18 elapsed; calculated 10:16/km elapsed average). Exact GPS and HR samples stay local. The watch summary records the runner’s outing, not Miles’s presence or the cause of slowing. Displayed replay data provenance is independently labelled.
- A question-first debrief above the map uses the same existing replay calculation and jump controls, without new queries or invented findings.
- Replay first, with a responsive side panel showing the latest recorded route sample
  and independently recent runner HR at the current cursor.
- Three jump buttons: slowest full kilometer, first recorded watch pause, longest
  unconnected GPS interval outside known pauses. A split's time can include pauses
  and elapsed recording gaps; they are observations, not inferred causes.
- Connected track time is the sum of adjacent same-segment intervals divided by the
  workout's elapsed duration. In the hosted fictional replay, 94.6% is displayed as 95% when rounded to a whole percent. This is not GPS accuracy, sensor completeness, actual outing coverage, or a motion percentage.
  GPS snapshot values are withheld when a connection is unknown or the watch is
  paused; runner HR is withheld after 30 seconds without a prior accepted sample.
  A query failure clears the insight values rather than showing stale ones as current.
- Two Grafana Business Text panels: data-driven field journal and human-care notebook.
- Two Grafana Business Charts panels: split fingerprint (pace versus positive climb, partial split visibly distinct) and invented companion signal time series. The fictional burro pace, heart rate and **unitless** hydration index are mathematical demo inputs, not biological estimates or thresholds. They are gated on the database's synthetic flag, also shown at the cursor, and always blank for recorded workouts.
- Real public-domain Colorado photography from NARA/USFWS and actual georeferenced USGS Topo rasters centered on Frederick and Vail are included with visible source credits. The lines over those real maps are invented and not a navigable course. The real local workout retains the existing OpenStreetMap basemap and recorded GPS coordinates.
- Ten existing Grafana native analysis panels remain below the editorial panels. All award replay panels identify the selected workout as fictional preview or recorded locally via the origin banner and panel descriptions. The public hosted dashboard explicitly labels generated runner, course and companion panels as fictional replay.
- Two fictional datasets: the original invented route and a separate signal-gap
  variant. The latter has a recorded pause, an independent GPS discontinuity and a
  missing HR interval. Neither is a measurement of Siva, Miles or a real location. Miles’s actual pace, heart rate and hydration were not measured.
- The care notebook’s 87 → 0 false closures refers to [100 staged software scenarios](../community-rehearsal/evidence/evaluation.json); the research also evaluated 150 held-out synthetic cases. These are software evaluation results, not observed race outcomes or animal-health evidence.

## Run with the existing Grafana installation

The repository builds the local SQLite-backed dashboard. The separately hosted Cloud demonstration queries public-safe generated replay data and a route-free summary through Infinity; this source is not an export of the exact current Cloud dashboard.

From the repository, with the existing supported Grafana/plugins. Tested front-end versions: Grafana 12.1.1, HTML Graphics 2.2.3, Business Text 6.2.0 and Business Charts 7.2.2. SQLite plugin 4.0.6 is the existing data source; use the pinned versions with Grafana 12.1.1 (newer Business Text/Charts releases may require Grafana 12.3+). If missing, install the two community panels through the Grafana plugin catalog or use the existing installer’s explicit `--install-plugins` flag with your server-admin approval. Do not upgrade the original environment automatically.

```sh
python3 scripts/make_demo.py --variant award-gap --db runtime/award.sqlite
python3 scripts/build_dashboard.py --edition award
python3 scripts/install_grafana.py --edition award --db "$(pwd)/runtime/award.sqlite" --url http://127.0.0.1:3030 --dry-run
python3 scripts/install_grafana.py --edition award --db "$(pwd)/runtime/award.sqlite" --url http://127.0.0.1:3030
```

Use the server-visible absolute database path (container path where appropriate).
The installer retains its checks and refuses conflicting source configuration; it
creates a separate dashboard `burro-race-golden-grot` and datasource
`burro-race-award-sqlite`. Do not overwrite the existing dashboard or DB.
The award datasource can later use a separately imported supported workout,
read-only and locally, using the existing importer instructions. Do not post private
recordings or exported health data. On a second installation, use the edition's
explicit `--overwrite` only if you intend to update that edition.

## Portable offline preview

```sh
python3 scripts/make_award_preview.py
```

Open `runtime/golden-grot-preview.html` in a desktop browser. It uses the exact
award panel HTML/CSS/JS and actual SQLite query results **from two generated
fictional workouts**, without a server, account, or remote request. It is an
interactive panel harness, not a hosted Grafana dashboard and not a substitute
for validating the Grafana installation. It contains only fictional frames, source
code, existing public project illustration and credited public-domain imagery. The Business Text and Business Charts panels, care notebook and native analysis panels remain available in the actual Grafana dashboard. See [asset provenance](../assets/award/README.md).

## Verification

```sh
python3 -m unittest discover -s tests -v
node tests/test_replay.cjs
python3 scripts/build_dashboard.py --check
python3 scripts/build_dashboard.py --edition award --check
# Optional: requires a supported installed Playwright browser.
python3 scripts/make_award_preview.py
python3 tests/browser_award.py
```

The award tests cover source/dashboard isolation, all 23 query refs for both
SQLite fixtures, synthetic companion suppression for recorded workouts, pause
and GPS-gap selection, HR staleness, empty states, split ranking, and error
invalidation. Browser test checks desktop/mobile sizing, real georeferenced map
selection, actual controls, fixture switching, missing signals, no external
requests and no JS errors. As a separate renderer verification, an isolated
Grafana 12.1.1 browser received SQL-evaluated fictional frames through a test
adapter; Business Text and Business Charts actually rendered and all 25 refs
(including two additional native Geomap segment refs) were exercised in the 19-panel split-layout preview, including the synchronized race-moment buttons, separate cursor and quality panels. That
fixture adapter is not the native SQLite plugin. In the cloud test environment the real Grafana 12.1.1 process
started, but its SQLite plugin could not open the Unix socket under the sandbox.
Prior 15-panel edition: native Grafana + SQLite end-to-end verification passed on December 30, 2026 on macOS with Colima and Grafana 12.1.1. All four pinned catalog plugins loaded; the original and award installers queried the native SQLite source, saved isolated 11- and 15-panel dashboards, and the actual award dashboard rendered in the browser. The slowest-split jump paused at Km 5; the GPS-gap jump withheld all GPS and fictional companion values while independently fresh runner HR remained available. Both Business Text and Business Charts panels rendered. All 17 Python and 14 JavaScript tests passed, including non-overlapping panel layouts and equal-height care/companion panels. The native browser test confirmed the introduction fits at laptop and desktop widths, and the care card fills its 528 px content panel exactly. The revised 19-panel edition also passed native verification on December 30: the installer accepted all 23 main query refs and the actual Grafana browser verified synchronized slowest-split, GPS-gap and watch-pause jumps, missing companion and GPS data, available independent runner HR, and visible timeline bands. The introduction fit at 1280px laptop width (337px content and scroll heights); the care card fit at desktop width (528px). There were no page errors. The repository screenshots now show the native 19-panel dashboard. The running instance uses only two generated fictional workout databases and listens on localhost.

The repository includes a separate native integration job: `bash scripts/test_native_award.sh`. It launches an isolated, loopback-only Grafana 12.1.1 Docker container using four pinned plugins; the original and award dashboards must each pass their actual API queries and remain separate. Only the two fictional fixtures are mounted. See its [current CI result](https://github.com/sivalinb/burro-race-replay/actions/workflows/award-dashboard.yml); a CI pass demonstrates reproducible installation, not continuous operation of a personal instance.

## Contest submission gate

- Confirm the entrant owns the dashboard and has the necessary rights, has not
  already entered the Personal category this year, and satisfies the contest rules.
- The split-panel edition was verified in the local Grafana instance with official pinned plugins on December 30, 2026 and fresh actual Grafana screenshots were captured. Refresh screenshots if the dashboard changes using *only* a generated fictional dataset, and confirm the instance remains maintained. Public shareable screenshots are
  accepted by the organizer, but they do not prove live/current maintenance by
  themselves.
- Review [award rules](https://grafana.com/legal/golden-grot-awards-rules-and-regulations/),
  including the perpetual reuse license for submitted materials. No submission has
  been made. [Portal](https://pretalx.com/grafanacon-2027/cfp) closes Jan 11, 2027
  at 9:59 p.m. Mountain.
