"""Upload package for the Skanda Sashti long video, to the channel standard (UPLOAD_STANDARD.md): title with a Tamil hook
and English keywords, a 2,400-3,000 character description with chapters from the recorded narration (+ 5.2 s bumper),
25 tags, a question-led pinned comment and end-screen notes. Seasonal: publish by late October (Soorasamharam mid-Nov).

    .venv\\Scripts\\python tools\\ss_upload.py     -> output/skanda-sashti/youtube_upload.txt   (needs ffprobe on PATH)
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.ledger import Ledger  # noqa: E402

SLUG = "skanda-sashti"
CHAPTERS = {1: "மயிலும் சேவலும் ரகசியம் | The Secret", 2: "தமிழ்க் கடவுள் முருகன் | The Tamil God",
            3: "சூரபத்மன் | Surapadman", 4: "ஆறுமுகன் பிறப்பு | Birth of Arumugan", 5: "சக்திவேல் | The Vel",
            6: "திருச்செந்தூர் பாசறை | Thiruchendur", 7: "தொலைந்த திருமேனி | The Lost Idol", 8: "ஆறு நாள் போர் | The Six-Day War",
            9: "ரகசியம் வெளிப்படுகிறது | The Secret Revealed", 10: "சூரசம்ஹாரம் இன்று | Soorasamharam Today",
            11: "கந்த சஷ்டி விரதம் | The Fast", 12: "ஆறுபடைவீடுகள் | The Six Abodes"}
TITLE = "மயிலும் சேவலும் உண்மையில் யார்? 😮 கந்த சஷ்டி ரகசியம் | Skanda Sashti Story in Tamil"
ALTS = ["கந்த சஷ்டி ஏன் 6 நாள்? சூரசம்ஹாரம் முழுக் கதை | Kanda Sashti 2026 | Thiruchendur Murugan",
        "முருகன் சூரனை ஏன் அழிக்கவில்லை? கந்த சஷ்டி ரகசியம் | Soorasamharam Story Tamil"]
TAGS = ["tamil temple", "temples", "ascension the sacred journey", "skanda sashti", "kanda sashti", "kanda sashti 2026",
        "soorasamharam", "thiruchendur murugan", "lord murugan", "murugan story tamil", "arupadai veedu",
        "kanda sashti kavasam", "murugan temples", "tamilnadu temples", "famous temples in tamilnadu", "tamil devotional",
        "tamil spiritual", "sikkal singaravelar", "palani murugan", "swamimalai", "thiruparankundram", "kandha puranam",
        "devotional stories", "கந்த சஷ்டி", "சூரசம்ஹாரம்"]
EN_KEYWORDS = ("Skanda Sashti, Kanda Sashti 2026, Soorasamharam, Thiruchendur Murugan temple, Lord Murugan story, Kandha Puranam, "
               "Arupadai Veedu, six abodes of Murugan, Kanda Sashti Kavasam, Kanda Sashti fasting, Sikkal Singaravelar, "
               "Palani, Swamimalai, Thiruthani, Pazhamudircholai, Thiruparankundram, Batu Caves, Tamil god Murugan, "
               "famous temples in Tamilnadu, Tamil devotional")
HASHTAGS = ("#KandaSashti #SkandaSashti #Soorasamharam #Murugan #முருகன் #கந்தசஷ்டி #Thiruchendur #ArupadaiVeedu "
            "#VetrivelMuruganukkuArohara #LordMurugan #TamilDevotional #TamilTemple #KandaSashtiKavasam #Palani #Swamimalai #Sikkal")
OUTRO = """இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை."""
LINK_TPK = "[PASTE LINK: திருப்பரங்குன்றம் long video]"


def probe(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def chapter_times():
    b = json.load(open(f"briefs/{SLUG}.json", encoding="utf-8"))
    style = json.load(open("config_doc.json", encoding="utf-8"))["tts"].get("style")
    L = Ledger(f"work/{SLUG}/tts_index.json")
    first, n = {}, 0
    for ln in open(f"output/{SLUG}/ss_tamil_script.md", encoding="utf-8").read().splitlines():
        m = re.match(r"## SCENE (\d+)", ln)
        if m:
            first[int(m.group(1))] = n
        elif ln.startswith("[படம்"):
            n += 1
    t = probe(json.load(open("config_doc.json", encoding="utf-8"))["render"]["bumper"])
    starts = {}
    for i, c in enumerate(b["cues"]):
        starts[i] = t
        hit = L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": b["voice"], "rate": b["rate"],
                     "pitch": b["pitch"], "style": style})
        if not hit:
            sys.exit(f"{c['id']} not recorded yet")
        t += hit["meta"]["duration_s"] + c.get("pause_after", 0)
    return {s: (0.0 if s == 1 else starts[first[s]]) for s in CHAPTERS if s in first}, t


def main():
    times, end = chapter_times()
    ch = "\n".join(f"{mmss(t)} {CHAPTERS[s]}" for s, t in sorted(times.items()))
    tag_text = ", ".join(TAGS)
    assert len(TITLE) <= 100 and all(len(a) <= 100 for a in ALTS), [len(TITLE)] + [len(a) for a in ALTS]
    assert len(tag_text) <= 500, len(tag_text)
    desc = f"""முருகனின் மயிலும் சேவலும் உண்மையில் யார்? கந்த சஷ்டி ஏன் சரியாக ஆறு நாட்கள்? சூரசம்ஹாரத்தின் முழுக் கதை.
The full story of Skanda Sashti and the Soorasamharam at Thiruchendur: why Lord Murugan kept the asura by his side forever.

கந்த புராணம் சொல்லும் சூரபத்மனின் கதை, சிவனின் நெற்றிக்கண்ணிலிருந்து பிறந்த ஆறுமுகன், அன்னை பார்வதி வழங்கிய சக்திவேல், திருச்செந்தூர் கடற்கரையில் நடந்த ஆறு நாள் போர், மாமரமாக மாறிய சூரன், மயிலும் சேவலும்.

திருச்செந்தூரின் நாழிக்கிணறு, பன்னீர் இலை விபூதி, பதினேழாம் நூற்றாண்டில் கடலில் தொலைந்து மீண்ட சண்முகர் திருமேனி, சிக்கல் சிங்காரவேலர், ஆறுபடைவீடுகளின் ஆறு கதைகள்.

முக்கிய தலைப்புகள்:
- மயிலும் சேவலும் உண்மையில் யார்?
- ஏன் ஆறு? ஆறுமுகம், சரவணபவ, ஆறு நாள் விரதம்
- சூரசம்ஹாரம், நமக்குள் இருக்கும் சூரன்
- ஆறுபடைவீடுகள்

⏱️ CHAPTERS
{ch}

▶️ திருப்பரங்குன்றம், முதல் படைவீடு: {LINK_TPK}

👉 Subscribe செய்யுங்கள் | Like | Comment | Share

{OUTRO}

{EN_KEYWORDS}

{HASHTAGS}

ℹ️ புராணக் கதைகளும் கோயில் மரபுகளும் பக்தர்களின் நம்பிக்கைகளும் திரையில் குறிப்பிடப்பட்டுள்ளன. Legends and beliefs are labelled on screen. AI-generated illustrations (Google Flow); AI voice; original music."""
    assert len(desc) <= 3000, f"description {len(desc)} chars"
    pin = ("உங்களுக்குள் நீங்கள் வெல்ல விரும்பும் சூரன் எது? ஒரே வார்த்தையில் சொல்லுங்கள் 👇\n"
           "நீங்கள் சூரசம்ஹாரத்தை நேரில் பார்த்திருக்கிறீர்களா? 🙏 வெற்றிவேல் முருகனுக்கு அரோகரா!")
    txt = f"""TITLE ({len(TITLE)} chars):
{TITLE}

ALTERNATE TITLES:
""" + "\n".join(f"- {a}" for a in ALTS) + f"""

THUMBNAIL: {SLUG}.thumb.jpg  (your Flow thumbnail)
PUBLISH BY: late October (Soorasamharam falls in mid-November, so it should be live before searches peak)

DESCRIPTION ({len(desc)} chars):
{desc}

TAGS ({len(tag_text)} chars, {len(TAGS)} tags):
{tag_text}

PINNED COMMENT (post it yourself, then Pin):
{pin}

END SCREEN: 1) the Thiruparankundram video  2) the Chola temples video  3) Subscribe.
RELATED VIDEO for the 3 Shorts: this video.

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 (1920x1080, about {mmss(end)}) | Thumbnail: {SLUG}.thumb.jpg
- Subtitles: {SLUG}.ta.srt (Tamil), {SLUG}.en.srt (English)
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI images + AI voice)
"""
    open(f"output/{SLUG}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
    print(f"title {len(TITLE)}, description {len(desc)}, tags {len(tag_text)} ({len(TAGS)}); length {mmss(end)}")


if __name__ == "__main__":
    main()
