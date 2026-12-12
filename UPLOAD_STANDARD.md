# Upload standard (the user's channel-strategy feeds of 2026-10-04 and 2026-10-05)

Applies to **every new long video and Short**. The user asked (2026-10-05): "Use this in future video and shorts...
especially title, description, tags and things to put in comments section." Worked example: `tools/nm_upload.py`.

## Why (the numbers behind it, as of early Oct 2026)
- Breakout month: 11,256 of 17,491 lifetime views (64%) and 41 of 65 subscribers came in the last 30 days.
- Reference channel "அதுதான் ரகசியம்" (312K subscribers, ~111.8K average views): **long-form documentary is
  their engine.** Their last 90 days: long-form averaged 87,351 views, Shorts 5,106, so one long video is worth
  about 17 Shorts. Ours: long-form averaged 568, Shorts 402.
- **Our biggest gap is search: only 3% of our views** (337 in 30 days) came from YouTube search. Theirs are
  driven by search and the festival calendar (Purattasi viratham 82.6K, Aadi Amavasai 118K, Krishna Jayanthi 70.2K).
  "புரட்டாசி" alone has about 4,305 searches a month.
- Tamil-script keywords show almost no measurable search volume, while English forms do (searches a month):
  tamilnadu temples 3,833, famous temples in tamilnadu 5,154, tamil temple 5,071, 108 divya desam 5,282,
  kal garudan 4,362, chidambaram temple 4,256, lord vishnu 13,620. **Keep the Tamil, and always add the English
  transliteration.**
- "tamil temple history" has very low volume, so don't use it as a tag or keyword.

## Thumbnail / cover formula (user, 2026-10-06; takes priority over the zones below)
Copy the Thiruparankundram Short cover (output/thiruparankundram-short/thiruparankundram-short.thumb.jpg):
- Flow photo, no text: ONE sacred object in extreme close-up, an action frozen mid-moment (pouring, lighting, locking, splashing),
  vivid gold / jasmine white / marigold / kumkum red on a dark blurred temple background; lower-middle kept simple.
- Text by our cover tool: an orange badge (place or series tag) + a 2-4 word Tamil hook, orange with a white outline, ending "?!",
  a contradiction the video answers ("அபிஷேகம் இல்லை?!", "6 மாதம் பூட்டு?!").
- Never show or say the answer. Shorts end: "…முழு வீடியோவை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிறோம். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள். (say plainly that the video IS LINKED below)"
  Never refer to "our previous / full X video"; set the long video as the Short's Related video.

## Thumbnail: three zones (their strict template)
- Set `thumbnail.zones = {"top", "center", "bottom"}` in the brief; `run.py thumbnail` then calls `make_zone_thumbnail`.
- **Top edge:** the benefit or question, in white text with a heavy black outline.
- **Centre:** the bare subject name (deity, place, person, or a big number), huge, in gold.
- **Bottom:** the payoff or promise.
- The ASCENSION brand mark sits top-right.
- Use cinematic devotional art (no faces of real people), saturated gold and yellow, and a gopuram or cosmic background.
- A "vs" layout (for example சிவனா? vs விஷ்ணுவா?) is an option when the topic really is a comparison.
- Their emotional driver is relief (தோஷம் நீங்கும்). **Use a benefit promise only when the script truly covers
  it** (see the feedback-no-misleading-content memory). Otherwise use a curiosity payoff.
- Tamil card fonts can't draw "&", "·" or Latin letters; use commas.

## Title (100 characters or fewer)
- **Place or event + emotional hook or question + English transliteration at the end.**
- Put the place name early; don't open with "ரகசியம்".
- A question the viewer must answer scores best, because it drives comments. Their scored example:
  "மகாமகம் குளத்தில் மூழ்கினால் தோஷம் நீங்குமா? 😱 கும்பகோணம் ரகசியம் | Mahamaham Kumbakonam" (82) beat
  "மகாமகம் ரகசியம் — 12 ஆண்டுக்கு ஒருமுறை மட்டும்!" (72).
- Prepare 2–3 alternates.
- **Pair each long video with its Short using the same hook and two different titles.** For example, the Kal Garuda
  long video and its Short ("4 பேர் தூக்கிய கருடன்… 64 பேர் ஆனது எப்படி?").

## Description (2,400–3,000 characters; the first two lines win the search snippet)
1. Lines 1–2: the promise or question in Tamil, then one English line with the keywords.
2. 3–5 short story paragraphs, naming the place and the deity naturally and repeatedly.
3. A visitor route.
4. முக்கிய தலைப்புகள் (key topics) bullets.
5. CHAPTERS, computed from the TTS ledger plus the 5.2 s bumper.
6. Links to related channel videos (this builds the description → search → suggested loop).
7. "👉 Subscribe செய்யுங்கள் | Like | Comment | Share" and the CHANNEL_OUTRO.
8. An English keyword block of about 20 comma-separated keywords.
9. 15–20 hashtags.
10. A disclaimer: traditions are labelled, AI voice and images, original music.

## Tags (25–27, about 460–500 characters)
- Open with "tamil temple, temples, ascension the sacred journey, ascension tamil" (channel name, then brand).
- Then the specific temple, deity and place transliterations.
- Then the high-volume broad terms: tamilnadu temples, famous temples in tamilnadu, 108 divya desam,
  lord vishnu or lord shiva temple tamil, temple documentary tamil, kovil varalaru, tamil spiritual.
- Add one or two Tamil-script tags.
- Never use "tamil temple history".
- Never claim anything the script doesn't cover.

## Comments section (pinned comment; post it, then Pin)
- Ask a question the viewer can answer: "வரலாறா? ஆன்மீக அற்புதமா?", "நீங்கள் அங்கே சென்றிருக்கிறீர்களா?",
  "உங்களுக்குப் பிடித்த ஒரு பாசுர வரியை எழுதுங்கள்".
- Then add ▶️ a link to the paired long video or Short, or to the strongest related video.
- In the video itself, ask a comment question at the midpoint as well as at the end.

## End screen and linking
- **End screen:** the strongest related video (proof of concept: the Chola Nageswaraswamy video, 2,175 views;
  or the Sarangapani gates video), the next video in the series, and Subscribe.
- **Shorts:** set "Related video" to the long video.

## Content strategy
1. **Long-form first, 15–20 minutes** (their long-form runs 15–27 min), with Shorts as feeders.
2. **One seasonal pillar:** festival and vratham videos, planned 3–4 weeks before the search spike. Next windows:
   Aippasi, Karthigai Deepam, Skanda Sashti.
3. **Answer what people search** (searches a month):
   - how to pray in temple tamil: 4,784
   - how to pray navagraha in temple in tamil: 4,612
   - why tamil nadu temple so rich: 3,740
   - how to go tirupati temple tamil: 3,286
4. Weekly series by deity (see output/channel-plan).
5. **Keep the authentic look** (our differentiator) and make the packaging stronger.
