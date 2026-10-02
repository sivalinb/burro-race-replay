# Illustrated assets and generation disclosure

Created with Codex’s built-in ImageGen, using the user’s existing Siva-and-Miles reference illustration. These are illustrations, not race footage. The moving marker follows the selected runner’s GPS timestamps; it does not measure Miles separately.

## Team marker — `assets/siva-and-miles.png`

Reference-based prompt: create a friendly, polished editorial cartoon of Siva and Miles running side by side, full body, keeping the reference identity and details. Siva has warm brown skin, short dark hair, a blue race shirt and bib 1407; Miles is a gray burro with a blue halter and olive pack. Clear warm outlines, expressive but calm, tasteful storybook colors, isolated transparent background, no extra labels or invented sponsor logos. The illustration should work both as a title image and moving map marker. Preserve a humane loose lead and no distress imagery.

## Community vision — `assets/community.png`

Reference-based prompt: a wide three-scene illustrated story in the same warm editorial style. Left: Siva and gray Miles run on a Colorado foothill trail, Siva in blue with bib 1407, Miles with blue halter and olive pack. Middle: a calm checkpoint where a runner voluntarily requests support, an experienced handler listens, and a fictional companion burro remains nearby; no implied medical diagnosis. Right: organizers, a veterinary professional and volunteers gather around a map and a support trailer to coordinate a return plan. Clear separated scenes, friendly natural colors, no written text, no emergency sensationalism. This is a vision illustration, not a claim that these incidents happened.

## Architecture and flow

`scripts/build_visuals.py` draws editable SVG diagrams and embeds the generated team marker. The supplied PNGs were rendered from that code using Sharp. Diagram arrows keep private watch data apart from public-source model requests. Regenerate the SVGs locally to edit the layout.
