---
name: feedback-no-repeat-images
description: Never use the same image twice in a video; render must stop if images are fewer than cues (user 2026-10-18)
metadata:
  type: feedback
---

No picture, painting, photo or clip may appear twice in one video. Tirupati render reused ~34 pictures across 117 cues (one 11 times) and the user rejected it; also the first image was a plain hill photo and the ending dragged.

**Why:** repeats make the video look cheap; the user had already said it and the agent ignored it.
**How to apply:** one unique image per cue (~1 per 8-12 s); video-renderer must stop and report a shortfall instead of reusing; first image = strongest hook image; keep the final 3 minutes tight. Rule is written into video-renderer, flow-prompt-writer, script-architect. See [[feedback-agent-models]].
