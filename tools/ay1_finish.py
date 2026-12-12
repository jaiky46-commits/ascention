"""Ayyappan Ep 1 finishing: curious 16:9 thumbnails (tools/wide_cover.py), chapter times from the narration, and the
YouTube upload text (title Tamil-then-English, ~2.6k description, 25 tags, pinned comment, hashtags).
Run after the render, with the ffmpeg bin folder on PATH (Tamil shaping)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hf_inserts as h  # noqa: E402
import wide_cover  # noqa: E402
from ayyappan_eps import ep01 as m  # noqa: E402

SLUG = "ayyappan-01"
O = f"output/{SLUG}/"
F = O + "flow/"

# Thumbnails: A (main) = the impossible birth; B (alternate for A/B testing) = the demon no one could kill.
wide_cover.make(F + "a03_mahishi.jpg", ["யாராலும் கொல்ல முடியாத", "அரக்கி?!"], "ஐயப்பன் 1", O + f"{SLUG}.thumb.jpg", 0.5)
wide_cover.make(F + "a10_baby_bell.jpg", ["சாத்தியமே இல்லாத", "பிறப்பு?!"], "ஐயப்பன் 1", O + f"{SLUG}.thumb_B.jpg", 0.5)

# Chapters: scene headings in the script, timed from the actual TTS takes (+5.2 s bumper).
brief = json.load(open(f"briefs/{SLUG}.json", encoding="utf-8"))
t, starts = 5.2, []
for c in brief["cues"]:
    starts.append(t)
    d, _ = h.cue_timing(SLUG, c)
    t += d + c.get("pause_after", 0.25)
heads, idx = [], 0
for it in m.SCRIPT:
    if it[0] == "##":
        heads.append((it[1], idx))
    else:
        idx += 1
fmt = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
chapters = "\n".join(("0:00" if i == 0 else fmt(starts[k])) + " " + title for i, (title, k) in enumerate(heads))

TITLE = "சாத்தியமே இல்லாத பிறப்பு! ஐயப்பன் பிறந்த ரகசியம் | Ayyappan Birth Story in Tamil | Sabarimala"
DESC = f"""யாராலும் கொல்ல முடியாத ஒரு அரக்கி. சாத்தியமே இல்லாத ஒரு வரம். பம்பை நதிக்கரையில், கழுத்தில் மணியுடன் அழுத ஒரு குழந்தை. பன்னிரண்டு வயதில், புலிப்பால் தேடித் தனியாகக் காட்டுக்குள் நடந்த ஒரு சிறுவர். ஐயப்பன் பிறந்த முழுக் கதை — சபரிமலை மண்டல காலத் தொடரின் முதல் பகுதி.

இந்த வீடியோவில்:
• மகிஷியின் வரம் — ஏன் "சாத்தியமே இல்லை"?
• மோகினி அவதாரம், ஹரிஹரபுத்திரன், தர்மசாஸ்தா (புராணம், கேரள மரபு)
• சங்கரன்கோவில் சங்கரநாராயணர், ஊர் காவல் ஐயனார் — தமிழ்நாட்டுத் தொடர்பு
• பம்பை நதிக்கரையில் மணிகண்டன், பந்தள அரச குடும்பம், திருவாபரணம்
• குருதட்சிணை அதிசயம், அரண்மனைச் சதி, புலிப்பால்
• இருமுடியின் தொடக்கம், பெரியார் புலிகள் காப்பகக் காடு
• சபரிமலை என்ற பெயரின் கதை, பதினெட்டுப் படிகள், ஐந்து சாஸ்தா கோயில்கள்

{chapters}

The story of Lord Ayyappa's birth, in Tamil:
- Mahishi's boon, and why it seemed impossible.
- The Mohini avatar, and Hariharaputra, the son of Hari and Hara.
- The baby found with a bell on the banks of the Pampa.
- Manikandan's childhood in the Pandalam palace.
- The palace plot, and the twelve-year-old who walked into the forest for tiger's milk.

This is Episode 1 of our Sabarimala Mandala season series (2026–27).
Ayyappa's story is told in several versions across Kerala and Tamil Nadu. Puranic stories, temple traditions and devotees' beliefs are labelled on screen (புராணம் / மரபு / நம்பிக்கை).

ஆதாரம் / Sources: Ayyappa traditions of Kerala and Tamil Nadu (Bhoothanatha Upakhyanam and temple tradition); the Mohini episode in the Bhagavata Purana (Canto 8); Pandalam and Sabarimala temple traditions.

அடுத்த வீடியோ: 41 நாள் விரதம் — ஒவ்வொரு விதிக்கும் பின்னால் உள்ள காரணம் (மண்டல காலம் நவம்பர் 17 தொடக்கம்).

சபரிமலை 2026–27 முக்கிய நாட்கள்: நவம்பர் 16 மாலை நடை திறப்பு · நவம்பர் 17 மண்டல காலத் தொடக்கம் · டிசம்பர் 27 மண்டல பூஜை · ஜனவரி 14/15 மகரவிளக்கு (சரியான தேதியைத் தேவஸ்வம் போர்டு அறிவிப்பில் உறுதி செய்யுங்கள்).
Sabarimala 2026–27 key dates: opens 16 Nov evening; Mandala season from 17 Nov; Mandala Pooja 27 Dec; Makaravilakku 14/15 Jan (confirm with the Devaswom Board).

இந்த வீடியோவில் உள்ள படங்கள் AI மூலம் உருவாக்கப்பட்ட சித்தரிப்புகள். AI குரல்.

இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.

#Ayyappa #Sabarimala #SwamiyeSaranamAyyappa #AyyappanStory #ஐயப்பன் #சபரிமலை #DevotionalStories"""
TAGS = ["ஐயப்பன்", "ஐயப்பன் கதை", "ஐயப்பன் வரலாறு", "சபரிமலை", "மணிகண்டன்", "பந்தளம்", "மகிஷி", "ஹரிஹரபுத்திரன்",
        "சாமியே சரணம் ஐயப்பா", "மண்டல காலம்", "ayyappa", "ayyappan story tamil", "ayyappan varalaru", "sabarimala",
        "lord ayyappa", "swamiye saranam ayyappa", "manikandan story", "pandalam", "mahishi", "hariharaputra",
        "sabarimala 2026", "mandala pooja", "ayyappa devotional", "tamil devotional", "devotional stories tamil"]
PIN = ("ஐயப்பன் கதையில் உங்களை அதிகம் உலுக்கியது எது? 1️⃣ சாத்தியமே இல்லாத வரம் 2️⃣ மணி கட்டிய குழந்தை 3️⃣ அரண்மனைச் சதி "
       "4️⃣ புலிப்பாலுக்காகக் காட்டுக்குள் சிறுவர் — எண்ணைச் சொல்லுங்கள் 👇 இதுவரை எத்தனை முறை சபரிமலை சென்றிருக்கிறீர்கள்? சாமியே சரணம் ஐயப்பா! 🙏")

tags = ", ".join(TAGS)
assert len(TITLE) <= 100 and len(tags) <= 500 and len(DESC) <= 5000, (len(TITLE), len(tags), len(DESC))
txt = f"""TITLE ({len(TITLE)} chars):
{TITLE}

DESCRIPTION ({len(DESC)} chars):
{DESC}

TAGS ({len(TAGS)} tags, {len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
{PIN}

THUMBNAIL: {SLUG}.thumb.jpg ("யாராலும் கொல்ல முடியாத அரக்கி?!"). Alternate for YouTube's Test & Compare: {SLUG}.thumb_B.jpg ("சாத்தியமே இல்லாத பிறப்பு?!").

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 | Subtitles: {SLUG}.ta.srt (Tamil), {SLUG}.en.srt (English)
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
- Playlist: ஐயப்பன் தொடர் — Sabarimala 2026–27. Publish by 1 Nov 2026.
- Shorts to link to this video (Related video): ayyappan1-demon-teaser, ayyappan1-baby-teaser.
"""
open(O + "youtube_upload.txt", "w", encoding="utf-8").write(txt)
if os.path.exists(O + "youtube.txt"):
    os.remove(O + "youtube.txt")
print(chapters)
print(f"title {len(TITLE)}, description {len(DESC)}, tags {len(TAGS)} ({len(tags)} chars); end {fmt(t)}")
