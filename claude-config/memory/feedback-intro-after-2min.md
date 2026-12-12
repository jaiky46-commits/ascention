---
name: feedback-intro-after-2min
description: Long videos open straight on the hook (no channel intro bumper); channel intro goes after ~2 minutes; first 2 min must be intense
metadata:
  node_type: memory
  type: feedback
  originSessionId: d0ef5de7-f0d7-48c4-bc3f-2fa3bc579b6e
  modified: 2026-10-16T15:04:33.231Z
---

User (2026-10-16): skip the channel intro at the start of long videos; put the Ascension intro bumper after ~2 minutes. First 2 minutes must be engagement-optimised and the narration intense.

**Why:** long videos retain only 15-22% (avg view ~3-5 min of 22); the 5.2 s bumper + slow start loses viewers before the hook. Goal is 5+ min average view duration (see [[project-subscriber-analysis-2026-10-16]]).

**How to apply:** new long videos: no bumper at t=0; splice `assets/brand/ascension_bumper.mp4` at the first cue boundary after ~120 s (pipeline currently only prepends at start via render.bumper in pipeline/render.py, so subtitle/chapter offsets after the splice need +5.2 s). Shorts unaffected. Open on the payoff question in 15 s, new curiosity gap every 60-90 s, intense delivery (see [[feedback-narration-audio]], [[feedback-script-riddle-structure]]).
