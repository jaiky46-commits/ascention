---
name: feedback-tamil-text-shaping
description: "Pillow on this PC has no libraqm, so Tamil text in thumbnails/covers draws broken; use tools/tk_cover.py (libass) for every cover/thumbnail"
metadata:
  node_type: memory
  type: feedback
  originSessionId: f957a385-b70d-41a9-bef3-fd80b8681ba1
  modified: 2026-11-04T08:21:00.917Z
---

Pillow 12 on this Windows venv has no raqm, so `pipeline/thumbnail.py` (make_thumbnail, make_shorts_cover, zone thumbnails) draws Tamil vowel signs in the wrong place (dotted circles in கோ, wrong marks in குரல்). Found 2026-11-04: the Kumbakonam long thumbnail and its 3 Short covers are broken (not yet re-made). Burned captions (libass) and HyperFrames cards are fine.

**Why:** I wrongly reported the Kumbakonam thumbnail as fine on 2026-11-04 because I only checked the file existed, not how it looked.
**How to apply:** make every cover/thumbnail with `tools/tk_cover.py make_cover(base, size, hook, badge, out, bias_x, bias_y, hook_lines, fs_scale)` (Pillow for the picture, ffmpeg libass for the Tamil text, orange hook + white outline, orange place badge). Always LOOK at the finished image before saying it is fine. Related: [[project-thirukkadaiyur-shorts]], [[project-thumbnail-formula]].
