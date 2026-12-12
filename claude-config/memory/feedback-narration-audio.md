---
name: feedback-narration-audio
description: "Nathamuni narration audio preferences (Oct 2026) - Pallavi voice, no sound effects, light music only; QA the voice before any video"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 85df3ccf-d4f3-4ae4-a6bd-0c4b2e052878
  modified: 2026-10-04T05:06:07.888Z
---

For the Nathamuni story, and narration audio built after it unless the user says otherwise:
- **Voice:** Pallavi (ta-IN-PallaviNeural). The user rejected Kani's pronunciation.
- **No sound effects.** No bells, impacts, rustles or whooshes. The user first asked to drop the "wave" sound and limit bells, then said "dont make with effects". Use voice plus light music only (tanpura drone with a soft Mohanam melody, ducked under the voice).
- **Voice first.** Deliver voice-only audio for QA first, and do not start the video until the user approves it ("Do not engage on the video yet… one at a time").

**Why:** the user QAs the narration by ear before images and video are made.

**How to apply:** use `tools/story_audio.py` (USE_SFX = False) and `tools/style_test.py`. Spoken-Tamil spellings may be mispronounced by the TTS voices, so offer a formal-Tamil comparison when pronunciation is questioned. See [[user-radhika-windows-no-gpu]].
