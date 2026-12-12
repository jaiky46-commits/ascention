"""Upload packages for the Nathamuni long video and its two Shorts, built to the channel's upload standard
(UPLOAD_STANDARD.md, from the user's 2026-10-04 competitor reference):
  title = Tamil hook + English transliteration; description ~2,500-3,000 chars (2-line promise, story with the
  place/deity names, முக்கிய தலைப்புகள், chapters, CTA + channel outro, English keyword block, 15-20 hashtags,
  disclaimer); 25-27 tags (<=500 chars) opening "tamil temple, temples, <brand>"; a question-led pinned comment;
  end screens / related video that link the channel's videos to each other.
Chapter times come from the recorded narration (cumulative clock + the 5.2s intro bumper), as render.py builds it.

    .venv\\Scripts\\python tools\\nm_upload.py      (needs ffprobe on PATH)
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.ledger import Ledger  # noqa: E402

OUTRO = """இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை."""
LINK_SG = "[PASTE LINK: சாரங்கபாணி கோயிலின் 6 மாத ரகசிய வாசல்கள் video]"
LINK_NG = "[PASTE LINK: 1100 வருட சோழர் அதிசயம் – கும்பகோணம் நாகேஸ்வரர் கோவில் video]"
LINK_LONG = "[PASTE LINK: this Nathamuni long video, once uploaded]"
CUTS = {  # slug -> chapters (scene number -> label), key topics, script file
    "nathamuni": {
        "script": "output/nathamuni/nathamuni_tamil_script.md", "out": "output/nathamuni/youtube_upload.txt",
        "chapters": {1: "தொலைந்த 4000 பாசுரங்கள் | The Mystery", 3: "முந்தைய வீடியோவிலிருந்து | From Our Last Video",
                     4: "ஆராவமுதே… | The Song at Sarangapani", 5: "ஓராயிரத்துள் இப்பத்தும் | The Clue",
                     7: "தேடல் தொடங்குகிறது | The Search Begins", 9: "ஆழ்வார்திருநகரி | Alwarthirunagari",
                     11: "கண்ணிநுண் சிறுத்தாம்பு | The Key: 11 Hymns", 12: "உறங்காப்புளி | The Sleepless Tamarind",
                     13: "12,000 முறை | 12,000 Recitations", 15: "4000 பாசுரங்கள் | The Divya Prabandham",
                     16: "அரையர் சேவை | Arayar Sevai", 18: "வரலாறா? மரபா? | History or Tradition?",
                     19: "பயண வழி | Visit the 3 Places", 20: "நிறைவு | Closing"},
        "topics": ['"ஓராயிரத்துள் இப்பத்தும்": சாரங்கபாணியில் கிடைத்த குறிப்பு', "கண்ணிநுண் சிறுத்தாம்பு: 11 பாசுரங்கள், 12,000 முறை",
                   "உறங்காப்புளி மரம், ஆழ்வார்திருநகரி", "நாலாயிர திவ்யப் பிரபந்தம், அரையர் சேவை"],
    },
    "nathamuni-22": {
        "script": "output/nathamuni/nathamuni_22_tamil_script.md", "out": "output/nathamuni-22/youtube_upload.txt",
        "chapters": {1: "தொலைந்த 4000 பாசுரங்கள் | The Mystery",
                     4: "ஆராவமுதே… | The Song at Sarangapani", 5: "யார் இந்த நாதமுனிகள்? | Who Was He",
                     6: "ஓராயிரத்துள் இப்பத்தும் | The Clue", 8: "பாடல்கள் ஏன் தொலைந்தன? | Why Were They Lost",
                     9: "தேடல் தொடங்குகிறது | The Search Begins", 11: "ஆழ்வார்திருநகரி | Alwarthirunagari",
                     12: "நம்மாழ்வார் கதை | The Story of Nammalvar", 14: "கண்ணிநுண் சிறுத்தாம்பு | The Key: 11 Hymns",
                     15: "உறங்காப்புளி, 12,000 முறை | The Tamarind Penance",
                     18: "4000 பாசுரங்கள் | The Divya Prabandham", 19: "அரையர் சேவை | Arayar Sevai",
                     20: "ராமானுஜர் வரை | The Legacy", 21: "யோக ரகசியம் | Yoga Rahasya",
                     23: "வரலாறா? மரபா? | History or Tradition?", 24: "பயண வழி | Visit the 3 Places", 25: "நிறைவு | Closing"},
        "topics": ['"ஓராயிரத்துள் இப்பத்தும்": சாரங்கபாணியில் கிடைத்த குறிப்பு', "நம்மாழ்வார், மதுரகவி, உறங்காப்புளி",
                   "11 பாசுரங்கள், 12,000 முறை", "நாதமுனிகள் முதல் ராமானுஜர் வரை"],
    },
}
EN_KEYWORDS = ("Nathamuni, Naalayira Divya Prabandham, 4000 Divya Prabandham, Divya Prabandham story, 108 Divya Desam, "
               "Sarangapani Temple Kumbakonam, Kumbakonam temple, Aravamudhan, Alwarthirunagari, Nammalvar, Madhurakavi Alvar, "
               "Kanninun Siruthambu, Uranga Puli tamarind, Arayar Sevai, Kattumannarkoil, Lord Vishnu, Perumal temple, "
               "Tamilnadu temples, Famous temples in Tamilnadu, Tamil temple")
TAGS = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "nathamuni", "naalayira divya prabandham",
        "divya prabandham", "4000 divya prabandham", "108 divya desam", "sarangapani temple", "sarangapani temple kumbakonam",
        "kumbakonam temple", "alwarthirunagari", "nammalvar", "madhurakavi alvar", "kanninun siruthambu", "aravamudhan",
        "tamilnadu temples", "famous temples in tamilnadu", "lord vishnu", "perumal temple", "arayar sevai",
        "temple documentary tamil", "நாதமுனிகள்", "நாலாயிர திவ்ய பிரபந்தம்"]
HASHTAGS = ("#நாதமுனிகள் #Nathamuni #DivyaPrabandham #நாலாயிரதிவ்யப்பிரபந்தம் #4000Pasurams #108DivyaDesam #Sarangapani "
            "#Kumbakonam #கும்பகோணம் #Alwarthirunagari #Nammalvar #Perumal #பெருமாள் #LordVishnu #TamilnaduTemples "
            "#TamilTemple #Aanmeegam")
DISCLAIMER = ("ℹ️ இந்த வீடியோவில் வரும் தெய்வீக அனுபவங்களும் மரபுக் கதைகளும் ஸ்ரீவைஷ்ணவ சம்பிரதாயத்தின்படி சொல்லப்படுகின்றன; "
              "வரலாற்றுச் சான்றுகளாகக் கூறப்படவில்லை. Traditions are labelled on screen. AI voice (Microsoft neural TTS), "
              "AI-generated images (Google Flow). Original music.")


def probe(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def chapter_times(slug):
    """scene number -> start time in the uploaded video (bumper + cumulative narration clock)."""
    cut = CUTS[slug]
    b = json.load(open(f"briefs/{slug}.json", encoding="utf-8"))
    style = json.load(open("config_doc.json", encoding="utf-8"))["tts"].get("style")
    L = Ledger(f"work/{slug}/tts_index.json")
    script = open(cut["script"], encoding="utf-8").read().splitlines()
    first_line_of_scene, n = {}, 0
    for ln in script:
        m = re.match(r"## SCENE (\d+)", ln)
        if m:
            first_line_of_scene[int(m.group(1))] = n
        elif ln.startswith("[படம்"):
            n += 1
    t = probe(json.load(open("config_doc.json", encoding="utf-8"))["render"]["bumper"])
    starts = {}
    for i, c in enumerate(b["cues"]):
        starts[i] = t
        hit = L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": b["voice"], "rate": b["rate"],
                     "pitch": b["pitch"], "style": style})
        if not hit:
            sys.exit(f"narration for {c['id']} is not recorded yet -- run tools/story_audio.py {slug} first")
        t += hit["meta"]["duration_s"] + c.get("pause_after", 0)
    prev_video = next(starts[i] for i, c in enumerate(b["cues"]) if c["text"].startswith("நம்முடைய முந்தைய வீடியோவில்"))
    return {s: (0.0 if s == 1 else starts[first_line_of_scene[s]]) for s in cut["chapters"]}, t, prev_video


def long_package(slug):
    cut = CUTS[slug]
    times, end, prev_video = chapter_times(slug)
    title = "தொலைந்த 4000 பாசுரங்கள் மீண்டது எப்படி? 😱 நாதமுனிகள் ரகசியம் | Nathamuni Divya Prabandham Story"
    alts = ["11 பாடல்கள்… 4000 பாசுரங்கள்! நாதமுனிகளின் தேடல் | Naalayira Divya Prabandham History Tamil",
            "ஆயிரம் பாடல்களில் இது பத்து! 😱 சாரங்கபாணி கோயில் ரகசியம் | Sarangapani Temple Kumbakonam",
            "12,000 முறை ஓதிய பாசுரம்! நாதமுனிகள் கதை | Nammalvar & Nathamuni | 108 Divya Desam"]
    tag_text = ", ".join(TAGS)
    assert len(title) <= 100 and all(len(a) <= 100 for a in alts), [len(title)] + [len(a) for a in alts]
    assert len(tag_text) <= 500, len(tag_text)
    ch = "\n".join(f"{mmss(t)} {cut["chapters"][s]}" for s, t in sorted(times.items()))
    topics = "\n".join("- " + x for x in cut["topics"])
    desc = f"""4000 தமிழ்ப் பாசுரங்கள் ஒருகாலத்தில் முழுவதுமாகத் தொலைந்து போயிருந்தன! வெறும் 11 பாடல்களிலிருந்து நாலாயிர திவ்யப் பிரபந்தம் வரை… நாதமுனிகளின் தேடல் எப்படி முடிந்தது?
How were the lost 4000 Tamil hymns of the Naalayira Divya Prabandham recovered? The story of Nathamuni, from Kumbakonam to Alwarthirunagari.

கும்பகோணம் சாரங்கபாணி கோயிலில் ஒலித்த "ஆராவமுதே…" பாடலின் கடைசி வரி: "ஓராயிரத்துள் இப்பத்தும்". அதைக் கேட்ட நாதமுனிகள், மீதமுள்ள பாடல்களைத் தேடிப் புறப்பட்டார்.

அந்தத் தேடல் அவரை ஆழ்வார்திருநகரிக்கு அழைத்துச் சென்றது. அங்கே வழி: மதுரகவி ஆழ்வாரின் "கண்ணிநுண் சிறுத்தாம்பு" பதினொரு பாசுரங்களை, உறங்காப்புளி மரத்தடியில், 12,000 முறை ஓதுவது. வைணவ மரபுப்படி, நம்மாழ்வாரின் அருளால் 4000 பாசுரங்களும் மீண்டன: நாலாயிர திவ்யப் பிரபந்தம்.

பயண வழி: சாரங்கபாணி கோயில், காட்டுமன்னார்கோயில், ஆழ்வார்திருநகரி.

முக்கிய தலைப்புகள்:
{topics}

⏱️ CHAPTERS
{ch}

▶️ சாரங்கபாணி கோயிலின் 6 மாத ரகசிய வாசல்கள்: {LINK_SG}
▶️ 1100 வருட சோழர் அதிசயம், நாகேஸ்வரர் கோவில்: {LINK_NG}

👉 Subscribe செய்யுங்கள் | Like | Comment | Share

{OUTRO}

{EN_KEYWORDS}

{HASHTAGS}

{DISCLAIMER}"""
    assert len(desc) <= 3000, f"description {len(desc)} chars (standard: 2,400-3,000)"
    pin = (f"நாதமுனிகளின் இந்தப் பயணம் உங்களுக்கு வரலாறாகத் தோன்றுகிறதா, அல்லது ஒரு ஆன்மீக அற்புதமாகத் தோன்றுகிறதா? 🤔\n"
           f"உங்களுக்குப் பிடித்த ஒரு பாசுர வரியையும் கமெண்டில் எழுதுங்கள் 👇🙏\n"
           f"▶️ சாரங்கபாணி கோயிலின் 6 மாத ரகசிய வாசல்கள்: {LINK_SG}")
    txt = f"""TITLE ({len(title)} chars):
{title}

ALTERNATE TITLES:
""" + "\n".join(f"- {a}" for a in alts) + f"""

THUMBNAIL (three zones): top "தொலைந்த 4000 பாசுரங்கள் மீண்டது எப்படி?" / centre "நாதமுனிகள்" / bottom "11 பாடல்கள்… 12,000 முறை… பிறகு?"

DESCRIPTION ({len(desc)} chars):
{desc}

TAGS ({len(tag_text)} chars, {len(TAGS)} tags):
{tag_text}

PINNED COMMENT (post it yourself, then Pin):
{pin}

END SCREEN (last 20 s): 1) the Sarangapani 6-month gates video  2) the Nageswaraswamy Chola video  3) Subscribe.
CARDS: at {mmss(prev_video)} ("நம்முடைய முந்தைய வீடியோவில்"), add a card to the Sarangapani gates video.

UPLOAD SETTINGS:
- Video: {slug}.mp4 (1920x1080, about {mmss(end)}) | Thumbnail: {slug}.thumb.jpg
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
- Subtitles: {slug}.ta.srt (Tamil), {slug}.en.srt (English)
- After the Shorts are up: set this video as their "Related video".
"""
    os.makedirs(os.path.dirname(cut["out"]), exist_ok=True)
    open(cut["out"], "w", encoding="utf-8").write(txt)
    print(f"{slug}: title {len(title)}, description {len(desc)} chars, tags {len(tag_text)} chars; chapters "
          + ", ".join(mmss(t) for _, t in sorted(times.items())))


SHORTS = {
    "nathamuni-4000-short": {
        "title": "ஆயிரத்தில் பத்து! 4000 பாசுரங்கள் தொலைந்திருந்தால்? 😮 நாதமுனிகள் | 4000 Pasurams Secret #Shorts",
        "zones": 'top "ஆயிரம் பாடல்களில் இது பத்து!" / centre "4000?" / bottom "தொலைந்த பாசுரங்களின் ரகசியம்"',
        "promise": "இன்று நம்மிடம் இருக்கும் 4000 பாசுரங்கள் ஒருகாலத்தில் தொலைந்து போயிருந்தன! ஒரு பாடலின் கடைசி வரி எப்படி அவற்றைத் தேடும் பயணத்தைத் தொடங்கியது?",
        "en": "The lost 4000 Tamil hymns: one line at the Sarangapani temple, Kumbakonam, started Nathamuni's search.",
        "pin": "நீங்கள் சாரங்கபாணி கோயிலுக்குச் சென்றிருக்கிறீர்களா? 🙏 கமெண்டில் சொல்லுங்கள் 👇",
    },
    "nathamuni-11-to-4000-short": {
        "title": "11 பாசுரங்கள்… 4000 பாசுரங்களுக்கான சாவியா? 😮 நாதமுனிகள் | Nathamuni & the 4000 Hymns #Shorts",
        "zones": 'top "இது எப்படி சாத்தியம்?" / centre "11… 4000?" / bottom "நாதமுனிகளின் 12,000 முறை தேடல்"',
        "promise": "பதினொரு பாடல்கள் எப்படி 4000 பாசுரங்களுக்கான சாவியாக மாறின? மதுரகவி ஆழ்வாரின் கண்ணிநுண் சிறுத்தாம்பு, 12,000 முறை!",
        "en": "How 11 hymns became the key to 4000: Madhurakavi Alvar's Kanninun Siruthambu, recited 12,000 times (Sri Vaishnava tradition).",
        "pin": "வரலாறா? ஆன்மீக அற்புதமா? 🤔 கமெண்டில் சொல்லுங்கள் 👇",
    },
}


def shorts_packages():
    tags = ", ".join(TAGS[:18] + ["shorts", "tamil shorts"])
    assert len(tags) <= 500
    for slug, sh in SHORTS.items():
        assert len(sh["title"]) <= 100, (slug, len(sh["title"]))
        desc = f"""{sh['promise']}
{sh['en']}

▶️ முழுக் கதை (நாதமுனிகள்): {LINK_LONG}

{OUTRO}

{EN_KEYWORDS}

#Shorts {HASHTAGS}

{DISCLAIMER}"""
        txt = f"""TITLE ({len(sh['title'])} chars):
{sh['title']}

COVER (three zones): {sh['zones']}

DESCRIPTION ({len(desc)} chars):
{desc}

TAGS ({len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
{sh['pin']}
▶️ முழுக் கதை 👉 {LINK_LONG}

LINK IT: YouTube Studio -> Content -> Shorts -> this Short -> Details -> "Related video" -> the Nathamuni long video -> Save.

UPLOAD SETTINGS:
- Video: {slug}.mp4 (vertical) | Cover: {slug}.thumb.jpg | Subtitles: {slug}.ta.srt, {slug}.en.srt
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
"""
        os.makedirs(f"output/{slug}", exist_ok=True)
        open(f"output/{slug}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
        print(f"{slug}: title {len(sh['title'])}, description {len(desc)} chars")


if __name__ == "__main__":
    for slug in CUTS:
        long_package(slug)
    shorts_packages()
