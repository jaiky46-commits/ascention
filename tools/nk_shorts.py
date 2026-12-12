"""Five Nachiyar Koil Shorts (Kal Garudan), in the approved Agastiyar-Short style:
big hook card -> twist -> comment question -> 15-min video link; ~60s each, Kumar
storyteller voice from config_shorts.json, OpenCV steady motion, still cards,
HD images (phone photos auto-framed sharp). Puratasi (Sep–Oct, Perumal's month)
angle in the hashtags and in shorts 4 and 5.

    .venv\\Scripts\\python tools\\nk_shorts.py            (writes the 5 briefs)
    .\\mv.cmd --config config_shorts.json all briefs\\<slug>.json   (each)
    .venv\\Scripts\\python tools\\nk_shorts.py upload     (youtube_upload.txt for each rendered one)
"""
import json
import os
import subprocess
import sys

IMG = "assets/images/"
LINK = "[PASTE NACHIYAR KOIL 15-MIN VIDEO LINK HERE]"
TRAD, LEG, BELIEF, PUR = "TEMPLE TRADITION", "TEMPLE LEGEND", "DEVOTEES' BELIEF", "PURANIC STORY"
FEST = "FESTIVAL AT NACHIYAR KOIL"
# channel outro (CHANNEL_OUTRO.md), on every video/Short from 2026-10-01
OUTRO_SPOKEN = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
                "எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
OUTRO_TEXT = """இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை."""
HASH = ("#Shorts #புரட்டாசி #Puratasi #PurattasiMonth #Perumal #Govinda #NachiyarKoil #KalGarudan #Garuda "
        "#கும்பகோணம் #Kumbakonam #ஓம்நமோநாராயணாய #DivyaDesam #Aanmeegam #TamilShorts")
BASE_TAGS = ["நாச்சியார் கோயில்", "கல் கருடன்", "புரட்டாசி", "புரட்டாசி மாதம்", "பெருமாள்", "கருடன்",
             "Nachiyar Koil", "Kal Garudan", "Puratasi", "Purattasi Saturday", "Perumal temple", "Kumbakonam temples", "Shorts"]


def u(n, **kw):
    return {"visual": {"kind": "bg", "src": f"{IMG}kg_u_{n:02d}.jpg", "darken": 0.05, **kw}}


def w(name, **kw):
    return {"visual": {"kind": "bg", "src": f"{IMG}nk_{name}.jpg", "darken": 0.05, **kw}}


def card(text, bg, scale=1.0, label=None):
    v = {"kind": "quote", "bg": f"{IMG}{bg}.jpg", "motion": "still"}
    if scale != 1.0:
        v["scale"] = scale
    if label:
        v["label"] = label
    return {"visual": v, "quote": {"text": text}}


def T(d, tag):
    d["tag"] = tag
    return d


SHORTS = [
    {
        "slug": "nachiyar-koil-4-to-64-short",
        "title": "4 பேர் தூக்கிய கருடன் 64 பேர் ஆனது எப்படி? 😱 நாச்சியார் கோயில் கல் கருடன் #Shorts",
        "thumb": ("nk_nk4.jpg", "4 பேர்… 64 பேர்?!", "நாச்சியார் கோயில் கல் கருடன்"),
        "hook": "நான்கு பேர் தூக்கிய கல் கருடன்… வாசலுக்கு வந்தால் அறுபத்து நான்கு பேர்! 😱",
        "en": "Four men lift the stone Garuda in the sanctum… by the gate it takes sixty-four! The famous Kal Garuda Sevai of Nachiyar Koil near Kumbakonam, as devotees describe it.",
        "pin": "இது அதிசயமா, பக்தியின் சக்தியா? 🙏 உங்கள் கருத்தை கமெண்டில் சொல்லுங்கள் 👇",
        "cues": [
            ("a01", "நான்கு பேர் தூக்கிய சிலை… வாசலுக்கு வந்தால், அறுபத்து நான்கு பேர்!", card("4 பேர்… 64 பேர்?!", "nk_nk4", 1.4)),
            ("a02", "கும்பகோணம் அருகே, நாச்சியார் கோயிலின் கல் கருடன்.", T(w("g_patteeswaram", bias_y=0.3), "ILLUSTRATIVE · CHOLA GARUDA")),
            ("a03", "கருவறையிலிருந்து புறப்படும்போது, நான்கு பேர் போதும்.", T(u(13), "KAL GARUDA SEVAI")),
            ("a04", "முதல் வாசல்… எட்டு பேர்!", card("8", "kg_u_12", 5.0, "BEARERS")),
            ("a05", "அடுத்த வாசல்… பதினாறு!", card("16", "kg_u_34", 5.0, "BEARERS")),
            ("a06", "முப்பத்திரண்டு!", card("32", "kg_u_40", 5.0, "BEARERS")),
            ("a07", "அறுபத்து நான்கு!!", card("64", "nk_nk4", 5.0, "BEARERS")),
            ("a08", "திரும்பி வரும்போது, அப்படியே தலைகீழ் – மீண்டும் நான்கு பேர் என்கிறார்கள் பக்தர்கள்.", T(w("nk4", bias_x=0.5), FEST)),
            ("a09", "இது அதிசயமா, பக்தியின் சக்தியா? கமெண்ட்டில் சொல்லுங்கள்!", card("அதிசயமா? பக்தியா?", "nk_g_patteeswaram", 1.4)),
            ("a10", "முழுக் கதை, பதினைந்து நிமிட வீடியோவில். லிங்க் இங்கேயே!", w("nk13", bias_y=0.15, motion="zoom_out")),
        ],
    },
    {
        "slug": "nachiyar-koil-bride-first-short",
        "title": "மணப்பெண் முன்னே, பெருமாள் பின்னே! 💍 நாச்சியார் கோயில் பெயர் ரகசியம் #Shorts",
        "thumb": ("nk_g_lakshmi_narayan.jpg", "மணப்பெண் முன்னே!", "நாச்சியார் கோயில் ரகசியம்"),
        "hook": "உலகையே ஆளும் பெருமாள்… இங்கே மனைவிக்குப் பின்னால் நடக்கிறார்! 💍",
        "en": "The Lord who rules the universe walks behind his bride here! The temple tradition of Vanjulavalli and the sage's condition – why a Perumal temple is called Nachiyar Koil.",
        "pin": "உங்கள் வீட்டில் முதலிடம் யாருக்கு? 😄 கமெண்டில் சொல்லுங்கள் 👇",
        "cues": [
            ("b01", "உலகையே ஆளும் பெருமாள்… இங்கே மனைவிக்குப் பின்னால் நடக்கிறார்!", card("மணப்பெண் முன்னே… பெருமாள் பின்னே!", "kg_u_46", 1.2)),
            ("b02", "மேதாவி முனிவரின் மகள் வஞ்சுளவல்லி. அவள் மகாலட்சுமியின் அவதாரம் என்கிறது மரபு.", T(w("k_river", bias_x=0.6), TRAD)),
            ("b03", "அவளை மணக்க, மகாவிஷ்ணுவே ஐந்து வடிவங்களில் வந்தார்.", T(w("v_thanjavur1", bias_y=0.2), "VISHNU · CHOLA STONE, MUSEUM")),
            ("b04", "முனிவர் ஒரு நிபந்தனை வைத்தார்…", card("ஒரு நிபந்தனை…", "kg_u_54", 1.4)),
            ("b05", "எல்லாவற்றிலும் என் மகளுக்குத்தான் முதலிடம்!", card("என் மகளுக்கே முதலிடம்!", "kg_u_10", 1.3)),
            ("b06", "பெருமாள் புன்னகையுடன் சொன்னார் – அப்படியே ஆகட்டும்!", T(w("g_lakshmi_narayan", bias_y=0.3), "LAKSHMI-NARAYANA ON GARUDA · MUSEUM")),
            ("b07", "அதனால்தான் பெருமாள் கோயிலாக இருந்தும், இதன் பெயர் – நாச்சியார் கோயில்!", w("nk13", bias_y=0.1)),
            ("b08", "உங்கள் வீட்டில் முதலிடம் யாருக்கு? கமெண்ட்டில் சொல்லுங்கள்!", card("உங்கள் வீட்டில் முதலிடம் யாருக்கு?", "nk_nk2", 1.2)),
            ("b09", "முழுக் கதை, பதினைந்து நிமிட வீடியோவில். லிங்க் இங்கேயே!", w("nk12", motion="zoom_out")),
        ],
    },
    {
        "slug": "nachiyar-koil-flying-stone-short",
        "title": "பறக்க முயன்ற கல் கருடன்! 🦅 உளி வீசிய சிற்பியின் கதை | நாச்சியார் கோயில் #Shorts",
        "thumb": ("nk_g_patteeswaram.jpg", "பறக்க முயன்ற கல்!", "கல் கருடன் மரபுக் கதை"),
        "hook": "ஒரு கல் சிலை… வானத்தை நோக்கிப் பறக்க முயன்றதாம்! 🦅",
        "en": "A stone Garuda that tried to fly – the temple legend of the sculptor of Nachiyar Koil, told as locals tell it.",
        "pin": "இந்தக் கதையை நம்புகிறீர்களா? 🙏 கமெண்டில் சொல்லுங்கள் 👇",
        "cues": [
            ("c01", "ஒரு கல் சிலை… வானத்தை நோக்கிப் பறக்க முயன்றதாம்!", card("இந்தக் கல் பறக்க முயன்றதாம்!", "nk_g_patteeswaram", 1.2)),
            ("c02", "நாச்சியார் கோயிலில், ஒரு சிற்பி கருடனைக் கல்லில் வடிக்கத் தொடங்கினார்.", T(u(21), LEG)),
            ("c03", "இரவும் பகலும் உளி ஓசை. ஒவ்வொரு இறகும் உயிரோட்டமாக.", T(u(16), LEG)),
            ("c04", "கடைசியாக, சிலையின் கண்களைச் செதுக்கினார்…", T(w("g_patteeswaram", bias_y=0.2), "LEGEND · IMAGE ILLUSTRATIVE")),
            ("c05", "அந்த நொடியில்… சிறகுகள் அசைந்தன!", card("சிறகுகள் அசைந்தன!", "nk_g_belur", 1.6)),
            ("c06", "பதறிப்போன சிற்பி, உளியை வீசினார். கருடன் மீண்டும் கல்லானான்.", T(w("garuda_delhi", bias_y=0.3), "LEGEND · IMAGE ILLUSTRATIVE")),
            ("c07", "ஊர் மக்கள் சொல்கிறார்கள் – அவன் உயிர் இன்னும் அந்தக் கல்லுக்குள்தான்!", card("அவன் உயிர் இன்னும் கல்லுக்குள்!", "nk_g_patteeswaram", 1.2, "LOCALS SAY")),
            ("c08", "அதனால்தான் திருவிழாவில், அவனைத் தூக்க அறுபத்து நான்கு பேர் தேவைப்படுகிறார்கள் என்கிறார்கள்!", T(w("nk4", bias_x=0.5), FEST)),
            ("c09", "இதை நம்புகிறீர்களா? கமெண்ட்டில் சொல்லுங்கள். முழுக் கதைக்கு லிங்க் இங்கேயே!", w("nk13", bias_y=0.15, motion="zoom_out")),
            ("c10", OUTRO_SPOKEN, card("ஒவ்வொரு கோயிலும் ஒரு கதை.", "nk_nk13", 1.4, "SUBSCRIBE")),
        ],
    },
    {
        "slug": "garuda-periya-thiruvadi-short",
        "title": "அமுதம் கையில் இருந்தும் ஒரு துளியும் சுவைக்காத கருடன்! 🙏 பெரிய திருவடி | புரட்டாசி #Shorts",
        "thumb": ("nk_g_vahanam.jpg", "ஒரு துளியும் சுவைக்கவில்லை!", "கருடன் – பெரிய திருவடி"),
        "hook": "சாகா வரம் தரும் அமுதம் கையில் இருந்தும், ஒரு துளியும் சுவைக்காதவன் யார்? 🙏",
        "en": "He held the nectar of immortality yet never tasted a drop – the puranic story of Garuda, Periya Thiruvadi, Vishnu's own vehicle. This Puratasi, remember Garuda when you worship Perumal.",
        "pin": "உங்கள் ஊர் கருட சேவை எது? 🙏 கமெண்டில் சொல்லுங்கள் 👇 ஸ்ரீ கருடாய நமஹ!",
        "cues": [
            ("d01", "சாகா வரம் தரும் அமுதம் கையில் இருந்தும், ஒரு துளியும் சுவைக்காதவன் யார் தெரியுமா?", card("அமுதம் கையில்… ஒரு துளியும் இல்லை!", "nk_g_vahanam", 1.1)),
            ("d02", "அவன்தான் கருடன். காசியப முனிவருக்கும் வினதைக்கும் பிறந்த மகன்.", T(w("g_patteeswaram", bias_y=0.3), PUR)),
            ("d03", "தன் தாய் வினதையை அடிமைத்தனத்திலிருந்து மீட்க, தேவலோகத்திலிருந்து அமுதத்தையே கொண்டு வந்தான்.", T(w("garuda_delhi", bias_y=0.25), PUR)),
            ("d04", "தேவர்கள் தடுத்தும் பின்வாங்கவில்லை. ஆனால் தனக்காக ஒரு துளியும் எடுக்கவில்லை.", T(w("g_alagar_vishnu", bias_y=0.6), PUR)),
            ("d05", "அந்தத் தன்னலமற்ற மனதைக் கண்ட மகாவிஷ்ணு, எனக்கு வாகனமாக இரு என்று அருளினார்.", T(w("g_lakshmi_narayan", bias_y=0.3), PUR)),
            ("d06", "அதனால்தான் கருடனை, பெரிய திருவடி என்று அழைக்கிறார்கள்.", card("பெரிய திருவடி", "nk_g_patteeswaram", 2.0, "PERIYA THIRUVADI")),
            ("d07", "இந்தப் புரட்டாசி மாதத்தில், பெருமாளைத் தரிசிக்கும்போது, கருடனையும் வணங்க மறக்காதீர்கள்.", T(w("g_vahanam", bias_y=0.3), "ILLUSTRATIVE · A GARUDA VAHANAM")),
            ("d08", "உங்கள் ஊர் கருட சேவை பற்றி கமெண்ட்டில் சொல்லுங்கள். ஸ்ரீ கருடாய நமஹ!", card("ஸ்ரீ கருடாய நமஹ", "nk_nk4", 1.6)),
            ("d09", "நாச்சியார் கோயில் கல் கருடனின் முழுக் கதை – லிங்க் இங்கேயே!", w("nk13", bias_y=0.15, motion="zoom_out")),
        ],
    },
    {
        "slug": "nachiyar-koil-puratasi-short",
        "title": "புரட்டாசியில் தரிசிக்க வேண்டிய அதிசயக் கோயில்! 🙏 நாச்சியார் கோயில் | Puratasi Special #Shorts",
        "thumb": ("nk_nk13.jpg", "புரட்டாசி சிறப்பு!", "நாச்சியார் கோயில் – கும்பகோணம்"),
        "hook": "புரட்டாசி – பெருமாளுக்கு உகந்த மாதம். இந்த மாதம் தரிசிக்க ஒரு அதிசயக் கோயில்! 🙏",
        "en": "Puratasi is Perumal's month. A temple to visit this Puratasi: Nachiyar Koil near Kumbakonam – a Divya Desam, a raised maadakoil, the Goddess-first tradition, the Kal Garuda and the famous brass lamps.",
        "pin": "இந்தப் புரட்டாசியில் நாச்சியார் கோயில் செல்ல நினைப்பவர்கள் – \"கோவிந்தா\" 🙏👇",
        "cues": [
            ("e01", "புரட்டாசி மாதம் – பெருமாளுக்கு உகந்த மாதம். இந்த மாதம் தரிசிக்க, ஒரு அதிசயக் கோயில்!", card("புரட்டாசி சிறப்பு", "nk_nk13", 2.0, "PURATASI SPECIAL")),
            ("e02", "கும்பகோணம் அருகே, நாச்சியார் கோயில். நூற்றெட்டு திவ்ய தேசங்களில் ஒன்று.", w("nk13", bias_y=0.1)),
            ("e03", "உயர்ந்த மேடையில் கருவறை – சோழ மன்னன் கோச்செங்கணான் கட்டிய மாடக்கோயில் என்கிறது மரபு.", T(u(13), TRAD)),
            ("e04", "இங்கே தாயாருக்கே முதலிடம். அதனால்தான் இது, நாச்சியார் கோயில்.", T(u(46), TRAD)),
            ("e05", "இங்குள்ள கல் கருடனைத் தூக்க, திருவிழாவில் நான்கு பேரிலிருந்து அறுபத்து நான்கு பேர் வரை தேவைப்படுவதாகச் சொல்கிறார்கள் பக்தர்கள்.", T(w("nk4", bias_x=0.5), FEST)),
            ("e06", "திருமணத் தடை நீங்கவும், நாக தோஷம் நீங்கவும், பக்தர்கள் இங்கே வேண்டுகிறார்கள்.", T(u(3), BELIEF)),
            ("e07", "தரிசனம் முடிந்ததும், புகழ்பெற்ற நாச்சியார்கோயில் குத்துவிளக்கையும் பாருங்கள்.", T(w("l_lamp1", bias_x=0.4), "IMAGE ILLUSTRATIVE")),
            ("e08", "இந்தப் புரட்டாசியில் செல்ல நினைப்பவர்கள், கமெண்ட்டில் கோவிந்தா என்று சொல்லுங்கள்!", card("இந்தப் புரட்டாசியில்… நாச்சியார் கோயில்!", "nk_nk4", 1.2)),
            ("e09", "முழுக் கதை, பதினைந்து நிமிட வீடியோவில். லிங்க் இங்கேயே!", w("nk12", motion="zoom_out")),
        ],
    },
]


def credits(cues):
    used = {c["visual"].get("src") or c["visual"].get("bg") for c in cues}
    rows = json.load(open(IMG + "nk_credits.json", encoding="utf-8"))
    return [r for r in rows if r["file"] in used]


def brief(sh):
    cues = []
    for cid, text, d in sh["cues"]:
        c = {"id": cid, "text": text, **json.loads(json.dumps(d))}
        cues.append(c)
    img, text, kicker = sh["thumb"]
    return {
        "slug": sh["slug"], "title": sh["title"], "description": sh["hook"], "format": "short",
        "source": "Nachiyar Koil (Thirunaraiyur Nambi Temple) near Kumbakonam; legends and devotees' beliefs presented as "
                  "tradition (labelled on screen). Same sources as the 15-min Kal Garudan video.",
        "music_credit": "Original tanpura-style drone (D / Sa-Pa), synthesized for this channel with ffmpeg -- no external source.",
        "tags": BASE_TAGS,
        "photo_credits": ["Temple photos: taken at Nachiyar Koil, supplied by the channel. Other photos via Wikimedia Commons; "
                          "non-temple images are labelled on screen."]
                         + [f"{r['author']} -- {r['license']} -- {r['page']}" for r in credits(cues)],
        "thumbnail": {"image": IMG + img, "text": text, "kicker": kicker, "bias_x": 0.5, "bias_y": 0.3},
        "cues": cues,
    }


def write_briefs():
    for sh in SHORTS:
        b = brief(sh)
        with open(f"briefs/{sh['slug']}.json", "w", encoding="utf-8") as f:
            json.dump(b, f, ensure_ascii=False, indent=2)
        print(f"briefs/{sh['slug']}.json: {len(b['cues'])} cues, {sum(len(c['text'].split()) for c in b['cues'])} words")


def write_uploads(only=None):
    for sh in SHORTS:
        if only and sh["slug"] not in only:
            continue
        mp4 = f"output/{sh['slug']}/{sh['slug']}.mp4"
        if not os.path.exists(mp4):
            continue
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                                   capture_output=True, text=True).stdout)
        b = json.load(open(f"briefs/{sh['slug']}.json", encoding="utf-8"))
        photo = "\n".join("• " + p.replace(" -- ", " (", 1).replace(" -- ", "): ", 1).replace("https://", "")
                          for p in b["photo_credits"][1:])
        tags = ", ".join(b["tags"])
        txt = f"""TITLE ({len(sh['title'])} chars):
{sh['title']}

DESCRIPTION:
{sh['hook']}

▶️ நாச்சியார் கோயில் கல் கருடன் – முழு 15 நிமிட வீடியோ / Full 15-min video:
{LINK}

{OUTRO_TEXT}
🙏 புரட்டாசி மாத சிறப்பு – Puratasi special. ஓம் நமோ நாராயணாய!

{sh['en']}
Legends and devotees' beliefs are presented as tradition (labelled on screen).

ℹ️ AI குரல் (Microsoft neural TTS). 🎵 இசை: இந்தச் சேனலுக்காக உருவாக்கப்பட்ட தம்புரா பாணி ஒலி.
📷 Temple photos: taken at Nachiyar Koil, supplied by the channel. Other photos via Wikimedia Commons (licences as listed); non-temple images are labelled on screen:
{photo}

{HASH}

TAGS ({len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
{sh['pin']}
🔱 முழுக் கதை – 15 நிமிட வீடியோ 👉 {LINK}

LINK THE SHORT TO THE 15-MIN VIDEO:
1. Upload the 15-min Nachiyar Koil video first; copy its link (Share -> Copy link).
2. Paste it in the two {LINK} places above.
3. YouTube Studio -> Content -> Shorts -> this Short -> Details -> "Related video" ->
   choose the Nachiyar Koil 15-min video -> Save (puts a tappable link on the Short).

UPLOAD SETTINGS:
- Video: {sh['slug']}.mp4 (vertical, {dur:.0f}s)
- Cover: {sh['slug']}.thumb.jpg
- Subtitles: {sh['slug']}.ta.srt (Tamil)
- Language: Tamil | Audience: Not made for kids | Comments: ON
- Altered or synthetic content: YES (AI voice)
- Post one per day through Puratasi (ends mid-October) – Saturdays get the most Perumal-devotee traffic.
"""
        open(f"output/{sh['slug']}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
        print(f"{sh['slug']}: title {len(sh['title'])}, tags {len(tags)}, {dur:.0f}s")


if __name__ == "__main__":
    if sys.argv[1:2] == ["upload"]:
        write_uploads(sys.argv[2:] or None)
    else:
        write_briefs()
