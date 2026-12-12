---
name: project-annadhana-prabhuve-song
description: Annadhana Prabhuve Ayyappan song - original lyrics + ElevenLabs prompt written 2026-12-05; waiting on user to generate the song
metadata:
  type: project
---
On 2026-12-05 the user wanted lyrics and music from an existing "Annadhana Prabhuve" song. I told them that only the traditional chant line is free to use and that the label's verses and tune can't be copied. The user agreed to new lyrics, with the music matching the style but not the tune.

Folder: D:\Claude Project\Ayyappan\annadhana-prabhuve-song. It holds LYRICS.md (Tamil + meaning) and SONG_PROMPT_ELEVENLABS_5MIN.txt (104 BPM adi talam, chenda/thavil/nadaswaram, male lead + pilgrim chorus, theme: sharing food on the path). The user never sent the reference song link.

**Why:** copying the label's lyrics or melody puts monetisation and strikes at risk.
**How to apply:** next step is the user generating the song; then the same video pipeline as [[project-padinettu-padi-song]].

**2026-12-05 v2:** the user pasted the original song's lyrics (uploader Sri Lenin Kanniyakumari) and asked for a rewrite with a more divine feel. "சரணம் ஐயப்பா சுவாமி சரணம் ஐயப்பா" and "அன்னதான பிரபுவே" were kept. Other lines were replaced with different traditional saranams (Achankovil, Kulathupuzha, Mahishi mardhana, Makara Jyothi, Harihara sudhan) plus new lines. The voice is described as a male in his 50s in classic Tamil bhajan style; Veeramani's name is NOT used. The prompt is SONG_PROMPT_ELEVENLABS_v2.txt and v1 is kept as .bak. The user never sent the music reference audio.

**2026-12-05 20:45:** the user generated the song (`Downloads\__2026-12-05T133601.mp4`, 5:04, audio only), now copied to work\song_src.mp4. ASR is in work\asr.json. FLOW_PROMPTS.md has 56 stills (A01-A56) + D01/D02 + T01. The user wants Ayyappan drawn in HyperFrames at the END (4:36-5:04). Plan: trace D02 (an ink line-art copy of D01) into SVG strokes, draw them with a gold pen tip, fade D01 colour on top, then "சுவாமியே சரணம் ஐயப்பா" at 4:57. Waiting on the user's Flow images. After that, reuse ayyappan-yatra-song\work\build_video.py.

**2026-12-05 21:20:** the user pasted 55 Flow images. A06, A36 and A47 were DROPPED (women / headscarves / a European monk), and A44, A46 and A53 never came. The user's "D01" is actually the LINE ART, which was enough. The HF ending is built by work\vectorize.py (Zhang-Suen skeleton -> 924 polylines) and work\build_hf.py (gold pen with keyframes, gild.png fill, rays, title at 297 s). It renders to work\hf_ending.mp4. The main render is work\build_video.py (59 shots incl. 8 real footage, 1 s crossfade into HF at 276 s) -> final\annadhana-prabhuve.mp4.
**2026-12-05 21:29 DONE:** final\annadhana-prabhuve.mp4 (5:04) + .ta/.en.srt. After a frame QC, 7 more images were dropped for women in frame (A09 A18 A26 A29 A49 A52 A55). The final cut has 52 shots (44 Flow + 8 real) + the HF drawing. Lesson: check crowd images at 768px, because the 384px contact sheet missed the women. Cover + UPLOAD_PACK are not done yet.

- 2026-12-05: cover done (covernnadhana-prabhuve_cover.jpg, cropped shrine+18 steps from user image to drop women in crowd; no tiger yet) + UPLOAD_PACK.txt done (title 1: அன்னதான பிரபுவே சரணம் ஐயப்பா | Annadhana Prabhuve Ayyappan Song). Ready to upload.
