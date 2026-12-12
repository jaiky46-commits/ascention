---
name: project-padmanabhaswamy-two-parts
description: Padmanabhaswamy vault-mystery 2-part Ascension video (30 Flow stills + 3 clips per part, 3 Shorts per part, motion graphics) written 2026-10-31; voice/images/render pending
metadata:
  type: project
---

User asked (2026-10-31) for a Padmanabhaswamy temple + Vault B mystery story in 2 parts of about 10 min each, 30 Flow images per part (overrides the 25 cap, see [[feedback-flow-prompts-rules]]), 6 animated Flow clips in total (3 per part, incl. a snake of light entering the vault so it glows, and Vishnu motion graphics), 3 Shorts per part, full upload packs and thumbnails. No channel intro bumper: only a 3-second channel-name title card in the long videos; Shorts have no intro.

Files: `D:\Claude Project\Perumal\padmanabhaswamy-part1` and `-part2` (+ `-short-1..3` folders), START.md in D:\Claude Project\Perumal. Each part: NARRATION.md (30 numbered cues, one image each), FLOW_PROMPTS.md, HF_INSERTS.md (15-17 inserts + fact sheet), SHORTS.md, THUMBNAIL.md, UPLOAD_PACK.txt. Generators in the session scratchpad (gen_flow.py, gen_pack.py) are throwaway.

Part 1 = 2011 inventory, vaults A-F, treasure, the cobra door of Vault B, 8 Jul 2011 stay. Part 2 = nagabandham/Garuda mantra tradition, devaprasnam, 1990/2002 conflicting records, 2020 verdict, pepper trade, 1750 surrender, Arattu airport closure, Lakshadeepam, Babiya, Ananta.

**Not done:** Flow images/clips, voice (Kumar) and timing (narration is ~650 words/part, likely ~9 min; top up if short), HF build, render, thumbnails, subtitles, chapter timestamps.
**Fact policy:** Vault B contents never claimed; curse = rumour; Rs 1 lakh crore = media estimate; airport/lamp-count/equinox lines not verified by search, check before upload. See [[feedback-no-misleading-content]].

**Update 2026-10-31 (Part 1 rendered):** all 30 Flow stills + 3 clips cleaned (tools/pm_clean.py, pm_clipclean.py; Flow numbers 12/28 were mislabelled, mapped by eye). Voice Kumar 9.22 min (tools/pm_voice.py). Long video built by tools/pm1_build.py (30 slots, 3 clips, 3 s ASCENSION title card, NO intro/light clip) then `run.py render`: output\padmanabhaswamy-part1\padmanabhaswamy-part1.mp4 + .ta/.en.srt. 3 Shorts rendered (tools/pm_short_voice/audio/render.py, 55-69 s). Thumbnails/covers via padmanabhaswamy-part1\_make_covers.py. Upload packs in each folder; upload to YouTube is manual. **Not built:** HyperFrames inserts (HF_INSERTS.md plan only); Part 2 images/voice/render; Part 1 chapters fixed to real times.
