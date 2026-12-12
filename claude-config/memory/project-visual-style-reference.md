---
name: project-visual-style-reference
description: "Visual style reference (Oct 2026) - \"அதுதான் ரகசியம்\" Meenakshi video look; videos mix Flow photos with a few animated Frames-to-Video clips"
metadata:
  node_type: memory
  type: project
  originSessionId: 85df3ccf-d4f3-4ae4-a6bd-0c4b2e052878
  modified: 2026-10-04T10:22:41.304Z
---

On 2026-10-04 the user gave https://www.youtube.com/watch?v=-Qov9bljQV4 (channel "அதுதான் ரகசியம்", Madurai Meenakshi) as the visual reference.

Its look: semi-realistic cinematic digital painting, epic Indian mythological art, ornate gold detail, jewel tones, dark moody temple backgrounds, glowing lamps and floating golden particles, characters facing the camera.

The user wants scene-by-scene visuals as a **mix**: "Give me few animated videos and few photos. Do not have only animated prompts." Animate only the key moments (8 s Google Flow "Frames to Video" clips, started from the same Flow photo); every other shot stays a photo with a slow zoom.

**How to apply:** for each new video, write the photo prompts in this style (FLOW_PROMPTS.md) plus a short animated list (FLOW_ANIMATION_PROMPTS.md), as in tools/nm_anim_prompts.py. Real 20th-century people get no AI likeness. See [[ascension-video-standard]] and [[project-upload-standard]].

**Second reference (2026-10-06), for history and temple documentaries:** Ragasiya Ulagam (@RagasiyaUlagamTamil, about 7.4K subscribers, a few hundred views a video, so it's a style model rather than a performance proof). The video was "ஸ்ரீரங்கத்தின் 10 மர்மங்கள்" (youtube.com/watch?v=Hkwm9dN2fDU).
- **Images:** hyper-real cinematic digital art, golden hour or fiery sunset, saturated gold and amber with teal shadows, HDR glow, light rays and particles, epic aerials, lamp-lit interiors, crowds, heroic historical scenes. The user asked for "the same quality".
- **Thumbnails:** a hero image or two, a giant 3D gold Tamil hook with a thick black outline on a red brush stroke, a huge cracked-gold number, a big "?", and a white sub-line on a red tag.
- **Worked example:** tools/c5_flow_prompts.py, with a STYLE line appended to every prompt.
- **Why Flow is asked for text-free backgrounds:** Flow can't spell Tamil, so the pipeline adds the Tamil text.

**Update 2026-10-06: photos only.** The user said: "I cannot get the animate videos. Cancel the animation part when making videos. Use only the photos to make the video." From now on, don't ask for Flow clips. Write photo prompts only; every shot gets the slow Ken Burns zoom. The clip code stays available but off (c5_build.USE_CLIPS = False).
