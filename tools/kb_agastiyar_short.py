"""Kumbeswarar Agastiyar-sannidhi Short: three pots -- Brahma's pot (Kumbakonam),
Agastya the pot-born Kumbamuni, and the Kaveri from his kamandalam -- and the belief
that Agastya merged (aikkiyam) at this temple. Kumar storyteller voice from
config_shorts.json. The Agastya sculptures are from museums / other places (credited)
and are used only for the sage himself, never presented as this temple's shrine.

Sources: Maalaimalar special article on Adi Kumbeswarar (Agastya "Kullamuni" merged
here, worshipped Kumbeswarar and Mangalambigai, meditation before his sannidhi);
temple.dinamalar.com id=591 (gallery: "அகத்தியர் உற்சவர்"). Kumbhayoni and the
Kaveri-from-the-kamandalam are standard puranic traditions, narrated as such.

    .venv\\Scripts\\python tools\\kb_agastiyar_short.py
    .\\mv.cmd --config config_shorts.json all briefs\\kumbeswarar-agastiyar-short.json
    .venv\\Scripts\\python tools\\kb_agastiyar_short.py upload
"""
import json
import subprocess
import sys

SLUG = "kumbeswarar-agastiyar-short"
IMG = "assets/images/"
LINK = "[PASTE KUMBESWARAR 15-MIN VIDEO LINK HERE]"
TITLE = "குடத்தில் பிறந்த முனிவர், குடத்தின் ஊரில்! 🔥 அகத்தியர் சன்னதி | கும்பேஸ்வரர் கோயில் #Shorts"


def bg(src, **kw):
    return {"kind": "bg", "src": IMG + src, **kw}


def card(bg_src, text):
    return {"quote": {"text": text}, "visual": {"kind": "quote", "bg": IMG + bg_src, "motion": "still"}}


CUES = [
    ("g01", "குடத்தில் பிறந்த ஒரு முனிவர்... குடத்தின் ஊரிலேயே ஐக்கியமானார்!",
     card("ag_statue_kerala.jpg", "குடத்தில் பிறந்த முனிவர்!")),
    ("g02", "அவர்தான், அகத்தியர். புராணப்படி, ஒரு கும்பத்திலிருந்து பிறந்ததால், கும்பமுனி.",
     {"visual": bg("ag_lacma_pd.jpg", bias_y=0.3, darken=0.05)}),
    ("g03", "கும்பகோணம், ஆதி கும்பேஸ்வரர் கோயிலில், அகத்தியருக்கு ஒரு சன்னதி இருக்கிறது.",
     {"visual": bg("wm_kumbeswarar_gopuram_tank.jpg", bias_y=0.3, darken=0.05)}),
    ("g04", "இங்கே, இறைவனையும் அம்பாளையும் தியானித்து, இங்கேயே ஐக்கியமானார் என்பது நம்பிக்கை.",
     {"visual": bg("wm_kumbeswarar_pillared_hall.jpg", bias_y=0.4, darken=0.05)}),
    ("g05", "குடத்தில் பிறந்தவர், குடத்தின் ஊரில்! இது தற்செயலா?",
     {"visual": bg("ag_statue_kerala.jpg", bias_y=0.3, darken=0.05, motion="zoom_out")}),
    ("g06", "இன்னும் ஒரு குடம் இருக்கிறது! அகத்தியரின் கமண்டலத்திலிருந்துதான், காவிரி பெருகியது என்பது மரபு.",
     card("wm_mm_panorama.jpg", "இன்னொரு குடம்... காவிரி!")),
    ("g07", "அந்தக் காவிரிக் கரையில்தான், இந்தக் கும்பகோணம்!",
     {"visual": bg("wm_kumbeswarar_tank_view.jpg", bias_x=0.55, darken=0.05)}),
    ("g08", "அந்தச் சன்னதி முன் அமர்ந்து, கண்களை மூடினால், மனம் அமைதியாகும் என்கிறார்கள் பக்தர்கள்.",
     {"visual": bg("ag_sage_south.jpg", bias_y=0.3, darken=0.1)}),
    ("g09", "உங்கள் ஊரில் அகத்தியர் கோயில் இருக்கிறதா? கமெண்ட்டில் சொல்லுங்கள்!",
     card("ag_lacma_12c.jpg", "உங்கள் ஊரில் அகத்தியர் கோயில்?")),
    ("g10", "முழுக் கதை, பதினைந்து நிமிட வீடியோவில். லிங்க் இங்கேயே!",
     {"visual": bg("wm_kumbeswarar_gopuram_corridor.jpg", bias_y=0.25, darken=0.1, motion="zoom_out")}),
]


def credits():
    used = {v for _, _, c in CUES for v in (c["visual"].get("src"), c["visual"].get("bg")) if v}
    rows = []
    for f in ("wm_kumbeswarar_credits.json", "ag_credits.json"):
        rows += json.load(open(IMG + f, encoding="utf-8"))
    return [r for r in rows if r["file"] in used]


def write_brief():
    b = {
        "slug": SLUG,
        "title": TITLE,
        "description": "குடத்தில் பிறந்த கும்பமுனி அகத்தியர், குடத்தின் ஊரான கும்பகோணத்தில் – ஆதி கும்பேஸ்வரர் கோயில் அகத்தியர் சன்னதி.",
        "source": "Adi Kumbeswarar Temple, Kumbakonam -- Agastya sannidhi; belief that Agastya (Kullamuni) worshipped Kumbeswarar and Mangalambigai and merged here (Maalaimalar special article); Agastya utsavar pictured on temple.dinamalar.com (id=591). Agastya as Kumbhayoni / Kumbamuni (born from a pot) and the Kaveri flowing from his kamandalam are puranic traditions, narrated as such. Agastya sculptures shown are from museums / other places, credited.",
        "format": "short",
        "music_credit": "Original tanpura-style drone (D / Sa-Pa), synthesized for this channel with ffmpeg -- no external source.",
        "tags": ["அகத்தியர்", "அகத்தியர் சன்னதி", "கும்பமுனி", "சித்தர்கள்", "கும்பேஸ்வரர் கோயில்", "கும்பகோணம்", "காவிரி",
                 "Agathiyar", "Agastya", "Siddhar", "Kumbeswarar temple", "Kumbakonam temple", "Shorts"],
        "photo_credits": ["Photos via Wikimedia Commons (cropped, resized, slow zoom). Licences as listed per photo. "
                          "Agastya sculptures are from museums / other places, not this temple."]
                         + [f"{r['author']} -- {r['license']} -- {r['page']}" for r in credits()],
        "thumbnail": {"image": IMG + "ag_statue_kerala.jpg", "text": "குடத்தில் பிறந்த முனிவர்!",
                      "kicker": "கும்பேஸ்வரர் கோயில் ரகசியம்", "bias_x": 0.5, "bias_y": 0.3},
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
குடத்தில் பிறந்த முனிவர், குடத்தின் ஊரில்! 🔥 புராணப்படி கும்பத்திலிருந்து பிறந்த கும்பமுனி அகத்தியருக்கு, கும்பகோணம் ஆதி கும்பேஸ்வரர் கோயிலில் ஒரு சன்னதி இருக்கிறது. இங்கே அவர் ஐக்கியமானார் என்பது நம்பிக்கை. அவரது கமண்டலத்திலிருந்து பெருகிய காவிரியின் கரையில்தான் கும்பகோணம்! 🙏 உங்கள் ஊரில் அகத்தியர் கோயில் இருக்கிறதா? கமெண்டில் சொல்லுங்கள்!

▶️ கும்பேஸ்வரர் கோயிலின் முழுக் கதை / Full 15-min video:
{LINK}

🔔 இதுபோன்ற ஆன்மீக ரகசியங்களுக்கு Ascension – The Sacred Journey சேனலை SUBSCRIBE செய்யுங்கள்! ❤️ பிடித்திருந்தால் LIKE & SHARE!

Born from a pot, resting in the town of the pot! Sage Agastya (Kumbamuni) has a sannidhi at Adi Kumbeswarar Temple, Kumbakonam, where tradition says he worshipped and merged. By legend, the Kaveri itself flowed from his kamandalam. Legends are narrated as tradition.

ℹ️ AI குரல் (Microsoft neural TTS). 🎵 இசை: இந்தச் சேனலுக்காக உருவாக்கப்பட்ட தம்புரா பாணி ஒலி.
📷 Photos: Wikimedia Commons (licences as listed). Agastya sculptures shown are from museums / other places, not this temple:
{photo}

#Shorts #அகத்தியர் #Agathiyar #Siddhar #சித்தர்கள் #கும்பகோணம் #Kumbakonam #ஓம்நமசிவாய #OmNamahShivaya #ShivaTemple #TamilNaduTemples #Aanmeegam #ஆன்மீகம் #TamilShorts #Kaveri

TAGS:
{tags}

PINNED COMMENT (post it yourself, then Pin):
உங்கள் ஊரில் அகத்தியர் கோயில் / சன்னதி இருக்கிறதா? 🙏 ஊர் பெயரை கமெண்டில் சொல்லுங்கள் 👇
🔱 கும்பேஸ்வரர் கோயில் முழுக் கதை – 15 நிமிட வீடியோ 👉 {LINK}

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
