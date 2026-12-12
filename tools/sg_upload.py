"""Writes output/sarangapani-gates/youtube_upload.txt: titles, description with chapter times taken
from the rendered narration (cumulative clock + bumper, same as render.py), tags, pinned comment and
the upload settings for the extra audio track and subtitle files.

    .venv\\Scripts\\python tools\\sg_upload.py      (needs ffprobe on PATH)
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.ledger import Ledger  # noqa: E402

SLUG = "sarangapani-gates"
OUT = f"output/{SLUG}/"
CHAPTER_EN = {0: "The Secret Gates", 1: "The Mysterious Gates & the Cosmic Clock", 2: "The Sun's Two Paths",
              3: "The Chariot Sanctum", 4: "Day & Night of the Devas", 5: "Two Paths of the Soul", 6: "Conclusion"}


def probe(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def chapters():
    b = json.load(open(f"briefs/{SLUG}.json", encoding="utf-8"))
    cfg = json.load(open("config_doc.json", encoding="utf-8"))
    tts = cfg["tts"]
    L = Ledger(f"work/{SLUG}/tts_index.json")
    t = probe(cfg["render"]["bumper"])
    rows = [(0.0, "ஆறு மாத ரகசிய வாசல்கள்", CHAPTER_EN[0])]
    for c in b["cues"]:
        if c["visual"]["kind"] == "chapter":
            n = len(rows)
            rows.append((t, c["chapter"], CHAPTER_EN[n]))
        hit = L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": tts["voice"], "rate": tts["rate"],
                     "pitch": tts["pitch"], "style": tts["style"]})
        t += hit["meta"]["duration_s"] + c.get("pause_after", 0)
    return rows, t


def main():
    rows, end = chapters()
    title = "6 மாதம் மட்டுமே திறக்கும் வாசல்! 😱 சாரங்கபாணி கோயில் ரகசியம் | Sarangapani Temple Secret Gates"
    alts = ["ஒரே நாளில் இரண்டு வாசலையும் கடக்க முடியாது! சாரங்கபாணி கோயில் | Uttarayana & Dakshinayana Gates",
            "சூரியனின் பயணமும் கோயில் வாசல்களும்! 😱 சாரங்கபாணி | Kumbakonam Temple Astronomy Secret",
            "பீஷ்மர் காத்திருந்தது ஏன்? சாரங்கபாணி கோயிலின் 6 மாத வாசல் ரகசியம் | Uttarayanam Explained"]
    tags = ["சாரங்கபாணி கோயில்", "உத்தராயண வாசல்", "தக்ஷிணாயண வாசல்", "சாரங்கபாணி கோவில்", "கும்பகோணம் கோயில்கள்",
            "திவ்ய தேசம்", "தேர் வடிவ கருவறை", "ஆரா அமுதன்", "Sarangapani Temple", "Sarangapani temple Kumbakonam",
            "Uttarayana gate", "Dakshinayana gate", "Kumbakonam temples", "Divya Desam", "Aravamudhan",
            "temple astronomy", "Bhishma Uttarayana", "Tamil temple history", "தை மாதம்", "Makara Sankranti"]
    tag_text = ", ".join(tags)
    assert len(title) <= 100 and all(len(a) <= 100 for a in alts), [len(title)] + [len(a) for a in alts]
    assert len(tag_text) <= 500, len(tag_text)
    ch = "\n".join(f"{mmss(t)} {ta} | {en}" for t, ta, en in rows)
    text = f"""TITLE ({len(title)} chars):
{title}

ALTERNATE TITLES:
""" + "\n".join(f"- {a}" for a in alts) + f"""

DESCRIPTION:
ஒரு கோயில் வாசல்… ஆறு மாதங்கள் திறந்திருக்கும். அடுத்த ஆறு மாதங்கள்… பூட்டு! 😱 கும்பகோணம் சாரங்கபாணி கோயிலின் உத்தராயண, தக்ஷிணாயண வாசல்களுக்குப் பின்னால் சூரியனின் பயணம், தேர் வடிவக் கருவறை, பீஷ்மரின் காத்திருப்பு, ஆன்மாவின் இரு பாதைகள்… எல்லாம் ஒரே கதையில்! 🙏

Two gates, each open for only about six months, and no one can walk through both on the same day. At the Sri Sarangapani temple in Kumbakonam, one of the 108 Divya Desams, the Uttarayana and Dakshinayana gates connect the sun's yearly journey, the chariot-shaped sanctum, Bhishma's wait on the bed of arrows, and the two paths of the soul in the Gita. Legends are narrated as tradition; the architectural climate explanations are presented as one interpretation.

🔊 Audio: Tamil (original) and English. Choose the audio track in ⚙️ Settings.
💬 Subtitles: Tamil, English, Hindi, Kannada, Telugu.

⏱️ CHAPTERS
{ch}

இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை.

ℹ️ AI குரல் (Microsoft neural TTS). Images: AI-generated art (Google Flow), plus a real photo of the Mahamaham tank, Kumbakonam (Wikimedia Commons).

#சாரங்கபாணி #Sarangapani #கும்பகோணம் #Kumbakonam #DivyaDesam #திவ்யதேசம் #Uttarayanam #உத்தராயணம் #Perumal #பெருமாள் #TamilTemples #TempleHistory #TempleSecrets #Aanmeegam #OmNamoNarayanaya

TAGS ({len(tag_text)} chars):
{tag_text}

PINNED COMMENT (post it yourself, then Pin):
நீங்கள் சாரங்கபாணி கோயிலுக்குச் சென்றபோது… எந்த வாசல் வழியாக நுழைந்தீர்கள்? உத்தராயணமா, தக்ஷிணாயணமா? 👇

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 (1920x1080, {mmss(end)}) | Thumbnail: {SLUG}.thumb.jpg
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
- Subtitles (Studio > Subtitles > Add language > Upload file > With timing):
    Tamil   {SLUG}.ta.srt
    English {SLUG}.en.srt
    Hindi   {SLUG}.hi.srt
    Kannada {SLUG}.kn.srt
    Telugu  {SLUG}.te.srt
- English audio track (Studio > Languages > Add language: English > Audio > Add > upload):
    {SLUG}.en-audio.m4a   (same length as the video, lines start with the Tamil lines)
  If your channel doesn't show the Audio option yet, multi-language audio isn't enabled for it;
  upload the subtitles now and add the audio when YouTube enables the feature.
"""
    open(OUT + "youtube_upload.txt", "w", encoding="utf-8").write(text)
    print(OUT + "youtube_upload.txt written; chapters:", ", ".join(mmss(t) for t, _, _ in rows), "| end", mmss(end))


if __name__ == "__main__":
    main()
