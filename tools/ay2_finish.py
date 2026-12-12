"""Ayyappan Ep 2 finishing (copy of ay1_finish.py): curious 16:9 thumbnails (tools/wide_cover.py), chapter times from the narration, and the
YouTube upload text (title Tamil-then-English, ~2.6k description, 25 tags, pinned comment, hashtags).
Run after the render, with the ffmpeg bin folder on PATH (Tamil shaping)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hf_inserts as h  # noqa: E402
import wide_cover  # noqa: E402
from ayyappan_eps import ep02 as m  # noqa: E402

SLUG = "ayyappan-02"
O = f"output/{SLUG}/"
F = O + "flow/"

# Thumbnails: main = the user's finished Flow thumbnail ("ஏன் 41 நாள்?!") as is + brand mark; B = a curious alternate.
from PIL import Image, ImageDraw, ImageFont
from pipeline.visuals import _cover_crop
im = _cover_crop(Image.open(F + "a02_thumb_bg.jpg").convert("RGB"), 1280, 720, bias_y=0.5)
d = ImageDraw.Draw(im)
bf = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "palab.ttf"), 26)
d.text((30, 18), "ASCENSION", font=bf, fill=(255, 205, 40), stroke_width=2, stroke_fill=(0, 0, 0))
im.save(O + f"{SLUG}.thumb.jpg", quality=95)
wide_cover.make(F + "v13_tea_stall.jpg", ["டீக்கடைக்காரரும்", "சாமியா?!"], "ஐயப்பன் 2", O + f"{SLUG}.thumb_B.jpg", 0.5)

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

TITLE = "ஏன் 41 நாள்? ஐயப்ப விரதத்தின் ரகசியங்கள் | Ayyappa Viratham Rules in Tamil | Sabarimala 2026"
DESC = f"""கருப்பு உடை ஏன்? செருப்பில்லாமல் ஏன்? ஒருவரை ஒருவர் "சாமி" என்று ஏன் அழைக்கிறோம்? ஏன் சரியாக 41 நாட்கள்? ஐயப்ப விரதத்தின் ஒவ்வொரு விதிக்கும் பின்னால் உள்ள காரணம் — மண்டல காலம் தொடங்கும் முன் இந்த வீடியோவைப் பாருங்கள். கன்னி சாமிகளுக்கு முக்கியமான குறிப்புகளும் உண்டு.

இந்த வீடியோவில்:
• யோக நிலையில் ஐயப்பன் — விரதத்தின் அடிப்படை
• மண்டலம் — சபரிமலையில் 41 நாள், பல இடங்களில் 48 நாள்
• துளசி, ருத்ராட்ச மாலை; குருசாமியின் பங்கு; மாலை கழற்றும் முறை
• கருப்பு உடை — துறவு, சமத்துவம், சனி பற்றிய நம்பிக்கை, நடைமுறைக் காரணம்
• எளிய உணவு, அன்னதானம், வெறுங்கால், தரையில் உறக்கம்
• "தத்வமசி" — சாந்தோக்ய உபநிடதத்தின் மகாவாக்கியம்; ஏன் எல்லோரும் "சாமி"
• பதினெட்டுப் படிகள், கெட்டு நிறை, கன்னி பூஜை, மாளிகைப்புறத்து அம்மன் கதை
• உடல்நலம், பம்பையைச் சுத்தமாக வைத்திருப்போம்

{chapters}

The 41-day Ayyappa vratham, explained in Tamil:
- the mala, the black clothes, the food, walking barefoot and brahmacharya;
- why every devotee is called "Swamy" ("Tat tvam asi");
- tips for first-time pilgrims (Kanni Swamy).

This is Episode 2 of our Sabarimala Mandala season series (2026–27). Vratham rules vary between guru swamys and families, so follow your own guru swamy. If you have a health condition, consult your doctor before the fast and the climb.

சபரிமலை 2026–27: நவம்பர் 16 மாலை நடை திறப்பு · நவம்பர் 17 மண்டல காலத் தொடக்கம் · டிசம்பர் 27 மண்டல பூஜை · ஜனவரி 14/15 மகரவிளக்கு (தேவஸ்வம் போர்டு அறிவிப்பில் உறுதி செய்யுங்கள்).

கன்னி சாமிகளுக்கு: மாலை அணியும் முன் உங்கள் குருசாமியைச் சந்தியுங்கள்; விரத காலத்திலேயே தினமும் நடைப்பயிற்சி செய்யுங்கள்; சந்தேகம் வந்தால் குருசாமியிடம் கேளுங்கள்; பம்பையில் துணிகளையோ பிளாஸ்டிக்கையோ விட்டுவிட வேண்டாம். இந்த வீடியோவை உங்கள் குழுவில் உள்ள கன்னி சாமிகளுக்கு அனுப்புங்கள்.
For first-time pilgrims: meet your guru swamy before wearing the mala, walk a little every day during the vratham, ask your guru swamy when in doubt, and keep the Pampa clean.

முந்தைய பகுதி: ஐயப்பன் பிறந்த கதை (ஐயப்பன் 1). அடுத்த பகுதி: மாலை அணியும் முதல் நாள் — என்ன செய்ய வேண்டும்?

ஆதாரம் / Sources: common Sabarimala vratham practice; "Tat tvam asi" (Chandogya Upanishad); Travancore Devaswom Board calendar.

இந்த வீடியோவில் உள்ள படங்கள் AI மூலம் உருவாக்கப்பட்ட சித்தரிப்புகள். AI குரல்.

இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.

#Ayyappa #Sabarimala #AyyappaViratham #SwamiyeSaranamAyyappa #MandalaKalam #ஐயப்பன் #சபரிமலை"""
TAGS = ["ஐயப்பன் விரதம்", "41 நாள் விரதம்", "ஐயப்பன் மாலை", "சபரிமலை", "கன்னி சாமி", "மண்டல காலம்", "தத்வமசி", "சாமியே சரணம் ஐயப்பா",
        "கருப்பு உடை", "ஐயப்பன்", "ayyappa viratham", "ayyappa vratham rules", "41 days viratham", "ayyappa mala", "sabarimala",
        "sabarimala 2026", "mandala kalam", "kanni swamy", "tattvamasi", "swamiye saranam ayyappa", "ayyappa", "ayyappa devotional",
        "sabarimala rules tamil", "tamil devotional", "tamil spiritual"]
PIN = ("இந்த ஆண்டு நீங்கள் மாலை அணிகிறீர்களா? நீங்கள் கன்னி சாமியா? 🙏 உங்கள் ஊர் பெயரோடு கமெண்டில் சொல்லுங்கள் 👇 "
       "இந்த வீடியோவை உங்கள் குழுவில் உள்ள கன்னி சாமிகளுக்கு அனுப்புங்கள். சாமியே சரணம் ஐயப்பா!")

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

THUMBNAIL: {SLUG}.thumb.jpg (your Flow thumbnail "ஏன் 41 நாள்?!"). Alternate for YouTube's Test & Compare: {SLUG}.thumb_B.jpg ("டீக்கடைக்காரரும் சாமியா?!").

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 | Subtitles: {SLUG}.ta.srt (Tamil), {SLUG}.en.srt (English)
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
- Playlist: ஐயப்பன் தொடர் — Sabarimala 2026–27. Publish by 8 Nov 2026.
- Shorts to link to this video (Related video): ayyappan2-black-teaser, ayyappan2-swamy-teaser.
"""
open(O + "youtube_upload.txt", "w", encoding="utf-8").write(txt)
if os.path.exists(O + "youtube.txt"):
    os.remove(O + "youtube.txt")
print(chapters)
print(f"title {len(TITLE)}, description {len(DESC)}, tags {len(TAGS)} ({len(tags)} chars); end {fmt(t)}")
