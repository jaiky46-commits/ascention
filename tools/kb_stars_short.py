"""Kumbeswarar 27-stars Short, rebuilt (2026-10-01) to the 4 -> 64 Short's standard:
the old version used ffmpeg zoompan (shaky) and the old Valluvar voice. Now: config
voice (Kumar storyteller), OpenCV steady motion + grade + dissolves, hook card,
27 / 12 / 1 big-number escalation, comment question, link, channel outro.

    .venv\\Scripts\\python tools\\kb_stars_short.py
    .\\mv.cmd --config config_shorts.json all briefs\\kumbeswarar-27-stars-short.json
    .venv\\Scripts\\python tools\\kb_stars_short.py upload
"""
import json
import subprocess
import sys

SLUG = "kumbeswarar-27-stars-short"
IMG = "assets/images/"
LINK = "[PASTE KUMBESWARAR 15-MIN VIDEO LINK HERE]"
TITLE = "27 நட்சத்திரங்கள் + 12 ராசிகள்… ஒரே கல்லில்! ✨ உங்கள் நட்சத்திரம் இங்கே | கும்பேஸ்வரர் #Shorts"
TRAD = "TEMPLE TRADITION"
OUTRO_SPOKEN = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
                "எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
OUTRO_TEXT = """இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை."""


def bg(src, tag=None, **kw):
    d = {"visual": {"kind": "bg", "src": IMG + src, "darken": 0.05, **kw}}
    if tag:
        d["tag"] = tag
    return d


def card(text, bg_src, scale=1.0, label=None):
    v = {"kind": "quote", "bg": IMG + bg_src, "motion": "still"}
    if scale != 1.0:
        v["scale"] = scale
    if label:
        v["label"] = label
    return {"visual": v, "quote": {"text": text}}


CUES = [
    ("s01", "இருபத்தேழு நட்சத்திரங்கள். பன்னிரண்டு ராசிகள். ஒரே ஒரு கல்லில்!",
     card("27 + 12… ஒரே கல்லில்!", "gen_starfield_ridge.png", 1.3)),
    ("s02", "கும்பகோணம், ஆதி கும்பேஸ்வரர் கோயில்.", bg("wm_kumbeswarar_gopuram_tank.jpg", bias_y=0.3)),
    ("s03", "இங்குள்ள ஒரு மண்டபத்தில், வானத்தையே கல்லில் செதுக்கியிருப்பதாகச் சொல்லப்படுகிறது.",
     bg("wm_carved_pillars.jpg", TRAD, bias_y=0.35)),
    ("s04", "அசுவினி முதல் ரேவதி வரை… இருபத்தேழு நட்சத்திரங்கள்!", card("27", "gen_starfield_ridge.png", 5.0, "NAKSHATRAS")),
    ("s05", "மேஷம் முதல் மீனம் வரை… பன்னிரண்டு ராசிகள்!", card("12", "wm_pillar_row.jpg", 5.0, "RASIS")),
    ("s06", "எல்லாம்… ஒரே கல்லில்!", card("1", "wm_relief_carving.jpg", 5.0, "STONE")),
    ("s07", "தொலைநோக்கி இல்லாத காலத்தில், வானத்தின் வரைபடமே கல்லில்!", bg("wm_pillar_row.jpg", TRAD, bias_y=0.4)),
    ("s08", "இது வெறும் சிற்பம் அல்ல. நம் முன்னோர்களின் வான அறிவு.",
     card("வெறும் சிற்பம் அல்ல… வான அறிவு!", "wm_relief_carving.jpg", 1.2)),
    ("s09", "உங்கள் நட்சத்திரம் என்ன? கமெண்ட்டில் சொல்லுங்கள்!", card("உங்கள் நட்சத்திரம் என்ன?", "gen_open_sky_dawn.png", 1.3)),
    ("s10", "முழுக் கதை, பதினைந்து நிமிட வீடியோவில். லிங்க் இங்கேயே!",
     bg("wm_kumbeswarar_pillared_hall.jpg", bias_y=0.4, motion="zoom_out")),
    ("s11", OUTRO_SPOKEN, card("ஒவ்வொரு கோயிலும் ஒரு கதை.", "wm_kumbeswarar_gopuram_tank.jpg", 1.4, "SUBSCRIBE")),
]


def credits():
    used = {v for _, _, c in CUES for v in (c["visual"].get("src"), c["visual"].get("bg")) if v}
    rows = json.load(open(IMG + "wm_kumbeswarar_credits.json", encoding="utf-8"))
    return [r for r in rows if r["file"] in used]


def write_brief():
    b = {
        "slug": SLUG, "title": TITLE, "format": "short",
        "description": "27 நட்சத்திரங்களும் 12 ராசிகளும் ஒரே கல்லில் – கும்பகோணம் ஆதி கும்பேஸ்வரர் கோயிலின் வான அதிசயம்.",
        "source": "Adi Kumbeswarar Temple, Kumbakonam -- the 27 nakshatras and 12 rasis carved on a single stone in a mandapam "
                  "is commonly reported (Wikipedia 'Adi Kumbeswarar Temple'); narrated as 'said to be'.",
        "music_credit": "Original tanpura-style drone (D / Sa-Pa), synthesized for this channel with ffmpeg -- no external source.",
        "tags": ["நட்சத்திரம்", "27 நட்சத்திரங்கள்", "12 ராசிகள்", "ஜோதிடம்", "கும்பேஸ்வரர் கோயில்", "கும்பகோணம்",
                 "Tamil astrology", "nakshatra", "rasi", "Kumbakonam temple", "ancient Indian astronomy", "Shorts"],
        "photo_credits": ["Photos via Wikimedia Commons (licences as listed). Starry-sky / dawn scenes are AI-generated art."]
                         + [f"{r['author']} -- {r['license']} -- {r['page']}" for r in credits()],
        "thumbnail": {"image": IMG + "wm_carved_pillars.jpg", "text": "27 + 12 = ஒரே கல்!",
                      "kicker": "உங்கள் நட்சத்திரம் இங்கே", "bias_x": 0.5, "bias_y": 0.35},
        "cues": [{"id": i, "text": t, **json.loads(json.dumps(c))} for i, t, c in CUES],
    }
    with open(f"briefs/{SLUG}.json", "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=2)
    print(f"briefs/{SLUG}.json: {len(CUES)} cues")


def write_upload():
    mp4 = f"output/{SLUG}/{SLUG}.mp4"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                               capture_output=True, text=True).stdout)
    b = json.load(open(f"briefs/{SLUG}.json", encoding="utf-8"))
    photo = "\n".join(f"• {r['author']} ({r['license']}): {r['page'].replace('https://', '')}" for r in credits())
    tags = ", ".join(b["tags"])
    txt = f"""TITLE ({len(TITLE)} chars):
{TITLE}

DESCRIPTION:
27 நட்சத்திரங்கள், 12 ராசிகள் – ஒரே கல்லில்! ✨ அசுவினி முதல் ரேவதி வரை, மேஷம் முதல் மீனம் வரை – கும்பகோணம் ஆதி கும்பேஸ்வரர் கோயிலின் ஒரு மண்டபத்தில், முழு வானமும் ஒரே கல்லில் செதுக்கப்பட்டிருப்பதாகச் சொல்லப்படுகிறது. 👇 உங்கள் நட்சத்திரம் என்ன? கமெண்டில் சொல்லுங்கள்!

▶️ முழு 15 நிமிடப் பயணம் – ஆதி கும்பேஸ்வரர் கோயில் / Full 15-min video:
{LINK}

{OUTRO_TEXT}

Your birth star, carved in a temple stone! At Adi Kumbeswarar Temple, Kumbakonam, all 27 nakshatras and 12 rasis are said to be carved on a single stone. Comment your nakshatra!

ℹ️ AI குரல் (Microsoft neural TTS). 🎵 இசை: இந்தச் சேனலுக்காக உருவாக்கப்பட்ட தம்புரா பாணி ஒலி.
📷 Photos: Wikimedia Commons (licences as listed):
{photo}
Starry-sky / dawn scenes are AI-generated art, not photographs.

#Shorts #நட்சத்திரம் #TamilAstrology #ராசி #ஜோதிடம் #Nakshatra #கும்பகோணம் #Kumbakonam #ஓம்நமசிவாய #OmNamahShivaya #AncientIndia #TempleArchitecture #TamilNaduTemples #TamilShorts #Aanmeegam

TAGS ({len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
உங்கள் நட்சத்திரம் என்ன? ✨ ராசி என்ன? 👇 கமெண்டில் சொல்லுங்கள்!
🔱 முழுக் கதை – 15 நிமிட வீடியோ 👉 {LINK}

LINK THE SHORT TO THE 15-MIN VIDEO:
YouTube Studio -> Content -> Shorts -> this Short -> Details -> "Related video" -> the Kumbeswarar 15-min video -> Save.

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 (vertical, {dur:.0f}s) – this REPLACES the earlier shaky version
- Cover: {SLUG}.thumb.jpg | Subtitles: {SLUG}.ta.srt (Tamil)
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI sky art)
"""
    open(f"output/{SLUG}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
    print(f"youtube_upload.txt: title {len(TITLE)}, tags {len(tags)}, {dur:.0f}s")


if __name__ == "__main__":
    write_upload() if sys.argv[1:] == ["upload"] else write_brief()
