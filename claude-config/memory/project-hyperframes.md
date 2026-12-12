---
name: project-hyperframes
description: "HyperFrames animated inserts — used in Srirangam (9 inserts, published-ready 2026-10-07) and written for Nayanmars Ep 1; tools/hf_inserts.py; Remotion deliberately not used"
metadata:
  node_type: memory
  type: project
  originSessionId: 85df3ccf-d4f3-4ae4-a6bd-0c4b2e052878
  modified: 2026-10-19T07:16:12.643Z
---

The user approved HyperFrames animations on 2026-10-06.

**Where they are used**
- **Srirangam (perumal-01):** 9 inserts, rendered and in the finished video on 2026-10-07.
  - 12,000 count, river split, river island, three Rangams, seven walls + 21 gopurams, 13-tier gopuram + 236 ft, 1000 struck out → 953 pillars, 14 vs 48 years exile bars, 11 of 12 Azhwars / 247 pasurams.
- **Nayanmars Ep 1:** 8 inserts are written but not rendered. They wait for the photos.
- No other videos use them.

**Remotion (in use since Ayyappan, 2026-10-07):** the user asked twice, so both engines are now used.
- Project: `D:\Claude Project\Remotion\ayyappan-fx` (src/Fx.tsx). Compositions: Boon, Impossible, TwelveYears, Journey, Days41, Climb, Tattvamasi.
- An HF entry with the template `"remotion:<Comp>"` renders through Remotion.
- Remotion's bundled ffmpeg crashes on this PC, so it writes JPEG frames (`--sequence`) and our ffmpeg encodes them.
- It uses the HyperFrames chrome-headless-shell.
- Srirangam was done with HyperFrames only.

**Tool**
- Command: `tools/hf_inserts.py write|render <slug>`.
- Templates: count, chips, highlight (names_at, dim_at), equation, tiles, counter, echo, columns, bignum (first + strike), river (schematic, labelled "வரைபடம் அல்ல"), walls, tiers, bars.
- `cue_timing(slug, cue)` matches the TTS take by **text**, not the newest file. An edit-and-restore of a script leaves several takes per cue id, and the newest one is wrong.
- `episode()` supports the nayanmar-, perumal- and ayyappan- slugs. Episodes declare `HF = {line start: (name, template, params)}`. The `*_series.build` scripts swap in `kind: clip` when `output/<slug>/hf/<name>.mp4` exists.
- The speed: 9 inserts rendered in about 7 minutes.

**Install**
- Engine: `D:\Claude Project\HyperFrames Test\chola-test\node_modules` (hyperframes 0.8.137 + gsap).
- Node: portable `~/tools/node-v24.19.0-win-x64`. The winget installer needs admin. Telemetry is off.

**Layered 2.5D openings (2026-10-19, Chakrapani):** template `layered` in hf_inserts.py + driver `tools/hf_opening.py <cmd> <anim_dir>` (placeholders/layers/retime/write/render/stitch/stills/all). One Flow still -> depth planes (band/lum/ellipse masks), spinning wheel cut-out, sun dim, halo/rays/mist/sparks, hook + honesty chip; beats keyed to Tamil word prefixes, re-timed from work/<slug>/tts_index.json. Config + README in output/Ascention/chakrapani-kumbakonam/anim. Lessons: tilted (perspective) wheels must not spin in-plane; keep figure-scene parallax small (soft ellipse edges double); cap halo (halo_max) or the painted wheel blows out. 5 scenes ~5 min.

**Rules**
- Render at most 2 workers, and never alongside a long render (memory reaper; the user said "Do not make the memory to stop").
- Order: build → hf write → lint + snapshot check → hf render → build → run.py.
- Content stays above y≈860, because captions sit at 0.88.

Related: [[project-files-location]], [[project-perumal-series]]
