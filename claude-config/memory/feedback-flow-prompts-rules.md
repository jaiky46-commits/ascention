---
name: feedback-flow-prompts-rules
description: Every Flow prompt sheet starts with "no watermark"; max 25 Flow images per video; mix real idol/statue photos + HyperFrames (user 2026-10-27)
metadata:
  type: feedback
---

When the user asks for Flow prompts: (1) put "no watermark, no sparkle mark, no logo" at the START of every prompt (not only the style line at the end); (2) at most **25** Flow images per video; (3) fill the rest of the video with about as many real, licence-checked photos of idols/statues/temple (Commons) plus HyperFrames animation inserts; (4) Flow watermark (Gemini sparkle) must be removed from the images before rendering (flow-generate `clean`).

**Why:** the user said the watermark lowers video quality, and 52 Flow images was too many to generate.
**How to apply:** prompt tables begin each prompt with "No watermark." and the sheet header states it. Plan = 25 Flow + ~23 photos + ~12 HF inserts (SLOT_PLAN.md in output\Ascention\sarangapani-pathala-srinivasan). See [[project-visual-style-reference]], [[project-hyperframes]], [[feedback-no-repeat-images]].


**UPDATE 2026-11-05 (user):** the 25-image cap is lifted - use **50-70 Flow images per long video** (a 10-min video needs ~110+ distinct pictures; Thirukkadaiyur had ~189 cuts / ~130 distinct in 10:06). Free Flow = 40/day, so 60 images = 2 days. Still start every prompt with "No watermark"; fill the rest with licence-checked photos. The Nov batch sheets (thiruvannamalai/palani/rameswaram-part1) were written at 25 and need expanding to ~60.
