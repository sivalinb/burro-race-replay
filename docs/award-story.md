# Between Hoofbeats: observability on four hooves and two feet

## The personal story

I enjoy Colorado endurance events, and pack burro racing gives the finish line a
different meaning: Siva is the runner, Miles is the burro, and they finish as a
team. The original Apple Watch workout became an interactive Grafana replay.
The next question was more interesting than a finishing time: where did the runner
slow down, what does the watch record, and what do I still need to learn by
paying attention to my teammate? The watch summary alone does not establish
Miles’s presence or the reason for slowing.

The field journal is deliberately a replay, not a live animal tracking system.
It combines a real geographic basemap with an illustrated moving partnership.
The public Colorado routes and measurements are fictional for privacy; the
original local import remains a recorded runner workout; Miles’s actual pace,
heart rate and hydration were not measured. During an unknown GPS
interval the trail is visibly broken. Without fresh recorded heart-rate data the
reading becomes unavailable. When the dataset is real, imaginary companion
signals disappear entirely. A handler's direct observations and qualified
veterinary judgment remain essential.

## A 60-second walkthrough

- **0–15 s: the partnership.** Start at the dark Colorado field journal and
  introduce the two teammates. The topography and historical image locate the
  story in a real landscape.
- **15–30 s: find the slow kilometer.** Jump to it; inspect elapsed pace,
  positive climb, a watch pause and the timestamp-aligned runner signals.
- **30–45 s: the missing signal.** Jump to the GPS gap. The track stops instead
  of inventing a path; independently fresh runner heart rate can still appear.
- **45–60 s: the second teammate.** Show the care notebook, then the explicitly
  imaginary companion time series. Explain that telemetry assists a question;
  it does not clear an animal to race. Finish with the public reproducible
  fixture and the private local-workout path.

## Why these Grafana panels

| Panel | Question it helps answer |
| --- | --- |
| HTML Graphics | Where were we at this instant, and is the route data trustworthy? |
| Business Charts | Which full kilometers were slower, how does climbing compare, and how would separate companion streams look in a simulation? |
| Business Text | What is the story behind the data, and which observations require a human? |
| Native Geomap, Stats, Time series, Bar chart and Table | What do the recorded workout and its individual splits actually contain? |

The unusual panels are used for distinct jobs. They complement 10 native panels
and the local numbers are queried from SQLite rather than typed into screenshots.
The separately hosted Cloud dashboard uses Infinity for generated replay data and
its route-free public summary. This repository is the reproducible local implementation,
not a copy of the latest hosted JSON.
The [source and image credits](../assets/award/README.md) identify the actual
public-domain Colorado photographs and USGS maps.

## Reuse

A runner or hiker can import a supported Health export or timestamped GPX
locally and replay a different outing. The same elapsed-time and signal-gap
logic generalizes to cycling, trail running and other recorded outings.
Additional companion sensor streams would require their own consent, reliable
provenance, appropriate sensors and expert interpretation; this project does
not establish biological validity, field adoption or animal welfare outcomes.

The independent [community support rehearsal](../community-rehearsal/README.md)
explores a second question with the same principle: do not close a support
record until the evidence is present. Its staged software evaluation of
100 staged software cases produced 87 → 0 false closures; 150 held-out
synthetic cases were also evaluated. The [evaluation artifact](../community-rehearsal/evidence/evaluation.json)
is software evidence, not an actual race incident report or a claim about animal safety.

## Evidence and constraints

See [setup, tests, and status](golden-grot.md) for reproducible steps. The current repository images are actual browser screenshots of Grafana 12.1.1 with its native SQLite plugin and fictional generated workout data. Native integration passed on December 30, 2026 with the pinned SQLite plugin in the locally running Grafana 12.1.1 container, including all saved dashboard queries and browser interaction with the slowest-split and GPS-gap controls. Continuous maintenance beyond this verification remains a separate requirement. No real race or animal-care outcomes are claimed.
