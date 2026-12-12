---
name: project-pinnani-ep08-britannia
description: Pinnani Ep 8 Britannia vs Parle-G (15 min) and the new Pinnani package rules set 2026-10-30
metadata:
  node_type: memory
  type: project
  originSessionId: 137bdcd8-fc28-4ad0-bdd0-249504a46688
  modified: 2026-10-30T17:41:24.476Z
---

2026-10-30: user chose Ep 8 = Britannia vs Parle-G ("Parle-G mystery" angle). Files in `D:\Claude Project\Pinnani\ep08-britannia\` (beat_sheet.md, sources.md, narration_ta.txt). Length set to **15 min (~1,400 words)**, not 24.
**New Pinnani rules (user, 2026-10-30), apply to every Pinnani episode from now on:**
- Flow images up to **50** per long video, plus **more HyperFrames graphics** than before.
- Thumbnail designed in a more **suspense** way (see [[project-thumbnail-formula]]).
- **4 teaser Shorts** per episode (was 3), full suspense, no reveal, push viewers to the long video and to subscribe (see [[feedback-shorts-teaser]]).
- Long video AND every Short ship with a full upload pack and thumbnail/cover (see [[feedback-shorts-full-packaging]]).
- **Pinnani logo intro plays first, then the long video**, for all long videos (`tools/pinnani_prepend_intro.py`; see [[project-case-study-channel]]).
**Why:** raise watch time and subscribers. **How to apply:** plan Flow prompts N=50 + T1, 4 Shorts slugs `pinnani-britannia-*`, upload.md per video.
Open: volume lead is "Parle's claim, older estimates"; Tamil Nadu chapter stays short (3 verified facts); fetch primary filings before recording.

**DONE 2026-10-31 04:11:** long `ep08-britannia\final\ep08-britannia.mp4` (14.86 min, intro first) + .ta/.en.srt, thumbnails A/B; 4 Shorts `pinnani-britannia-packet|rupees|counter|kolkata` (55-64 s) in `ep08-britannia\shorts\<slug>\` with covers, subs, UPLOAD_PACK.txt, youtube_upload.txt. B18 missing (49 stills used). Flow sparkle removed via `flow-auto clean --mode delogo --box 76x76+2593+1373` (2752x1536 images).
**Gotchas:** thumbnails/Shorts need `.venv\Scripts` on PATH or Tamil shaping breaks (Raqm); render was memory-killed twice with Chrome open (34 procs) — final mux leaves a moov-less mp4, rerun resumes from cached segments; Shorts builder needs manual `output\<slug>` junctions and PYTHONPATH edge73 for 403.
