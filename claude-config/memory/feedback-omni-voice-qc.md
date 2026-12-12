---
name: feedback-omni-voice-qc
description: "Voice QC is for OmniVoice (male and female) only, before video render; NO QC for Kumar voice (user 2026-12-08)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 8d28f976-f99e-4e29-9a88-20feb6978261
  modified: 2026-12-10T17:23:41.025Z
---

Every OmniVoice render (male or female) gets pronunciation QC with the `omni-voice-qc` skill once the voice is done, before the video render. Kumar voice needs no QC (user, 2026-12-08: "There is no need to do the qc for kumar voice. Only for Omni male and female qc voice is required").

**Why:** the Omni-voiced Sabarimala V2 video was rendered with many pronunciation errors, stutters and a misread km number; Kumar does not need that check.

**How to apply:** after Omni generation, run `~/.claude/skills/omni-voice-qc`, fix real errors, then render. For Kumar, go straight from voice to render. Related: [[feedback-narration-audio]], [[feedback-always-give-eta]].

2026-12-10: user asked that Omni voice come out right the first time without them doing QC. Built the self-check into `D:\Claude Project\VoiceTest\gen_sabari_long.py` (backup .bak1): `omni_say.py` + `say_rules.json` respell, hear back, retake up to 3x, log doubtful lines to `pronunciation_log.md`. Reuse it in any new Omni script and add confirmed respellings to the rules file.

Sabarimala paths voice choice (2026-12-08): V4, V5 = Kumar; V6 and V7 = Omni male (V7 changed from Kumar to Omni later on 2026-12-08).
