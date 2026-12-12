---
name: project-cartoon-story-shorts
description: "Full-story 2D-cartoon Shorts (~2 min, 34 Flow images, Omni male) built 2026-11-09 - Palani (Short 13), Soorasamharam (Short 14); how to build the next one and the gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: eeab78c9-50f7-43a6-8b8b-c59ab9bab93b
  modified: 2026-11-09T13:43:02.717Z
---

User (2026-11-09) saw an NSS Tamil Stories Short (Thyagaraja, 175 s, stills + narration, 200k views) and asked for the same on our temples, as **2D cartoon style**, for topics that already have a long video, and **not a topic already told** (Uppiliappan, Nathamuni were refused). Done: Short 13 Palani gnana pazham, Short 14 Soorasamharam (peacock/rooster secret = cliffhanger to the Skanda Sashti long video). User approved the Short 14 render and v2 take of line 1.

Recipe (files in D:\Claude Project\Ascension\<topic>-story-short\): build.py -> SCRIPT.md + FLOW_PROMPTS.md (34 prompts, "No watermark" first, locked style line + character locks, 36 cues = 34 images + 2 CTA cards) + lines.json; user pastes Flow images into flow\; copy to ASCII names pics\pNN.jpg (cv2 cannot read names with ellipsis or apostrophe); add NEW[n] to Mana_Vizhippunarvu\tools\a10_data.py; `tools\ns_short_voice.py n` then `SHORTS_CONFIG=config_shorts_story.json tools\ns_short_render.py n` (big captions: size 74, outline 7). Output D:\Claude Project\Ascension\new-shorts-2026-11-06\short-n + UPLOAD_PACK.txt.

**Why / gotchas:** slug MUST contain "-short-" (pm_voice_omni treats it as a Short only then, else 0 cues). kdd_short_render cue-count limit relaxed to >=13. Flow sometimes returns stitched multi-panel images - check every image on a contact sheet; add "ONE single full-frame illustration, no collage" when redoing. Never put the secret/answer in the images (Short 14 prompt 21 wrongly showed the peacock). Voice ~3 h when sharing CPU with another Omni job; do not run two Omni jobs at once (RAM ~6 GB each). Spoken lines: no digits/Latin.
**How to apply:** see [[feedback-shorts-teaser]] (end on a tease to the long video), [[feedback-no-repeat-images]], [[feedback-always-give-eta]]. Long-video URL placeholder [LONG VIDEO LINK] stays until the user gives it.
