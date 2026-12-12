# Resume point — 2026-09-28 (Windows PC, no GPU)

## Channel identity: **Ascension – The Sacred Journey**
Tamil spiritual / temple-history videos. This repo was pulled from
github.com/manid7790/Mana_Vizhippunarvu (private; downloaded as ZIP through
Chrome), which was built for a *different* channel concept ("மன விழிப்புணர்வு",
Osho talks, deliberately near-matching another channel's name). **Do not use
anything from that identity:**
- old intro `assets/brand/signature_bumper.mp4` (title card + chime) — replaced
- Baloo Thambi 2 thumbnail font (copied the other channel's look) — replaced
- `assets/channel_art/` profile/banner (Osho photo) — **do not upload**; new
  Ascension profile icon + banner still to be made (offered, not done)

Now in both `config.json` and `config_shorts.json`:
- `channel_name` / `channel_name_ta`: "Ascension – The Sacred Journey"
- `render.bumper`: `assets/brand/ascension_bumper.mp4` (gold "ASCENSION / The
  Sacred Journey" card, original rising temple-bell signature music, exactly
  5.2s so caption/chapter offsets don't change). Rebuild: `.venv\Scripts\python tools\make_bumper.py`
- `text.font_display`: `fonts/NotoSerifTamil-Bold.ttf` (thumbnail headlines)
- Music bed: `music/spiritual_pad.mp3` — original tanpura-style drone (D, Sa-Pa),
  60s seamless loop, synthesized with ffmpeg (no copyright). Picked up
  automatically via `config.music.file`.

## How to run (Windows)
Use the launcher, from the project folder in PowerShell:

    .\mv.cmd all briefs\<slug>.json                                   # long-form 1920x1080
    .\mv.cmd --config config_shorts.json all briefs\<slug>.json       # Short 1080x1920

`mv.cmd` puts ffmpeg (winget Gyan.FFmpeg 9.0.2) and `.venv\Scripts` on PATH.
`.venv\Scripts\fribidi.dll` (from MSYS2) is REQUIRED — without it Pillow draws
Tamil in thumbnails/quote cards with broken vowel signs. Python 3.12 venv at `.venv`.

Rendering is CPU-only: a Short ~3 min, the 15-min video ~50 min, swapping only the
intro on a finished long video ~15 min (full re-encode). Offered to switch
`render.preset` from `medium` to `veryfast` (~3x faster, bigger file, same look) —
**user has not answered yet.**

## Voice
edge-tts (free Microsoft Edge "Read Aloud" voices — not licensed for commercial use;
suggest Azure AI Speech if the channel is monetized).
- "Divine" male voice (user's choice): `ta-IN-ValluvarNeural`, `rate -20%`,
  `pitch -14Hz`, `voice_fx: "bass=g=3:f=120,aecho=0.8:0.75:45|85|140:0.28|0.18|0.10"`
  (temple-hall echo; brief-level `voice_fx` key, applied in render.py).
- Shorts use the same but `rate -10%` (snappier).
- Female option: `ta-IN-PallaviNeural` with `pitch +0Hz`.
- 2026-09-29: user found the voice not engaging enough. `tools/voice_samples.py` wrote 7 styles
  to `output/voice_samples/` (00_compare_all.mp3 plays all). "Dynamic" = per-sentence
  rate/pitch changes + pauses, lighter echo. **User picked #4 Kumar** ("Fix with Kumar").
  Now the default in both configs: `ta-LK-KumarNeural`, pitch -4Hz, rate -8% (long) / -3% (Shorts),
  `"style": "storyteller"` (pipeline/tts.py splits each cue into sentences, shifts rate/pitch by
  punctuation, adds pauses), light hall echo. New briefs should OMIT voice/rate/pitch/voice_fx so
  the config applies (old temple brief scripts still hardcode Valluvar).
- Smooth zoom (user: video "shouldn't be shaking"): `render.smooth_zoom: 4` in config_shorts.json
  supersamples the canvas before zoompan (1px jumps -> 1/4px). ~15x slower per segment. Long-form
  not switched (user: don't re-render 15-min videos). `motion: "still"` = no movement at all.
- `kumbeswarar-gopuram-short` (2026-09-30, first Kumar + smooth-zoom Short, 102s, "கிரேன் இல்லை,
  இயந்திரம் இல்லை! 128 அடி கோபுரம்") — DONE; built by `tools/kb_gopuram_short.py` (+ `upload`).
  Storyteller pauses make Shorts longer — aim for ~9-10 cues for <60s next time.
- `kumbeswarar-agastiyar-short` (2026-09-30, 63s, "குடத்தில் பிறந்த முனிவர், குடத்தின் ஊரில்! 🔥") — DONE;
  `tools/kb_agastiyar_short.py` (+ `upload`). Three pots: Brahma's pot / Agastya Kumbamuni / Kaveri from his
  kamandalam. Agastya images `assets/images/ag_*.jpg` (credits `ag_credits.json`) are museum/other-place
  sculptures — never present them as this temple's shrine (no free photo of the sannidhi exists).
  Sources: Maalaimalar special article (Agastya merged here), temple.dinamalar.com id=591.
- Rule of thumb for the Kumar storyteller voice: ~75 Tamil words ≈ 60s.
- Sleep: set to "Never" on AC via powercfg on 2026-09-30 (told the user; revert if asked).
## Nachiyar Koil – Kal Garudan (4th long video, 2026-09-30)
- Narration = user's script `C:\Users\Radhika\Downloads\Kal_Garudan_Script_v2.md`, parsed verbatim by
  `tools/nk_briefs.py` (🎙️ = Tamil, 💬 = English subs). Only changes: line 4 "science cannot answer"
  reworded as belief (user's own production brief forbids that claim); the five names split into 5 cues;
  spoken chapter titles. Script reads ~10:15 at storyteller pace (not 15 min) — told the user.
- Render: `.\mv.cmd --config config_doc.json all briefs\nachiyar-koil-kal-garudan.json`
  (config_doc.json = config.json + smooth_zoom 4). Then `tools/make_en_srt.py nachiyar-koil-kal-garudan`
  and `tools/nk_upload.py`.
- NEW pipeline features: brief `"timeline": [stages]` + cue `"tl"` (lit stage, carries forward) draws a
  story-timeline bar at the bottom; cue `"tag"` draws an honesty chip top-left ("TEMPLE LEGEND",
  "DEVOTEES' BELIEF", "GARUDA · MUSEUM SCULPTURE"...). visual `"scale"` enlarges quote text (4/8/16/32/64
  counters). English text uses `text.font_latin` (Segoe UI Semibold) — Noto Sans Tamil has no Latin glyphs.
- Photos: `kg_u_NN.jpg` = 57 user photos from `output/Photos of Kaal Garudar` (index in kg_user_images.json;
  05/07/09/32 blurry). `nk_*.jpg` Commons, credits `nk_credits.json`. The Commons "Thirunaraiyur1-21" set is
  the village's SHIVA temple, not Nachiyar Koil — don't use. Real Nachiyar Koil: nk_nk2/4/7/8/12/13, nk_pano.
- No free photo of the Kal Garuda idol itself exists; kg_u_15 is the temple's painted Garuda board —
  user called it "the pigeon photo": NEVER use it.
- v2 (2026-09-30, user feedback on the 10-min v1: "shaking", timeline everywhere, too short, low quality):
  * `render.engine: "cv2"` (all configs) — OpenCV sub-pixel Ken Burns, eased, slow (≤2%/s, max 10%).
    ffmpeg zoompan steps whole pixels = the shaking; do not go back to it. preset medium, crf 16-18.
  * small sources (phone photos) are framed whole & sharp over a blurred copy instead of being blown up
    (make_image_canvas, upscale > 1.15).
  * brief `timeline_shots` = the only cue ids that show the bar (ch1, ch4, ch5, ch6, ch7).
  * EXTRA narration (x01–x28 in tools/nk_briefs.py, ~375 words, hedged) brings it to exactly 15:00.
  * HD Commons stills: nk_g_* (Garuda), nk_v_* (Chola-era Vishnu), nk_k_river, nk_t_tvk, nk_l_lamp1/3.
    Excluded: nk_g_alagar (camera bolted on), nk_l_lamp2 (people), nk_k_tree/k_trichy (weak).
- The user's production brief also asked for 4K, AI reconstructions, real festival footage, nadaswaram/thavil —
  not possible on this CPU-only PC without licensed media; done with photos + graphics + drone instead.

- NEXT: user has a script for the next long video and wants it styled after
  youtube.com/watch?v=LaVkeFDKMtU (Perception 65, 37-min on-location trek vlog of Thiruchengode
  Ardhanareeswarar hill: 🔥 hook title on one striking detail — "3-legged sage Bhringi" —
  first-person journey, dense timestamp chapters per mandapam/stop). Waiting for the script.

## Videos — status
1. **`kumbeswarar-temple`** (15-min long-form, Adi Kumbeswarar Temple, Kumbakonam) — **DONE, ready to upload**
   - `output/kumbeswarar-temple/`: `.mp4` (14:54, Ascension intro, drone),
     `.thumb.jpg` (gopuram, "கும்பகோணம் பிறந்த கதை"), `.ta.srt`, `.mp3` (audio only),
     **`youtube_upload.txt`** = final title / description (10 chapters, 28 photo
     credits — required by CC BY-SA, keep them) / tags / upload settings.
   - User will upload manually. Tick "altered or synthetic content" (AI voice + AI legend art).
2. **`kumbeswarar-temple-short`** (name-origin legend Short, 67s) — **DONE, ready to upload**
   - drone + new-font cover + new channel name; title/desc in `youtube.txt`.
3. **`mahamaham-short`** ("கங்கையே வந்து நீராடும் குளம்! 😱 மகாமகம் 2028", more engaging
   hook/curiosity/1909-photo/2028-urgency/comment-CTA structure, 60s) — **DONE, ready to upload**
   - The 1909 scan (`wm_mm_1909_a.jpg`) is a 3-panel fold-out (seams at ~30% and ~61%,
     caption strip at bottom) — for vertical crops use `wm_mm_1909_a_right.jpg`
     (clean right panel with temple towers). `youtube_upload.txt` done.

4. **`kumbeswarar-5-secrets-short`** ("கும்பேஸ்வரர் கோயிலின் 5 ரகசியங்கள்! 🔱", 63s teaser that
   holds back secret #5 to drive viewers to the 15-min video) — **DONE, ready to upload**
   - `output/kumbeswarar-5-secrets-short/youtube_upload.txt`: title, description with
     `[PASTE 15-MIN VIDEO LINK HERE]` placeholders (x2, incl. pinned comment), 15
     audience-based hashtags (first 3 shown above title), tags, and the YouTube Studio
     "Related video" steps to link the Short to the long video.
   - Upload the 15-min video FIRST, then paste its link and set Related video.

5. **`kumbeswarar-quiz-short`** ("3 கேள்விகள் – எத்தனைக்கு பதில் தெரியும்? 🔱", 65s quiz:
   question card -> "3... 2... 1..." card -> big answer card, x3; comment-your-score +
   subscribe + 15-min-video CTA) — **DONE, ready to upload**
   - `output/kumbeswarar-quiz-short/youtube_upload.txt` (link placeholders, pinned
     comment, 15 hashtags, Related-video steps). Note: `chapter` cards draw text small —
     use `quote` cards (with `quote.text`) for anything that must be big.

6. **`broken-pot-motivation-short`** ("வாழ்க்கை உங்களை உடைத்துவிட்டதா? 💔 இந்த 1 நிமிடம்
   உங்களுக்காக", 64s, broad Tamil-motivation angle built for SHARES: broken-pot legend ->
   "உடைவது முடிவல்ல" -> "send this to someone who needs it") — **DONE, ready to upload**
   - `output/broken-pot-motivation-short/youtube_upload.txt` (15-min link placeholders x2).
   - Lesson learned: very long Tamil words (e.g. இடத்திலிருந்துதான்) clip on quote
     cards — split them in `quote.text`.

7. **`kumbeswarar-27-stars-short`** ("உங்கள் நட்சத்திரம் இந்தக் கல்லில் இருக்கிறது! ✨", 51s,
   astrology angle, "comment your nakshatra") — **DONE, ready to upload**
8. **`kumbeswarar-darshan-walk-short`** ("60 விநாடியில் கும்பேஸ்வரர் தரிசனம் 🙏", 59s, virtual walk
   gopuram -> corridors -> towards sanctum; no sanctum/linga photo exists, don't show idols
   as the linga) — **DONE, ready to upload**
9. **`shiva-meditation-short`** ("1 நிமிட சிவ தியானம் 🕉️", 74s, guided breath + japa,
   voice -20%) — **DONE, ready to upload**

**All 8 Shorts' `youtube_upload.txt` contain `[PASTE 15-MIN VIDEO LINK HERE]`** — once
the user uploads the long video and gives its URL, fill every placeholder.

## Sri Sarangapani Temple (2nd temple) — DONE, ready to upload
Built with `tools/sp_briefs.py` (writes all 4 briefs) + `tools/sp_upload.py` (writes
`youtube_upload.txt` incl. chapters). Photos: `assets/images/sp_*.jpg` (34, Wikimedia;
credits in `assets/images/sp_credits.json`). Render preset is now **veryfast** in both configs.
- **`sarangapani-temple`** — 14:50, "சாரங்கபாணி கோயிலின் 7 அதிசயங்கள் 😱 …" countdown format:
  mystery cold open (11 pasurams -> 4000 songs, paid off in wonder 7), subscribe ask after
  hook + mid-video, comment questions, recap, breathing moment, link to Kumbeswarar video.
  Voice -20%. Description has 12 chapters + `[PASTE KUMBESWARAR 15-MIN VIDEO LINK HERE]`.
- Shorts (voice -10%), each links to the long video via `[PASTE SARANGAPANI 15-MIN VIDEO LINK HERE]`:
  `sarangapani-gate-short` (51s, 6-month gates), `sarangapani-stone-chariot-short` (48s),
  `sarangapani-4000-songs-short` (60s, Nathamuni).
- The user's ChatGPT images (chatgpt.com/c/6aba3838-...) could not be loaded — ChatGPT pages
  hang the Chrome extension. If the user saves them to `assets/images/sarangapani/`, swap them
  into the legend cues in `tools/sp_briefs.py` and re-render.
- Don't show a street/gopuram of Kumbakonam while narrating another place (fixed for Thirukurugur).

## Sri Nageswaraswamy Temple (3rd temple) — DONE, ready to upload
Tamil narration + ENGLISH subtitles (`tools/make_en_srt.py <slug>` -> `.en.srt`, uses each cue's "en").
Built with `tools/ng_briefs.py`, `tools/ng_upload.py`, `tools/ng_package.py` (production_package.md:
storyboard, image plan, AI prompts, music plan, fact check, checklist). Photos: `ng_*.jpg` Wikimedia
(credits `ng_credits.json`) + `ng_u_*.jpg` = 11 user photos, internet source unknown (watermarked /
low-res ones excluded; user agreed). Kept "The Sacred Journey" intro.
- `nageswaraswamy-temple` 15:10, 11 sections per the user's brief; Chithirai sun presented as
  tradition (sources differ: Chithirai vs Panguni).
- Shorts: hidden-temple (55s), sculptures (56s), legend (51s), chithirai-sun (62s).
  `nageswaraswamy-stone-chariot-short` exists but the user said NOT needed — don't deliver it.
- LESSON: when copying a download script for a new temple, verify the info.json path — the first
  Nageswaraswamy download silently reused Sarangapani's list (caught and fixed). Always eyeball
  a contact sheet of new photos before rendering.
- The PC went to sleep mid-render once (01:22–03:29): suggest disabling sleep during renders.

## Photos
`assets/images/wm_*.jpg` — 30 Wikimedia Commons photos (temple, Mahamaham tank,
two public-domain 1909 Mahamaham photos). Credits (author/licence/URL) in
`assets/images/wm_kumbeswarar_credits.json`; every video's description must list
the ones it uses. `gen_*.png` = AI art, used only for legend scenes.
User wanted to use images from a ChatGPT share link — it would not load in Chrome;
asked user to save those images into `assets/images/` themselves. Not done yet.

## Code changes made this session (Windows fixes + features)
- `pipeline/captions.py` burn filter: forward slashes + `fontsdir=fonts` (Windows).
- `pipeline/render.py`: stereo AAC output (`-ac 2`); optional `voice_fx` filter.
- `pipeline/tts.py`: cache filename includes spec hash (voice switches no longer reuse wrong audio).
- `pipeline/describe.py`: channel name printed once when Tamil == English.
- `pipeline/thumbnail.py`: kicker gets a dark stroke; docstring updated for new font.
- `tools/make_bumper.py`, `mv.cmd` added.

## Open items / reminders
- Native Tamil speaker should review scripts (all narration written by AI).
- New Ascension channel art (profile + banner) — offered.
- `veryfast` preset — offered.
- Azure TTS for monetization — suggested.
- Power (2026-09-30): AC screen-off and sleep were 60 min; set to Never during renders at the user's OK. Restore with: powercfg /change standby-timeout-ac 60 ; powercfg /change monitor-timeout-ac 60

## NEXT: Chola Empire SERIES (decided 2026-09-30)
- User wants a multi-episode series (15-min episodes + Shorts each), not one-offs. Waiting for the user's reference video to model structure/pacing on.
- Strategy input the user pasted: Shorts = discovery, 15-min = authority; Tamil titles + English keyword after "|"; top keyword "ancient engineering", also "chola empire".
- Idea: group the 4 finished temple films as "Season 1: Kumbakonam temples".
- SHORTS: every new Short follows SHORTS_BRIEF.md (user template, 2026-09-30) and delivers its 13 output items. My "why it went viral" analysis was rejected by the user — do not use it.

## Puri Jagannath (2026-10-01) — CONTENT ONLY so far
- tools/puri_script.py -> output/puri-jagannath/puri_jagannath_tamil_script.md + puri_jagannath_narration.mp3 (20:11).
- Two unnamed voices: B believer = Kumar storyteller; R rationalist = ta-IN-PallaviNeural -4%. Starts with Krishna & Balarama (incl. Yamuna-plough, Govardhan), Subhadra, end of Dwaraka, Nila Madhava/daru legend, history, wonders both views, Anasara/Nabakalebara, Rath Yatra, visitors, Puri, close.
- User will send photos after listening; THEN make the 20-min Tamil-only video (no English subs), thumbnail and 1 Short per SHORTS_BRIEF.md.
- Google Drive upload failed ("caller does not have permission"); Gmail does not load in the Chrome extension.
- PURI PHOTOS: output/Photos of Puri/ (01_temple … 09_nearby, credits.csv = author/licence/page for every file; free-licence Commons only). Fetched by tools/fetch_commons.py (resumable, network-tolerant). TODO when used: review each folder for off-topic images; credit used ones in the description.
- Puri video still pending: user will pick photos after listening to the narration MP3; then 20-min Tamil-only video + thumbnail + 1 Short (SHORTS_BRIEF.md) + CHANNEL_OUTRO.md ending.
- 2026-10-01: user PAUSED the Puri video ("work only on Uppiliappan"). Puri assets ready: narration MP3/script (output/puri-jagannath), 199 photos + review.html (output/Photos of Puri). Do not touch until the user resumes it.
- UPPILIAPPAN video in progress: narration tools/uppiliappan_script.py (12:22, 3 voices), brief tools/up_briefs.py -> briefs/uppiliappan.json (per-cue voice + pause_after support added to render.py), photos output/Photos of Uppiliappan (no Markandeya paintings).

## PURATASI (2026-10-02) — user said: finish everything, do not ask for more permission
- tools/puratasi.py -> 12 briefs: puratasi-perumal(+5 shorts) = WITH FLOW images (output/Puratasi illustrations/flow, user-made in Google Flow; shorts crop 16:9 to full vertical via visual "fill"); puratasi-perumal-illustrated (+5 shorts -illustrated) = code-drawn art only (tools/draw_illustrations.py).
- Cold-open hook + chapter-end teaser hooks added; script otherwise verbatim (user script). SEO upload files: tools/puratasi_upload.py (needs -illustrated slugs too).
- Final delivery: copy both sets into output/Puratasi FINAL/{With Flow, Illustrated}/ + QC + upload txts. Publish plan: film+Short1 Fri Oct 2 eve; Short4 Sat Oct 3 am; Short2 Oct 4; Short3 Oct 6; Short5 Oct 9 eve.
- render.py: segment cache (.key per scene; RENDER_ADOPT/RENDER_REDO env for adopting old segments), per-cue voice + pause_after; visuals: cv2 engine, look grade+dissolve, zoom_rate/zoom_max, Tamil tag chips.
- 2026-10-02 BUG FIXED in render.py: narration was joined with ffmpeg concat "-c copy" of per-cue mp3s -> ~57 ms encoder padding per cue kept -> voice drifts behind pictures/subtitles (6.7 s on the 117-cue Puratasi film) and the last seconds (the outro) were cut. Now decoded to narration.wav. ALL earlier long videos (Kumbeswarar, Sarangapani, Nageswaraswamy, Nachiyar, Uppiliappan) were rendered with the bug: drift ~ cues x 57 ms. Re-render with RENDER_ADOPT=1 to fix cheaply.
- 2026-10-02 user: fix the drift ONLY for Puratasi (now) then Uppiliappan. Do NOT re-render Kumbeswarar, Sarangapani, Nageswaraswamy or Nachiyar Koil. One job at a time.
- 2026-10-02 user: STOP the illustrated Puratasi set (do not work on it). The FINAL folder "2 - Illustrated (no Flow)" holds the earlier version (has the audio-drift bug). Deliver the With-Flow set only.

## STATUS SAVED 2026-10-02 (user: "save the work, I will tell you when to resume")
- DONE & synced (audio-drift fix applied): Puratasi With-Flow film + 5 Shorts -> output/Puratasi FINAL/1 - With Flow (cinematic)/ (upload txts inside). Illustrated Puratasi set NOT updated (user stopped it; folder 2 holds the old drifting version - do not upload).
- DONE: Uppiliappan film output/uppiliappan/uppiliappan.mp4 (12:00, synced, full outro card, chapters refreshed) + 3 Shorts output/uppiliappan-short-1..3 (tools/up_shorts.py; 67-69 s; cards fixed to fit; youtube_upload.txt each).
- PAUSED: Puri video (narration + 199 photos ready). Not to touch: Kumbeswarar, Sarangapani, Nageswaraswamy, Nachiyar re-renders.
- Wait for the user before starting anything new.
- 2026-10-02 NEW: Sarangapani 6-month gates long video. Script output/sarangapani-gates/sarangapani_gates_tamil_script.md ([படம்: name] per line), FLOW_PROMPTS.md (33). Waiting for user Flow images in output/sarangapani-gates/flow/. Then build brief (parse script) + render + Shorts.

## Sarangapani 6-month gates (2026-10-03)
- Scripts: output/sarangapani-gates/sarangapani_gates_{tamil,english}_script.md; Flow prompts: FLOW_PROMPTS.md (33).
- `tools/sg_build.py` -> briefs/sarangapani-gates.json (Tamil, Kumar, config_doc.json, cues carry `en` for .en.srt)
  and briefs/sarangapani-gates-english.json (Prabhat, config_doc_en.json). Uses flow/<scene>.png when present, else fallbacks.
- Narration pre-synthesised (cached in work/<slug>/tts): Tamil 11.6 min, English 11.1 min (target was ~15).
- WAITING: user's Flow images in output/sarangapani-gates/flow/. Then: re-run sg_build.py, render Tamil, then English, then Shorts.
- Subtitle tracks for the Tamil film (upload to YouTube, not burned): en / hi / kn / te.
  Hindi/Kannada/Telugu text lives in tools/sg_subs.py (review copies: output/sarangapani-gates/*_subtitles.md).
  Regenerate after any script/timing change: sg_build.py, then
  `make_en_srt.py --config config_doc.json --lang en,hi,kn,te sarangapani-gates` (needs ffmpeg on PATH).
  make_en_srt.py now takes --lang/--config and accounts for pause_after (old version drifted ~0.25 s per cue).
- 2026-10-03: user CANCELLED the separate English-voice video. Instead: English dub audio track for the Tamil
  upload (YouTube multi-language audio) via tools/dub_track.py -> output/sarangapani-gates/sarangapani-gates.en-audio.m4a.

## Nathamuni (PAUSED 2026-10-04, waiting on the user's Flow photos + animated clips)
- Two long cuts: 13-min `nathamuni` (nathamuni_tamil_script.md) and 22.8-min `nathamuni-22` (nathamuni_22_*.md,
  fact-checked per the user's pasted sources). Build: `tools/nm_build.py` / `tools/nm_build.py 22`.
- Narration (Pallavi, formal Tamil, light music, NO SFX): output/nathamuni/audio/*_narration.mp3 -- awaiting user QA.
- Shorts: nathamuni-4000-short, nathamuni-11-to-4000-short (tools/w1_shorts.py), audio done.
- Visuals: photos per FLOW_PROMPTS.md (47; #36-47 only for the 22-min cut) into output/nathamuni/flow/;
  16 animated Frames-to-Video clips per FLOW_ANIMATION_PROMPTS.md into output/nathamuni/anim/ (style ref: the
  "அதுதான் ரகசியம்" Meenakshi video). TODO when clips arrive: render support for "play clip, then hold its last
  frame with slow zoom for the rest of the shot", fallback to photo when no clip.
- Upload texts: tools/nm_upload.py -> output/nathamuni/youtube_upload.txt, output/nathamuni-22/youtube_upload.txt,
  and each Short's folder (UPLOAD_STANDARD.md).

### Nathamuni 22-min + Shorts RENDER (started 2026-10-05 ~00:15; user: "do not stop at any cost", resume if interrupted)
- One script does everything, and every step is cached, so re-running resumes: `bash work/nm22_render.sh > work/nm22_render.log 2>&1`
  (briefs -> narration -> music beds -> render 22-min -> en.srt -> 2 Shorts -> sync_check -> nm_upload).
- 6 curiosity hooks were added to nathamuni_22_tamil_script.md (backup: *_v1_before_hooks.md); user asked for "more curious".
- After it finishes: check sync_check passed, view frames, then make thumbnails per UPLOAD_STANDARD.md (zones), report.
- **DONE 2026-10-05 02:05**: output/nathamuni-22/ (23.7 min mp4, thumb, ta/en srt, youtube_upload.txt) and both Shorts
  (output/nathamuni-4000-short/, output/nathamuni-11-to-4000-short/). sync_check passed on all 6 subtitle tracks.
  Short 1 cover/opening card switched to nm_crumbling_leaves (nm_palm_leaves_dark shows Devanagari-like lettering).

## Chola "கைவிடப்பட்ட 5 சிவன் கோயில்கள்" (started 2026-10-06; narration done, awaiting user QA + Flow images)
- Story script: tools/c5_script.py (Tamil + English in one list) -> output/chola-5-temples/chola5_*.md; brief: tools/c5_build.py.
- Narration (Pallavi, formal, light music): output/chola-5-temples/audio/ -- long 19.1 min + 3 Shorts (chola5-*-short in w1_shorts.py).
- Flow prompts: output/chola-5-temples/FLOW_PROMPTS.md (31 photos -> flow/, 6 clips -> anim/, T1/T2 thumbnail).
- Render when images arrive: c5_build -> music_bed -> run.py all (config_doc) -> make_en_srt -> sync_check; Shorts via w1_shorts.
- 2026-10-06: all 33 photos in (photos only, no clips). Render: `bash work/c5_render.sh > work/c5_render.log 2>&1` (resumable).

## QUEUE (user, 2026-10-06), one at a time, in this order
1. Chola 5 temples render (running), then re-apply the user's Flow thumbnail with tools/c5_thumbs.py after the render.
2. Skanda Sashti story (22 min + 3 Shorts), narration then Flow prompts (photos only). Publish by about late Oct (Soorasamharam mid-Nov).
3. Bhagavad Gita series, Ep 1 (user pasted the full script, packaging and G1-G18 prompts in chat on 2026-10-06; saved to output/channel-plan/GITA_SERIES_EP1.md when started).
4. Ayyappan series, Ep 1 (by 1 Nov) and Ep 2 (by 8 Nov) (user pasted the full scripts and prompts in chat on 2026-10-06).

## 2026-10-06 ~12:10: usage limit hit. TO DO (in order)
- BUG FOUND: NotoSansTamil-Bold has NO "→" glyph (it drew as a box). Fixed in c5_build, w1_shorts, nm_build, c5_thumbs ("…" or "–").
  Still needs: a guard in pipeline/render.py (fail if a card text has a char the font lacks); fix the nk_briefs Kal Garudan "4 → 8 …" cards (old video, maybe already published, so tell the user).
- RE-RENDER (cached, only the affected shots and the final steps): Chola long (restarted at about 12:10 via work/c5_render.sh), then the Chola
  Paluvettaraiyar Short; Nathamuni-22 long (cards l78, l86) and nathamuni-11-to-4000-short (s00): `tools/nm_build.py 22`, `w1_shorts.py <slug>`, run.py all.
- After the Chola render: `python tools/c5_thumbs.py` (re-applies the user's thumbnail and the Short covers), then c5_upload.py and sync_check.
- Skanda Sashti narration recorded (output/skanda-sashti/audio/) -> send it to the user for QA; the Flow prompts are in output/skanda-sashti/FLOW_PROMPTS.md.
- Then the Gita Ep 1 and Ayyappan Ep 1-2 (pasted in chat 2026-10-06; see the session transcript).
- 2026-10-06 13:10 queue: work/after_c5.sh = Chola thumbs+upload -> Skanda Sashti render (long 21.9 min + 3 Shorts, user's thumbnail) -> Nathamuni "→" fix re-render.
- Gita Ep 1: narration done 21.8 min (output/gita-01/audio/); Flow prompts NOT yet written (user's G1-G18 + new g19-g22: eighteen, chariot_symbol, gita_world, jyotisar).
- 2026-10-06: 63 NAYANMARS series. The plan and Ep 1 are saved verbatim at D:\Claude Project\63 Nayanmars\63_NAYANMARS_SERIES_PLAN_and_EP01.md;
  15 episode folders nayanmar-01..15 (junctions in output/). Not started yet (the queue: Gita details from the user first).
- GITA: 18 episode folders at D:\Claude Project\Bhagavad Gita\gita-NN (junctions). Tool: tools/gita_series.py + tools/gita_eps/epNN.py.
  Ep 1 done (21.8 min). The Ep 2 draft is 960 words: extend it to ~1,650 once the user sends the "details for Gita" (verse doc).
- 2026-10-06 13:22: the USER WILL WRITE THE GITA SCRIPTS: don't work on Gita. Keep Ep 1 + the tool for when the user's scripts arrive.
  Next for me after the renders: Ayyappan Ep 1-2 (publish by 1 Nov / 8 Nov), then 63 Nayanmars Ep 1.

## STATUS 2026-10-07 04:30 (latest; supersedes the queue notes above)
- Ready to upload:
  - Chola long + 3 Shorts; Nathamuni-22 + 1 Short.
  - Skanda long (new thumb "அசுரன் இன்னும் கோயிலில்?!") + ss-asura-teaser, ss-sea-teaser. Don't upload ss-peacock/six/sikkal.
  - sarangapani-gates-teaser.
  - Srirangam perumal-01 (26.6 min, 9 HyperFrames inserts) + srirangam-true-teaser, srirangam-water-teaser.
- Waiting on the user:
  - Ayyappan Ep1/Ep2 narration review + Flow photos (D:\Claude Project\Ayyappan). Publish by 1 Nov / 8 Nov.
  - Nayanmars Ep1 review + 31 photos.
- Tools added: tools/ayyappan_series.py, tools/perumal_series.py, tools/hf_inserts.py (13 templates), tools/wide_cover.py (16:9 teaser-style thumbnail), tools/p1_thumb.py.
- Run all Pillow Tamil text with the ffmpeg bin folder on PATH (libraqm).
