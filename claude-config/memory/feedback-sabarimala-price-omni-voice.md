---
name: feedback-sabarimala-price-omni-voice
description: "Sabarimala 1976-vs-2026 price Short + the 8 follow-up 45-min Sabarimala episodes use OmniVoice MALE, not Kumar (user 2026-12-07)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e3c8eb64-056a-4458-9f75-1c70a67d7528
  modified: 2026-12-10T06:23:05.088Z
---

User 2026-12-07: "I do not want kumar voice. It has to be omni male voice" for the Sabarimala price Short (idea 6 from the 1976 Devaswom-guide video analysis). Apply the same to the follow-up Sabarimala episodes (ideas 2,3,4,5,7,8,9,10), each 45 min narration (~3,100 words), written one at a time with Opus narration-writer; idea 1 (18 rules) skipped by user.

User 2026-12-07 (again): "I want omni male voice for the shorts" - ALL Shorts in this Sabarimala batch use Omni male (word budget ~97 wpm, so a 2:30 Short = ~240 words).

**Why:** user prefers the Omni male clone for Sabarimala content (see [[project-sabarimala-paths-7]], [[project-ascension-nov-batch-2026-11-05]]).
**How to apply:** voice script D:\Claude Project\VoiceTest\gen_price_short_queue.py (reads only cues above the first '---' of NARRATION.md; folder D:\Claude Project\Ayyappan\sabarimala-price-short). Omni is ~12-23x slower than real time: state ETA, run detached, don't voice until the two 1976 prices (pushpabhishekam Rs20, thulabharam Rs10) are verified against the Princeton scan.

**Progress 2026-12-07:** Short folder D:\Claude Project\Ayyappan\sabarimala-price-short (250 words/23 cues, FLOW_PROMPTS 25 imgs, UPLOAD_PACK; voice NOT started, 1976 Rs20 pushpabhishekam + Rs10 thulabharam CONFIRMED by user screenshot of guide p.56 on 2026-12-07; voice may start on go). Brief: D:\Claude Project\Ayyappan\SABARIMALA_45MIN_BRIEF.md + wordcount.py (4,200-4,600 words = 45 min). Episodes done: #3 sastha-temples (4,290 words, 194 cues), #2 before-the-road (4,287 words, 246 cues); #4 pamba-2018-flood (4,262 words, 242 cues); #7 irumudi (4,360 words, 248 cues); #8 thiruvabharanam-88km (4,319 words, 262 cues; OVERLAPS sabarimala-paths V6 - user must decide; title should say 83 km not 88); #5 pilgrim-numbers started. In progress/next order: 2 before-the-road, 4, 7, 8, 5, 9, 10. User confirmed "45 min for each episode".

Update 2026-12-07 (user, for ALL 7 long episodes; episode 8 removed): show maps at the moment the narration talks about the place; voice must have no pronunciation errors (run VoiceTest/qa_pronounce.py + listen to flags); NO shake in the video (steady centred zoom only, no drift/parallax). Price Short is done: do not re-render it.
Flow prompts: Ayyappan/FLOW_PROMPTS_ALL_530.txt (all 7 long episodes).
2026-12-07 18:15: user wants ep1 voice (sastha-temples) to start only AFTER the sabarimala-paths v3 VIDEO is rendered; queued as VoiceTest/gen_sabari_long.py waiting for v3 output/*.ta.srt (does not survive a reboot). User pasted the long-episode images (529 PNGs + 2 V2 thumbnail jpgs) into sabarimala-paths/sabari-paths-v3-sannidhanam/Flow (wrong series folder); still to be matched to IDs and moved to each episode's flow folder. Omni QC skill [[feedback-omni-voice-qc]] replaces qa_pronounce.py.
2026-12-07 later: user said "Pause the video 1 voice" - the queued ep1 job was stopped (nothing voiced from it yet). Do not restart until the user says. Long-episode thumbnails (all 7) are built: <episode>\<slug>_THUMBNAIL.jpg.
Night of 7-8 Dec: user restarted it: "Start the voice render by 2 AM. Once the voice render is done. QC the voice. Fix the voice and run the full render", then "You can start at 1.15AM". Scheduled via VoiceTest\start_sastha_0115.ps1 (log sastha_long_run.log; QC runs automatically). Image-to-ID matching saved in Ayyappan\flow_match.json (only sc57 missing). Ep1 stills in <episode>\flow\; 18 foreign-looking ones have new prompts in FLOW_PROMPTS_FIX.md - always name India/Kerala people and architecture in Flow prompts.
2026-12-08 00:30: long-episode renderer built and tested: Ayyappan\tools\render_long.py <slug> [maps|plan|test] + one ep_<slug>.py per episode (picture cues, maps, bar charts, date cards). Ep1 config done; after voice QC just run it with no mode. Foreign pictures not replaced: list their ids in <episode>\flow\_skip.txt.
2026-12-08 01:00 user: no picture on screen more than 5 s ("Don't let a picture stay for 5 seconds"), user will fetch all images; I told them each is used only once. Ep1 = 619 new prompts in <episode>\FLOW_PROMPTS_V2.txt (opened for user); downloads go to <episode>\flow_new; then match to vNNN (flow_v2\index.txt), clean marks, CHECK every image, save as flow\vNNN.png (renderer then switches to unique-picture mode; check "slots short" in plan). Other 6 episodes will need the same density.
2026-12-08 03:30: ep1 V2 images DONE (711 downloaded, 619 matched, 12 illustrated/disturbing ones swapped for spares, marks inpainted, saved flow\v001-v619.png; plan: 0 slots short, 609 unique pictures, max 5 s). Remaining for ep1: voice -> QC/fix -> run render_long.py with no mode.
2026-12-08 10:41: user said "Let's pause the voice job now" - ep1 voice STOPPED at 255/391 lines (cached). Do not restart until the user says. Resume: in VoiceTest run voice\venv\Scripts\python.exe -X utf8 -u gen_sabari_long.py sabarimala-sastha-temples (skips cached lines); then QC/fix -> full render.
2026-12-10 11:05: user said "Resume the voice job" - restarted (136 lines left, log VoiceTest\sastha_long_resume.log, ETA voice ~16:10; qc.py runs after). D: had only 2.8 GB free - check space before the full render.
2026-12-10 ~11:55 user: "Create the render in e drive" - render_long.py now writes video, srt and work files to E:\Sabarimala Render\<slug>\ (E: had 17.5 GB free; backup render_long.py.bak3; plan mode verified).
