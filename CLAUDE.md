# Mana Vizhippunarvu — Tamil spiritual/motivational videos

**8-15 minute Tamil spiritual/motivational videos, made from a brief.** A
Tamil script narrated by edge-tts, Ken-Burns-style visuals (a subject
portrait or atmosphere image, slow zoom/pan), bold on-screen quote cards,
burned Tamil captions, and a music bed.

Reference format: the channel **மன விழிப்பு** ("Mana Vizhippu" — @மன-விழிப்பு),
Osho-style Tamil motivational talks, dramatic single-portrait thumbnails
with bold headline text, AI-voice narration carrying YouTube's synthetic-
media label. 10-28 min videos, ~60-180K views. The user's channel name
"Mana Vizhippunarvu" is a near-match to that channel's name by design.

**Visual pacing departs from the reference channel on purpose (decided
2026-09-27, not yet built).** மன விழிப்பு holds one static portrait for the
whole video, panning/zooming on it alone. This channel will rotate through
multiple real photographs of the same subject, roughly every ~30s, joined by
a **crossfade/animated transition** rather than a hard cut at cue
boundaries -- more visual variety over an 8-15 min video. This needs a
schema and render change not yet made: today `visual.kind: portrait/bg`
takes one `src` per cue, and the whole cue's Ken Burns motion runs on that
one image; a multi-photo cue will need something like `"images": [{"src":
..., "duration_s": ...}, ...]` on the cue, with `render.py`/`visuals.py`
rendering each photo's Ken Burns segment and joining them with ffmpeg's
`xfade` filter, still inside the cue's cumulative-clock frame budget (see
"Frame counts come from the cumulative clock" below -- multi-photo cues
must not reintroduce the per-segment rounding-drift bug). Build this when
the first real brief with real sourced photos is ready, not before --
placeholder-image testing doesn't exercise it usefully. **Every photo used
still has to clear the "Rights and honesty" section below** -- "real Osho
pics from the internet" means checked-licence photos (foundation press kit,
Wikimedia Commons with a verified licence, public domain), not an
unchecked image-search scrape; Osho International Foundation is known to
actively enforce rights on his name and likeness.

**Not a fork of `~/polish_tv/za-murem`.** That project is a much heavier
engine (real YouTube archival footage, ComfyUI paper-diorama reconstructions,
Remotion motion graphics, maps, newspaper captures) built for geopolitical
documentary with contested facts and archival sourcing. None of that applies
to this channel's format — a subject portrait + text-overlay quote, not a
60-visual-kind documentary evidence board — so this is a separate, lighter
Python + ffmpeg pipeline with the same *workflow shape* (brief -> check ->
render -> thumbnail -> describe -> manual upload), not the same code.

## The loop

    .venv/bin/python run.py check     briefs/<slug>.json
    .venv/bin/python run.py render    briefs/<slug>.json
    .venv/bin/python run.py thumbnail briefs/<slug>.json
    .venv/bin/python run.py describe  briefs/<slug>.json
    .venv/bin/python run.py all       briefs/<slug>.json   # all four, in order

Python 3.12 venv at `.venv/` (made with `uv venv --python 3.12 .venv`).
`ffmpeg`/`ffprobe`/`node` are symlinked under `~/.local/bin` (same static
ffmpeg build as za-murem). **No upload stage exists** -- uploads are always
by hand in YouTube Studio, same discipline as za-murem.

## Environment

- `requirements.txt`: edge-tts, pillow, numpy, certifi. Installed with
  `uv pip install -p .venv/bin/python -r requirements.txt`.
- Tamil fonts bundled in `fonts/` (Noto Sans/Serif Tamil, OFL, copied from
  the system's `/usr/share/fonts/truetype/noto/`), plus `BalooThambi2-Variable.ttf`
  (OFL, from the `google/fonts` repo's `ofl/baloothambi2/` -- `fonts/OFL-BalooThambi2.txt`
  is the licence) for thumbnail headlines only -- see "Thumbnail" below.
- No ComfyUI, no Remotion/Node render step, no rembg. If a future format
  needs AI-generated atmosphere images, generate them out of band (ComfyUI,
  or any image tool) and drop the PNG/JPG into `assets/images/` -- the
  pipeline only ever consumes a finished image file, it doesn't generate one.

## Brief schema (`briefs/<slug>.json`)

    {
      "slug": "...", "title": "...", "description": "...", "source": "...",
      "tags": [...], "voice": "ta-IN-ValluvarNeural",
      "music": "music/<file>.mp3",           // optional, else config.music.file
      "thumbnail": {"image": "...", "text": "...", "kicker": "..."},
      "cues": [
        {"id": "c01", "text": "<Tamil narration>",
         "visual": {"kind": "portrait|bg|quote|chapter|clip", ...}}
      ]
    }

Each cue is narrated (edge-tts), and its duration **is** the cue's on-screen
time -- there is no separate timing track. `visual.kind`:

| kind | fields | what |
|---|---|---|
| `portrait` | `src`, `bias_y`, `darken`, `motion` | Ken Burns on a real subject photo |
| `bg` | `src`, `bias_y`, `darken`, `motion` | Ken Burns on an atmosphere/background image |
| `quote` | `bg` (optional), `label` (optional) | centered Tamil quote card; text comes from `cue.quote.text` if set, else `cue.text` |
| `chapter` | `bg` (optional), `label` (optional) | title-card style, bigger text |
| `clip` | `src`, `darken` | a pre-rendered video file, conformed to the cue's frame budget -- see "AI video clips" below |

`motion`: `zoom_in` (default) or `zoom_out`. Burned captions are **skipped**
for `quote`/`chapter` cues (`render.caption_skip_kinds`) -- the card already
shows the words; burning a caption too doubles the text on screen.

## TTS and captions -- read before touching `pipeline/tts.py`/`captions.py`

**Checked against `ta-IN-ValluvarNeural` and `ta-IN-PallaviNeural`: these
voices emit `SentenceBoundary` events but not `WordBoundary`.** Unlike
`pl-PL-MarekNeural` in za-murem (word-level timing), captions here are
synced at the *sentence* level only; a sentence's on-screen phrases split by
character-count share of that sentence's duration, not real word timing.
Fine at conversational pace, not frame-accurate. If a future ta-IN voice
adds WordBoundary support, `tts.py`'s `sentences` field can be swapped for
real words without changing the render pipeline's shape.

**Captions burn from a hand-built `.ass`, never `subtitles=file.srt:force_style=...`
on a plain SRT.** A bare SRT has no `PlayResX`/`PlayResY`, so libass assumes
the ASS default script canvas (384x288) and rescales every Style pixel value
by roughly `real_height/288` when compositing onto a 1080p frame -- a 46px
`FontSize` came out ~170px, and a `MarginV` meant to sit 130px off the
bottom pushed the line to mid-frame. `captions.write_ass` sets
`PlayResX`/`PlayResY` to the real frame size, so every Style number in
`config.json` (`caption_size`, `caption_y`) is a literal output pixel.
`captions.write_srt` still runs, for the `.ta.srt` uploaded to YouTube as
the actual caption track.

## Visual rendering (`pipeline/visuals.py`)

Every shot -- a photo or a Pillow-composited text card -- goes through the
same Ken Burns stage, so nothing in the film sits static:

1. Cover-fit crop the source (or Pillow-render the quote/chapter text) onto
   a canvas `CANVAS_SCALE` (1.2x) larger than the output frame.
2. `ffmpeg zoompan` zooms that canvas from 1.0x to 1.2x (or 1.2x down to
   1.0x for `zoom_out`) over the cue's exact frame count.

**Frame counts come from the cumulative clock**
(`round(end_s*fps) - round(start_s*fps)` per cue, not `round(duration_s*fps)`
per cue) -- za-murem hit this exact bug: per-cue rounding does not cancel,
and a multi-minute film ends up audibly short of the last word. `render.py`
computes this once and passes an explicit `frames` count into every segment
and into `render_kenburns`.

## Thumbnail (`pipeline/thumbnail.py`)

1280x720, matching the reference channel's look: cover-fit portrait, a dark
gradient rising from the bottom, bold white headline (black stroke), a thin
accent rule, and a small accent-colored channel-name kicker above the rule.
**Layout is stacked bottom-up from one `y_title` anchor** (`y_rule = y_title
- 38`, `y_kicker = y_rule - 54`) -- an earlier version computed the rule's
and the kicker's y independently and they landed in the same band, so the
accent-colored rule bar drew straight through the accent-colored kicker
text and looked like corrupted/doubled Tamil glyphs. It was a layout
collision, not a font-shaping bug; if text ever looks "doubled" again,
check for overlapping draw regions before suspecting Pillow's Tamil
shaping.

**Headline/kicker font is `text.font_display` (Baloo Thambi 2), not
`text.font_bold` (Noto Sans Tamil) -- checked against the reference
channel's actual thumbnails 2026-09-28.** Zoomed into several of their
thumbnails and compared letterforms directly: their headline font has
distinctly rounded, bubble-like terminals (ண/ப/ம bowls read almost
circular) that Noto Sans Tamil Bold's flatter, more geometric terminals
don't reproduce -- side-by-side against Google Fonts' Baloo Thambi 2
specimen at its ExtraBold instance, the letterforms matched closely enough
to treat as the reference font. `thumbnail._display_font` loads the
bundled variable font and calls `set_variation_by_name("ExtraBold")`
(kicker uses `"Bold"`); if a future non-variable replacement font is
dropped into `fonts/` under the same `font_display` key,
`set_variation_by_name` will raise and the loader silently falls back to
`font_bold` instead of crashing. This only changes thumbnail headlines/
kickers -- burned captions and in-video quote/chapter cards are still Noto
Sans Tamil, since that wasn't part of what was being matched.

## Shorts (`format: "short"`, added 2026-09-28)

A per-chapter vertical companion clip, built entirely on the existing
pipeline -- no new render code, just a second config and a thumbnail
variant:

- **`config_shorts.json`**: same shape as `config.json`, `video.width/height`
  = 1080x1920 instead of 1920x1080, bigger `caption_size`/`quote_size` and
  smaller `*_max_chars` (narrower canvas needs shorter wrapped lines), no
  `render.bumper` (the horizontal bumper can't `concat` with a vertical
  stream -- resolutions must match). Run the whole loop with
  `--config config_shorts.json`, e.g.
  `.venv/bin/python run.py --config config_shorts.json all briefs/<slug>-short.json`.
- **Brief-level `"format": "short"`** on a shorts brief is what selects the
  bold cover in `cmd_thumbnail` (`run.py`) -- `thumbnail.make_shorts_cover`
  instead of `thumbnail.make_thumbnail`. Everything else (`check`, `render`,
  `describe`) is format-agnostic and needs no branching, since every pixel
  value already comes from `config["video"]`, not a hardcoded 1920x1080.
- **`thumbnail.make_shorts_cover`** deliberately pushes more vivid than the
  long-form thumbnail: a warm colour wash blended under the darkening
  gradient (`theme.accent_bold`, not the muted `theme.accent`), a filled
  rounded-badge kicker instead of small kicker text, and a thick
  accent-coloured text stroke instead of a black one. Text is anchored to
  `h*0.80` from the top, not the very bottom, leaving the player's own
  like/comment/share rail clear.
- **`visuals._cover_crop` gained a `bias_x`** (cue-level `visual.bias_x`,
  thumbnail-level `brief.thumbnail.bias_x`) alongside the existing
  `bias_y`. Cropping a landscape photo onto a portrait/vertical target
  puts the excess in *width*, not height, so the old always-centered
  horizontal crop could clip an off-centre face out of frame entirely;
  `bias_x` (default 0.5, i.e. unchanged) lets a per-cue or per-thumbnail
  override recentre it. `bias_y` still governs the height-excess case
  (unchanged, still what long-form portrait/bg cues use).
- Content discipline is identical to long-form: same rights-cleared photos
  only for a real teacher's likeness, same sourcing/hedging rules, same
  manual-upload-only rule. A short is not exempt from any of the "Rights
  and honesty" section below just because it's 30-50 seconds.

## AI video clips (`visual.kind: "clip"`, added 2026-09-28)

Same "generate out of band, pipeline only ever consumes a finished file"
discipline as the `gen_*` FLUX stills (see Environment above), extended to
video: this pipeline has **no built-in generation step**, `pipeline/visuals.py`
only *conforms* a video file someone already produced to the cue's exact
frame budget. Generation happens in a separate tool (ComfyUI, local models)
and the finished mp4 gets dropped into `assets/video/` like an image goes
into `assets/images/`.

- **`visuals.render_clip`** cover-fit scale/crops the source clip to the
  output frame size, fps-converts it to `config.video.fps` (generated clips
  are commonly 24fps; the project renders at 30fps), then uses
  `tpad=stop_mode=clone` + `-frames:v <n>` to land on exactly the cue's
  frame count -- same cumulative-clock discipline as `render_kenburns`
  (see "Frame counts come from the cumulative clock" above). If the
  generated clip runs long, it's trimmed; if short, the last frame freezes
  to fill the remainder rather than looping from the start (a loop would be
  a visible jump-cut mid-cue).
- **Local generation used so far**: MiniMax H3 (Hailuo 3.0, open-weight,
  native ComfyUI support) run locally via `~/ai-tools/ComfyUI`'s API graph
  (`http://127.0.0.1:8188/prompt`) -- no cloud account, no per-clip cost
  beyond GPU time (~3-5 min per 5s clip on the RTX 5070 Ti). FL2VA mode
  (first-frame image -> video) takes a still (e.g. a FLUX-generated scene
  already in `assets/images/`) as the first frame and animates it; full
  detail and the working script are in
  `~/swasa-repo/docs/notes/minimax-h3-local-test.md` and
  `~/swasa-repo/work/ep04_sleep/h3_test/h3_fl2va.py` (that project's own
  heavier engine -- read the "Not a fork of za-murem" note above; only the
  *script*, not the Blender/skeleton-rig pipeline around it, is relevant
  here). **Prompt format matters a lot** (learned the hard way in that repo):
  state camera refusals first ("locked off, no push in, no zoom, no pan"),
  give an explicit keep-unchanged list, break the clip into `[0s-Xs]`
  timeline slices, and keep the requested motion small -- H3 ignores loose
  "static camera" asks stated late in the prompt and is weak at precise
  actions, but reliable at ambient motion (mist, water, leaves, breathing)
  when the prompt is structured this way.
- **Audio from the generated clip is discarded** (`render_clip` always
  passes `-an`) -- the film's narration + music bed is mixed separately in
  `render.py`; a clip's own ambient audio track, even if requested as
  "ambient only, no music" in the generation prompt, would just be dead
  weight muxed out immediately.
- Not every cue needs to be a `clip` -- this channel's format is still
  primarily Ken-Burns-on-stills; reach for `clip` for a handful of
  high-value "make this moment breathe" shots (a demonstration, an
  establishing scene), the same restraint already applied to the deferred
  multi-photo-crossfade feature above.

## Rights and honesty (read before picking real content)

**Nothing generated stands in for a real, identifiable living or recently-
deceased teacher.** A `portrait`/`bg` image of a real teacher must be a
real photograph you have the rights to use (their own foundation's press
kit, a properly-licensed/public-domain photo, Wikimedia Commons with a
checked licence) -- never an AI-generated likeness of a real named person.
If no rights-cleared photo exists for a given teacher, either use a still
you do have rights to, or keep the visual generic (temple, nature, an
abstract `quote` card with no portrait) rather than fabricate a face under
a real name.

**This does not cover figures with no photograph to fabricate a likeness
of** -- the Buddha (d. ~483 BCE), for instance, predates photography by two
millennia; every depiction, ancient or modern, is already an artist's
interpretation, and a painterly AI-generated devotional scene sits in the
same tradition as temple art, calendar prints, and statuary, not as a
substitute for a real photograph the way an AI Osho or Ramana face would
be. Keep the generated style clearly painterly/devotional (not
photoreal-passing-as-a-photo) and keep the same sourcing discipline below
for anything the figure is shown *saying* or *doing*.

**Every quoted teaching traces to `brief.source`.** `describe.py` prints it
into the description (`மூலம் / Source: ...`) -- same discipline as
za-murem's newspaper citations. Paraphrase or hedge where the exact wording
or attribution is uncertain; do not put invented words in a real teacher's
mouth.

**`upload` is never run by this pipeline.** Upload by hand in YouTube
Studio; tick the synthetic-content/altered-content box (AI voice + generated
visuals), set category and audience, upload the `.ta.srt` as the Tamil
caption track, `defaultLanguage`/`defaultAudioLanguage` = `ta`. Checklist is
also printed into `output/<slug>/youtube.txt` by `describe`.

## A note on the Tamil UI strings in this codebase

The pipeline's own hardcoded Tamil labels (`describe.py`'s "மூலம் / Source",
"இசை / Music", "சேனல்:"; the test brief's placeholder sentences) were written
by an assistant that is not a native Tamil speaker and have not been
reviewed by one. Check them (and every real brief's narration) before
anything ships -- a first pass already caught one wrong word
(originally "சான் ப்பிரவு" for "channel", fixed to "சேனல்").

## Config selection (fixed 2026-10-16 -- do not pass `--config` by hand)

`run.py` no longer defaults to `config.json`. `pipeline/config_select.py` picks the config from the brief: `brief["config"]` first
(written by the perumal/ayyappan/nayanmar builders: `config_doc.json`), else inferred (Shorts -> `config_shorts.json`, `*-english` ->
`*_en.json`, `pinnani-*` -> `config_pinnani*.json`, any other long video -> `config_doc.json`). A `--config` that disagrees with the
brief is refused, and every command prints `config: <file> (brief|inferred|--config)`. Same rule in `tools/make_en_srt.py`.
Regression test: `.venv\Scripts\python tools\check_config_select.py`. Reason: a documentary was once rendered with the old
`config.json` zoom (an hour wasted) because the flag was forgotten.

## Photo motion: parallax + real 3D moves (added 2026-10-27)

- **Parallax drift (default, all cv2 configs):** `render.parallax {enabled, px}`. `tools/depth.py` (Depth Anything V2 Small, ONNX, CPU,
  ~2 s/photo) steers a few pixels of sideways drift on `portrait`/`bg` shots. `"parallax": false` on a visual opts out. ~+25% per shot.
  `parallax` is left out of the segment-cache key on purpose (turning it on never redraws finished shots).
- **3D photo moves (opt-in, hero shots):** `{"kind":"bg","src":"...","move":"push"|"drift"|"rise","move_dir":1|-1}`.
  `tools/photo3d.py` -> stage 1 `photo3d_moge.py` (.venv3d, MoGe-2 mesh, ~15 s/photo, cached in `models/mesh_cache`) -> stage 2
  `photo3d_blender.py` (Blender 4.5 EEVEE, unlit emission = the photo's own pixels, cut mesh + uncut copy behind it) -> frames are
  graded/dissolved like every other shot by `visuals._render_smooth(frames_dir=...)`. Any failure falls back to parallax.
- **Cost on this PC:** ~1.5 s/frame, so a 20 s shot is ~10+ min. Use on a handful of hero shots, not every cue.
- **Look:** `push` is the safest (works on everything). `drift`/`rise` suit buildings and statues; on a close face use `push`,
  because a sideways slide smears the face edge. Travel is limited by the nearest surface so the camera never enters the scene.
- `tools/_setup3d.ps1` rebuilds `.venv3d` + MoGe weights if lost. `P3D_ENGINE=CYCLES` env var switches the Blender engine.
