"""Upload package for the five forgotten Chola temples long video, to the channel standard (UPLOAD_STANDARD.md) and
the user's plan (title scored 83/100, description, tags), without the High Court lines (user 2026-10-06).
Chapter times come from the recorded narration (cue clock + pauses + the 5.2 s intro bumper).

    .venv\\Scripts\\python tools\\c5_upload.py     -> output/chola-5-temples/youtube_upload.txt   (needs ffprobe on PATH)
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.ledger import Ledger  # noqa: E402

SLUG = "chola-5-temples"
CHAPTERS = {1: "அறிமுகம் | Intro", 2: "கைவிடப்பட்டது யார்? | Who Abandoned Them?",
            3: "கோயில் 1: நார்த்தாமலை விஜயாலய சோழீஸ்வரம் | Narthamalai",
            4: "கோயில் 2: கீழையூர் இரட்டைக் கோயில் | Keezhaiyur Twin Temples",
            5: "கோயில் 3: கொடும்பாளூர் மூவர் கோயில் | Moovar Koil",
            6: "கோயில் 4: கங்கைகொண்ட சோழபுரம் | Gangaikonda Cholapuram",
            7: "கோயில் 5: உடையாளூர் | Udayalur", 8: "நிறைவு, பயண வழி | Closing and Route"}
TITLE = "தமிழ்நாட்டின் கைவிடப்பட்ட 5 சிவன் கோயில்கள் | Chola Temple Documentary Tamil"
ALTS = ["ராஜராஜ சோழர் எங்கே உறங்குகிறார்? கைவிடப்பட்ட 5 சிவன் கோயில்கள் | Chola Temple Documentary Tamil",
        "மூன்று கோயில் கட்டினார்… இரண்டுதான் மிஞ்சியது! சோழர் மறந்த 5 கோயில்கள் | Chola Dynasty Lord Shiva"]
TAGS = ["tamil temple", "temples", "ascension the sacred journey", "lord shiva", "chola dynasty", "raja raja cholan",
        "tamil history", "temple history tamil", "famous temples in tamilnadu", "shiva temples", "tamilnadu temples",
        "chola temple documentary", "gangaikonda cholapuram", "moovar koil", "kodumbalur", "narthamalai",
        "keezhaiyur twin temple", "udayalur", "ponniyin selvan", "ancient tamil temple", "temple secrets tamil",
        "kovil varalaru", "tamil devotional", "சோழர் கோயில்கள்", "ராஜராஜ சோழன்"]
EN_KEYWORDS = ("Lord Shiva temples, Chola dynasty, Raja Raja Cholan, Rajendra Chola, Tamil history, temple history Tamil, "
               "famous temples in Tamilnadu, Tamilnadu temples, Narthamalai Vijayalaya Choleeswaram, Keezhaiyur twin temples, "
               "Paluvettaraiyar, Kodumbalur Moovar Koil, Gangaikonda Cholapuram, Ponneri Chola Gangam, Udayalur, "
               "Pallippadai, Ponniyin Selvan history, ancient Tamil temples, Chola temple documentary, Tamil temple")
HASHTAGS = ("#LordShiva #CholaDynasty #RajaRajaCholan #TamilHistory #TempleHistoryTamil #சோழர் #ராஜராஜசோழன் "
            "#GangaikondaCholapuram #MoovarKoil #Kodumbalur #Narthamalai #PonniyinSelvan #TamilnaduTemples "
            "#ShivaTemple #AncientTemples #TamilTemple")
OUTRO = """இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை."""
LINK_NG = "[PASTE LINK: 1100 வருட சோழர் அதிசயம் – கும்பகோணம் நாகேஸ்வரர் கோவில் video]"
LINK_NATH = "[PASTE LINK: நாதமுனிகள் / தொலைந்த 4000 பாசுரங்கள் video]"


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
    for ln in open(f"output/{SLUG}/chola5_tamil_script.md", encoding="utf-8").read().splitlines():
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
    return {s: (0.0 if s == 1 else starts[first[s]]) for s in CHAPTERS}, t


def main():
    times, end = chapter_times()
    ch = "\n".join(f"{mmss(t)} {CHAPTERS[s]}" for s, t in sorted(times.items()))
    tag_text = ", ".join(TAGS)
    assert len(TITLE) <= 100 and all(len(a) <= 100 for a in ALTS), [len(TITLE)] + [len(a) for a in ALTS]
    assert len(tag_text) <= 500, len(tag_text)
    desc = f"""சோழர்கள் கட்டிய, இன்று மக்கள் மறந்துவிட்ட 5 சிவன் கோயில்கள். மூன்று கருவறை கட்டிய ஒரு மன்னர், மண்ணுக்குள் போன ஒரு தலைநகரம், ராஜராஜ சோழரின் கடைசி மர்மம்.
Lord Shiva temples of the Chola dynasty that time forgot: Narthamalai, Keezhaiyur, Kodumbalur Moovar Koil, Gangaikonda Cholapuram and Udayalur.

நார்த்தாமலையின் விஜயாலய சோழீஸ்வரம்: கட்டியவர் ஒருவர், பெயர் நிலைத்தது இன்னொருவருக்கு. கீழையூரின் இரட்டைக் கோயில்கள்: பொன்னியின் செல்வனின் பழுவேட்டரையர் குடும்பம் உண்மையில் கட்டிய கோயில்கள், ராஜராஜ சோழரின் ரத்த உறவு.

கொடும்பாளூர் மூவர் கோயில்: ஒரு மன்னர், இரண்டு அரசிகள், மூன்று கருவறைகள், இன்று நிற்பது இரண்டு. கங்கைகொண்ட சோழபுரம்: கோயில் நிற்கிறது, தலைநகரம் மறைந்தது. உடையாளூர்: தோட்டத்தில் புதைந்த லிங்கமும், ஊரின் பழைய பெயரில் ஒளிந்திருக்கும் குறிப்பும்.

பயண வழி: முதல் நாள் நார்த்தாமலை, கொடும்பாளூர் (புதுக்கோட்டை பக்கம்). இரண்டாம் நாள் கீழையூர், கங்கைகொண்ட சோழபுரம், உடையாளூர் (அரியலூர், கும்பகோணம் பக்கம்).

முக்கிய தலைப்புகள்:
- விஜயாலய சோழர் மற்றும் கி.பி. 862 கல்வெட்டின் திருப்பம்
- பழுவேட்டரையர் முதல் ராஜராஜ சோழர் வரை
- மூவர் கோயிலின் மறைந்த மூன்றாவது கருவறை
- சோழ கங்கம், பள்ளிப்படை, உடையாளூர் மர்மம்

⏱️ CHAPTERS
{ch}

▶️ 1100 வருட சோழர் அதிசயம், நாகேஸ்வரர் கோவில்: {LINK_NG}
▶️ தொலைந்த 4000 பாசுரங்கள், நாதமுனிகள்: {LINK_NATH}

👉 Subscribe செய்யுங்கள் | Like | Comment | Share

{OUTRO}

{EN_KEYWORDS}

{HASHTAGS}

ℹ️ இந்த வீடியோவில் உள்ள படங்கள் AI மூலம் உருவாக்கப்பட்ட சித்தரிப்புகள்; உண்மையான கோயில்களின் தோற்றத்திலிருந்து சற்று வேறுபடலாம். Visuals are AI-generated illustrations and may differ from the actual temples. AI voice (Microsoft neural TTS); original music. Traditions and local beliefs are labelled on screen."""
    assert len(desc) <= 3000, f"description {len(desc)} chars"
    pin = ("இந்த ஐந்தில், நீங்கள் முதலில் செல்ல விரும்புவது எந்தக் கோயில்? 🤔\n"
           "உங்கள் ஊரில் இப்படி மறக்கப்பட்ட கோயில் இருந்தால், அதன் பெயரையும் எழுதுங்கள். அடுத்த வீடியோ அதுவாகவும் இருக்கலாம் 👇🙏")
    txt = f"""TITLE ({len(TITLE)} chars, your scored title 83/100):
{TITLE}

ALTERNATE TITLES (for an A/B test; run them through your scorer first):
""" + "\n".join(f"- {a}" for a in ALTS) + f"""

THUMBNAIL: {SLUG}.thumb.jpg

DESCRIPTION ({len(desc)} chars):
{desc}

TAGS ({len(tag_text)} chars, {len(TAGS)} tags):
{tag_text}

PINNED COMMENT (post it yourself, then Pin):
{pin}

END SCREEN (last 20 s): 1) the Chola Nageswaraswamy video  2) the Nathamuni video  3) Subscribe.
RELATED VIDEO for the 3 Shorts: this video (post Short 1 two days after this, then the others 2-3 days apart).

UPLOAD SETTINGS:
- Video: {SLUG}.mp4 (1920x1080, about {mmss(end)}) | Thumbnail: {SLUG}.thumb.jpg
- Subtitles: {SLUG}.ta.srt (Tamil), {SLUG}.en.srt (English)
- Language: Tamil | Audience: Not made for kids
- Altered or synthetic content: YES (realistic AI images of real places + AI voice)
"""
    open(f"output/{SLUG}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
    print(f"title {len(TITLE)}, description {len(desc)}, tags {len(tag_text)} chars ({len(TAGS)}); chapters "
          + ", ".join(mmss(t) for _, t in sorted(times.items())) + f"; length {mmss(end)}")


if __name__ == "__main__":
    main()
