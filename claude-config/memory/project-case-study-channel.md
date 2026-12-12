---
name: project-case-study-channel
description: "Pinnani – பின்னணி, the user's second YouTube channel (Tamil business case studies, Sarvam \"gokul\" voice); started 2026-10-06"
metadata:
  node_type: memory
  type: project
  originSessionId: 3d0cda9a-6e92-49eb-8971-22bbef43d78e
  modified: 2026-10-14T13:52:29.072Z
---

Second channel, separate from Ascension. Decided 2026-10-07:
- **Name: Pinnani – பின்னணி.** User asked for an English line after the name that makes viewers curious; I proposed "Pinnani – What Really Happened?" (alternatives in CHANNEL_PLAN.md). Not yet confirmed by the user.
- **Niche:** business/brand case studies (user supplied Ep 1 = Toyota script, ~30 min, spoken Tamil with English words).
- **Cadence (user):** 2 documentaries + 2 Shorts per week. Proposed Tue/Fri 6:30 PM docs, Wed/Sun 12:30 PM Shorts.
- **Voice: Sarvam AI bulbul:v3 speaker "gokul"** — `D:\Claude Project\Pinnani\channel_voice.json`; key in `C:\Users\Radhika\.sarvam_key` (never copy it into repo/memory). bulbul:v2 is deprecated.
- **Gokul reads years digit by digit** ("1950" -> one nine five zero; checked with Sarvam STT saarika:v2.5). Write years in Tamil words in narration; counts like 7,000 read fine.
- Files: `D:\Claude Project\Pinnani\` (CHANNEL_PLAN.md, ep01-toyota\{narration_ta.txt, sources.md, flow_prompts.md, flow\, audio\}). Old `D:\Claude Project\Case Study Channel\` holds voice auditions (couldn't rename: folder was locked).
- Narration builder: `tools/pinnani_tts.py <episode dir>` (repo) -> per-sentence Sarvam takes, narration.wav, timings.json, <slug>.ta.srt. Not yet wired into run.py render; that's the next step once Flow images exist.
- Fact-check every script (user-supplied ones too): Ep 1's Zoho teaser claimed Zoho began in a Tenkasi thatched shed — false, fixed. See [[feedback-no-misleading-content]].
- Pinnani visual style lock (moody teal-and-amber 35mm documentary) is different from Ascension's golden-hour look; no logos/real faces/text in images.

Voice audition history (rejected): edge-tts Tamil voices, MS multilingual voices, AI4Bharat Indic-TTS, gTTS, MMS. Local tts_venv at C:\Users\Radhika\tts_venv (torch DLLs blocked by Windows Application Control on D:, sklearn DLL blocked too).

Related: [[ascension-channel-project]], [[project-files-location]], [[user-radhika-windows-no-gpu]].

**2026-10-07 later:** user asked to model Pinnani on "Mr.Tamilan Case Study" (failure stories; their Nirma video got 2.4M views in 6 days, 20× their norm). Picked **Ep 2 = Ambassador car** (proven nostalgia demand, almost no recent Tamil case study; pairs with Toyota). Files in `ep02-ambassador\` (narration, sources, upload.md with analysis/titles/thumbnail/Shorts, flow_prompts A01–A25 + T1). Ep 1's closing teaser changed from Zoho to Ambassador (text only); Zoho is now Ep 3.
**Sarvam free credits ran out** (HTTP 402) with Ep 2 at 79/218 sentences and Ep 1's new teaser not yet voiced. After the user tops up, rerun `tools/pinnani_tts.py` for ep02 then ep01 (cached sentences cost nothing).
Gotcha: the sentence splitter splits on ". " — write initials without spaces (பி.எம்.பிர்லா).

**2026-10-07, order + voice:** user made **Ambassador Ep 1** (`ep01-ambassador\`) and Toyota Ep 2 (`ep02-toyota\`, copied; old `ep01-toyota\` was locked, user can delete it). **User rule: never mention the next video in narration** (both closes now end with a generic sign-off). User wants to **re-choose the voice before starting**; Gokul is on hold. Shortlist file `D:\Claude Project\Pinnani\voice_shortlist.mp3` (Mani, Aditya, Soham, Rehan, Varun, Gokul, Pooja, Ritu), picked by measured pitch/expressiveness/pace. Episode audio already voiced in Gokul must be re-voiced if another voice is chosen.
**VOICE CHOSEN (final, 2026-10-07): edge-tts `ta-MY-SuryaNeural`, rate +4% ("a little faster" than the -4% sample), peaks -4%, pitch -3Hz, studio fx** — in channel_voice.json (Sarvam settings kept under "previous_sarvam"). `tools/pinnani_tts.py <ep> hook,ch1` records only those chapters (preview files get a _hook-ch1 suffix). Ep 1 hook+ch1 recorded: `ep01-ambassador\preview_surya_hook-ch1.mp3` (2.9 min), awaiting user OK before the rest. edge-tts is free but not licensed for commercial use; Azure AI Speech has the same Surya voice if monetised.

**Ep 1 Ambassador production (2026-10-07):** narration 12.8 min (Surya). Video pipeline: `tools/pinnani_brief.py <ep>` (timings + `visual_plan.json` + `hf_inserts.json` -> `briefs/pinnani-<slug>.json`, cue audio pre-sliced; render.py now accepts cue `audio_file`+`sentences`) then `.\mv.cmd --config config_pinnani.json render briefs\pinnani-<slug>.json` (output/pinnani-<slug> is a junction to <ep>\render). Config: no bumper, own music bed `D:\Claude Project\Pinnani\music\pinnani_bed.wav`. HyperFrames: hf_inserts.py supports `pinnani-` slugs (teal theme); 8 inserts for Ep 1 (8 yrs, 24,000, Mark chips, ₹47,500, sales bars, 40,000, 24,000→2, ₹80 cr). Remotion again not used (same reason as before; told the user). Thumbnails: `tools/pinnani_thumb.py <ep>` with `thumb.json` (Baloo Thambi 2 ExtraBold, all-Tamil per user). English subs from `narration_en.txt` (one line per sentence). User's Flow files come named like `A07.png_2K_<stamp>.jpg`; copy to `A07.jpg`. Ep 1 still missing images A02 (station taxis), A09 (govt office), A23 (village shed); user's A01 file = thumbnail image, their A02 file = wedding car.
**Ep 1 Ambassador RENDERED 2026-10-07 12:18:** `D:\Claude Project\Pinnani\ep01-ambassador\render\pinnani-ep01-ambassador.mp4` (12.8 min, 1080p, -16 LUFS, 687 MB) + .ta.srt/.en.srt + thumbnail_A/B.jpg. Full render took ~45 min (segments ~30, final mux ~13). Shorts for Ep 1 not made yet. Next: Ep 2 Toyota in Surya (needs the user's 36 Flow images; old prompts in ep02-toyota\flow_prompts.md).

**2026-10-07 evening:** user REMOVED Toyota (script moved to `Pinnani\_archive\toyota-script`; Ep1 narration still mentions Toyota's kaizen, which is a standalone fact). **Ep 2 = Nokia's Chennai (Sriperumbudur) factory**, chosen from YouTube demand checks (Tamil coverage of the plant is only news clips; Nokia fall videos 165K-754K; Tata Nano/Byju's/Nokia-general are saturated). User ordered **30-minute narration** (Ep1 was 12.8 min): Surya recording is 29.5 min, 440 sentences, structured as a "case file with three suspects" (smartphone revolution, Microsoft deal, tax war) + verdict + Salcomp/iPhone twist. Files in `ep02-nokia\`: narration_ta.txt, sources.md (balanced: tax claims shown as claims + Nokia replies; workers anonymised), upload.md, flow_prompts.md (N01-N38 + T1), visual_plan.json, hf_inserts.json (13 graphics, all validated), thumb.json. Waiting on user's Flow images, then run pinnani_brief -> hf_inserts write/render -> render (expect ~1.5 h). English subtitles for Ep 2 NOT yet written (needs narration_en.txt, one line per sentence, 440 lines). Surya reads digits unpredictably: write numbers/years in Tamil words. Pace ≈ 94 words/min incl. pauses.
**Intro (pending):** user supplied logo `brand\logo_original.png` (circle emblem, "PINNAI" + "Real Casies. Deeper Truths." both MISPELLED; channel is PINNANI, tagline "Real Cases"). Plan: keep emblem, redraw wordmark/tagline correctly, 6 s animation (hit at 1.8 s, name 2.6 s, fade 5.4 s), prepend to all videos via config bumper, re-encode Ep1 (~13 min). Music: 5 original mysterious tracks made by `tools/pinnani_intro_music.py` in `brand\intro_music\` (00_compare_all.mp3) — user to pick; animation not built yet.

**INTRO DONE 2026-10-08:** user chose "detective noir" track and a new logo `brand\logo_intro.jpg` (correct: பின்னணி + THE STORY BEHIND; the earlier misspelled PINNAI logo is NOT used). `tools/pinnani_intro.py` renders `brand\pinnani_intro.mp4` (5.0 s, 1080p30, ~2 min to render; music `brand\pinnani_intro_music.wav`). `tools/pinnani_prepend_intro.py <ep>` joins it to `<ep>\render\pinnani-<slug>.mp4` by stream copy (~6 s, no re-encode, because same x264 settings) -> `<ep>\final\<slug>.mp4` + .ta/.en.srt shifted +5 s. Ep 1 final = `ep01-ambassador\final\` (12.92 min), verified (no decode errors, caption sync at the join). PIPELINE FOR EVERY EPISODE: pinnani_tts -> (images) -> pinnani_brief -> hf_inserts write/render -> pinnani_brief again -> mv.cmd render -> pinnani_prepend_intro -> upload files are in `final\`. Do not set render.bumper in config_pinnani.json (the prepend script handles the intro).

**Ep 1 SHORTS DONE 2026-10-08 (teasers, replace the old reveal-y Short 1/2 in upload.md):** `tools/pinnani_shorts.py` (cover | brief | upload) + `config_pinnani_shorts.json` (vertical, Surya via brief voice override, Pinnani bed ducked). Slugs `pinnani-ambassador-wait-teaser` (58 s, cover "8 வருஷம் / காத்திருந்த கார் / இப்போ எங்கே?!" on A01) and `pinnani-ambassador-tn-teaser` (67 s, "ராஜா கார் / கடைசி அத்தியாயம் / தமிழ்நாட்டில்?!" on A24); files in `ep01-ambassador\shorts\<slug>\` (output\<slug> junctions). Cover style = user's reference Mr.Tamilan Nirma thumbnail (emotional face, black brush strokes, yellow / white-on-red stack, red "?!"). `mv.cmd all` OVERWRITES the cover -> rerun `pinnani_shorts.py cover` after rendering. Run mv.cmd from PowerShell (cmd //c from bash can't find it).

**Ep 2 Nokia production 2026-10-08:** user's Flow set lacks N02, N14, N28, N31, N36, T1 (N12 = duplicate of N11, dropped); visual_plan.json reworked (original in visual_plan.orig.json). Thumbnails without T1: `pinnani_thumb.py` now supports per-variant `image`/`bias_x`/`text_x`/`text_y`/`plate_xy`, an `inset` (feathered crop of a 2nd image) and line styles `brush`/`brushwhite` (black brush stroke, red ?!). A = N06 phone-in-hand + N26 padlocked gate, "நோக்கியா சென்னை / தொழிற்சாலையை / கொன்றது யார்?!" + plate "3 சந்தேக நபர்கள்"; B = N06 + N35 empty hall, "20 கோடி போன்கள் / தயாரித்த இடத்தில் / இப்போ என்ன?!". New title/description (chapters +5 s intro)/24 tags in upload.md (old in upload.orig.md). English subs: narration_en.txt (440 lines) -> `tools/pinnani_en_srt.py <ep>` -> render\pinnani-<slug>.en.srt, run BEFORE pinnani_prepend_intro. HF inserts render ~2 min each.
**Ep 2 Nokia DONE 2026-10-08 17:40:** `ep02-nokia\final\ep02-nokia.mp4` (29.56 min) + .ta/.en.srt; thumbnails A/B; upload.md. Shorts `pinnani-nokia-who-teaser` (63 s) and `pinnani-nokia-now-teaser` (60 s) in `ep02-nokia\shorts\<slug>\` (pinnani_shorts.py now takes a slug-prefix filter: `cover|brief|upload pinnani-nokia`). Gotchas: long Tamil quote cards in Shorts can run off the 1080 edge — keep long-word cards at scale ≤0.85; the main render was killed 3x by Claude Code's low-memory reaper (Chrome open) — segments cache, so resumes are cheap; PowerShell vars are case-insensitive ($S = $s).

**2026-10-12 — Ep 3 = Aircel, Ep 4 = HMT (both written, awaiting the user's Flow images).**
User first asked for "a product that failed, more known"; I recommended HMT from demand checks and they agreed,
then changed the order: **Ep 3 Aircel, Ep 4 HMT**. The user typed "airtel" — I asked, and they confirmed they
meant **Aircel** (the failed TN network), not Airtel. Always check that one.
- **USER RULE (2026-10-12): no 2G allegations, no court/tribunal/legal matters, in any episode.** For Aircel this
  means the 2012 licence loss and the Aircel-Maxis case are left out entirely and the collapse is explained by
  capital cost + debt + the Sept 2016 price war + the lapsed RCom merger. Stated openly in `ep03-aircel/sources.md`
  under "what that costs us". Never say why the merger failed (the reported reasons were legal).
- **USER RULE: 24-minute narrations** (not 30) = ~2,250 Tamil words at Surya's 93.8 words/min. Measured, not guessed.
- **USER RULE: 24 Flow images + 1 thumbnail image (T1) per episode**, and the **thumbnail must be a pictorial
  representation that makes people watch — the title carries the content, the picture carries the hook** (short
  3-line text only). Flow prompts must be "path breaking and more intense": each episode now has its own
  intensified style lock (Aircel = chiaroscuro teal night, 35mm anamorphic; HMT = warm brass/steel macro).
- **USER RULE: 3 teaser Shorts per episode** (was 2), none revealing the answer. Aircel Shorts never say Jio/debt/
  merger/Maxis; HMT Shorts never say Titan/Hosur/TIDCO/quartz/the 350 engineers.
- Files: `ep03-aircel\` and `ep04-hmt\` each have narration_ta.txt, sources.md, flow_prompts.md, visual_plan.json,
  hf_inserts.json (11 and 14 graphics, all key/sentence-index validated), thumb.json, upload.md. Render + shorts
  junctions already created. **narration_en.txt is NOT written for either** — do it after the narration is final
  (any script edit changes the 1:1 sentence count), before `pinnani_en_srt.py`.
- Pinnani only ever uses the `bignum` and `bars` HyperFrames templates; hf_inserts keys must match a paragraph's
  text with the leading "!" stripped, and at/sub_at/row indices are sentence indices *inside that paragraph*.
  Validate with a script before rendering — I did for both.
- **Gotchas found:** a long Tamil heredoc through Bash failed (use the Write tool for narration files); I typed a
  Devanagari "न" inside a Tamil word, which would have mispronounced — **always scan narrations for
  the Devanagari range U+0900 to U+097F before recording**; Windows Python needs PYTHONIOENCODING=utf-8 to print Tamil.
- Episode theses (what makes them worth 24 min): **Aircel was right too early** (₹1/day Pocket Internet in 2013,
  killed by someone doing the same with more capital); **HMT's product outlived its company** (the watches still
  run and now sell above original price) and **both HMT and Titan were government-owned** — TIDCO's ₹10 cr of 1984
  is now ~₹1 lakh crore and a bigger stake than Tata Sons', so the lesson is not "PSU bad".
- Topical hook for HMT: *Made in India: A Titan Story* (Amazon MX Player, 3 June 2026) told the winner's story.

**2026-10-14 — Ep 3 Aircel near-complete; Short 2 still blocked.** Long video, 24 images, 11 HyperFrames, and
2 of 3 Shorts (`pinnani-aircel-signal-teaser`, `pinnani-aircel-jersey-teaser`) are done end to end. Third Short
**`pinnani-aircel-rupee-teaser`** is blocked on 3 missing Flow images — **C18** (coin + glowing phone macro),
**C19** (woman lit by phone screen in dark doorway, night), **C09** (telecom tower over paddy fields at sunrise)
— prompts in `ep03-aircel\FLOW_PROMPTS_V2.md` Tier 2. If only C18 arrives, substitute C10/C21/C14 for C19/C09 and
still build (build itself is ~5-6 min once images exist). **Title card non-issue:** user thought the Pinnani
logo intro was missing from the Aircel long video; verified byte-identical intro frame + matching duration delta
(5.023 s) vs Ep 2 Nokia — the intro bumper (`pinnani_prepend_intro.py`) was already correctly applied in
`ep03-aircel\final\ep03-aircel.mp4`. User confirmed. If this "title card missing" question comes up again for any
episode, check `final\` (not `render\`) first — the delta/frame check above is the fast way to confirm.
See [[feedback-no-flow-automation]] for why Flow image generation can't be scripted/automated end-to-end.
