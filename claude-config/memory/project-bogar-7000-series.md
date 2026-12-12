---
name: project-bogar-7000-series
description: "Tamil Siddha text Bogar 7000 -> 70 videos (~100 verses each), Kumar voice, one looped Flow sage clip per video; state, files, workflow (2026-11-26)"
metadata:
  node_type: memory
  type: project
  originSessionId: 61734881-d0c9-479c-b9bf-f4390e054099
  modified: 2026-11-26T09:08:40.984Z
---

Series: 70 Tamil videos from Pogar_7000_MKSUGUMARAN.pdf (decoded to Unicode). All files in `D:\Claude Project\Bogar\` (STYLE_SPEC.md, AGENT_PROMPT.md, QUEUE.md = live status, videos\vNN\ with verses.txt, NARRATION.md, COVERAGE.md, ANIMATION_BRIEF.md, FLOW_PROMPTS.md). Repo junctions output\Ascention\bogar-NN -> videos\vNN; voice via `tools\narrate_md.py bogar-NN` (Kumar). Reference style: user's "decode the book" explainer video.

State at 2026-11-26 ~15:00 (user paused): v01 fully done (voice, clip, 1080p render, .ta/.en.srt, thumbnail); v02 voice + render done (subs/thumbnail pending); v03 narration + voice done (clip, render pending); 21 narrations written fresh by agents in waves of 4 (v04,05,08,09,10,13,14,15,18,19,20,24,25,29,30 + v34,35,39,40 in flight); earlier-agent drafts exist for ~30 others (unreviewed, no FLOW_PROMPTS). See QUEUE.md.

**Why:** user wants every verse covered, top-notch Kumar narration, one animated clip per video, ONE episode at a time for production (narration was approved for all). Plan is free Flow: user generates clips in Flow themself ("I will get you the animated image"); each clip = same still as first+last frame so it loops; sage + new scene each video.
**How to apply:** run max 4 agents at once (14 at once hit the 429 limit); each agent follows AGENT_PROMPT.md; keep honesty rules (poem says, no recipes/doses, safety line). Finish with a continuity pass (openings vs previous tease), then review of earlier drafts (>=1000 words). Render recipe: flow-auto clean clip, loop_one.mp4, ffmpeg -stream_loop with narration.mp3 (crf 24, ~20 min per video). Subtitles: tokens from timing_ledger word_timings (offsets are absolute); English lines written by hand per cue.

**v03 re-done 2026-12-03 in a NEW visual style (user's request): real photos + maps + few Flow.** 112 shots: 8 Flow anim clips (user made them; 7 came out 3.9 s -> user chose "you stretch": minterpolate slow-mo / ping-pong to ~10 s), 16 Flow stills, 57 Wikimedia Commons photos (CREDITS.txt), 6 crops of the real PDF page (verse lines highlighted), 4 HyperFrames maps on Commons relief maps, 21 Tamil HF cards. Output C:\Users\Radhika\Bogar_v03\bogar-03-final-v2.mp4 (830.6 s, reused audio.m4a mix). Scripts in Bogar_v03\work\scripts (plan03 shot list, cards03, maps03, assemble03, commons_fetch) - reuse for v04+.
Gotchas: flow-auto clean is very slow and misses the sparkle on 2K stills (real mark at ~(2496,1280) of 2752x1536 -> cv2 inpaint); Flow video mark at x>=1848, y 880-990 of 1080p -> crop 1800x1012+24+20; Flow stills sometimes have baked English text (check every still); Commons 429 if two fetchers run at once; a group with only an anim must take the full cue span (lost 1.2 s once).

Ep3 upload (2026-12-03): UPLOAD_PACK_EP3_v2.txt + THUMBNAIL_PROMPT_EP3.txt in Bogar_v03. Bogar covers = Siddhar style via Mana_Vizhippunarvu/tools/siddhar_cover.py SRC OUT "போகர் 7000" "பகுதி –N" "hook?!" (ref D:/Claude Project/Siddhar/who-is-a-siddhar/thumbnail_v2.jpg). Photo credits too long for one comment (11k) -> CREDITS_COMMENT.txt (author+licence, <10k).
