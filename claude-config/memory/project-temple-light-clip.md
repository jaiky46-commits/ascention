---
name: project-temple-light-clip
description: 48 s light-trail temple clip goes into every Ascension TEMPLE long video before the channel intro (no channel name in clip); built 2026-10-21; Tirupati v4 has it
metadata:
  type: project
---

User (2026-10-21) asked for the "single point of light draws temple architecture" motion graphic (inspired by a Ben Kaluza Studio Short) to be added to the Tirupati video at ~3-4 min and to every future Ascension TEMPLE long video. Ascension only, not Pinnani/other channels.

**Why:** gives a music-only breather + a subscribe ask mid-video; no channel name in it because the bumper right after already names the channel.

**How to apply:**
- Brief `mid_intro.src = assets/brand/ascension_temple_intro.mp4` (clip 48 s + bumper 5.2 s = 53.2 s); render.py/make_en_srt.py probe the length and shift captions/subs. tools/tirupati_build.py already points at it.
- Add the subscribe cue to both .srt (clip time 44.8-47.8 s). Chapters shift +48 s after the insert.
- Temples only; not Gita/Meditation, not Shorts.
- Source: output\Ascention\light-trail-temples-clip\hf (1920x1080 HyperFrames canvas, ~5 min render); Shorts: light-trail-temples-short (48 s vertical, brand + subscribe at end), light-trail-temples-15s (fast, brand only).
- Tirupati: tirupati_v4.mp4 made by stream-copy splice at the keyframe 245.833 s (v3 kept). Spliced, not re-rendered.
- Subscribe line Tamil was written by Claude, not native-reviewed. See [[project-hyperframes]], [[project-tirupati-v2-paused]].
