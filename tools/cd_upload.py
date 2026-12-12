"""Writes output/chidambaram/youtube_upload.txt: titles, description with chapter times from the rendered
narration (cumulative clock + bumper, as render.py builds it), tags, pinned comment, upload settings
(Tamil + English subtitles only; no dub). Every tag and title phrase is something the narration covers.

    .venv\\Scripts\\python tools\\cd_upload.py      (needs ffprobe on PATH)
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.ledger import Ledger  # noqa: E402

SLUG = "chidambaram"
CH_EN = ["Behind the Curtain", "Thillai: the Forest Temple Town", "What 'Chidambaram' Means", "The Dance of Bliss",
         "The Golden Hall & 108 Karanas", "The Chidambara Rahasyam", "Closing"]


def probe(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def main():
    b = json.load(open(f"briefs/{SLUG}.json", encoding="utf-8"))
    cfg = json.load(open("config_doc.json", encoding="utf-8"))
    tts = cfg["tts"]
    L = Ledger(f"work/{SLUG}/tts_index.json")
    t = probe(cfg["render"]["bumper"])
    rows = [(0.0, "திரைக்குப் பின்னால்")]
    for c in b["cues"]:
        if c["visual"]["kind"] == "chapter":
            rows.append((t, c["chapter"]))
        hit = L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": tts["voice"], "rate": tts["rate"],
                     "pitch": tts["pitch"], "style": tts["style"]})
        t += hit["meta"]["duration_s"] + c.get("pause_after", 0)
    ch = "\n".join(f"{mmss(t)} {ta} | {en}" for (t, ta), en in zip(rows, CH_EN))
    title = "திரைக்குப் பின்னால் கடவுள் இல்லை?! 😮 சிதம்பர ரகசியம் | Chidambaram Temple Secrets"
    alts = ["தில்லை எப்படி சிதம்பரம் ஆனது? 😮 பெயருக்குள் ஒரு தத்துவம் | Thillai to Chidambaram",
            "21,600 தங்க ஓடுகள், 72,000 ஆணிகள்! பொன்னம்பல ரகசியம் | Chidambaram Golden Roof",
            "நடராஜர் கால் விரல் காந்த ரேகையில்? உண்மை என்ன! | Chidambaram Myth vs Fact"]
    tags = ["சிதம்பரம்", "சிதம்பர ரகசியம்", "தில்லை நடராஜர்", "தில்லை", "பொன்னம்பலம்", "சிற்றம்பலம்", "ஆனந்தத் தாண்டவம்",
            "பஞ்ச பூத ஸ்தலம்", "பஞ்ச சபை", "Chidambaram", "Chidambara Rahasyam", "Thillai Nataraja", "Nataraja temple",
            "Chidambaram temple history", "Pancha Bhoota", "Ananda Tandava", "Govindaraja Perumal", "Nataraja CERN",
            "Tamil temple history"]
    tag_text = ", ".join(tags)
    assert len(title) <= 100 and all(len(a) <= 100 for a in alts) and len(tag_text) <= 500
    text = f"""TITLE ({len(title)} chars):
{title}

ALTERNATE TITLES:
""" + "\n".join(f"- {a}" for a in alts) + f"""

DESCRIPTION:
ஒரு கோயிலின் மிகப் புனிதமான இடம்… திரை விலகுகிறது… பின்னால் எதுவுமே இல்லை! 😮 தில்லை மரக் காடாக இருந்த ஊர் எப்படி சிதம்பரம் ஆனது? சிதம்பரம் என்ற பெயரின் பொருள், ஆனந்தத் தாண்டவக் கதை, பொன்னம்பலக் கூரையின் ரகசியம், கோபுரங்களின் 108 கரணங்கள், சிதம்பர ரகசியம்… மற்றும் ஒரு உண்மைச் சோதனை! 🙏

Before it was Chidambaram, it was Thillai, a forest of thillai mangrove trees. What does the name Chidambaram mean, why did Nataraja dance here, and what lies behind the curtain? Legends and traditions are labelled on screen, and one viral claim is fact-checked.

💬 Subtitles: Tamil, English.

⏱️ CHAPTERS
{ch}

இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை.

ℹ️ AI குரல் (Microsoft neural TTS). Images: AI-generated art (Google Flow), illustrative.

#சிதம்பரம் #Chidambaram #Nataraja #நடராஜர் #சிதம்பரரகசியம் #Thillai #PanchaBhoota #Shiva #சிவன் #TamilTemples #TempleHistory #TempleSecrets #Aanmeegam #OmNamahShivaya

TAGS ({len(tag_text)} chars):
{tag_text}

PINNED COMMENT (post it yourself, then Pin):
நீங்கள் சிதம்பரம் சென்றிருக்கிறீர்களா? அந்தத் திரை விலகியபோது உங்களுக்கு என்ன தோன்றியது? 🙏👇

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 (1920x1080, {mmss(t)}) | Thumbnail: {SLUG}.thumb.jpg
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
- Subtitles (Studio > Subtitles > Add language > Upload file > With timing):
    Tamil   {SLUG}.ta.srt
    English {SLUG}.en.srt
- After upload: set this video as the "Related video" on the Chidambaram Short.
"""
    open(f"output/{SLUG}/youtube_upload.txt", "w", encoding="utf-8").write(text)
    if os.path.exists(f"output/{SLUG}/youtube.txt"):
        os.remove(f"output/{SLUG}/youtube.txt")
    print("written; chapters:", ", ".join(mmss(r[0]) for r in rows), "| end", mmss(t))


if __name__ == "__main__":
    main()
