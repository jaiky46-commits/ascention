"""3 Uppiliappan Shorts per SHORTS_BRIEF.md (mystery hook -> escalate -> delay -> reveal ->
emotion -> comment question -> loop) + the channel outro (CHANNEL_OUTRO.md).
Narrator = config_shorts voice (Kumar storyteller); the old man speaks in his own voice.

    .venv\\Scripts\\python tools\\up_shorts.py          (briefs)
    .\\mv.cmd --config config_shorts.json all briefs\\uppiliappan-short-N.json
    .venv\\Scripts\\python tools\\up_shorts.py upload   (youtube_upload.txt)
"""
import json
import os
import subprocess
import sys

IMG = "assets/images/"
UPD = "output/Photos of Uppiliappan/01_temple/"
G, GS, T, H, E = (UPD + "01_003_Uppiliappan_koil2.jpg", UPD + "01_004_Uppiliappan_koil3.jpg", UPD + "01_005_Uppiliappan_koil1.jpg",
                  UPD + "01_002_Pillared_hall_at_the_Oppiliappan_temple_in_Thirunageswaram.jpg", UPD + "01_001_Temple_Elephant_oppiliappan_temple.jpg")
OLD = {"voice": "ta-IN-ValluvarNeural", "rate": "-18%", "pitch": "-14Hz"}
TRAD = "கோயில் மரபு"
LINK = "[PASTE UPPILIAPPAN VIDEO LINK HERE]"
OUTRO = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
         "எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
OUTRO_CARD = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
              "எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
OUTRO_TEXT = """இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை."""


def bg(src, tag=None, **kw):
    d = {"visual": {"kind": "bg", "src": src, "darken": 0.04, "fill": True, **kw}}
    if tag:
        d["tag"] = tag
    return d


def card(text, bgsrc, scale=1.2, label=None):
    v = {"kind": "quote", "bg": bgsrc, "motion": "still", "scale": scale}
    if label:
        v["label"] = label
    return {"visual": v, "quote": {"text": text}}


def old(d):
    d.update(OLD)
    return d


SHORTS = {
    "uppiliappan-short-1": {
        "title": "இந்தக் கோயிலில் பெருமாளுக்கு உப்பே இல்லை?! 😱 உப்பிலியப்பன் ரகசியம் #Shorts",
        "thumb": (G, "உப்பே இல்லை?!", "உப்பிலியப்பன் கோவில்"),
        "hook": "இந்தக் கோயிலில் பெருமாளுக்கு உப்பே இல்லை! 😱 ஏன் தெரியுமா?",
        "pin": "உப்பு இல்லாத உணவை ஒரு நாள் முழுக்க உங்களால் சாப்பிட முடியுமா? 😄👇",
        "cues": [
            ("ஒரு பெருமாள் கோயில்… அங்கே நைவேத்யத்தில், உப்பே இல்லை!", card("உப்பே இல்லை?!", IMG + "nk_l_lamp1.jpg", 2.0)),
            ("சாதம் இருக்கிறது. குழம்பு இருக்கிறது.", bg(IMG + "nk_l_lamp3.jpg")),
            ("ஆனால்… உப்பு? இல்லை!", card("உப்பு?", IMG + "gen_candle_flame.png", 3.0)),
            ("ஏன்? அதற்குப் பின்னால் ஒரு வாக்குறுதி இருக்கிறது.", bg(G, None, bias_x=0.5, bias_y=0.2)),
            ("மார்க்கண்டேய முனிவரின் மகளை மணக்க, ஒரு வயதான மனிதர் வந்தார்.", bg(IMG + "gen_ashram_courtyard.png", TRAD)),
            ("முனிவர் சொன்னார் – என் மகளுக்கு, உப்பு கூட சரியாகப் போடத் தெரியாது!", card("உப்பு கூட போடத் தெரியாது!", IMG + "gen_ashram_courtyard.png", 1.2, "MARKANDEYA")),
            ("அவள் உப்பு இல்லாமல் சமைத்தாலும்… அதையே நான் சாப்பிடுவேன்.", old(card("அதையே நான் சாப்பிடுவேன்", IMG + "gen_open_sky_dawn.png", 1.2, "THE OLD MAN"))),
            ("அந்த முதியவர்… பெருமாளே! அன்று முதல், இங்கே உப்பு இல்லாத நைவேத்யம் என்கிறது மரபு.", bg(IMG + "nk_g_alagar_vishnu.jpg", TRAD, bias_y=0.3)),
            ("அதனால்தான் அவர் பெயர்… உப்பிலியப்பன்!", card("உப்பிலியப்பன்!", G, 1.25)),
            ("உப்பு இல்லாத உணவை உங்களால் சாப்பிட முடியுமா? கமெண்ட்டில் சொல்லுங்கள்!", card("உங்களால் முடியுமா?", T, 1.4)),
            (OUTRO, card(OUTRO_CARD, G, 0.9, "SUBSCRIBE")),
        ],
    },
    "uppiliappan-short-2": {
        "title": "வாசலில் வந்த அந்த முதியவர் யார்? 😱 கண் திறந்ததும் அதிர்ச்சி! | உப்பிலியப்பன் #Shorts",
        "thumb": (IMG + "gen_open_sky_dawn.png", "அந்த முதியவர் யார்?", "உப்பிலியப்பன் கதை"),
        "hook": "ஒரு முனிவரின் வாசலில் வந்த அந்த வயதான மனிதர்… உண்மையில் யார்? 😱",
        "pin": "நீங்கள் யூகித்தீர்களா அந்த முதியவர் யார் என்று? 👇",
        "cues": [
            ("ஒரு வயதான மனிதர்… ஒரு முனிவரின் வாசலில்.", card("அவர் யார்?", IMG + "gen_open_sky_dawn.png", 2.4)),
            ("கையில் தண்டம். மெதுவான நடை.", bg(IMG + "gen_ashram_courtyard.png", TRAD)),
            ("முனிவரே… உங்கள் மகளை நான் மணக்க விரும்புகிறேன்.", old(card("உங்கள் மகளை மணக்க விரும்புகிறேன்", IMG + "gen_open_sky_dawn.png", 1.15, "THE OLD MAN"))),
            ("மார்க்கண்டேயர் அதிர்ந்தார். என் மகளையா?", card("என் மகளையா?!", IMG + "gen_ashram_courtyard.png", 1.3)),
            ("முதியவர் போகவில்லை. முனிவர் கண்களை மூடினார்… நாராயணா…", bg(IMG + "gen_temple_bell.png", TRAD)),
            ("கண் திறந்தார்… முதியவர் இல்லை!", card("முதியவர் இல்லை!", IMG + "gen_candle_flame.png", 1.5)),
            ("அங்கே… சங்கு! சக்கரம்! ஸ்ரீமன் நாராயணன்!", bg(IMG + "nk_g_alagar_vishnu.jpg", TRAD, bias_y=0.3)),
            ("தேடிய மருமகன்… தானே வாசலுக்கு வந்திருந்தார்!", bg(IMG + "nk_g_lakshmi_narayan.jpg", TRAD, bias_y=0.3)),
            ("அந்தக் கதை நடந்த இடம்… கும்பகோணம் அருகே, உப்பிலியப்பன் கோயில்.", bg(G, None, bias_y=0.2)),
            ("நீங்கள் யூகித்தீர்களா அவர் யார் என்று? கமெண்ட்டில் சொல்லுங்கள்!", card("யூகித்தீர்களா?", GS, 1.15)),
            (OUTRO, card(OUTRO_CARD, G, 0.9, "SUBSCRIBE")),
        ],
    },
    "uppiliappan-short-3": {
        "title": "ஒரே கருவறையில் பெருமாளும் தாயாரும்… ஏன்? 🙏 உப்பிலியப்பன் கோவில் அதிசயம் #Shorts",
        "thumb": (GS, "தனி சன்னதி இல்லை!", "உப்பிலியப்பன் கோவில்"),
        "hook": "பெரும்பாலான பெருமாள் கோயில்களில் தாயாருக்குத் தனி சன்னதி. ஆனால் இங்கே… இல்லை! 🙏",
        "pin": "உங்கள் ஊர் பெருமாள் கோயிலில் தாயாருக்குத் தனி சன்னதி இருக்கிறதா? 👇",
        "cues": [
            ("இந்தக் கோயிலில் தாயாருக்கு… தனி கருவறையே இல்லை!", card("தனி கருவறை இல்லை?!", GS, 1.6)),
            ("பெரும்பாலான பெருமாள் கோயில்களில், தாயாருக்குத் தனி சன்னதி இருக்கும்.", bg(IMG + "sp_shrine_lamps.jpg", "ANOTHER VISHNU TEMPLE")),
            ("ஆனால் உப்பிலியப்பன் கோயிலில்… பூமிதேவி தாயார், பெருமாளுடன் ஒரே கருவறையில்.", bg(G, None, bias_y=0.2)),
            ("ஏன்? அதற்கு ஒரு திருமணக் கதை இருக்கிறது.", card("ஏன்?", H, 3.0)),
            ("மார்க்கண்டேயர் வளர்த்த மகள், பூமிதேவி. துளசி செடியின் அடியில் கிடைத்தவள் என்கிறது மரபு.", bg(IMG + "gen_dewdrop_macro.png", TRAD)),
            ("அவளை மணக்க, பெருமாளே ஒரு வயதான மனிதராக வந்தார்.", bg(IMG + "gen_open_sky_dawn.png", TRAD)),
            ("திருமணத்திற்குப் பிறகு, அவளுடன் இங்கேயே எழுந்தருளினார்.", bg(IMG + "nk_g_lakshmi_narayan.jpg", TRAD, bias_y=0.3)),
            ("அதனால்தான்… தனி கருவறை அல்ல. ஒரே கருவறை.", card("ஒரே கருவறை.", G, 1.4)),
            ("உங்கள் ஊர் பெருமாள் கோயிலில், தாயாருக்குத் தனி சன்னதி இருக்கிறதா? கமெண்ட்டில் சொல்லுங்கள்!", card("உங்கள் ஊரில்?", T, 1.6)),
            (OUTRO, card(OUTRO_CARD, G, 0.9, "SUBSCRIBE")),
        ],
    },
}


def write():
    for slug, sh in SHORTS.items():
        cues = []
        for i, (text, d) in enumerate(sh["cues"]):
            c = {"id": f"u{i:02d}", "text": text, **json.loads(json.dumps(d)), "pause_after": 0.15}
            cues.append(c)
        cues[-1]["pause_after"] = 1.5
        img, ttext, tkick = sh["thumb"]
        b = {"slug": slug, "title": sh["title"], "description": sh["hook"], "format": "short", "music": "none",
             "music_credit": "No music bed (voice only).",
             "source": "Uppiliappan / Oppiliappan Temple (Thiruvinnagar) tradition: Markandeya, Bhumi Devi, the old man, salt-free naivedyam; narrated as temple tradition.",
             "tags": ["உப்பிலியப்பன் கோவில்", "ஒப்பிலியப்பன்", "திருவிண்ணகர்", "உப்பு இல்லாத நைவேத்யம்", "பெருமாள்", "கும்பகோணம்",
                      "Uppiliappan Temple", "Oppiliappan", "Kumbakonam temples", "Perumal", "Shorts"],
             "photo_credits": ["Photos via Wikimedia Commons; dawn / ashram / bell / flame scenes are AI-generated art; non-temple images labelled."],
             "thumbnail": {"image": img, "text": ttext, "kicker": tkick, "bias_x": 0.5, "bias_y": 0.25},
             "cues": cues}
        json.dump(b, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(slug, len(cues), "cues")


def upload():
    for slug, sh in SHORTS.items():
        mp4 = f"output/{slug}/{slug}.mp4"
        if not os.path.exists(mp4):
            continue
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                                 capture_output=True, text=True).stdout)
        tags = ", ".join(["உப்பிலியப்பன் கோவில்", "ஒப்பிலியப்பன்", "திருவிண்ணகர்", "உப்பு இல்லாத நைவேத்யம்", "பெருமாள்", "கும்பகோணம்",
                          "புரட்டாசி", "Uppiliappan Temple", "Oppiliappan", "Kumbakonam temples", "Perumal", "Shorts"])
        txt = f"""TITLE ({len(sh['title'])} chars):
{sh['title']}

DESCRIPTION:
{sh['hook']}

▶️ முழுக் கதை – உப்பிலியப்பன் கோவில் (12 நிமிடம்):
{LINK}

{OUTRO_TEXT}

ℹ️ AI குரல்; legends are narrated as temple tradition.

#Shorts #உப்பிலியப்பன் #Uppiliappan #Oppiliappan #கும்பகோணம் #Kumbakonam #பெருமாள் #Perumal #புரட்டாசி #Puratasi #TamilTemples #DivyaDesam #Aanmeegam #TamilShorts #OmNamoNarayanaya

TAGS ({len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
{sh['pin']}
🔱 முழுக் கதை 👉 {LINK}

LINK IT: YouTube Studio -> Content -> Shorts -> this Short -> Details -> "Related video" -> the Uppiliappan video -> Save.

UPLOAD SETTINGS:
- Video: {slug}.mp4 (vertical, {d:.0f}s) | Cover: {slug}.thumb.jpg | Subtitles: {slug}.ta.srt
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
"""
        open(f"output/{slug}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
        if os.path.exists(f"output/{slug}/youtube.txt"):
            os.remove(f"output/{slug}/youtube.txt")
        print(slug, f"{d:.0f}s", len(sh["title"]))


if __name__ == "__main__":
    upload() if sys.argv[1:] == ["upload"] else write()
