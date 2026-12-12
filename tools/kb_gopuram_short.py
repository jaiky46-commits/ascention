"""Kumbeswarar "no cranes, no machines" Short: the 11-tier east rajagopuram and the
carved pillar halls, a 3-second look-closer beat, a like-for-the-sculptors ask
and the 15-min video CTA. First Short in the Kumar storyteller voice and the
smooth (supersampled) zoom -- voice keys are left out so config_shorts.json's
voice applies.

    .venv\\Scripts\\python tools\\kb_gopuram_short.py      (writes the brief)
    .\\mv.cmd --config config_shorts.json all briefs\\kumbeswarar-gopuram-short.json
    .venv\\Scripts\\python tools\\kb_gopuram_short.py upload  (after render: youtube_upload.txt)
"""
import json
import subprocess
import sys

SLUG = "kumbeswarar-gopuram-short"
IMG = "assets/images/"
LINK = "[PASTE KUMBESWARAR 15-MIN VIDEO LINK HERE]"
TITLE = "கிரேன் இல்லை, இயந்திரம் இல்லை! 😱 128 அடி கோபுரம் | கும்பேஸ்வரர் கோயில் #Shorts"


def bg(src, **kw):
    return {"kind": "bg", "src": IMG + src, **kw}


def card(bg_src, text):
    return {"quote": {"text": text}, "visual": {"kind": "quote", "bg": IMG + bg_src, "motion": "still"}}


CUES = [
    ("k01", "கிரேன் இல்லை. இயந்திரம் இல்லை. ஆனால், இந்தக் கோபுரம் நூற்று இருபத்தெட்டு அடி உயரம்!",
     card("wm_kumbeswarar_gopuram_tank.jpg", "கிரேன் இல்லை. இயந்திரம் இல்லை!")),
    ("k02", "கும்பகோணம், ஆதி கும்பேஸ்வரர் கோயிலின் கிழக்கு ராஜகோபுரம். பதினொரு நிலைகள்.",
     {"visual": bg("wm_kumbeswarar_gopuram_tank.jpg", bias_y=0.3, darken=0.05)}),
    ("k03", "கிட்டத்தட்ட, ஒரு பதினொரு மாடிக் கட்டடத்தின் உயரம்!",
     {"visual": bg("wm_kumbeswarar_gopuram_corridor.jpg", bias_y=0.2, darken=0.05, motion="zoom_out")}),
    ("k04", "இப்போது, மூன்று விநாடி, இந்தக் கோபுரத்தை உற்றுப் பாருங்கள். எத்தனை உருவங்கள் தெரிகின்றன?",
     card("wm_kumbeswarar_gopuram_corridor.jpg", "3 விநாடி உற்றுப் பாருங்கள்!")),
    ("k05", "மூன்று... இரண்டு... ஒன்று...",
     {"visual": bg("wm_kumbeswarar_gopuram_corridor.jpg", bias_y=0.25, darken=0.0)}),
    ("k06", "தெய்வங்கள், முனிவர்கள், புராணக் காட்சிகள்... ஒவ்வொரு நிலையிலும், நூற்றுக்கணக்கான சிற்பங்கள்!",
     {"visual": bg("wm_gopuram_mandapam.jpg", bias_x=0.3, bias_y=0.4, darken=0.05)}),
    ("k07", "ஒரு முழுப் புத்தகத்தை, கல்லில் எழுதி, வானத்தை நோக்கி நிறுத்தியிருக்கிறார்கள்.",
     {"visual": bg("wm_gopuram_courtyard.jpg", bias_x=0.45, bias_y=0.4, darken=0.05)}),
    ("k08", "உள்ளே நுழைந்தால், இன்னொரு அதிசயம். நீண்ட தூண் மண்டபம். மேலே, வண்ண ஓவியக் கூரை.",
     {"visual": bg("wm_kumbeswarar_pillared_hall.jpg", bias_y=0.4, darken=0.05)}),
    ("k09", "ஒவ்வொரு தூணிலும், யாளிகள், நடன மங்கையர், தெய்வ உருவங்கள்.",
     {"visual": bg("wm_pillar_row.jpg", bias_y=0.4, darken=0.05)}),
    ("k10", "ஒரே ஒரு தூணைச் செதுக்கவே, எத்தனை மாதங்கள் ஆகியிருக்கும்?",
     {"visual": bg("wm_carved_pillar.jpg", bias_y=0.35, darken=0.05, motion="zoom_out")}),
    ("k11", "இதைச் செய்த சிற்பிகளின் பெயர்கள், நமக்குத் தெரியாது. ஆனால், அவர்களின் பக்தி, இன்றும் இங்கே நிற்கிறது.",
     {"visual": bg("wm_corridor_ceiling.jpg", bias_y=0.3, darken=0.1)}),
    ("k12", "அந்தப் பெயர் தெரியாத கலைஞர்களுக்கு மரியாதையாக, ஒரு லைக் போடுங்கள்!",
     card("wm_carved_pillars.jpg", "பெயர் தெரியாத சிற்பிகளுக்கு ஒரு லைக்!")),
    ("k13", "இந்தக் கோயிலின் முழுக் கதை, அமுதக் குடம் முதல் மகாமகம் வரை, பதினைந்து நிமிட வீடியோவில் இருக்கிறது. லிங்க், இங்கேயே இருக்கிறது!",
     card("wm_kumbeswarar_tank_view.jpg", "முழுக் கதை: 15 நிமிட வீடியோ")),
    ("k14", "நீங்கள் இந்தக் கோபுரத்தை நேரில் பார்த்திருக்கிறீர்களா? கமெண்ட்டில் சொல்லுங்கள். இதுபோன்ற கோயில் அதிசயங்களுக்கு, சப்ஸ்கிரைப் செய்யுங்கள்!",
     {"visual": bg("wm_kumbeswarar_gopuram_tank.jpg", bias_y=0.3, darken=0.1, motion="zoom_out")}),
]


def credits():
    used = {v for _, _, c in CUES for v in (c["visual"].get("src"), c["visual"].get("bg")) if v}
    rows = json.load(open(IMG + "wm_kumbeswarar_credits.json", encoding="utf-8"))
    return [r for r in rows if r["file"] in used]


def write_brief():
    b = {
        "slug": SLUG,
        "title": TITLE,
        "description": "கிரேன் இல்லாத காலத்தில் 11 நிலை, 128 அடி ராஜகோபுரம் – கும்பகோணம் ஆதி கும்பேஸ்வரர் கோயிலின் கல் அதிசயம்.",
        "source": "Adi Kumbeswarar Temple, Kumbakonam -- four gopurams, the tallest the eastern rajagopuram with 11 tiers, about 128 ft; pillared mandapams with painted ceilings; expanded in the Thanjavur Nayak period (Wikipedia 'Adi Kumbeswarar Temple'). '11-storey building' is a height comparison, not a claim about the builders' methods.",
        "format": "short",
        "music_credit": "Original tanpura-style drone (D / Sa-Pa), synthesized for this channel with ffmpeg -- no external source.",
        "tags": ["கும்பேஸ்வரர் கோயில்", "கும்பகோணம்", "ராஜகோபுரம்", "கோபுரம்", "தமிழர் கட்டடக்கலை", "கோயில் அதிசயம்",
                 "Kumbeswarar temple", "Kumbakonam temple", "temple gopuram", "Tamil temple architecture",
                 "ancient Indian architecture", "South Indian temples", "Shorts"],
        "photo_credits": ["Photos via Wikimedia Commons (cropped, resized, slow zoom). Licences as listed per photo."]
                         + [f"{r['author']} -- {r['license']} -- {r['page']}" for r in credits()],
        "thumbnail": {"image": IMG + "wm_kumbeswarar_gopuram_tank.jpg", "text": "கிரேன் இல்லாமல் 128 அடி!",
                      "kicker": "11 நிலைக் கோபுரம்", "bias_x": 0.5, "bias_y": 0.3},
        "cues": [{"id": i, "text": t, **c} for i, t, c in CUES],
    }
    with open(f"briefs/{SLUG}.json", "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=2)
    print(f"briefs/{SLUG}.json: {len(CUES)} cues")


def write_upload():
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                f"output/{SLUG}/{SLUG}.mp4"], capture_output=True, text=True).stdout)
    b = json.load(open(f"briefs/{SLUG}.json", encoding="utf-8"))
    photo = "\n".join(f"• {r['author']} ({r['license']}): {r['page'].replace('https://', '')}" for r in credits())
    tags = ", ".join(b["tags"])
    txt = f"""TITLE:
{TITLE}

DESCRIPTION:
கிரேன் இல்லை, இயந்திரம் இல்லை – ஆனால் 128 அடி உயரம், 11 நிலைகள்! 😱 கும்பகோணம் ஆதி கும்பேஸ்வரர் கோயிலின் கிழக்கு ராஜகோபுரத்தையும், சிற்பத் தூண் மண்டபங்களையும் 1 நிமிடத்தில் பாருங்கள். 👀 கோபுரத்தில் எத்தனை உருவங்களைக் கண்டீர்கள்? கமெண்டில் சொல்லுங்கள்!

▶️ முழுக் கதை – அமுதக் குடம் முதல் மகாமகம் வரை / Full 15-min video:
{LINK}

❤️ பெயர் தெரியாத அந்தச் சிற்பிகளுக்கு மரியாதையாக ஒரு LIKE!
🔔 இதுபோன்ற கோயில் அதிசயங்களுக்கு Ascension – The Sacred Journey சேனலை SUBSCRIBE செய்யுங்கள்!

No cranes. No machines. Yet this temple tower in Kumbakonam rises about 128 ft in 11 tiers, covered in hundreds of sculptures. A 1-minute look at the east rajagopuram and carved pillar halls of Adi Kumbeswarar Temple. Full story in the 15-min video above.

ℹ️ AI குரல் (Microsoft neural TTS). 🎵 இசை: இந்தச் சேனலுக்காக உருவாக்கப்பட்ட தம்புரா பாணி ஒலி.
📷 Photos: Wikimedia Commons (licences as listed):
{photo}

#Shorts #TempleArchitecture #கும்பகோணம் #Kumbakonam #கோபுரம் #Gopuram #AncientIndia #TamilNaduTemples #IncredibleIndia #TamilShorts #ஓம்நமசிவாய #OmNamahShivaya #ShivaTemple #IndianArchitecture #TamilCulture

TAGS:
{tags}

PINNED COMMENT (post it yourself, then Pin):
கோபுரத்தில் எத்தனை உருவங்களைக் கண்டீர்கள்? 👀 நேரில் பார்த்திருக்கிறீர்களா? 👇
🔱 முழுக் கதை – 15 நிமிட வீடியோ 👉 {LINK}

TIP: Reply to comments in the first hour – replies and likes on comments push this Short into more feeds.

LINK THE SHORT TO THE 15-MIN VIDEO:
1. Copy the Kumbeswarar 15-min video link (Share -> Copy link).
2. Paste it in the two {LINK} places above.
3. YouTube Studio -> Content -> Shorts -> this Short -> Details ->
   "Related video" -> choose the 15-min Kumbeswarar video -> Save.
   (This puts a tappable link to the long video right on the Short.)

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 (vertical, {dur:.0f}s)
- Cover: {SLUG}.thumb.jpg
- Subtitles: {SLUG}.ta.srt (Tamil)
- Language: Tamil | Audience: Not made for kids | Comments: ON
- Altered or synthetic content: YES (AI voice)
"""
    open(f"output/{SLUG}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
    print(f"output/{SLUG}/youtube_upload.txt  title {len(TITLE)}  tags {len(tags)}  {dur:.0f}s")


if __name__ == "__main__":
    write_upload() if sys.argv[1:] == ["upload"] else write_brief()
