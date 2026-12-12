---
name: project-ayyappan-yatra-song
description: Next Ayyappan song video after Saranam At Dawn; 6:14 audio-only mp4; user wants Flow IMAGE prompts only (no clips) (2026-12-05)
metadata:
  node_type: memory
  type: project
  originSessionId: 4e815c70-513a-445c-9387-21d68a646486
  modified: 2026-12-04T19:34:18.193Z
---

Song: C:\Users\Radhika\Downloads\Ayyappan_Yatra_2026-12-04T182101.mp4. It is 6:14 and audio only; every frame is black.
Folder: D:\Claude Project\Ayyappan\ayyappan-yatra-song (work\song.wav, song16k.wav, asr.json from faster-whisper).

The user asked on 2026-12-05 for Flow prompts for **images only**. They make no Flow clips, generate the images themselves and paste them into the folder.

**Why:** the same workflow as [[project-saranam-at-dawn-song]], which ended up with 65 user-made Flow stills, real Commons footage and punch-in cuts.

**How to apply:** follow the lyrics line by line. Use the same hyper-real look, all-male devotees in black and the Ayyappa reference image for [REF] shots. Write about 60-65 prompts so cuts stay around 4.5 s with no repeated image. Reuse saranam-at-dawn\work\build_video.py (sections list + id_map + feathered patch over the Flow sparkle at 2435,1220-2562,1345 on 2752x1536).

**01:25 2026-12-05:** FLOW_PROMPTS.md written with 62 stills (Y01-Y62) in journey order (mala, irumudi, Erumeli, Azhutha stone, Karimala, Pamba, 18 steps, darshan, Makara Jyothi, return) + T01. The lyric table in it is from ASR; lines at 3:12 and 4:38 are unclear. Waiting for the user to generate the images.

**2026-12-05 02:00:** the user pasted 65 images into ayyappan-yatra-song\Flow. 3 were repeats of saranam images and 1 was a duplicate. Y48 was bad (mosque/headscarf crowd), so it was dropped; Y58 turned out to be the cover image and is mapped as T01; Y54 and the walk-down image are missing. The full render is running with work/build_video.py (60 Flow + 5 real photos, DUR=370.0, a new framing every ~3.5 s).

**2026-12-05 04:55:** DONE. finalyyappan-yatra.mp4 (6:10) + .ta/.en.srt in the project root, covers\cover_ayyappan-yatra_1280x720.jpg (hook "கல்லும் முள்ளும் மெத்தை?!", made from the T01 image), UPLOAD_PACK.txt. Still open: the real lyrics at 3:12/4:38.

2026-12-05: first-minute disguise animation written - FLOW_FIRST_MINUTE_DISGUISE.md (3 ingredient images + 8 x 8 s Ingredients-to-Video clips, Ayyappa in disguise helps a devotee); waiting on user to generate.
2026-12-05: user switched Yatra first minute to Thanjavur-painting animation - FLOW_FIRST_MINUTE_THANJAVUR.md (8 x 8 s clips, same Forest Boy story); realistic version superseded.

2026-12-05 18:55: golden-idol "MUSIC VIDEO" cover (user ref: Enge Manakkuthu Santhanam, 3.1M views) built as covers\cover_yatra_golden_1280x720.jpg from the user's Flow image golden_idol_raw.png (idol + golden 18 steps). New reusable tool: Mana_Vizhippunarvu\tools\gold_song_cover.py (libass Tamil masks + gold gradient; args base out "l1|l2" "English" --sparkle). Use it for song-video covers.
