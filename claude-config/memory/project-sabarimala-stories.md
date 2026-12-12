---
name: project-sabarimala-stories
description: "Sabarimala stories - 30 DIFFERENT stories: Video A = 10 new modern true stories (10 min), Video B = 20 pilgrim-path stories (20 min); both voiced (Kumar) 2026-12-04; waiting on Flow images"
metadata:
  node_type: memory
  type: project
  originSessionId: 58f0ac70-3b00-4449-9563-ac2b3f8b2861
  modified: 2026-12-04T00:36:30.793Z
---

User 2026-12-03/04: Video A = 10 stories in 10 min, Video B = 20 stories in 20 min. **2026-12-04 update: user wants 30 DIFFERENT stories — no story may appear in both videos.** Voice = Kumar (edge-tts storyteller; "do it with kumar voice itself"). Real footage as much as possible; music = spiritual_pad. Folders: D:\Claude Project\Ayyappan\sabarimala-stories-a and -b (junctions output\Ascention\...).

**Pace:** Kumar storyteller ~1.25 words/s ≈ 69 words/min. A v2 = 687 words → 9.74 min; B = 1,328 words → 19.04 min.

**Video B (unchanged):** 20 pilgrim-path stories (kanni swami, Vavar, kite, Thiruvabharanam, Thanka Anki, 1950 fire, Harivarasanam, Pullumedu, Makaravilakku…). Flow: sabarimala-stories-b\FLOW_PROMPTS.md F01-F23 + CB (CA dropped). 25 Commons photos in -b\footage_new.

**Video A v2 (new, modern true stories):** post office PIN 689713 + postmark; police wristband reunites Ooty girl; police push 80-85/min on 18 steps; Padi Pooja ₹1,37,900 booked into 2040s + vigilance probe; aazhi fire went out 2020; aravana 6.65 lakh tins pesticide 2023; Punyam Poonkavanam (P. Vijayan 2011, suspended 2025, revived 2026); melsanthi chosen by Pandalam children's lot; Sabari rail 1997, ~7 of 111 km; gold plates 42.8→38.258 kg, HC SIT 2025 (no accused named, verdict pending). Old A (v1) backed up in -a\old_v1. Flow: -a\FLOW_PROMPTS.md G01-G15 + GA cover (hook "தங்கம் குறைந்தது?!"). Commons photos in -a\footage_a (dl.py, credits_new.json).

**Next:** user's Flow images → shot plans → render A then B (one at a time) → en/ta srt, covers, upload packs, Shorts. Also reuse 102 photos/13 clips/20 maps from [[project-sabarimala-routes]].

**STATUS 2026-12-04 08:25 IST: A (9:49) and B (19:08) RENDERED + QC'd**, covers + UPLOAD_PACK.txt + CREDITS_COMMENT.txt in each folder. B cover is temporary (F14) until user gives CB. Flow marks removed with scratchpad lama_corner.py (LaMa on 512px corner patch, ~4 s/img; boxes: 2K sparkle 120x120 at w-315,h-315; 1K 70x70 at w-162,h-162; AI badge 64x52 at w-88,h-76). Next: Shorts (2-3 per video, teaser style).

**Shorts 2026-12-04:** user asked for 2 story Shorts (one per long video), Kumar voice. A1 = Ooty girl + police wristband (tease gold/aravana/child-picked priest), B1 = kanni swami's sharakkol + Malikappurathamma waits (tease mosque/kite/Makarajyothi). Folders D:\Claude Project\Ayyappan\sabarimala-stories-{a,b}-short-1 (NARRATION, EN, SHOTS, voice, final, cover, UPLOAD_PACK). Tools: tools/sabari_stories_short_voice.py <a|b>, tools/sabari_stories_short_render.py <a|b> [--plan] (vertical, resumable). Voice 1:44 / 1:48. G03/G04 are 1K only (soft when upscaled).
