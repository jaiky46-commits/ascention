# Mana Vizhippunarvu (மன விழிப்புணர்வு)

Tamil spiritual/motivational video pipeline: give it a **brief** (a JSON
script), it gives you back a finished video -- edge-tts narration,
Ken-Burns-panned visuals, burned Tamil captions, a music bed, and a
YouTube-ready thumbnail + description. Long-form (8-15 min) and Shorts
(under a minute) both run through the same pipeline, just a different
config file.

Channel format is modeled on **மன விழிப்பு** (@மன-விழிப்பு) -- Osho-style
Tamil motivational talks, dramatic single-portrait thumbnails, AI-voice
narration carrying YouTube's synthetic-media label. This channel's name is
a deliberate near-match by design.

**Nothing in this repo uploads to YouTube.** Every video is rendered
locally and uploaded by hand in YouTube Studio -- see "Uploading" below.

## Quickstart

Requires Python 3.12, `ffmpeg`/`ffprobe` on `PATH`, and (only if you want
AI-generated visuals) a local ComfyUI instance -- see "Generating visuals"
below. Nothing else needs an API key or a cloud account; `edge-tts` talks
to Microsoft's free public TTS endpoint and everything else runs offline.

```bash
uv venv --python 3.12 .venv
uv pip install -p .venv/bin/python -r requirements.txt
```

Then run the whole pipeline against any brief:

```bash
.venv/bin/python run.py all briefs/buddha-two-pots-short.json --config config_shorts.json
```

(`--config config_shorts.json` selects the vertical 1080x1920 Shorts
canvas; omit it, or pass `config.json` explicitly, for the horizontal
1920x1080 long-form canvas.)

Output lands in `output/<slug>/`: the `.mp4`, a `.ta.srt` caption file (the
one to upload as the actual YouTube caption track), a `.thumb.jpg`, and a
`youtube.txt` with the title/description/tags and an upload checklist.

## The loop

```bash
.venv/bin/python run.py check     briefs/<slug>.json   # validates the brief, estimates duration
.venv/bin/python run.py render    briefs/<slug>.json   # TTS + Ken Burns + captions + music -> mp4
.venv/bin/python run.py thumbnail briefs/<slug>.json   # 1280x720 (or Shorts cover if format:"short")
.venv/bin/python run.py describe  briefs/<slug>.json   # writes youtube.txt
.venv/bin/python run.py all       briefs/<slug>.json   # all four, in order
```

Add `--config config_shorts.json` to any of these to target the Shorts
canvas instead of the default long-form one.

## Writing a brief (`briefs/<slug>.json`)

```json
{
  "slug": "...", "title": "...", "description": "...", "source": "...",
  "tags": [...], "voice": "ta-IN-ValluvarNeural",
  "music": "music/<file>.mp3",
  "thumbnail": {"image": "...", "text": "...", "kicker": "..."},
  "cues": [
    {"id": "c01", "text": "<Tamil narration>",
     "visual": {"kind": "portrait|bg|quote|chapter|clip", "src": "..."}}
  ]
}
```

Each cue is narrated by edge-tts, and its spoken duration **is** the
cue's on-screen time -- there's no separate timing track to keep in sync.

| `visual.kind` | fields | what it does |
|---|---|---|
| `portrait` | `src`, `bias_y`, `bias_x`, `darken`, `motion` | Ken Burns pan/zoom on a real subject photo |
| `bg` | same as `portrait` | Ken Burns on an atmosphere/background image |
| `quote` | `bg` (optional), `label` (optional) | centered Tamil quote card (text from `cue.quote.text` or `cue.text`) |
| `chapter` | `bg` (optional), `label` (optional) | title-card style, bigger text |
| `clip` | `src`, `darken` | plays a pre-rendered video file instead of Ken Burns -- see below |

Add `"format": "short"` at the brief's top level to get the bold Shorts
thumbnail treatment from `run.py thumbnail` (everything else is
format-agnostic).

Full architecture detail -- TTS/caption timing quirks, the cumulative-clock
frame-count discipline, thumbnail layout math, font choices -- lives in
`CLAUDE.md`; this file is the "how do I start" version.

## Generating visuals

The pipeline itself **never generates an image or video** -- it only
consumes a finished file dropped into `assets/images/` or `assets/video/`.
Every `gen_*.png` and the one `assets/video/*.mp4` clip in this repo were
produced out-of-band with a local ComfyUI install (`~/ai-tools/ComfyUI` on
the machine this was built on) running open-weight models -- FLUX.1-dev
for stills, MiniMax H3 (Hailuo 3.0) for the one animated `clip` cue -- with
no cloud account and no per-generation cost beyond local GPU time. This is
optional: you can build a whole channel on `portrait`/`bg` cues pointing at
photos you already have, or on `quote`/`chapter` cards alone.

If you do want to regenerate or add more AI visuals, you need your own
ComfyUI instance with those model weights downloaded; the generation
scripts used aren't part of this repo (they live in a separate personal
project) but the prompt shapes and node graphs are documented in
`CLAUDE.md`'s "AI video clips" section.

## Content so far

- **Osho, *Vigyan Bhairav Tantra*** -- 5 long-form chapters
  (`briefs/vbt-ch01.json` .. `vbt-ch05.json`) plus a Short per chapter
  (`vbt-ch0N-short.json`), one technique each (breath gap, thought gap,
  fading sound, fixed gaze).
- **Ramana Maharshi** -- one Short (`ramana-who-am-i-short.json`), the
  "Who am I?" self-inquiry method.
- **Buddha** -- one Short (`buddha-two-pots-short.json`), the "Two Earthen
  Pots" parable (karma vs. ritual), sourced from vridhamma.org.

11 more Buddha parables and the rest of Osho's 112 VBT techniques are
unused material if you want to keep building either track.

## Rights and sourcing -- read before adding real content

- A `portrait`/`bg` image of a **real, identifiable living or
  recently-deceased teacher** (Osho, Ramana) must be a real photograph you
  have the rights to use -- never an AI-generated face under a real name.
  Figures who predate photography (the Buddha) are a different case --
  every depiction of them is already an artist's interpretation -- but keep
  the generated style clearly painterly/devotional, not photoreal.
- Every quoted teaching traces to `brief.source`; `describe.py` prints it
  into the YouTube description. Paraphrase or hedge where exact wording is
  uncertain -- don't invent words in a real teacher's mouth.
- Source scripture PDFs and raw/unvetted photo dumps used for research are
  intentionally **not** committed to this repo (see `.gitignore`) -- only
  the rights-checked, actually-used copies in `assets/images/` are
  tracked.
- Full discipline, with the reasoning behind each rule, is in `CLAUDE.md`'s
  "Rights and honesty" section.

## Uploading

Nothing in this pipeline uploads anything. For each video:

1. Open `output/<slug>/youtube.txt` -- it has the title, description, tags,
   and a checklist (synthetic-content box, caption upload, audience/category,
   `defaultLanguage`/`defaultAudioLanguage: ta`).
2. Upload the `.mp4` by hand in YouTube Studio.
3. Upload the `.ta.srt` as the Tamil caption track.
4. Upload the `.thumb.jpg` as the custom thumbnail.

## Fonts

`fonts/` bundles Noto Sans/Serif Tamil (OFL, used for captions and
in-video quote/chapter cards) and Baloo Thambi 2 (OFL, used only for
thumbnail headlines/kickers -- matched directly against the reference
channel's real thumbnails). Licenses are alongside the font files.

## Repo layout

```
run.py              CLI entry point (check / render / thumbnail / describe / all)
pipeline/            tts.py, visuals.py, captions.py, render.py, thumbnail.py, describe.py
briefs/               one JSON script per video
assets/images/        portrait/bg source photos and AI-generated stills
assets/video/         AI-generated video clips (visual.kind: "clip")
assets/brand/         channel bumper
assets/channel_art/   profile/banner art (not yet uploaded to YouTube Studio)
fonts/                bundled Tamil fonts (OFL)
music/                music beds (gitignored -- bring your own)
config.json           long-form (1920x1080) render settings
config_shorts.json    Shorts (1080x1920) render settings
output/               rendered videos (gitignored -- build artifact)
work/                 intermediate TTS/render cache (gitignored -- build artifact)
```
