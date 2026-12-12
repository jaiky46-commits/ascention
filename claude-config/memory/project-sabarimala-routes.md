---
name: project-sabarimala-routes
description: Sabarimala 3-routes Tamil Short (~2:30, ElevenLabs voice by user) + 10-min long; Opus 3D map animation; D:\Claude Project\Ayyappan\sabarimala-routes (2026-12-02)
metadata:
  type: project
---

Started 2026-12-02. User asked for a 10-min video plus a 2:30 Short on the routes to Sabarimala. Refs: youtube.com/shorts/FVdXw0IvVyo (Malayalam, 3 routes, 3D map, 236K views) and SgAS3c-nAh8 (Tamil, Erumeli Peruvazhi stop by stop, 463K views). The user's claude.ai chat link ("Sabarimala path narration and maps") could not be read through the browser.

**Done:** SHORT_NARRATION_ELEVENLABS.md (258 Tamil words, 21 map cues M01-M21, EN translation); LONG_NARRATION_10MIN.md (843 words, ~9:10 at ~92 wpm, intro after L08, answers the Short's teases: pebble/sharakkol/Pullumedu). The vfx-designer-opus map build was started -> short_map/ with placeholder cue timings to retime.
**Voice = Omni FEMALE** (user 2026-12-02, tools/sabari_voice.py). Long video rescoped: map first, then real-footage documentary with 9 rare-fact secrets; plan in LONG_VIDEO_PLAN.md awaiting approval; long voice NOT started (narration v2 pending).
**Why/How:** this Short shows the route facts (reference format) but holds back 3 answers for the long video ([[feedback-shorts-teaser]]); see [[project-ayyappan-series]].

**Update 2026-12-02 afternoon:** user approved the plan and the free-licence footage downloads (Commons/Pexels/Pixabay -> footage\, CREDITS.csv), and said skip the temple light clip for this long video. Narration v2 = LONG_NARRATION_v2.md (9 numbered secrets, 896 words, ~8.6 min voice + cards ≈ 9.5 min); tools/sabari_voice.py now reads v2. The 1902-fire/8-year-rebuild line still needs a second source.
**16:40 2 Dec:** user approved the map look and said "go" for the long voice. Short map final render (9:16, retimed to Omni voice 2:48) is running via the Opus agent; long voice queued to start after it (log VoiceTest\sabari_long.log, resumable: rerun `tools\sabari_voice.py long`). Short line M18 was built from 3 separately generated phrases (raw_parts) because Omni rushed it.
**Footage (2 Dec):** 102 photos + 13 videos from Wikimedia Commons in footage\ (CREDITS.csv, ATTRIBUTION.txt, INDEX.md with gaps). Pexels/Pixabay return 403 to scripts. Gaps: Petta Thullal, Karimala, Pullumedu, Saramkuthi/Malikappuram, Pampa Vilakku, Thiruvabharanam procession, Sabarimala video. 7 photos need rotating. Short cover done: covers\cover_sabarimala-routes-short-1_1080x1920.jpg (LaMa is blocked by Windows App Control, so the sparkle was removed with delogo).
**Short UPLOAD-READY 2 Dec 17:41:** D:\...\sabarimala-routes\final_short\ (mp4 2:48 with burned Tamil captions + spiritual_pad bed -22 dB, loudnorm -14; .ta.srt, .en.srt, cover, UPLOAD_PACK_SHORT.txt). Builder: tools\sabari_short_final.py. Upload the long first, then set it as the Short's Related video.

- 2026-12-02 20:40: user chose MAP SHOTS to fill long-video footage gaps (Petta Thullal, Kallidumkunnu, Karimala, Saramkuthi/Malikappuram, Pullumedu, Thiruvabharanam). Spec: sabarimala-routes\LONG_MAP_SHOTS.md. Opus agent builds 16:9 map after the long voice finishes (needs ledger timings; no render beside voice). Long voice restarted 20:34 from line 44/152 (killed twice by low memory; resumable).

- 2026-12-03 09:50: LONG VOICE DONE (608.7 s, voice\long\narration.wav + timing_ledger.json; 7 low-memory kills, resumed each time). Footage prepped to footage\prep\ (rotated, S10 date stamp cropped). Opus agent building 16:9 map shots in long_map\ per LONG_MAP_SHOTS.md. Titles + thumb plan in LONG_TITLES_AND_THUMBNAIL.md (title #4, thumb badge சபரிமலை ரகசியம் + பம்பையே/இல்லை?!). User wants 'episode 3 short' resumed after the voice - which one is unclear, asked.

- 2026-12-03 16:25: LONG VIDEO RENDERED final_long\sabarimala-routes-long.mp4 (10:14, 565 MB) via tools\sabari_long_final.py (104 segs, 20 map shots, 83 Commons photos/clips, bumper at 1:46, 202 ta captions, en.srt from LONG_EN.md). Upload pack + CREDITS_COMMENT_LONG.txt (credits too long for description -> first comment). Only the long cover is pending (user's Flow image, Prompt D/E). Blender (TWA) was SUSPENDED by me at user's request - resume it (NtResumeProcess on blender PID) when told. Lesson: one-pass concat filter with asplit/atrim around a bumper broke audio; build audio track separately, concat video with demuxer.

- 2026-12-03 17:57: LONG VIDEO RE-RENDERED with fixes: smooth cv2 sub-pixel zoom (zoompan shook photos: jitter 1.0 px -> 0.02), first line c000 replaced (old OmniVoice take repeated 'பெரும்பாலான'; seed 911 take, atempo 1.045, same slot length; backups *.bak_c000). Kept spiritual_pad (user). Saregama 'Ayyappa Swamiye' music refused (Content ID); Suno prompts (Madhyamavati + Mohanam) in SUNO_MUSIC_PROMPTS.md. Lesson: use faster_whisper (cached 'small', pass numpy audio) to catch repeated words in Omni takes.
