---
name: feedback-render-cache-by-path
description: "Render segment cache keys on image PATH not content; after swapping a photo in place, delete that cue's segments or the old picture is re-used"
metadata:
  node_type: memory
  type: feedback
  originSessionId: db636ca7-6d63-4292-981f-7a6e724326be
  modified: 2026-10-28T03:52:38.169Z
---

pipeline/render.py caches each shot in work\<slug>\segments\cNNN.mp4 (+ .key, .canvas.png) keyed by the visual spec (file path), not file content. Replacing flow\P13.jpg in place gave an identical re-render with the old photo (Ep7 Apple, 2026-10-28).

**Why:** the first re-render "finished" in 6 min but still showed the replaced photo; I only caught it by viewing a frame.
**How to apply:** after swapping an image in place, delete segments for every cue using it plus the next cue (dissolve) and their .canvas.png, re-run render, then extract a frame at that time to verify. Also: reap-for-memory kills renders when Chrome etc. are open; close Chrome first. See [[feedback-retry-render-low-memory]], [[project-pinnani-money-trail-format]].
