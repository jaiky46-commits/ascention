---
name: project-thumbnail-formula
description: "CORE thumbnail/cover formula (user 2026-10-06) — copy the Thiruparankundram \"அபிஷேகம் இல்லை?!\" cover: vivid sacred close-up in action + 2-4 word contradiction hook \"?!\"; never reveal the answer"
metadata:
  node_type: memory
  type: project
  originSessionId: 85df3ccf-d4f3-4ae4-a6bd-0c4b2e052878
  modified: 2026-10-06T16:29:04.927Z
---

On 2026-10-06 the user said to save this to core memory. Use it for every Short cover and long-video thumbnail from now on: Sarangapani, Skanda Sashti and all future videos.

**The reference:** `output/thiruparankundram-short/thiruparankundram-short.thumb.jpg`. A golden Vel decked with jasmine and marigold, a brass pot pouring milk over it, an orange badge "படை வீடு 1/6", and the hook "அபிஷேகம் இல்லை?!".

**What the photo needs (Google Flow, picture only, no text):**
- ONE sacred hero object or element, as an extreme close-up filling most of the frame. Examples: a Vel, a deity bronze, a temple door, a lamp, a garland.
- An ACTION frozen mid-moment: pouring, splashing, lighting, locking, a hand reaching or offering.
- A vivid devotional palette: polished gold, jasmine white, marigold orange, kumkum red, warm lamp glow, against a dark, softly blurred temple background. It should be bright and rich, not murky.
- Vertical 9:16 for Shorts (16:9 for long videos). Hyper-real, cinematic shallow depth of field.
- The lower-middle third stays simple, because the badge and hook go there.
- The photo must NOT show the answer. Show the mystery object, never the payoff.

**The text (added by our cover tool, `thumbnail.make_shorts_cover`):**
- **Badge:** an orange rounded pill with a short place or series tag ("படை வீடு 1/6", "கந்த சஷ்டி", "கும்பகோணம்").
- **Hook:** 2–4 Tamil words, huge orange with a thick white outline, ending in "?!". It's a contradiction, negation or impossible-sounding fact that the long video answers ("அபிஷேகம் இல்லை?!", "6 மாதம் பூட்டு?!", "அசுரன் இன்னும் கோயிலில்?!").
- It must stay true to the script ([[feedback-no-misleading-content]]).

**Short narration CTA:**
- Don't name or refer to "our previous/full X video".
- Point only at the linked video: "…முழு வீடியோவை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிறோம். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள். (say plainly that the video IS LINKED below)"
- Set the long video as YouTube's "Related video" on every Short.

**Why:** the user wants curiosity that makes viewers click through to the long videos. Covers that showed the answer, or narration that told the whole story, lost that.

**How to apply:** draft every new video's Flow cover prompt in this formula, with 2–3 hook options. See [[feedback-shorts-teaser]] and [[project-upload-standard]].

**Tools:**
- 16:9 version: `tools/wide_cover.py`.
- **Run any Pillow Tamil text with `<repo>\.venv\Scripts` on PATH** (that folder holds `fribidi.dll`). Without it
  Pillow's Raqm layout is unavailable and vowel signs break: dotted circles, a jumbled பெ, பேர் rendered as பரே,
  இல்லை as இல்லன. Check with `from PIL import features; features.check('raqm')` -> must be True.
  **Corrected 2026-10-12:** the old note here said to put *ffmpeg's bin* on PATH. That only ever worked because
  the old ffmpeg install was a shared build that happened to ship fribidi.dll. ffmpeg is now 9.0.2-full_build,
  a static build with no DLLs at all, so the ffmpeg trick silently stopped working and thumbnails rendered with
  broken Tamil (caught on the Aircel thumbnail). Pillow 12.3 bundles libraqm+harfbuzz but never fribidi (licence),
  so fribidi.dll must be findable. ffmpeg still needs to be on PATH for the render steps, just not for shaping.
