"""Writes output/thiruparankundram/youtube_upload.txt: titles, description with chapter times from the rendered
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

SLUG = "thiruparankundram"
CH_EN = ["Three Mysteries", "The Hill of the Supreme", "A Temple Carved Out of the Hill", "A Wedding After the War",
         "The Poem That Saved a Thousand", "Six Abodes, Six Chakras", "A Witness of 2,000 Years", "Closing"]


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
    rows = [(0.0, "மூன்று மர்மங்கள்")]
    for c in b["cues"]:
        if c["visual"]["kind"] == "chapter":
            rows.append((t, c["chapter"]))
        hit = L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": tts["voice"], "rate": tts["rate"],
                     "pitch": tts["pitch"], "style": tts["style"]})
        t += hit["meta"]["duration_s"] + c.get("pause_after", 0)
    ch = "\n".join(f"{mmss(t)} {ta} | {en}" for (t, ta), en in zip(rows, CH_EN))
    title = "முருகனுக்கு அபிஷேகம் இல்லை?! 😮 திருப்பரங்குன்றம் ரகசியங்கள் | Thiruparankundram Murugan Temple"
    alts = ["ஆயிரம் உயிர்களைக் காத்த கவிதை! திருமுருகாற்றுப்படை ரகசியம் | Thiruparankundram Story",
            "மலையைக் குடைந்த முருகன் கோயில்! 😮 முதல் படை வீடு | Arupadai Veedu 1 Thiruparankundram",
            "அப்பா அம்மாவின் திருமணத்துக்குச் செல்லும் மகன்! திருப்பரங்குன்றம் | Murugan Temple Madurai"]
    tags = ["திருப்பரங்குன்றம்", "திருப்பரங்குன்றம் முருகன் கோயில்", "ஆறுபடை வீடு", "முதல் படை வீடு", "குடைவரைக் கோயில்",
            "தெய்வானை திருமணம்", "நக்கீரர்", "திருமுருகாற்றுப்படை", "சரவணப் பொய்கை", "Thiruparankundram", "Thiruparankundram Murugan Temple",
            "Arupadai Veedu", "Murugan temple Madurai", "rock cut cave temple", "Thirumurugatruppadai", "Nakkeerar", "Deivanai wedding",
            "Tamil temple history"]
    tag_text = ", ".join(tags)
    assert len(title) <= 100 and all(len(a) <= 100 for a in alts) and len(tag_text) <= 500
    text = f"""TITLE ({len(title)} chars):
{title}

ALTERNATE TITLES:
""" + "\n".join(f"- {a}" for a in alts) + f"""

DESCRIPTION:
முருகனின் கோயில்… ஆனால் கருவறையில் உள்ள முருகனுக்கு அபிஷேகம் இல்லை?! 😮 மலையைக் குடைந்த பாண்டியர் குடைவரை, வேலுக்கு அபிஷேகம், தெய்வானை திருமணம், ஆயிரம் உயிர்களைக் காத்த நக்கீரரின் திருமுருகாற்றுப்படை, ஆறு படை வீடுகளும் ஆறு சக்கரங்களும், இரண்டாயிரம் ஆண்டுப் பழமையான சான்றுகள்… மற்றும் ஒரு உண்மைச் சோதனை! 🙏

The first of Murugan's six abodes: Thiruparankundram near Madurai. A Pandya rock-cut cave temple where the abhishekam goes to the Vel, the wedding of Murugan and Deivanai, Nakkeerar and the poem that saved a thousand, and Jain beds with Tamil-Brahmi inscriptions on the hill. Legends and traditions are labelled on screen, and one viral claim is fact-checked.
Source: Tamil Nadu Tourism – https://www.tamilnadutourism.tn.gov.in/destinations/tirupparankundram

💬 Subtitles: Tamil, English.

⏱️ CHAPTERS
{ch}

இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை.

ℹ️ AI குரல் (Microsoft neural TTS). Images: AI-generated art (Google Flow), illustrative.

#திருப்பரங்குன்றம் #Thiruparankundram #முருகன் #Murugan #ArupadaiVeedu #ஆறுபடைவீடு #Madurai #மதுரை #TamilTemples #TempleHistory #TempleSecrets #Aanmeegam #VetrivelMuruganukkuArogara

TAGS ({len(tag_text)} chars):
{tag_text}

PINNED COMMENT (post it yourself, then Pin):
நீங்கள் திருப்பரங்குன்றம் சென்றிருக்கிறீர்களா? உங்கள் திருமணம் அங்கே நடந்ததா? 🙏👇

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 (1920x1080, {mmss(t)}) | Thumbnail: {SLUG}.thumb.jpg
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
- Subtitles (Studio > Subtitles > Add language > Upload file > With timing):
    Tamil   {SLUG}.ta.srt
    English {SLUG}.en.srt
- After upload: set this video as the "Related video" on the Thiruparankundram Short.
"""
    open(f"output/{SLUG}/youtube_upload.txt", "w", encoding="utf-8").write(text)
    if os.path.exists(f"output/{SLUG}/youtube.txt"):
        os.remove(f"output/{SLUG}/youtube.txt")
    print("written; chapters:", ", ".join(mmss(r[0]) for r in rows), "| end", mmss(t))


if __name__ == "__main__":
    main()
