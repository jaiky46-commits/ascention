---
name: feedback-subtitle-sync
description: "Voice and subtitles must match exactly, with no lag; captions are timed from Kumar's WordBoundary word timings (pipeline changed 2026-10-03)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 85df3ccf-d4f3-4ae4-a6bd-0c4b2e052878
  modified: 2026-10-03T05:44:27.283Z
---

The user wants subtitles that match the voiceover exactly: "There should not be a lag at all moving forward."

**Why:** the old captions split each sentence by character share. Kumar pauses up to ~1 s at "…" and commas, so text appeared before it was spoken. The Puratasi mp3-concat drift was an earlier, separate sync bug.

**How to apply (pipeline as of 2026-10-03):**
- `pipeline/tts.py` asks edge-tts for `boundary="WordBoundary"` and stores `words` in the ledger meta. Cached entries without `words` are re-recorded automatically.
- `pipeline/captions.py` times each caption from its first word, and breaks a line at pauses over 0.5 s.
- `tools/make_en_srt.py` pins each translated sentence to its Tamil sentence's spoken span.
- After every render, run `tools/sync_check.py <slug>` (fails if any subtitle starts in a silence). render.py also rebuilds stale padded audio (mtime check plus a length check) and errors out if word timings overrun the audio. Videos rendered before this date (Sarangapani gates, Uppiliappan, Chidambaram v1) used the old timing.

See [[ascension-channel-project]].
