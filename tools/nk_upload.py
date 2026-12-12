"""youtube_upload.txt for the Nachiyar Koil Kal Garudan video: titles, description with
chapter timestamps (from the TTS ledger + intro bumper), tags, hashtags, pinned comment.

    .venv\\Scripts\\python tools\\nk_upload.py
"""
import json
import subprocess

SLUG = "nachiyar-koil-kal-garudan"
KUMB = "[PASTE KUMBESWARAR 15-MIN VIDEO LINK HERE]"


def _dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)


def _mmss(s):
    s = int(s)
    return f"{s // 60}:{s % 60:02d}"


def main():
    import sys, os
    sys.path.insert(0, os.getcwd())
    from pipeline.ledger import Ledger
    b = json.load(open(f"briefs/{SLUG}.json", encoding="utf-8"))
    cfg = json.load(open("config_doc.json", encoding="utf-8"))
    tts = cfg["tts"]
    L = Ledger(f"work/{SLUG}/tts_index.json")
    t = _dur(cfg["render"]["bumper"])
    chapters = [("0:00", "ரகசியம் | The Secret")]
    for c in b["cues"]:
        if c.get("chapter"):
            chapters.append((_mmss(t), f"{c['quote']['text']} | {c['chapter'].split('–')[-1].strip()}"))
        t += L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": tts["voice"], "rate": tts["rate"],
                    "pitch": tts["pitch"], "style": tts["style"]})["meta"]["duration_s"]
    total = _dur(f"output/{SLUG}/{SLUG}.mp4")
    chap = "\n".join(f"{a} {n}" for a, n in chapters)
    photo = "\n".join("• " + p.replace(" -- ", " (", 1).replace(" -- ", "): ", 1).replace("https://", "")
                      for p in b["photo_credits"][1:])
    tags = ", ".join(b["tags"] + ["புரட்டாசி", "புரட்டாசி மாதம்", "Puratasi", "Purattasi Saturday", "Perumal temple"])
    hashtags = ("#NachiyarKoil #KalGarudan #KalGarudaSevai #நாச்சியார்கோயில் #கல்கருடன் #புரட்டாசி #Puratasi "
                "#Perumal #Govinda #Garuda #Kumbakonam #DivyaDesam #TamilTemples #Aanmeegam #OmNamoNarayanaya")
    alt = [
        "கல்லுக்குள் உயிர்! 4 பேர் தூக்கியது 64 பேர் ஆனது எப்படி? | Nachiyar Koil Kal Garudan Mystery",
        "வியர்க்கும் கல் சிலை! நாச்சியார் கோயில் கல் கருடன் ரகசியம் | Stone Garuda of Nachiyar Koil",
        "பறக்க முயன்ற கல் கருடன் – முழு கதை | Kal Garuda Sevai Explained",
        "மனைவி முன்னே, பெருமாள் பின்னே! நாச்சியார் கோயில் ரகசியம் | Nachiyar Koil Story",
        "கல் கருட சேவை: 4 → 8 → 16 → 32 → 64 | நாச்சியார் கோயில் அதிசயம்",
    ]
    txt = f"""TITLE (recommended, {len(b['title'])} chars):
{b['title']}

ALTERNATE TITLES:
""" + "\n".join(f"- {a}" for a in alt) + f"""

DESCRIPTION:
4 பேர் தூக்கிய கருடன்… 64 பேர் ஆனது எப்படி? 😱 கும்பகோணம் அருகே நாச்சியார் கோயிலின் கல் கருடன் – வஞ்சுள மரத்தடியில் பிறந்த வஞ்சுளவல்லி, ஐந்து வடிவில் வந்த பெருமாள், "மணப்பெண் முன்னே" என்ற நிபந்தனை, பறக்க முயன்ற கல், கோச்செங்கணான் கட்டிய மாடக்கோயில், திருமங்கை ஆழ்வார், இறுதியில் கல் கருட சேவையின் அதிசயம். 🙏

The Mystery of Kal Garuda – Nachiyar Koil. A stone Garuda that four men lift in the sanctum – and sixty-four by the gate. The Vanjulavalli legend, the five vyuha forms of Vishnu, the raised Maadakoil of Kochenganan Chola, Thirumangai Alwar, and the Kal Garuda Sevai festival. English subtitles available (CC).

⏱️ CHAPTERS
{chap}

🙏 புரட்டாசி மாத சிறப்பு – பெருமாளுக்கு உகந்த இந்த மாதத்தில், நாச்சியார் கோயில் கல் கருடனின் முழுக் கதை. Puratasi special.

📜 Legends and devotees' beliefs are presented as tradition (labelled on screen), not as documented history or scientific fact. Kal Garuda Sevai dates change every year – please confirm with the temple before travelling.

▶️ Also watch – ஆதி கும்பேஸ்வரர் கோயில் (15 min): {KUMB}

🔔 இதுபோன்ற கோயில் வரலாறுகளுக்கு Ascension – The Sacred Journey சேனலை SUBSCRIBE செய்யுங்கள்! ❤️ LIKE & SHARE

ℹ️ AI குரல் (Microsoft neural TTS). 🎵 இசை: இந்தச் சேனலுக்காக உருவாக்கப்பட்ட தம்புரா பாணி ஒலி.
📷 Temple photos: taken at Nachiyar Koil, supplied by the channel. Other photos via Wikimedia Commons (licences as listed):
{photo}

{hashtags}

TAGS ({len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
கல் கருட சேவையை நேரில் பார்த்திருக்கிறீர்களா? எந்த வருடம்? 🙏 உங்களுக்குப் புல்லரித்திருந்தால் "கோவிந்தா" என்று கமெண்ட் செய்யுங்கள் 👇

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 (1920x1080, {_mmss(total)})
- Thumbnail: {SLUG}.thumb.jpg
- Subtitles: {SLUG}.ta.srt (Tamil) + {SLUG}.en.srt (English) -- upload both
- Language: Tamil | Audience: Not made for kids | Category: Education or Travel & Events
- Altered or synthetic content: YES (AI voice)
- End screen (last 20 s): Subscribe button + the Kumbeswarar video
- Publish during Puratasi (ends mid-October); a Saturday morning upload catches Perumal devotees.
- 5 companion Shorts are in output/nachiyar-koil-*-short and output/garuda-periya-thiruvadi-short.
"""
    open(f"output/{SLUG}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
    print(f"youtube_upload.txt: title {len(b['title'])}, tags {len(tags)}, {len(chapters)} chapters, {_mmss(total)}")


if __name__ == "__main__":
    main()
