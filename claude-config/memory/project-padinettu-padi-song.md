---
name: project-padinettu-padi-song
description: 18-steps Ayyappan song video (ElevenLabs song + Flow stills + Commons real footage), built 2026-12-04 in D:\Claude Project\Ayyappan\padinettu-padi-song
metadata:
  type: project
---

On 2026-12-04 the user asked for a song like K. Veeramani's "Onnam Thiruppadi" (Saregama). It was built with ORIGINAL lyrics: 18 steps = 5 senses, 8 passions, 3 gunas, then wisdom and ignorance gone, ending on Thathvamasi.

**What was made**
- The ElevenLabs song prompt is `SONG_PROMPT_ELEVENLABS_5MIN.txt`. The user's real song came out at 6:04.
- The user could NOT make Flow animation clips, so the video uses Flow stills plus real footage. The real material is from Wikimedia Commons, reused from `sabarimala-routes\footage`, and credited in UPLOAD_PACK.txt.
- `work\build_video.py` renders the video (cv2 Ken Burns + libass lyrics). It writes `final\padinettu-padi-song.mp4`, the .ta.srt and the .en.srt.
- Lyric times come from faster-whisper on the song. Use `condition_on_previous_text=False` and NO VAD, because music kills VAD.
- Thumbnail is `covers\cover_..._1280x720.jpg`, made with tk_cover from the coconut-on-steps Flow still.

**libass gotchas**
- Letter spacing (Spacing > 0) breaks Tamil shaping.
- Tamil and English shown as separate overlapping bottom events get re-stacked. Put both in ONE event with \N, and end each line before the next starts.

**How to apply:** for the next devotional song video, reuse build_video.py. Related: [[project-ayyappan-series]], [[feedback-flow-prompts-rules]].
