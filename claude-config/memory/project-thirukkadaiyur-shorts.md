---
name: project-thirukkadaiyur-shorts
description: "Thirukkadaiyur (user's own 10-min video) - 4 Shorts in omni MALE voice, thumbnail, packs, subtitles built 2026-11-04; tools/tk_*.py; folder D:\\Claude Project\\Perumal\\thirukkadaiyur"
metadata:
  node_type: memory
  type: project
  originSessionId: f957a385-b70d-41a9-bef3-fd80b8681ba1
  modified: 2026-11-04T08:21:01.070Z
---

Source video C:\Users\Radhika\Downloads\thirukkadaiyur_long.mp4 (606 s, user-made, omni male voice). Built 2026-11-04 in D:\Claude Project\Perumal\thirukkadaiyur: 4 Shorts (short-N: mp4, .ta/.en.srt, cover, UPLOAD_PACK.txt), thirukkadaiyur_long.thumb.jpg, UPLOAD_PACK_long.txt, long .ta/.en.srt (ASR timings, hand-corrected text, needs native proofread).
Shorts: voice = OmniVoice MALE clone (VoiceTest\voice\male), per-line speed 0.88 on slow lines; lengths 78.8 / 63.8 / 68.7 / 71.9 s. Pictures = frames cut from the long video (stills\t<sec>.jpg, captions/tags cropped out). Tools: tools/tk_shorts_data.py (scripts), tk_short_voice.py, tk_short_render.py (wraps kdd_short_render), tk_cover.py, tk_pack_*.py, tk_long_subs.py.
Short 2 was swapped (name-hides-a-pot, wonder 5) because the long video says the "world without death" question was already asked in an earlier Short.
Not uploaded; [LONG VIDEO LINK] placeholders remain in the packs.
Reference-video edit style measured 2026-11-04: ~160 shots per 10 min (~16/min, mean 3.2 s, nearly all HARD cuts, slow zoom inside each shot), ~130 distinct pictures, steady quiet G-D drone bed ~17 dB under voice. Plan to apply to future Tamil videos was NOT yet written. See [[feedback-tamil-text-shaping]], [[project-ascension-master-prompt]].

**Edit-style plan approved 2026-11-04** (plan file C:\Users\Radhika\.claude\plans\flickering-hatching-grove.md). Built: tools/shot_audit.py, tools/make_drone_bed.py (music/drone_G.wav, bed_db -14 in config_doc_ref.json), tools/shot_planner.py, config_doc_ref.json (hard cuts, 16 shots/min, ~13 pictures/min). NOT yet built: new card kinds in renderer, tools/ref_build.py slot builder, Flow prompt writer budget. Use config_doc_ref.json for new Tamil long videos.

**Shorts quality redo 2026-11-04 (user: "shorts quality not up to the mark")**: v1 was soft (492 px window stretched 3.9x), ~6 s per picture, filler cards, thin captions on faces. v2 = tools/tk_short_render2.py + tk_cover2.py + tk_shots.py: poster layout (1080x1220 window over blurred fill, 1.4x upscale), 2-3 shots per line (~2.5 s, snapped to word starts), no filler cards, bold 74 px captions in the band under the picture, AI tag only on AI frames. Pictures = shots\sNNN.jpg (one sharp frame per cut of the long video; many contain burned-in text/chapter bands, so check each before using; #87 had one). Voice/ledger/srt/packs unchanged; old videos kept as *.mp4.v1. Same layout is the better default for any Shorts cut from an existing long video. See [[feedback-shorts-narration-engaging]].
