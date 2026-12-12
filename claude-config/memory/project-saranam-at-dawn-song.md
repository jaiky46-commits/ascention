---
name: project-saranam-at-dawn-song
description: 6:04 Ayyappan song video; NO band since 2026-12-05 — v4 prompts = Pamba, hills celebration, Swamys climbing, tiger, Ayyappan (40 imgs)
metadata:
  type: project
---
The song file is `Downloads\Saranam_At_Dawn_2026-12-04T103628.mp4` (6:04). It covers the pilgrimage journey: irumudi, Neelimala, Pamba, the tiger and chin mudra, the 40-day vow, abhishekam and payasam, Makara Jyothi.
The user asked for real footage first, with Flow for the rest, and only 1 minute of Flow video (8 × 8 s).
- PLAN.md has the shot list. It uses 13 real shots (~23%) from the sabarimala-routes and sabarimala-paths footage, 8 Flow clips, and 27 stills plus a cover.
- FLOW_PROMPTS.md has the Flow prompts. The Ayyappa reference is `padinettu-padi-song\Flow\Ayyappa_seated_on_throne_f337a5ca_2K.png`.
- `work\asr.json` holds the lyric timings. It was made with the faster-whisper copy in `Mana_Vizhippunarvu\.venv`; set PYTHONIOENCODING=utf-8.
- The Commons search API rate-limits after a few queries. Downloads still work.
- Next step: get the Flow files, then reuse `padinettu-padi-song\work\build_video.py` (it needs a video-clip input added) to render.
Related: [[project-padinettu-padi-song]]

**Update 2026-12-04 22:30:** the user gave a style reference, NEELGORITHM "Pallikattu" (yt ztWwpb_YoFE): a hyper-real AI women's brass band at a night Kerala festival, cutting every ~1.2 s.
- FLOW_PROMPTS.md is rewritten as v2. It has 4 recurring band members (C1-C4) in a black/gold uniform plus saffron sash (ours, not the reference's maroon), 22 band shots, 13 lyric-story shots, a cover and 8 video prompts. The v1 files are kept as .bak.
- work\jobs.json + submit.py (phase 1 = no face refs; phase 2 = the 8 shots needing C1-C4) + watch_collect.py, which copies results to flow_images\<ID>.png.
- All 40 images were queued on the free plan (one at a time, ~70 s each). The Flow Connector side panel must be open, or the queue stays PAUSED.

**2026-12-05 change:** the user asked for the band to be an all-male celebration with no women anywhere. Cast is now Arjun (clarinet), Hari (trumpet), Vishnu (euphonium), Manu (snare). Old v2 women version: FLOW_PROMPTS_v2_women.bak. The old 32 jobs were cancelled and v3 phase 1 was resubmitted at 00:13.

**2026-12-05 00:19:** the user dropped the band completely. v4 FLOW_PROMPTS.md has P01-05 Pamba, H01-07 hills celebration, S01-07 climbing, G01-04 tiger, A01-03 Ayyappan, L01-13 lyric stills and T01, every row a full prompt, AYY ref only. There are no character refs (watch_collect phase2=True). Band versions are kept as FLOW_PROMPTS_v2_women.bak / v3_maleband.bak. The 40 jobs are queued and waiting for the side panel.

**2026-12-05 00:55:** the user generated all 40 v4 images in Flow themselves, into flow_images (plus 9 unused band leftovers). The ID map is in work/id_map.json and cleaned copies go to flow_clean/ID.png. QC passed (qc/v4_sheet1-2.jpg). **No Flow clips will be made**, so the video is stills + real footage only. 24 extra prompts are in FLOW_PROMPTS_EXTRA.md (E01-E24); the user offered to generate more.

**01:04 2026-12-05:** the full render is running (work/build_video.py, 81 shots, all 65 Flow images + 16 real footage). The Flow sparkle is removed by a feathered patch in the renderer (flow-auto clean gave a wrong box).

**2026-12-05 04:55:** thumbnail covers\cover_saranam-at-dawn_1280x720.jpg (tiger T01, hook "புலி மேல் பாலகன்?!") + UPLOAD_PACK.txt written. Upload-ready.

2026-12-05: first-minute disguise animation written - FLOW_FIRST_MINUTE_DISGUISE.md (3 ingredient images + 8 x 8 s Ingredients-to-Video clips, Ayyappa in disguise helps a devotee); waiting on user to generate.
2026-12-05: user generated 7 clips (not 8) in flow_clean\New flow; rendered final\saranam-at-dawn_v2_first-minute-story.mp4 (clips over 0:00-55.5, crop 1120x630+16+45 removes sparkle + Veo label).
