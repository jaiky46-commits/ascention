---
name: project-unsolved-universe-channel
description: "3rd channel \"Unsolved Universe\" (English, Kurzgesagt-style, \"What we don't know yet\"); Ep1 approved; pipeline + rules for Ep2/Ep3"
metadata:
  node_type: memory
  type: project
  originSessionId: 31093034-74ec-439a-8bb8-d92c9a3d94ee
  modified: 2026-10-14T04:58:41.724Z
---

Third YouTube channel, English, cartoon explainers. Name chosen 2026-10-14: **Unsolved Universe**, tagline **"What we don't know yet."** Topics are not only space (user: "We do not talk just about space"). Series "Cosmic History" (3 connected eps, basics to advanced) is the first playlist.

**Why:** user wants a new channel fully separate from the Tamil channels. Never reuse anything from Ascension / Pinnani (content, fonts, assets, tools/hf_inserts.py templates). HyperFrames engine install is generic and OK to reuse.

**How to apply:**
- Ep1 "The Trial of K2-18b" is built and APPROVED (`output/new-explainer-channel/cosmic-history/ep01-the-997-problem/ep01_trial.mp4`, 13:04). Pilot-first: user approved Ep1, next are Ep2 "The Impossible Galaxies" and Ep3 "The Planet Still Inside You".
- Pipeline: narration (edge-tts en-US-ChristopherNeural, -8% rate, -2Hz) -> `tools/cosmic_ep01_audio.py`; Flow images (user's signed-in Chrome; send "Create N separate images" in ONE message, 10 at a time works; refs change so use find each time; download via per-row button) -> `tools/cosmic_assets.py`; scenes + captions + SFX + assembly -> `tools/cosmic_build.py` + `tools/cosmic_kinds.py`; HyperFrames renders chapter by chapter (~3.5 min per video-minute).
- Rules: no image used twice; every shot moves; 100% non-static; thumbnails = one glowing subject + 2-4 word question, never reveal the answer; titles must not mislead.
- Model routing requested for Ep2/3: Opus for HyperFrames/render work (via subagents with model override), Sonnet for ideas, narration, Flow prompts.
- Ep2 target "one step ahead": motion inside images (spin/orbit/trails), camera moves between scenes, real star footage, Flow images at 2K, ~1 image per 5s.
- Final assembly (grain+vignette over 13 min) is memory heavy; close other apps first. Flow credits were low.

**Ep2/Ep3 rules (user, 2026-10-14):** real photos (NASA/ESA/ESO etc.) shown on a plain BLACK background (no blurred backdrop like Ep1); MORE real photos than Ep1 (Ep1 had 17); only 35 Flow images per episode; the rest real-time pictures from NASA/other sources. Channel topics will vary, not only space.
