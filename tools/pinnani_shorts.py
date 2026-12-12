r"""Pinnani teaser Shorts (Ep 1 Ambassador). Teasers per the channel rule: hook question -> clues ->
cliffhanger -> "linked video" CTA. They never give the answer (no mistake, no closure year, no ₹80 crore,
no Thiruvallur/Peugeot). Voice = Surya (channel_voice.json); captions from his word timings.

    .venv\Scripts\python tools\pinnani_shorts.py cover      (vertical covers, Nirma-reference style)
    .venv\Scripts\python tools\pinnani_shorts.py brief      (briefs\<slug>.json)
    .\mv.cmd --config config_pinnani_shorts.json all briefs\<slug>.json
    .venv\Scripts\python tools\make_en_srt.py --config config_pinnani_shorts.json <slug>
    .venv\Scripts\python tools\pinnani_shorts.py upload     (youtube_upload.txt)
output\<slug> is a junction to D:\Claude Project\Pinnani\ep01-ambassador\shorts\<slug>.
Needs fribidi.dll (.venv\Scripts) and ffmpeg on PATH for Tamil shaping.

Added 2026-10-22: Ep 5/6 Tesla teasers (pinnani-tesla-world-teaser-1/2 -> ep05-tesla\shorts, pinnani-tesla-india-teaser-1/2
-> ep06-tesla-india\shorts). Pass a slug prefix as 2nd arg to touch only some Shorts, e.g.
    .venv\Scripts\python tools\pinnani_shorts.py brief pinnani-tesla
Voice: the default is channel_voice.json (Surya), or the file named by env PINNANI_VOICE_FILE (same variable as
pinnani_tts.py). A Short can also carry its own "voice" dict; the Tesla Shorts use channel_voice_kani.json (ta-MY-KaniNeural)
so they match the Tesla long videos. A cue may carry "tag" (on-screen label, e.g. the flying-car "Illustration" chip) and a
cover may carry "note" (same label drawn on the cover). A Short may set "ai_note" to replace the upload-text AI footer.
Tesla rules: no founders named, no "not alone" verdict, no import-duty/policy verdict; facts only from narration_ta.txt/sources.md.
"""
import json
import os
import random
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = r"D:\Claude Project\Pinnani\ep01-ambassador"
A = EP.replace("\\", "/") + "/flow/"
N = "D:/Claude Project/Pinnani/ep02-nokia/flow/"  # Ep 2 Nokia (a path with "/" is used as given)
AC = "D:/Claude Project/Pinnani/ep03-aircel/flow/"  # Ep 3 Aircel
HM = "D:/Claude Project/Pinnani/ep04-hmt/flow/"  # Ep 4 HMT
TW = "D:/Claude Project/Pinnani/ep05-tesla/flow/"  # Ep 5 Tesla and the World
TI = "D:/Claude Project/Pinnani/ep06-tesla-india/flow/"  # Ep 6 Tesla and India
ONLY = ""  # slug prefix filter (2nd CLI arg)
VOICE = json.load(open(os.environ.get("PINNANI_VOICE_FILE", r"D:\Claude Project\Pinnani\channel_voice.json"),
                       encoding="utf-8"))
VOICE_KANI = json.load(open(r"D:\Claude Project\Pinnani\channel_voice_kani.json", encoding="utf-8"))
ILLUS = "Illustration - concept, not real footage"  # on-screen chip for any flying-car picture
W, H = 1080, 1920
YELLOW, WHITE, RED, INK = (255, 214, 30), (255, 255, 255), (214, 32, 24), (0, 0, 0)

CTA = "விடை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிற முழு வீடியோவில். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள்."
CTA_EN = "The answer is in the full video linked just below this one. Tap that link and watch it now."
OUTRO = "இது போல, ஒவ்வொரு வெற்றிக்கும் வீழ்ச்சிக்கும் பின்னால இருக்கிற கதையை தெரிஞ்சுக்க, பின்னணி சேனலை Subscribe பண்ணுங்க."
OUTRO_EN = "To know the story behind every rise and every fall like this, subscribe to Pinnani."
OUTRO_CARD = "ஒவ்வொரு வீழ்ச்சிக்கும் ஒரு பின்னணி உண்டு. சப்ஸ்கிரைப் பண்ணுங்க!"
RELATED = "Ep 1: Ambassador long video (ep01-ambassador.mp4)"


def img(src):
    return src if "/" in src else A + src


def bg(src, bias_x=0.5):
    return {"visual": {"kind": "bg", "src": img(src), "darken": 0.04, "fill": True, "bias_x": bias_x}}


def card(text, src, scale=1.2, bias_x=0.5):
    assert not re.search(r"[A-Za-z&·]", text), text  # the Tamil card font has no Latin
    return {"visual": {"kind": "quote", "bg": img(src), "motion": "still", "scale": scale, "bias_x": bias_x},
            "quote": {"text": text}}


def tag(d, text=ILLUS):
    """Put an on-screen label chip on a cue (returns the cue dict)."""
    d["tag"] = text
    return d


BR = "D:/Claude Project/Pinnani/ep08-britannia/flow/"  # Ep 8 Britannia vs Parle-G
# Ep 8 Shorts: output\<slug> is a junction to D:\Claude Project\Pinnani\ep08-britannia\shorts\<slug> (made by hand, like the others).
# Their title/description/pin/hashtags/tags are read from that folder's UPLOAD_PACK.txt (recommended title = the "* " line).
CTA8 = "விடை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிற முழு வீடியோவில். லிங்கைத் தொட்டு இப்போதே பாருங்க."
OUTRO8 = "பின்னணி சேனலை சப்ஸ்கிரைப் பண்ணுங்க."
OUTRO8_EN = "Subscribe to the Pinnani channel."
RELATED8 = "Ep 8: Britannia vs Parle-G long video (ep08-britannia.mp4)"


def pack8(slug):
    t = open(f"D:/Claude Project/Pinnani/ep08-britannia/shorts/{slug}/UPLOAD_PACK.txt", encoding="utf-8-sig").read()
    t = t.replace("\r\n", "\n")
    title = re.search(r"^\* \d+\. (.+?)\s+\[\d+ chars\]\s*$", t, re.M).group(1)
    desc = t.split("\n-----\n")[1].split("\n\nபின்னணி – ")[0].strip()
    hashtags = re.search(r"^(#Shorts .+)$", t, re.M).group(1)
    tags = t.split("(paste as one line):\n")[1].split("\n")[0].strip().split(", ")
    pin = t.split("PINNED COMMENT (post it yourself, then Pin):\n")[1].split("\n\nLINK IT")[0].strip()
    assert len(title) <= 100 and 25 <= len(tags) <= 27, slug
    return {"related": RELATED8, "title": title, "desc": desc, "hashtags": hashtags, "tags": tags, "pin": pin}


SHORTS = {
    "pinnani-ambassador-wait-teaser": {
        "title": "8 வருஷம் காத்திருந்து வாங்கிய கார்… இப்போ எங்கே?! 😱 | Ambassador #Shorts",
        "cover": {"image": "A01.jpg", "bias_x": 0.08, "y": 1010, "kicker": "அம்பாசிடர் கதை",
                  "lines": [("8 வருஷம்", "yellow", 230), ("காத்திருந்த கார்", "slash", 118), ("இப்போ எங்கே?!", "yellow", 132)]},
        "desc": ("ஒரு காலத்துல இந்த காரை வாங்க, பணம் கட்டிட்டு வருஷக்கணக்கா காத்திருந்தாங்க. கல்யாணம், ரயில் நிலையம், அரசு அலுவலகம்… "
                 "எங்க பார்த்தாலும் அதே வெள்ளை கார். போட்டியே இல்லாத ராஜா. அப்புறம் என்ன ஆச்சு? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "People once paid for this car and waited years to get it. Weddings, railway stations, government offices: the same "
                 "white car everywhere. A king with no rival. So what happened? The answer is in the linked full video (tap the link above the title)."),
        "pin": "உங்க வீட்டுல அல்லது ஊர்ல ஒரு Ambassador இருந்துச்சா? 🚗👇 அந்த ராஜாவுக்கு என்ன ஆச்சுன்னு உங்க யூகம் என்ன? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Ambassador #HindustanMotors #CaseStudyTamil #Pinnani #IndianCars",
        "tags": ["ambassador car", "ambassador car story", "hindustan ambassador", "ambassador car tamil", "king of indian roads",
                 "old car nostalgia tamil", "business case study tamil", "case study tamil", "pinnani", "அம்பாசிடர்",
                 "அம்பாசிடர் கார்", "Shorts"],
        "cues": [
            ("ஒரு காருக்காக, எட்டு வருஷம் காத்திருப்பீங்களா?",
             "Would you wait eight years for a car?", card("8 வருஷம் காத்திருப்பு?!", "A04.jpg", 1.2)),
            ("ஒரு காலத்துல, இந்தியாவுல மக்கள் அப்படி தான் இருந்தாங்க. பணம் கட்டிட்டு, வருஷக்கணக்கா காத்திருந்தாங்க.",
             "Once, in India, that is exactly what people did. They paid, and then waited for years.", bg("A04.jpg", 0.45)),
            ("சில நேரம், எட்டு வருஷம் வரைக்கும்னு சொல்லப்படுது.",
             "It is said the wait sometimes stretched to eight years.", bg("A11.jpg", 0.55)),
            ("கல்யாண மண்டபம். ரயில் நிலையம்.",
             "Wedding halls. Railway stations.", bg("A02.jpg", 0.4)),
            ("அரசு அலுவலகம். எங்க பார்த்தாலும், அதே வெள்ளை கார்.",
             "Government offices. Everywhere you looked, the same white car.", bg("A03.jpg", 0.5)),
            ("அம்பாசிடர். இந்திய ரோடுகளின் ராஜா. போட்டியே இல்லை.",
             "Ambassador. The King of Indian Roads. No rival at all.", bg("A10.jpg", 0.5)),
            ("ஆனா ஒரு நாள், இதே காருக்காக காத்திருக்க, ஒருத்தர் கூட இல்லை.",
             "But one day, there was not a single person left waiting for it.", bg("A20.jpg", 0.55)),
            ("எட்டு வருஷம் காத்திருந்த மக்கள், எங்கே போனாங்க? அந்த ராஜாவுக்கு, என்ன ஆச்சு?",
             "Where did the people who waited eight years go? What happened to that king?", bg("A01.jpg", 0.08)),
            (CTA, CTA_EN, bg("A25.jpg", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, "A17.jpg", 0.9)),
        ],
    },
    "pinnani-ambassador-tn-teaser": {
        "title": "இந்தியாவின் ராஜா கார்… கடைசி அத்தியாயம் தமிழ்நாட்டில்?! 🤯 | Ambassador #Shorts",
        "cover": {"image": "A24.jpg", "bias_x": 0.35, "y": 1060, "kicker": "அம்பாசிடர் கதை",
                  "lines": [("ராஜா கார்", "yellow", 190), ("கடைசி அத்தியாயம்", "slash", 112), ("தமிழ்நாட்டில்?!", "yellow", 128)]},
        "desc": ("ஐம்பத்தாறு வருஷம் இந்திய ரோடுகளை ஆண்ட ஒரு கார். அதோட கதை ஆரம்பிச்சது கொல்கத்தா பக்கத்துல. ஆனா அந்த கதையோட கடைசி "
                 "அத்தியாயம் நடந்தது நம்ம தமிழ்நாட்டுல. எப்படி? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "A car that ruled India's roads for 56 years. Its story began near Kolkata, but its last chapter played out in Tamil "
                 "Nadu. How? The answer is in the linked full video (tap the link above the title)."),
        "pin": "அம்பாசிடர் கதைக்கும் தமிழ்நாட்டுக்கும் என்ன சம்பந்தம்னு நினைக்கிறீங்க? 🤔👇 விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Ambassador #HindustanMotors #TamilNadu #CaseStudyTamil #Pinnani",
        "tags": ["ambassador car", "ambassador car history tamil", "hindustan motors", "hindustan ambassador", "king of indian roads",
                 "indian car history", "business case study tamil", "case study tamil", "pinnani", "அம்பாசிடர்",
                 "அம்பாசிடர் கார்", "Shorts"],
        "cues": [
            ("இந்தியாவோட ராஜா கார். அதோட கதையோட கடைசி அத்தியாயம்… நம்ம தமிழ்நாட்டுலயா?",
             "India's king of cars. And the last chapter of its story… in our own Tamil Nadu?",
             card("கடைசி அத்தியாயம் தமிழ்நாட்டில்?!", "A24.jpg", 1.1, 0.35)),
            ("ஒரு காலத்துல, இந்தியாவுல கார்னா, ஒரே ஒரு கார் தான்.",
             "Once, in India, 'car' meant just one car.", bg("A02.jpg", 0.4)),
            ("பிரதமர் போனாலும், டாக்ஸி ஓடினாலும், கல்யாண ஊர்வலம் போனாலும், அதே வெள்ளை கார். அம்பாசிடர்.",
             "Prime ministers, taxis, wedding processions: the same white car. Ambassador.", bg("A03.jpg", 0.5)),
            ("அதோட கதை ஆரம்பிச்சது, தமிழ்நாட்டுல இல்லை. ரொம்ப தூரத்துல, கொல்கத்தா பக்கத்துல, ஹூக்ளி நதிக்கரையில ஒரு பெரிய தொழிற்சாலையில.",
             "Its story did not begin in Tamil Nadu. It began far away, near Kolkata, in a huge factory on the banks of the Hooghly.",
             bg("A06.jpg", 0.35)),
            ("ஐம்பத்தாறு வருஷம், இந்திய ரோடுகளை ஆண்டது.",
             "For fifty-six years, it ruled India's roads.", bg("A10.jpg", 0.5)),
            ("ஆனா அந்த கதையோட கடைசி பக்கம் எழுதப்பட்டது, அங்க இல்லை. நம்ம தமிழ்நாட்டுல.",
             "But the last page of that story was not written there. It was written in our Tamil Nadu.", bg("A24.jpg", 0.35)),
            ("எப்படி? யாரால? அந்த ராஜா கார் கதைக்கும், தமிழ்நாட்டுக்கும், என்ன சம்பந்தம்?",
             "How? By whom? What does the king of cars have to do with Tamil Nadu?", bg("A22.jpg", 0.5)),
            (CTA, CTA_EN, bg("A25.jpg", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, "A17.jpg", 0.9)),
        ],
    },
    # ---- Ep 2 Nokia teasers: never say tax case / Microsoft / Vietnam / Salcomp / Apple / iPhone ----
    "pinnani-nokia-who-teaser": {
        "related": "Ep 2: Nokia Chennai long video (ep02-nokia.mp4)",
        "title": "20 கோடி போன்கள் செய்த தொழிற்சாலை… கொன்றது யார்?! 🕵️ | Nokia Chennai #Shorts",
        "cover": {"image": N + "N26.jpg", "bias_x": 0.62, "y": 1150, "kicker": "நோக்கியா சென்னை",
                  "lines": [("20 கோடி போன்கள்", "yellow", 150), ("செய்த தொழிற்சாலை", "slash", 112), ("கொன்றது யார்?!", "yellow", 140)]},
        "desc": ("ஸ்ரீபெரும்புதூர். ஒரு காலத்தில் உலகின் மிகப் பெரிய மொபைல் போன் தொழிற்சாலை என்று சொல்லப்பட்ட இடம். மூன்று வருஷத்தில் 20 கோடி "
                 "போன்கள். ஒரு நாள் ஒரு செய்தி: நவம்பர் 1 முதல் இங்கு உற்பத்தி இல்லை. மூன்று சந்தேக நபர்கள். குற்றவாளி யார்? "
                 "முழு வழக்கு, இணைக்கப்பட்டுள்ள வீடியோவில்.\n"
                 "Sriperumbudur: once called the world's biggest mobile-phone factory, 200 million phones in three years. Then one "
                 "message: no production from 1 November. Three suspects. Who did it? The full case file is in the linked video "
                 "(tap the link above the title)."),
        "pin": "உங்க யூகம் என்ன? இந்த தொழிற்சாலையை மூடியது யார்? 🕵️👇 மூணு சந்தேக நபர்களும், ஆதாரங்களும் இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Nokia #NokiaChennai #Sriperumbudur #CaseStudyTamil #Pinnani",
        "tags": ["nokia chennai plant", "nokia sriperumbudur", "nokia factory chennai", "nokia case study tamil", "nokia story tamil",
                 "sriperumbudur", "business case study tamil", "case study tamil", "pinnani", "நோக்கியா", "Shorts"],
        "cues": [
            ("இரண்டாயிரத்து பதினாலு. சென்னைக்கு பக்கத்துல, ஸ்ரீபெரும்புதூர்ல ஒரு பெரிய தொழிற்சாலை.",
             "2014. A huge factory at Sriperumbudur, near Chennai.", card("தொழிற்சாலையை கொன்றது யார்?!", N + "N26.jpg", 0.85, 0.62)),
            ("ஒரு காலத்துல, உலகத்துலயே பெரிய மொபைல் போன் தொழிற்சாலைன்னு இதை சொன்னாங்க.",
             "At one time, people called it the biggest mobile phone factory in the world.", bg(N + "N01.jpg", 0.5)),
            ("தொடங்கி மூணு வருஷத்துலயே, இருபது கோடிக்கும் மேல போன்கள் இங்க இருந்து வெளியே போச்சு.",
             "Within three years of opening, more than 200 million phones had left this place.", bg(N + "N11.jpg", 0.5)),
            ("எட்டாயிரத்துக்கும் மேல பேர் நேரடியா வேலை செஞ்சாங்க. அவங்கள்ல பெரும்பாலானவங்க பெண்கள்.",
             "More than 8,000 people worked here directly. Most of them were women.", bg(N + "N38.jpg", 0.5)),
            ("ஆனா ஒரு நாள், ஒரு செய்தி வந்துச்சு. நவம்பர் ஒன்னாம் தேதியில இருந்து, இங்க உற்பத்தி இல்லை.",
             "But one day, a message came. From the first of November, there will be no production here.", bg(N + "N04.jpg", 0.4)),
            ("இது ஒரு சாதாரண தொழிற்சாலை மூடல் இல்லை. இதுல மூணு சந்தேக நபர்கள் இருக்காங்க.",
             "This is not an ordinary factory closure. There are three suspects in it.", bg(N + "N27.jpg", 0.5)),
            ("இந்த தொழிற்சாலையை கொன்றது யார்? நீங்க யாரை சந்தேகப்படுறீங்க?",
             "Who killed this factory? Whom do you suspect?", bg(N + "N26.jpg", 0.62)),
            (CTA, CTA_EN, bg(N + "N35.jpg", 0.4)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, N + "N29.jpg", 0.9)),
        ],
    },
    "pinnani-nokia-now-teaser": {
        "related": "Ep 2: Nokia Chennai long video (ep02-nokia.mp4)",
        "title": "Nokia போன்கள் பிறந்த தொழிற்சாலை… இப்போ அங்கே என்ன?! 🤯 | Nokia Chennai #Shorts",
        "cover": {"image": N + "N06.jpg", "bias_x": 0.53, "y": 1150, "kicker": "நோக்கியா சென்னை",
                  "lines": [("நோக்கியா", "yellow", 200), ("தொழிற்சாலையில்", "slash", 120), ("இப்போ என்ன?!", "yellow", 150)]},
        "desc": ("ஒரு காலத்தில் மொபைல் போன் என்றாலே Nokia. அந்த போன்களில் கோடிக்கணக்கானவை நம்ம ஸ்ரீபெரும்புதூரில் தயாரானவை. 2014-ல் உற்பத்தி "
                 "நின்றது. அந்த பெரிய கட்டிடம் வருஷக்கணக்காக காலியாக நின்றது. இன்று அங்கே என்ன நடக்கிறது? விடை, இணைக்கப்பட்டுள்ள "
                 "வீடியோவின் கடைசியில்.\n"
                 "Once, 'mobile phone' meant Nokia, and many millions of them were made in Sriperumbudur. In 2014 production stopped "
                 "and the huge building stood empty for years. What happens inside it today? The answer is at the end of the linked "
                 "video (tap the link above the title)."),
        "pin": "அந்த கட்டிடத்துல இப்போ என்ன நடக்குதுன்னு நினைக்கிறீங்க? 🤔👇 உங்க முதல் Nokia போன் எது? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Nokia #NokiaChennai #Sriperumbudur #CaseStudyTamil #Pinnani",
        "tags": ["nokia chennai plant", "nokia sriperumbudur", "nokia factory now", "nokia 1100", "nokia story tamil",
                 "old nokia phone", "sriperumbudur", "case study tamil", "pinnani", "நோக்கியா", "Shorts"],
        "cues": [
            ("ஒரு காலத்துல, உலகமே கையில வச்சிருந்த போன் இங்க தான் தயாரானது. இன்னைக்கு அந்த இடத்துல என்ன இருக்கு?",
             "Once, the phone the whole world held was made right here. What is in that place today?",
             card("அந்த கட்டிடத்தில் இப்போ என்ன?!", N + "N35.jpg", 1.1, 0.4)),
            ("ஒரு காலத்துல, மொபைல் போன்னாலே அது Nokia தான்.",
             "At one time, \"mobile phone\" simply meant Nokia.", bg(N + "N06.jpg", 0.53)),
            ("அந்த போன்கள்ல கோடிக்கணக்கானது, நம்ம தமிழ்நாட்டுல, ஸ்ரீபெரும்புதூர்ல தயாரானது.",
             "Many millions of those phones were made in our Tamil Nadu, at Sriperumbudur.", bg(N + "N03.jpg", 0.5)),
            ("ஆனா இரண்டாயிரத்து பதினாலுல, அந்த தொழிற்சாலையில உற்பத்தி நின்னுடுச்சு.",
             "But in 2014, production at that factory stopped.", bg(N + "N29.jpg", 0.5)),
            ("அந்த பிரமாண்டமான கட்டிடம், வருஷக்கணக்கா காலியா நின்னுச்சு.",
             "That enormous building stood empty for years.", bg(N + "N35.jpg", 0.4)),
            ("இன்னைக்கு அந்த கட்டிடத்துக்குள்ள என்ன நடக்குது தெரியுமா? கேட்டா, நீங்க நிச்சயமா ஆச்சரியப்படுவீங்க.",
             "Do you know what happens inside that building today? When you hear it, you will surely be surprised.",
             bg(N + "N23.jpg", 0.5)),
            ("ஏன்னா, அந்த பதிலுக்கும், Nokia-வோட கதைக்கும், ஒரு நேரடி தொடர்பு இருக்கு.",
             "Because that answer has a direct link to Nokia's own story.", bg(N + "N18.jpg", 0.5)),
            (CTA, CTA_EN, bg(N + "N01.jpg", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, N + "N29.jpg", 0.9)),
        ],
    },
    # ---- Ep 3 Aircel teasers: never say Jio / debt / the merger / Maxis / the founder's exit ----
    "pinnani-aircel-signal-teaser": {
        "related": "Ep 3: Aircel long video (ep03-aircel.mp4)",
        "title": "ஒன்னரை கோடி பேர் சிம் வேலை செய்யல… ஏன்?! 😱 | Aircel #Shorts",
        "cover": {"image": AC + "T1.jpg", "bias_x": 0.35, "y": 1120, "kicker": "ஏர்செல் கதை",
                  "lines": [("ஒன்னரை கோடி பேர்", "yellow", 150), ("சிக்னல் இல்லை", "slash", 130), ("ஏன்?!", "yellow", 200)]},
        "desc": ("2018 பிப்ரவரி. தமிழ்நாட்டில் மட்டும் கிட்டத்தட்ட ஒன்னரை கோடி பேர் கையில் இருந்த சிம் கார்டுகள் வேலை செய்ய "
                 "நிறுத்தின. இந்தியா முழுக்க 8.5 கோடிக்கும் மேல் வாடிக்கையாளர்கள். சென்னையிலும் தமிழ்நாட்டிலும் நம்பர் ஒன். "
                 "வாடிக்கையாளர்கள் விட்டுப் போகவில்லை. அப்படியானால் என்ன நடந்தது? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "February 2018: the SIM cards in nearly 15 million hands in Tamil Nadu alone stopped working. More than 85 "
                 "million customers across India, number one in Chennai and Tamil Nadu, and the customers never left. So what "
                 "happened? The answer is in the linked full video (tap the link above the title)."),
        "pin": "உங்க முதல் மொபைல் நம்பர் எந்த நெட்வொர்க்ல இருந்துச்சு? 📱👇 இந்த நெட்வொர்க் ஏன் நின்னுடுச்சுன்னு உங்க யூகம் என்ன? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Aircel #TamilNadu #CaseStudyTamil #Pinnani #Telecom",
        "tags": ["aircel", "aircel tamil", "aircel shutdown", "aircel case study tamil", "aircel story tamil",
                 "tamil nadu telecom", "indian telecom history", "business case study tamil", "case study tamil",
                 "pinnani", "ஏர்செல்", "Shorts"],
        "cues": [
            ("இரண்டாயிரத்து பதினெட்டு, பிப்ரவரி. தமிழ்நாட்டுல ஒன்னரை கோடி பேர் கையில இருந்த சிம், வேலை செய்ய நிறுத்துச்சு.",
             "February 2018. In Tamil Nadu, the SIM cards in one and a half crore hands stopped working.",
             card("ஒன்னரை கோடி பேர்… சிக்னல் இல்லை?!", AC + "T1.jpg", 0.85, 0.35)),
            ("அது ஒரு சின்ன நெட்வொர்க் இல்லை.",
             "That was not a small network.", bg(AC + "C10.jpg", 0.5)),
            ("இந்தியா முழுக்க எட்டரை கோடிக்கும் மேல வாடிக்கையாளர்கள்.",
             "More than eighty-five million customers across India.", bg(AC + "C11.jpg", 0.5)),
            ("சென்னையிலும் தமிழ்நாட்டுலயும் அது நம்பர் ஒன். கடைசி நாள் வரைக்கும் நம்பர் ஒன்.",
             "In Chennai and Tamil Nadu it was number one. Number one until the very last day.", bg(AC + "C16.jpg", 0.5)),
            ("ஒரு காலத்துல சென்னை அணியோட ஜெர்சியில இருந்த பெயர் அது.",
             "Once, it was the name on the Chennai team's jersey.", bg(AC + "C15.jpg", 0.5)),
            ("ஆனா ஒரு மாசத்துல, எல்லாம் முடிஞ்சுது.",
             "But within one month, it was all over.", bg(AC + "C23.jpg", 0.5)),
            ("இங்க ஒரு விசித்திரம் இருக்கு. வாடிக்கையாளர்கள் அந்த நெட்வொர்க்கை விட்டு போகல.",
             "And here is the strange part. The customers never left that network.", bg(AC + "C02.jpg", 0.45)),
            ("மக்கள் அவ்வளவு விரும்பின ஒரு நெட்வொர்க், அப்போ ஏன் நின்னுடுச்சு?",
             "So why did a network people loved that much come to a stop?", bg(AC + "C24.jpg", 0.5)),
            (CTA, CTA_EN, bg(AC + "C03.jpg", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, AC + "C24.jpg", 0.9)),
        ],
    },
    "pinnani-aircel-rupee-teaser": {
        "related": "Ep 3: Aircel long video (ep03-aircel.mp4)",
        "title": "ஒரு ரூபாய்ல இண்டர்நெட் கொடுத்த நெட்வொர்க்… இப்போ எங்கே?! 🤯 | Aircel #Shorts",
        "cover": {"image": AC + "C18.jpg", "bias_x": 0.5, "y": 1130, "kicker": "ஏர்செல் கதை",
                  "lines": [("ஒரு ரூபாய்", "yellow", 200), ("இண்டர்நெட்", "slash", 140), ("இப்போ எங்கே?!", "yellow", 140)]},
        "desc": ("2013-ல் ஒரு நெட்வொர்க் ஒரு திட்டம் கொண்டு வந்தது: 24 ரூபாய், 100 MB, 30 நாள். அதாவது ஒரு நாளுக்கு ஏறக்குறைய "
                 "ஒரு ரூபாய். தமிழ்நாட்டில் பல லட்சம் பேர் முதல் முதலாக இண்டர்நெட்டைத் தொட்டது இப்படி. அந்தக் கணக்கு சரியாகவும் "
                 "இருந்தது. ஆனால் அந்த நெட்வொர்க் இன்று இல்லை. ஏன்? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "In 2013 one network sold 100 MB for ₹24 for 30 days — about a rupee a day — and that is how lakhs of people in "
                 "Tamil Nadu first touched the internet. The idea turned out to be exactly right. The network is gone anyway. "
                 "Why? The answer is in the linked full video (tap the link above the title)."),
        "pin": "உங்க முதல் டேட்டா பேக் எவ்வளவு ரூபாய்? 📶👇 இந்த யோசனை சரியா இருந்தும் அந்த கம்பெனி ஏன் இல்லை? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Aircel #Internet #CaseStudyTamil #Pinnani #TamilNadu",
        "tags": ["aircel", "aircel pocket internet", "aircel data pack", "aircel case study tamil", "aircel story tamil",
                 "cheap internet india", "indian telecom history", "business case study tamil", "case study tamil",
                 "pinnani", "ஏர்செல்", "Shorts"],
        "cues": [
            ("ஒரு நாளுக்கு ஒரு ரூபாய்ல இண்டர்நெட். இதை முதல்ல கொடுத்தது யாரு தெரியுமா?",
             "Internet for one rupee a day. Do you know who offered that first?",
             card("ஒரு ரூபாய்ல இண்டர்நெட்?!", AC + "C18.jpg", 1.0, 0.5)),
            ("இரண்டாயிரத்து பதிமூன்று. ஒரு நெட்வொர்க் ஒரு திட்டம் கொண்டு வந்துச்சு.",
             "The year 2013. One network brought out a plan.", bg(AC + "C19.jpg", 0.5)),
            ("இருபத்தி நாலு ரூபாய். நூறு எம்பி டேட்டா. முப்பது நாள் செல்லுபடி.",
             "Twenty-four rupees. A hundred megabytes of data. Valid for thirty days.", bg(AC + "C18.jpg", 0.5)),
            ("யாருக்கு இது? முதல் முதலா இண்டர்நெட்டை தொடுற சாதாரண மக்களுக்கு.",
             "For whom? For ordinary people touching the internet for the very first time.", bg(AC + "C10.jpg", 0.5)),
            ("தமிழ்நாட்டுல ஒரு தலைமுறை, முதல் தேடல், முதல் வீடியோ, முதல் மெசேஜ் பார்த்தது இப்படி தான்.",
             "A whole generation in Tamil Nadu had its first search, first video and first message exactly this way.",
             bg(AC + "C19.jpg", 0.4)),
            ("அதோட நிற்கல. தமிழ்நாடு உள்பட சில இடங்கள்ல, பெரிய கம்பெனிகளை விட முன்னமே நான்காம் தலைமுறை சேவையும் கொண்டு வந்தாங்க.",
             "They did not stop there. In Tamil Nadu and some other circles they brought 4G before the big players did.",
             bg(AC + "C09.jpg", 0.5)),
            ("அந்த கணக்கு சரியா இருந்துச்சு. இன்னைக்கு இந்தியா முழுக்க அதே கதை.",
             "That calculation was right. Today it is the story of the whole of India.", bg(AC + "C21.jpg", 0.5)),
            ("ஆனா அந்த நெட்வொர்க் மட்டும் இன்னைக்கு இல்லை. சரியா கணிச்சவங்க, எப்படி மறைஞ்சாங்க?",
             "But that one network is gone. How did the people who got it right disappear?", bg(AC + "C24.jpg", 0.5)),
            (CTA, CTA_EN, bg(AC + "C01.jpg", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, AC + "C24.jpg", 0.9)),
        ],
    },
    "pinnani-aircel-jersey-teaser": {
        "related": "Ep 3: Aircel long video (ep03-aircel.mp4)",
        "title": "CSK ஜெர்சியில இருந்த அந்த பெயர்… இன்னைக்கு எங்கே?! 🏏 | Aircel #Shorts",
        "cover": {"image": AC + "C15.jpg", "bias_x": 0.5, "y": 1120, "kicker": "ஏர்செல் கதை",
                  "lines": [("ஜெர்சியில இருந்த", "yellow", 140), ("அந்த பெயர்", "slash", 160), ("இன்னைக்கு எங்கே?!", "yellow", 130)]},
        "desc": ("IPL தொடங்கிய ஆரம்ப வருஷங்கள். சென்னை அணியின் ஜெர்சியில் மார்பில் இருந்த பெயர். அணியின் கேப்டன் அதன் விளம்பர "
                 "தூதுவர். அவர்கள் தொடங்கிய 'புலிகளை காப்போம்' பிரச்சாரம் நாடு முழுக்க பேசப்பட்டது. அவ்வளவு பெரிய பிராண்ட் "
                 "இன்று எங்கே? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "The early IPL years: the name across the chest of the Chennai team's jersey, with the captain as its brand "
                 "ambassador and a tiger campaign the whole country talked about. Where is that brand today? The answer is in "
                 "the linked full video (tap the link above the title)."),
        "pin": "அந்த மஞ்சள் ஜெர்சியில இருந்த பெயர் உங்களுக்கு ஞாபகம் இருக்கா? 🏏👇 அவ்வளவு பெரிய பிராண்ட் எப்படி மறைஞ்சது? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Aircel #CSK #IPL #CaseStudyTamil #Pinnani",
        "tags": ["aircel", "aircel csk", "csk jersey sponsor", "aircel case study tamil", "aircel story tamil",
                 "save our tigers", "ipl sponsor history", "business case study tamil", "case study tamil",
                 "pinnani", "ஏர்செல்", "Shorts"],
        "cues": [
            ("சென்னை அணியோட ஜெர்சியில இருந்த அந்த பெயர். இன்னைக்கு அது எங்க இருக்கு?",
             "That name on the Chennai team's jersey. Where is it today?",
             card("ஜெர்சியில இருந்த பெயர்… எங்கே?!", AC + "C15.jpg", 0.85, 0.5)),
            ("IPL தொடங்கின ஆரம்ப வருஷங்கள்.",
             "The early years of the IPL.", bg(AC + "C16.jpg", 0.5)),
            ("சென்னை அணியோட ஜெர்சியில, மார்புல இருந்த பெயர் அது.",
             "It was the name across the chest of the Chennai team's jersey.", bg(AC + "C15.jpg", 0.5)),
            ("சென்னை அணி வெல்லும்போது, அந்த பெயரும் சேர்ந்து வெல்லுது.",
             "When the Chennai team won, that name won along with it.", bg(AC + "C16.jpg", 0.45)),
            ("அணியோட கேப்டன், அந்த கம்பெனியோட விளம்பர தூதுவர்.",
             "The team's captain was that company's brand ambassador.", bg(AC + "C11.jpg", 0.5)),
            ("அவங்க தொடங்கின புலிகளை காப்போம் பிரச்சாரம், நாடு முழுக்க பேசப்பட்டுச்சு.",
             "The Save Our Tigers campaign they started was talked about across the country.", bg(AC + "C17.jpg", 0.5)),
            ("அப்போ அது அசைக்க முடியாத ஒரு பிராண்ட். தமிழ்நாட்டுல நம்ம ஊர் கம்பெனி.",
             "Back then it was an unshakeable brand. In Tamil Nadu, it was our own company.", bg(AC + "C10.jpg", 0.5)),
            ("இன்னைக்கு அந்த பெயர் எங்கயும் இல்லை. அவ்வளவு பெரிய பிராண்ட், எப்படி மறைஞ்சது?",
             "Today that name is nowhere. How did a brand that big disappear?", bg(AC + "C03.jpg", 0.5)),
            (CTA, CTA_EN, bg(AC + "C24.jpg", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, AC + "C24.jpg", 0.9)),
        ],
    },
    # ---- Ep 4 HMT teasers: never say Titan / Hosur / TIDCO / quartz / the 350 engineers ----
    "pinnani-hmt-running-teaser": {
        "related": "Ep 4: HMT long video (ep04-hmt.mp4)",
        "title": "இந்த கடிகாரம் இன்னும் ஓடுது… கம்பெனி மட்டும் இல்ல?! ⌚ | HMT #Shorts",
        "cover": {"image": HM + "T1.jpg", "bias_x": 0.3, "y": 1120, "kicker": "எச் எம் டி கதை",
                  "lines": [("இன்னும் ஓடுது", "yellow", 175), ("கம்பெனி மட்டும்", "slash", 125), ("இல்ல?!", "yellow", 200)]},
        "desc": ("உங்க வீட்டுல ஒரு பழைய ஸ்டீல் டப்பா இருக்கா? அதுக்குள்ள அப்பா அல்லது தாத்தா வச்சிருந்த கைக்கடிகாரம்? பேட்டரி "
                 "இல்லை, கையால சுத்தி விடணும். இப்போ சுத்தி விட்டா, பெரும்பாலும் அது இன்னும் ஓடும். ஆனா அதை செஞ்ச கம்பெனி "
                 "இன்னைக்கு இல்லை. ஒரு காலத்துல இந்தியாவுல விற்ற 100 கடிகாரத்துல 90 அவங்களோடது. எப்படி இது நடந்துச்சு? "
                 "விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "Find your father's old hand-wound watch, give it a few turns, and it will probably still run after forty "
                 "years. The company that made it is gone. It once sold ninety of every hundred watches in India. How did "
                 "that happen? The answer is in the linked full video (tap the link above the title)."),
        "pin": "உங்க வீட்டுல ஒரு HMT கடிகாரம் இன்னும் இருக்கா? ⌚👇 சுத்தி விட்டு பாருங்க, ஓடுதா? பொருள் உயிரோட இருக்கும்போது கம்பெனி எப்படி மறைஞ்சது? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #HMT #HMTWatch #CaseStudyTamil #Pinnani #Nostalgia",
        "tags": ["hmt", "hmt watch", "hmt janata", "hmt case study tamil", "hmt story tamil", "old watch nostalgia tamil",
                 "indian watch history", "business case study tamil", "case study tamil", "pinnani", "எச்எம்டி", "Shorts"],
        "cues": [
            ("உங்க வீட்டுல இருக்கிற அந்த பழைய கடிகாரம், இன்னும் ஓடுது. ஆனா அதை செஞ்ச கம்பெனி இல்லை.",
             "That old watch in your house still runs. But the company that made it does not exist.",
             card("இன்னும் ஓடுது… கம்பெனி இல்ல?!", HM + "T1.jpg", 0.85, 0.3)),
            ("வட்டமான டயல். ஸ்டீல் பெல்ட். பேட்டரி இல்லை. தினமும் கையால சுத்தி விடணும்.",
             "A round dial. A steel strap. No battery. You wind it by hand every day.", bg(HM + "H01.jpg", 0.5)),
            ("இப்போ அதை எடுத்து கொஞ்சம் சுத்தி விடுங்க. நாற்பது, ஐம்பது வருஷம் கழிச்சும் அது ஓடும்.",
             "Take it out and wind it. Even after forty or fifty years, it will run.", bg(HM + "H02.jpg", 0.5)),
            ("ஒரு காலத்துல, இந்தியாவுல விற்ற நூறு கடிகாரத்துல தொண்ணூறு, இந்த ஒரே கம்பெனியோடது.",
             "Once, ninety of every hundred watches sold in India came from this one company.", bg(HM + "H15.jpg", 0.5)),
            ("விளம்பரத்துல தங்களை என்ன சொன்னாங்க தெரியுமா? தேசத்தின் நேரக்காப்பாளர்கள்.",
             "Do you know what they called themselves in their advertising? Timekeepers to the nation.",
             bg(HM + "H14.jpg", 0.5)),
            ("தன் வாழ்நாள்ல பதினொன்னரை கோடிக்கும் மேல கடிகாரங்கள அது செஞ்சது.",
             "Across its life it made more than a hundred and fifteen million watches.", bg(HM + "H13.jpg", 0.5)),
            ("ஆனா இரண்டாயிரத்து பதினாறுல, அந்த கம்பெனி மூடப்பட்டுச்சு.",
             "But in 2016, that company was shut down.", bg(HM + "H03.jpg", 0.45)),
            ("பொருள் இன்னும் உயிரோட இருக்கு. கம்பெனி மட்டும் இல்லை. இது எப்படி நடந்தது?",
             "The product is still alive. Only the company is gone. How did that happen?", bg(HM + "H24.jpg", 0.5)),
            (CTA, CTA_EN, bg(HM + "H02.jpg", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, HM + "H01.jpg", 0.9)),
        ],
    },
    "pinnani-hmt-wait-teaser": {
        "related": "Ep 4: HMT long video (ep04-hmt.mp4)",
        "title": "கடிகாரம் வாங்க மாசக்கணக்கா காத்திருந்த காலம்… இப்போ?! 😱 | HMT #Shorts",
        "cover": {"image": HM + "H13.jpg", "bias_x": 0.5, "y": 1100, "kicker": "எச் எம் டி கதை",
                  "lines": [("பணம் கட்டி", "yellow", 185), ("மாசம் காத்திருப்பு", "slash", 120), ("ஒரு கடிகாரத்துக்கு?!", "yellow", 120)]},
        "desc": ("ஒரு காலத்துல இந்தியாவுல ஒரு கைக்கடிகாரம் வாங்க, பணம் முன்னமே கட்டி, பேரை பட்டியல்ல எழுதி வச்சு, "
                 "மாசக்கணக்கா காத்திருக்கணும். வெளிநாட்டு பிராண்டுகள் உள்ள வர முடியாது. உச்சத்துல ஒரு வருஷத்துல கிட்டத்தட்ட "
                 "70 லட்சம் கடிகாரங்கள். அவ்வளவு கேள்வி இருந்த கம்பெனி எப்படி மூடப்பட்டது? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "There was a time in India when you paid for a wristwatch in advance, had your name written in a ledger, and "
                 "waited months. Foreign brands were not allowed in. At its peak the company made about seven million watches "
                 "a year. So how did it close? The answer is in the linked full video (tap the link above the title)."),
        "pin": "ஒரு கடிகாரத்துக்கு மாசக்கணக்கா காத்திருப்பீங்களா? ⌚👇 உங்க வீட்டுல யாராவது இப்படி காத்திருந்து வாங்கினாங்களா? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #HMT #HMTWatch #CaseStudyTamil #Pinnani #IndianHistory",
        "tags": ["hmt", "hmt watch", "hmt waiting list", "hmt case study tamil", "hmt story tamil", "old india nostalgia",
                 "indian watch history", "business case study tamil", "case study tamil", "pinnani", "எச்எம்டி", "Shorts"],
        "cues": [
            ("ஒரு கடிகாரம் வாங்க, மாசக்கணக்கா காத்திருப்பீங்களா?",
             "Would you wait months just to buy a watch?",
             card("ஒரு கடிகாரத்துக்கு மாசம் காத்திருப்பு?!", HM + "H13.jpg", 0.8, 0.5)),
            ("ஒரு காலத்துல இந்தியாவுல அப்படி தான் இருந்துச்சு.",
             "Once, that is exactly how it was in India.", bg(HM + "H13.jpg", 0.5)),
            ("பணம் முன்னமே கட்டணும். பேரை பட்டியல்ல எழுதி வைக்கணும். அப்புறம் காத்திருக்கணும்.",
             "You paid in advance. Your name went into a ledger. Then you waited.", bg(HM + "H05.jpg", 0.5)),
            ("ஏன்னா வெளிநாட்டு பிராண்டுகள் இந்திய சந்தைக்கு வர முடியாது. போட்டியே இல்லை.",
             "Because foreign brands could not enter the Indian market. There was no competition.",
             bg(HM + "H15.jpg", 0.5)),
            ("உச்சத்துல ஒரு வருஷத்துல கிட்டத்தட்ட எழுபது லட்சம் கடிகாரங்கள்.",
             "At its peak, nearly seven million watches a year.", bg(HM + "H14.jpg", 0.5)),
            ("இந்தியாவுல இருந்த மற்ற எல்லா போட்டியாளர்களும் சேர்ந்து செஞ்சதை விட அதிகம்.",
             "More than every other maker in India put together.", bg(HM + "H07.jpg", 0.5)),
            ("எட்டாயிரம் பேர் வேலை செஞ்சாங்க. அஞ்சு தொழிற்சாலைகள்.",
             "Eight thousand people worked there. Five factories.", bg(HM + "H14.jpg", 0.45)),
            ("அவ்வளவு கேள்வி இருந்த ஒரு கம்பெனி, அப்புறம் எப்படி மூடப்பட்டுச்சு?",
             "A company in that much demand — how was it shut down later?", bg(HM + "H03.jpg", 0.45)),
            (CTA, CTA_EN, bg(HM + "H23.jpg", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, HM + "H01.jpg", 0.9)),
        ],
    },
    "pinnani-hmt-40km-teaser": {
        "related": "Ep 4: HMT long video (ep04-hmt.mp4)",
        "title": "ராஜாவுக்கு 40 கிலோமீட்டர் பக்கத்துல ஒரு புது கம்பெனி… என்ன ஆச்சு?! 🤯 | HMT #Shorts",
        "cover": {"image": HM + "H18.jpg", "bias_x": 0.5, "y": 1130, "kicker": "எச் எம் டி கதை",
                  "lines": [("நாற்பது கிலோமீட்டர்", "yellow", 135), ("பக்கத்துல", "slash", 170), ("ஒரு போட்டியாளர்?!", "yellow", 130)]},
        "desc": ("இந்திய கடிகார சந்தையை 90 சதவீதம் ஆண்ட ராஜா பெங்களூரில் இருந்தார். அவரை எதிர்க்க வந்த ஒரு புது கம்பெனி, "
                 "வெறும் 40 கிலோமீட்டர் தூரத்தில், இருபதாயிரம் பேர் வாழ்ந்த ஒரு சின்ன தமிழ்நாடு டவுனில் தொழிற்சாலை "
                 "கட்டியது. உற்பத்தி தொடங்கி இரண்டு வருஷத்தில் பத்து லட்சாவது கடிகாரம். அந்த கம்பெனி எது? ராஜாவுக்கு என்ன "
                 "ஆச்சு? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "The king of India's watch market, with about 90% share, sat in Bengaluru. A new challenger built its factory "
                 "just 40 km away, in a Tamil Nadu town of twenty thousand people — and hit its millionth watch within two "
                 "years of starting production. Which company, and what became of the king? The answer is in the linked full "
                 "video (tap the link above the title)."),
        "pin": "ஒரு சின்ன தமிழ்நாடு டவுன்ல இருந்து, இந்திய சந்தையை ஆண்ட ராஜாவை வீழ்த்த முடியுமா? 🤔👇 அந்த கம்பெனி எதுன்னு உங்க யூகம் என்ன? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #HMT #TamilNadu #CaseStudyTamil #Pinnani #BusinessStory",
        "tags": ["hmt", "hmt watch", "hmt case study tamil", "hmt story tamil", "tamil nadu industry",
                 "indian watch history", "business competition story", "business case study tamil", "case study tamil",
                 "pinnani", "எச்எம்டி", "Shorts"],
        "cues": [
            ("இந்திய கடிகார சந்தையை ஆண்ட ராஜாவுக்கு, வெறும் நாற்பது கிலோமீட்டர் பக்கத்துல ஒரு போட்டியாளர் கடை விரிச்சா?",
             "What if a rival opened shop just forty kilometres from the king of India's watch market?",
             card("நாற்பது கிலோமீட்டர் பக்கத்துல ஒரு போட்டியாளர்?!", HM + "H18.jpg", 0.78, 0.5)),
            ("ஒரு காலத்துல, இந்திய கடிகார சந்தையில தொண்ணூறு சதவீதம் ஒரே கம்பெனி கையில.",
             "Once, one company held about ninety percent of India's watch market.", bg(HM + "H15.jpg", 0.5)),
            ("அந்த கம்பெனி இருந்தது பெங்களூர்ல.",
             "That company was in Bengaluru.", bg(HM + "H07.jpg", 0.5)),
            ("எண்பதுகள்ல, ஒரு புது கம்பெனி களத்துல இறங்குது.",
             "In the eighties, a new company entered the field.", bg(HM + "H18.jpg", 0.5)),
            ("அவங்க தொழிற்சாலைக்கு தேர்ந்தெடுத்த இடம், ஒரு சின்ன தமிழ்நாடு டவுன். அப்போ அங்க வெறும் இருபதாயிரம் பேர்.",
             "They chose a small Tamil Nadu town for their factory. Back then it had just twenty thousand people.",
             bg(HM + "H18.jpg", 0.4)),
            ("அந்த இடம், ராஜாவுக்கு வெறும் நாற்பது கிலோமீட்டர் தூரம்.",
             "That place was only forty kilometres from the king.", bg(HM + "H19.jpg", 0.5)),
            ("அவங்க அனுபவம் உள்ள தொழிலாளர்களை தேடல. பக்கத்து கிராமத்து பிள்ளைகளுக்கு வருஷக்கணக்கா பயிற்சி கொடுத்தாங்க.",
             "They did not look for experienced workers. They trained village teenagers for years.",
             bg(HM + "H19.jpg", 0.45)),
            ("உற்பத்தி தொடங்கி வெறும் இரண்டு வருஷத்துல, பத்து லட்சாவது கடிகாரம். அந்த கம்பெனி எது? ராஜாவுக்கு என்ன ஆச்சு?",
             "Within two years of starting, their millionth watch. Which company was it, and what became of the king?",
             bg(HM + "H20.jpg", 0.5)),
            (CTA, CTA_EN, bg(HM + "H03.jpg", 0.45)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, HM + "H01.jpg", 0.9)),
        ],
    },
    # ---- Ep 5 Tesla and the World teasers: never name the founders, never say Musk joined later / "not alone" ----
    "pinnani-tesla-world-teaser-1": {
        "related": "Ep 5: Tesla and the World long video (ep05-tesla.mp4)",
        "voice": VOICE_KANI,
        "title": "டெஸ்லாவை உண்மையில் உருவாக்கியது யார்?! 🚗 | Tesla #Shorts",
        "cover": {"image": TW + "C03.png", "bias_x": 0.47, "y": 1010, "kicker": "டெஸ்லா கதை",
                  "lines": [("டெஸ்லாவை", "yellow", 200), ("உருவாக்கியது", "slash", 125), ("யார்?!", "yellow", 240)]},
        "desc": ("இன்று உலகமே பேசும் டெஸ்லா. அதன் பின்னால் இருக்கும் எலான் மஸ்க்கின் பயணம் இணையத்தில் தொடங்கியது: ஜிப்டூ, பேபால், பிறகு "
                 "ஸ்பேஸ்எக்ஸ். அதே காலத்தில் டெஸ்லா என்ற கார் நிறுவனமும் உருவானது. ஆனால் அதை உருவாக்கியது உண்மையில் யார்? விடை, "
                 "இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "Everyone talks about Tesla today. Elon Musk's path began on the internet (Zip2, PayPal), then SpaceX, and in the same "
                 "years a car company called Tesla appeared. But who really created it? The answer is in the linked full video "
                 "(tap the link above the title)."),
        "pin": "டெஸ்லாவை உருவாக்கியது யார்னு உங்க யூகம் என்ன? 🚗👇 விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Tesla #ElonMusk #CaseStudyTamil #Pinnani #SpaceX",
        "tags": ["tesla", "tesla tamil", "tesla story tamil", "who founded tesla", "elon musk story tamil", "elon musk tamil",
                 "zip2 elon musk", "elon musk paypal", "tesla case study tamil", "business case study tamil",
                 "case study tamil", "pinnani", "டெஸ்லா", "எலான் மஸ்க்", "Shorts"],
        "cues": [
            ("இன்று உலகமே பேசும் டெஸ்லா. அதை உருவாக்கியது யார்?",
             "The whole world talks about Tesla today. Who created it?",
             card("டெஸ்லாவை உருவாக்கியது யார்?!", TW + "C03.png", 1.0, 0.47)),
            ("ஆயிரத்து தொள்ளாயிரத்து எழுபத்தொன்றில், தென்னாப்பிரிக்காவில் எலான் மஸ்க் பிறந்தார். கணினிகள் மேல் ஆர்வம்.",
             "In 1971, Elon Musk was born in South Africa, curious about computers.", bg(TW + "C05.png", 0.5)),
            ("அவரது முதல் பெரிய முயற்சி கார் இல்லை. இணையம்.",
             "His first big venture was not a car. It was the internet.", bg(TW + "C07.png", 0.5)),
            ("அந்த நிறுவனம் விற்கப்பட்டது. பிறகு பேபால். ஈபே அதை வாங்கியது.",
             "That company was sold. Then PayPal. eBay bought it.", bg(TW + "C14.png", 0.5)),
            ("அடுத்து அவர் தேர்ந்தெடுத்தது? விண்வெளி. இரண்டாயிரத்து இரண்டில், ஸ்பேஸ்எக்ஸ்.",
             "What did he pick next? Space. In 2002, SpaceX.", bg(TW + "C11.png", 0.5)),
            ("அதே காலத்தில், உலகின் கார் தொழிலையே மாற்ற முயன்ற இன்னொரு நிறுவனம். பெயர் டெஸ்லா.",
             "In the same years, another company was trying to change the world's car industry. Its name: Tesla.",
             bg(TW + "C15.png", 0.5)),
            ("இரண்டாயிரத்து மூன்றில், டெஸ்லா தொடங்கியது.",
             "Tesla began in 2003.", bg(TW + "C16.png", 0.5)),
            ("டெஸ்லாவை தொடங்கியது எலான் மஸ்க்தானா? அல்லது வேறு யாராவதா?",
             "Did Elon Musk start Tesla? Or was it someone else?", bg(TW + "C04.png", 0.5)),
            (CTA, CTA_EN, bg(TW + "C24.png", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, TW + "C24.png", 0.9)),
        ],
    },
    "pinnani-tesla-world-teaser-2": {
        "related": "Ep 5: Tesla and the World long video (ep05-tesla.mp4)",
        "voice": VOICE_KANI,
        "ai_note": ("AI குரல்; AI-generated illustrations (Google Flow), not real footage. The flying-car pictures are concept "
                    "illustrations only, not proven technology."),
        "title": "கார் பறக்குமா? டெஸ்லாவின் புதிய கனவு… உண்மையா?! 🚗 | Tesla #Shorts",
        "cover": {"image": TW + "C01.png", "bias_x": 0.56, "y": 1010, "kicker": "டெஸ்லா கதை",
                  "note": ILLUS,
                  "lines": [("கார் பறக்குமா?!", "yellow", 200), ("டெஸ்லாவின் கனவு", "slash", 115), ("உண்மையா?!", "yellow", 190)]},
        "desc": ("இன்று கார்கள் சாலையில் ஓடுகின்றன. நாளை வானிலும் பறந்தால்? டெஸ்லாவின் புதிய ரோட்ஸ்டர் தொடர்பான காட்சிகளில் "
                 "ராக்கெட்டுகளை நினைவுபடுத்தும் தொழில்நுட்பம், மின்னல் வேகம், பறக்கும் கார் கற்பனை. இது உண்மையாகுமா, வெறும் மேடைக் "
                 "காட்சியா? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில். (பறக்கும் கார் படங்கள் கருத்துரு விளக்கப் படங்கள் மட்டுமே.)\n"
                 "Cars drive on roads today; what if they flew? Tesla's recent Roadster visuals hint at rocket-inspired tech, huge "
                 "speed and a flying-car idea. Is it real, or just a stage show? The answer is in the linked full video (tap the "
                 "link above the title). The flying-car pictures are concept illustrations, not real footage."),
        "pin": "பறக்கும் கார் வருமா? உங்க கணிப்பு என்ன? 🚗👇 விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Tesla #FlyingCar #TeslaRoadster #CaseStudyTamil #Pinnani",
        "tags": ["tesla", "tesla tamil", "tesla roadster", "tesla flying car", "flying car tamil", "elon musk tamil",
                 "tesla story tamil", "tesla case study tamil", "business case study tamil", "case study tamil",
                 "pinnani", "டெஸ்லா", "பறக்கும் கார்", "Shorts"],
        "cues": [
            ("ஒரு கார் பறக்க முடியுமா?",
             "Can a car fly?", tag(card("கார் பறக்க முடியுமா?!", TW + "C01.png", 1.0, 0.5))),
            ("இன்று நாம் சாலைகளில் கார்கள் ஓடுவதைப் பார்க்கிறோம். நாளை அவை வானிலும் பறந்தால்?",
             "Today we see cars running on roads. What if tomorrow they flew in the sky too?", tag(bg(TW + "C01.png", 0.5))),
            ("டெஸ்லாவின் புதிய ரோட்ஸ்டர் தொடர்பான காட்சிகளில், ராக்கெட்டுகளை நினைவுபடுத்தும் தொழில்நுட்பம். மின்னல் வேகம்.",
             "In the recent Tesla Roadster visuals: technology that recalls space rockets. Lightning speed.",
             tag(bg(TW + "C02.png", 0.5), "Illustration - not real footage")),
            ("ஒரு மேடை. ஒரு அறிமுகம். அந்தக் காட்சிகள் நம்மை ஆச்சரியப்பட வைக்கின்றன.",
             "A stage. A reveal. Those scenes make us wonder.", bg(TW + "C03.png", 0.5)),
            ("ஆனால் இது உண்மையாகுமா? அல்லது வெறும் மேடைக் காட்சியா?",
             "But will this become real? Or is it just a stage show?", bg(TW + "C16.png", 0.5)),
            ("இரண்டாயிரத்து எட்டில், நிதி நெருக்கடி. கார் தயாரிப்பிலும் சிக்கல்.",
             "In 2008, a financial crisis, and trouble making cars.",
             bg(TW + "C17.png", 0.5)),
            ("அந்த நிறுவனம் இவ்வளவு தூரம் எப்படி வந்தது? இந்த பறக்கும் கனவு நிஜமாகுமா?",
             "How did that company come this far? Will this flying dream come true?", bg(TW + "C04.png", 0.5)),
            (CTA, CTA_EN, bg(TW + "C24.png", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, TW + "C24.png", 0.9)),
        ],
    },
    # ---- Ep 6 Tesla India teasers: never give the verdict (no duty / local-manufacturing / policy reason as THE answer) ----
    "pinnani-tesla-india-teaser-1": {
        "related": "Ep 6: Tesla and India long video (ep06-tesla-india.mp4)",
        "voice": VOICE_KANI,
        "title": "டெஸ்லா இந்தியாவுக்கு வர இவ்வளவு லேட் ஏன்?! 🚗 | Tesla India #Shorts",
        "cover": {"image": TI + "C01.png", "bias_x": 0.45, "y": 1010, "kicker": "டெஸ்லா இந்தியா",
                  "lines": [("டெஸ்லா இந்தியா", "yellow", 165), ("இவ்வளவு லேட்", "slash", 150), ("ஏன்?!", "yellow", 240)]},
        "desc": ("அமெரிக்கா, சீனா, ஜெர்மனி, இங்கிலாந்து: எல்லா இடத்திலும் டெஸ்லா. ஆனால் உலகின் மிகப்பெரிய கார் சந்தைகளில் ஒன்றான "
                 "இந்தியாவுக்கு வர ஏன் இவ்வளவு ஆண்டுகள் ஆனது? 2025-ல் மும்பையில் முதல் ஷோரூம். அதற்கு முன் என்ன தடை? "
                 "விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "USA, China, Germany, UK: Tesla was everywhere. So why did it take so long to enter India, one of the world's biggest "
                 "car markets? The first Mumbai showroom opened in 2025. What held it back? The answer is in the linked full video "
                 "(tap the link above the title)."),
        "pin": "இந்தியாவுக்கு டெஸ்லா வர ஏன் இவ்வளவு லேட்னு நினைக்கிறீங்க? 🤔👇 விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Tesla #TeslaIndia #CaseStudyTamil #Pinnani #ElectricCars",
        "tags": ["tesla india", "tesla india tamil", "tesla india launch", "tesla mumbai showroom", "tesla model y india",
                 "tesla case study tamil", "elon musk india", "ev india tamil", "business case study tamil",
                 "case study tamil", "pinnani", "டெஸ்லா", "Shorts"],
        "cues": [
            ("அமெரிக்கா. சீனா. ஜெர்மனி. இங்கிலாந்து. எல்லா இடத்திலும் டெஸ்லா. இந்தியாவில்?",
             "USA. China. Germany. UK. Tesla everywhere. And India?",
             card("இந்தியாவுக்கு இவ்வளவு லேட் ஏன்?!", TI + "C01.png", 0.9, 0.45)),
            ("இந்தியா, உலகின் மிகப்பெரிய கார் சந்தைகளில் ஒன்று.",
             "India is one of the biggest car markets in the world.", bg(TI + "C03.png", 0.5)),
            ("கார் வாங்க விரும்பும் கோடிக்கணக்கான மக்கள்.",
             "Crores of people who want to buy a car.", bg(TI + "C27.png", 0.5)),
            ("வேகமாக வளரும் மின்சார வாகனச் சந்தை. இளம் தலைமுறை.",
             "A fast-growing EV market. A young generation.", bg(TI + "C05.png", 0.5)),
            ("இவ்வளவு வாய்ப்பிருந்தும், மஸ்க் இந்தியாவை உடனே தேர்ந்தெடுக்கவில்லை.",
             "Despite such an opportunity, Musk did not choose India right away.", bg(TI + "C15.png", 0.5)),
            ("டெஸ்லா இந்தியாவைப் புறக்கணிக்கவில்லை. ஆனால் அந்தப் பயணம் பல ஆண்டுகள் எடுத்தது.",
             "Tesla did not ignore India. But the journey took many years.", bg(TI + "C19.png", 0.5)),
            ("இரண்டாயிரத்து இருபத்தைந்தில், மும்பையில் முதல் ஷோரூம். மாடல் ஒய் அறிமுகம்.",
             "In 2025, the first showroom in Mumbai. The Model Y launched.", bg(TI + "C25.png", 0.5)),
            ("அதுவரை தடையாக இருந்தது எது? வரியா? அரசின் கொள்கைகளா? அல்லது டெஸ்லாவின் வணிகக் கணக்கா?",
             "What stood in the way until then? Tax? Government policy? Or Tesla's own business sums?", bg(TI + "C30.png", 0.5)),
            (CTA, CTA_EN, bg(TI + "C28.png", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, TI + "C28.png", 0.9)),
        ],
    },
    "pinnani-tesla-india-teaser-2": {
        "related": "Ep 6: Tesla and India long video (ep06-tesla-india.mp4)",
        "voice": VOICE_KANI,
        "title": "இந்தியாவில் கார் வாங்கும்போது முதலில் பார்ப்பது என்ன?! 💰 | Tesla India #Shorts",
        "cover": {"image": TI + "C07.png", "bias_x": 0.55, "y": 1010, "kicker": "டெஸ்லா இந்தியா",
                  "lines": [("கார் வாங்கும்போது", "yellow", 135), ("முதலில் பார்ப்பது", "slash", 120), ("என்ன?!", "yellow", 260)]},
        "desc": ("இந்தியாவில் கார் வாங்கும்போது பலர் முதலில் கவனிப்பது ஒன்று. அதற்குப் பிறகு மைலேஜ், பராமரிப்பு, உதிரிப்பாகங்கள், "
                 "சார்ஜிங். டெஸ்லாவின் ஆரம்ப வளர்ச்சியோ விலை அதிகமான சொகுசு மின்சாரக் கார்களைச் சுற்றியே இருந்தது. இந்தியாவுக்கு வர "
                 "இவ்வளவு ஆண்டுகள் ஆனதற்கு யார் காரணம்? விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\n"
                 "What do most Indians check first when buying a car? Then mileage, upkeep, spare parts, charging. Tesla's early "
                 "growth centred on expensive luxury EVs. Who is behind the long wait for India? The answer is in the linked full "
                 "video (tap the link above the title)."),
        "pin": "நீங்க கார் வாங்கும்போது முதல்ல என்ன பார்ப்பீங்க? 💰👇 டெஸ்லா லேட்டுக்கு யார் காரணம்? விடை இணைக்கப்பட்ட வீடியோவில்.",
        "hashtags": "#Shorts #Tesla #TeslaIndia #CaseStudyTamil #Pinnani #IndianCars",
        "tags": ["tesla india", "tesla india tamil", "tesla india price", "tesla india why late", "tesla model y india",
                 "tesla case study tamil", "ev india tamil", "tata motors ev", "business case study tamil",
                 "case study tamil", "pinnani", "டெஸ்லா", "Shorts"],
        "cues": [
            ("இந்தியாவில் கார் வாங்கும்போது, முதலில் எதைப் பார்ப்பீர்கள்?",
             "When you buy a car in India, what do you check first?",
             card("முதலில் பார்ப்பது என்ன?!", TI + "C07.png", 1.0, 0.55)),
            ("இந்தியாவில் பலர் முதலில் கவனிப்பது ஒன்று. அதற்குப் பிறகுதான் மற்றவை.",
             "Many people in India check one thing first. Everything else comes after.", bg(TI + "C07.png", 0.55)),
            ("மைலேஜ். பராமரிப்புச் செலவு. உதிரிப்பாகங்களின் விலை. சார்ஜிங் வசதி.",
             "Mileage. Upkeep cost. Price of spare parts. Charging facilities.", bg(TI + "C08.png", 0.55)),
            ("டெஸ்லாவின் ஆரம்ப வளர்ச்சி, விலை அதிகமான சொகுசு மின்சாரக் கார்களைச் சுற்றியே இருந்தது.",
             "Tesla's early growth centred on expensive luxury electric cars.", bg(TI + "C06.png", 0.5)),
            ("எலான் மஸ்க் இந்தியா பற்றி அவ்வப்போது பேசினார். பேச்சுவார்த்தைகளும் கருத்து வேறுபாடுகளும் ஆண்டுக்கணக்கில் நீடித்தன.",
             "Elon Musk spoke about India from time to time. Talks and disagreements dragged on for years.",
             bg(TI + "C11.png", 0.5)),
            ("இதற்கிடையில், டாடா மோட்டார்ஸ் போன்ற நிறுவனங்கள், இந்திய விலை வரம்பில் மின்சாரக் கார்களை அறிமுகப்படுத்தின.",
             "Meanwhile, companies like Tata Motors launched electric cars at Indian price points.", bg(TI + "C28.png", 0.5)),
            ("இந்த தாமதம் யாருடையது? இந்திய அரசின் கொள்கைகளா? டெஸ்லாவின் வணிகக் கணக்கா?",
             "Whose delay was this? India's policies? Or Tesla's business sums?", bg(TI + "C17.png", 0.5)),
            (CTA, CTA_EN, bg(TI + "C25.png", 0.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, TI + "C28.png", 0.9)),
        ],
    },
    # ---- Ep 8 Britannia teasers: never reveal the answer; CTA = "linked video" only ----
    "pinnani-britannia-packet": {
        **pack8("pinnani-britannia-packet"),
        "cover": {"image": BR + "T1.jpg", "bias_x": 0.5, "y": 1060, "kicker": "பிஸ்கட் கதை",
                  "lines": [("அஞ்சு ரூபா", "yellow", 170), ("ஏமாற்றமா", "slash", 150), ("?!", "yellow", 240)]},
        "cues": [
            ("அஞ்சு ரூபா பாக்கெட்டை இன்னைக்கு எடுத்துப் பாருங்க.",
             "Pick up a five-rupee packet today and look at it.",
             card("அஞ்சு ரூபா ஏமாற்றமா?!", BR + "T1.jpg", 0.85, 0.5)),
            ("விலை அதேதான். ஆனா உள்ள இருக்கிறது அதே இல்ல.",
             "The price is the same. But what is inside is not the same.", bg(BR + "B01.jpg", 0.5)),
            ("பார்லே நிர்வாகி ஒருத்தர், இரண்டாயிரத்துப் பதினெட்டுல பத்திரிகைக்குச் சொன்னார். விலையை ஏத்த மாட்டோம், பாக்கெட்டுல பிஸ்கட் எண்ணிக்கையைக் குறைப்போம்னு.",
             "In 2018 a Parle executive told the press: we will not raise the price, we will cut the number of biscuits in the packet.",
             bg(BR + "B16.jpg", 0.5)),
            ("சில இணையத் தகவல்கள், அஞ்சு ரூபா பாக்கெட் நூறு கிராமிலிருந்து ஐம்பத்தைந்து கிராம் வரை இறங்கியிருக்கலாம்னு சொல்லுது. இது உறுதி இல்ல, எங்க மதிப்பீடு மட்டும்.",
             "Some online accounts say the five-rupee packet may have dropped from a hundred grams to fifty-five. That is not confirmed, only our estimate.",
             bg(BR + "B30.jpg", 0.5)),
            ("அதே நிர்வாகி இன்னொண்ணும் சொன்னார்: இரண்டு ரூபாய் பாக்கெட்டுல ஒரு பிஸ்கட்டைக் குறைச்சாலே, விற்பனை முப்பது முதல் ஐம்பது சதவீதம் வரை பாதிக்கலாம்னு.",
             "The same executive said one more thing: cutting even one biscuit from a two-rupee packet could hit sales by thirty to fifty percent.",
             bg(BR + "B32.jpg", 0.5)),
            ("விலை அப்படியே இருக்கு, எடை மட்டும் குறையுது.",
             "The price stays, only the weight goes down.", bg(BR + "B31.jpg", 0.5)),
            ("ஒரு நிறுவனம் ஏன் இந்த ஒரே விலையை மட்டும் இவ்வளவு இறுக்கிப் பிடிக்குது?",
             "Why does a company hold on to this one price so tightly?", bg(BR + "B29.jpg", 0.5)),
            (CTA8, CTA_EN, bg(BR + "B37.jpg", 0.5)),
            (OUTRO8, OUTRO8_EN, card(OUTRO_CARD, BR + "B36.jpg", 0.9)),
        ],
    },
    "pinnani-britannia-rupees": {
        **pack8("pinnani-britannia-rupees"),
        "cover": {"image": BR + "T2.jpg", "bias_x": 0.5, "y": 1060, "kicker": "பிஸ்கட் கதை",
                  "lines": [("பார்லே-ஜி", "yellow", 190), ("தோத்ததா", "slash", 170), ("?!", "yellow", 240)]},
        "cues": [
            ("இந்தியாவுலயே அதிகம் தெரிஞ்ச பிஸ்கட் எது? பார்லே-ஜி. சந்தேகமே இல்ல.",
             "Which is the best-known biscuit in India? Parle-G. No doubt about it.",
             card("பார்லே-ஜி தோத்ததா?!", BR + "T2.jpg", 0.85, 0.5)),
            ("ஆனா நிறுவனங்களோட வருமானத்தைப் பாருங்க.",
             "But look at the companies' revenue.", bg(BR + "B26.jpg", 0.5)),
            ("இரண்டாயிரத்து இருபத்தைந்து நிதியாண்டுல, பிரிட்டானியா வருமானம் பார்லேவை விட அதிகம். இது நிறுவனங்கள் தாக்கல் செஞ்ச கணக்கு, பத்திரிகைகள்ல வந்தது.",
             "In financial year 2025, Britannia's revenue is higher than Parle's. These are the companies' filed accounts, reported in the press.",
             bg(BR + "B14.jpg", 0.5)),
            ("பார்லே உலகத்துலயே அதிகம் விற்கற பிஸ்கட் பிராண்டுன்னு, இரண்டாயிரத்துப் பதினொன்னுல நீல்சன் சொன்னதா சொல்லப்படுது.",
             "Parle-G is said to have been named the world's best-selling biscuit brand by Nielsen in 2011.",
             bg(BR + "B17.jpg", 0.5)),
            ("ஆனா இதுல ஒரு முரண் இருக்கு. ஒரு பக்கம் எல்லாருக்கும் தெரிஞ்ச பேரு.",
             "But there is a contradiction here. On one side, the name everyone knows.", bg(BR + "B11.jpg", 0.5)),
            ("இன்னொரு பக்கம் அதிகமா கல்லாவுல விழற ரூபாய்.",
             "On the other side, the rupees that fall most into the till.", bg(BR + "B09.jpg", 0.5)),
            ("எங்க கருத்துப்படி, ரெண்டு நிறுவனமும் விக்கறது அதே கோதுமையும் சர்க்கரையும்தான். அப்புறம் ரெண்டும் எப்படிச் சாத்தியம்?",
             "In our view, both companies sell the same wheat and sugar. So how are both possible?",
             bg(BR + "B12.jpg", 0.5)),
            ("பிரிட்டானியாவுக்கு இருக்கிற அந்த ஒண்ணு, பார்லேவுக்கு இல்லையா?",
             "Does Parle lack that one thing Britannia has?", bg(BR + "B07.jpg", 0.5)),
            (CTA8, CTA_EN, bg(BR + "B20.jpg", 0.5)),
            (OUTRO8, OUTRO8_EN, card(OUTRO_CARD, BR + "B03.jpg", 0.9)),
        ],
    },
    "pinnani-britannia-counter": {
        **pack8("pinnani-britannia-counter"),
        "cover": {"image": BR + "B04.jpg", "bias_x": 0.5, "y": 1060, "kicker": "பிஸ்கட் கதை",
                  "lines": [("கடைக்காரர்", "yellow", 170), ("பார்ப்பது", "slash", 160), ("?!", "yellow", 240)]},
        "cues": [
            ("ஒரு உதாரணத்துக்கு, தமிழ்நாட்டுல ஒரு சின்ன டவுன் கடை.",
             "For example, a small-town shop in Tamil Nadu.",
             card("கடைக்காரர் பார்ப்பது?!", BR + "B04.jpg", 0.85, 0.5)),
            ("காலையில கடைக்காரர் பிஸ்கட் பாக்கெட்டை அடுக்கறார்.",
             "In the morning the shopkeeper arranges the biscuit packets.", bg(BR + "B05.jpg", 0.5)),
            ("பிராண்ட் பேரை வெச்சு இல்ல. வேற ஒண்ணை வெச்சு.",
             "Not by brand name. By something else.", bg(BR + "B06.jpg", 0.5)),
            ("அவர் கண்ணுக்கு ஒரு பக்கம் வெறும் பாக்கெட்டுகள் தெரியுது. இன்னொரு பக்கம் வரிசையா வேற வேற அளவுல பாக்கெட்டுகள்.",
             "To his eyes, one side is just packets. The other side is rows of packets in different sizes.",
             bg(BR + "B07.jpg", 0.5)),
            ("ஒரு நிறுவனத்தோட பாக்கெட் அங்க ஒரே ஒரு இடத்துல மட்டும் நிக்குது. இன்னொரு நிறுவனத்தோடது, பல இடத்துல நிக்குது.",
             "One company's packet stands in only one spot there. Another company's stands in many spots.",
             bg(BR + "B24.jpg", 0.5)),
            ("கல்லாவுல விழற ரூபாய் கணக்கு, இந்த அடுக்குல இருந்து தொடங்குதா?",
             "Does the count of rupees in the till begin from this shelf?", bg(BR + "B09.jpg", 0.5)),
            ("இது ஒரு உதாரணம்தான், குறிப்பிட்ட கடை இல்ல. நீங்க அவர் இடத்துல நின்னா, எதை முதல்ல கவனிப்பீங்க? அந்த அடுக்கை அவர் எப்படிப் பிரிக்கிறார்?",
             "This is only an example, not a particular shop. If you stood in his place, what would you notice first? How does he split that shelf?",
             bg(BR + "B23.jpg", 0.5)),
            (CTA8, CTA_EN, bg(BR + "B39.jpg", 0.5)),
            (OUTRO8, OUTRO8_EN, card(OUTRO_CARD, BR + "B08.jpg", 0.9)),
        ],
    },
    "pinnani-britannia-kolkata": {
        **pack8("pinnani-britannia-kolkata"),
        "cover": {"image": BR + "B13.jpg", "bias_x": 0.5, "y": 1060, "kicker": "பிஸ்கட் கதை",
                  "lines": [("ரூபாய்", "yellow", 170), ("இருநூற்று", "slash", 150), ("தொண்ணூற்றைந்து?!", "yellow", 130)]},
        "cues": [
            ("கல்கத்தா. ஆயிரத்து எண்ணூற்று தொண்ணூற்றிரண்டு.",
             "Calcutta. Eighteen ninety-two.",
             card("ரூபாய் இருநூற்று தொண்ணூற்றைந்து?!", BR + "B13.jpg", 0.85, 0.5)),
            ("ஒரு வீட்டுல ஒரு சின்ன பிஸ்கட் தொழில். பிரிட்டிஷ் வியாபாரிகள் தொடங்கினதா சொல்லப்படுது, பிறகு குப்தா சகோதரர்கள் அதை வாங்கினாங்க.",
             "A small biscuit business in a house. It is said to have been started by British traders, and then the Gupta brothers bought it.",
             bg(BR + "B14.jpg", 0.5)),
            ("தொடக்க முதலீடு, வெறும் இருநூற்று தொண்ணூற்றைந்து ரூபாய்னு சொல்லப்படுது.",
             "The starting investment is said to be just two hundred and ninety-five rupees.", bg(BR + "B09.jpg", 0.5)),
            ("இன்னைக்கு அந்தப் பெயர்ல ஆயிரக்கணக்கான கோடி ரூபாய் வருமானம். ஒரு வீட்டுத் தொழில், இன்னைக்கு நாடு முழுக்க கடைகள்ல.",
             "Today that name earns thousands of crores of rupees. A house business, now in shops across the country.",
             bg(BR + "B39.jpg", 0.5)),
            ("ஆயிரத்துத் தொள்ளாயிரத்துப் பதினெட்டுல அது ஒரு கம்பெனியா பதிவானது.",
             "In 1918 it was registered as a company.", bg(BR + "B16.jpg", 0.5)),
            ("ஆயிரத்துத் தொள்ளாயிரத்து இருபத்துநாலுல மும்பையில தொழிற்சாலை. ஆயிரத்துத் தொள்ளாயிரத்து எழுபத்தொன்பதுல இப்போ இருக்கிற பெயர்.",
             "In 1924, a factory in Mumbai. In 1979, the name it carries today.", bg(BR + "B15.jpg", 0.5)),
            ("ஆனா இந்தக் கதையில ஒரு விஷயம், பலருக்கும் புரியாமலே இருக்கு.",
             "But in this story there is one thing many people still do not understand.", bg(BR + "B04.jpg", 0.5)),
            ("அந்த சின்ன வீட்டுல இருந்து, இவ்வளவு தூரம் இந்த நிறுவனத்தைக் கொண்டு வந்தது எது?",
             "What carried this company from that small house all this way?", bg(BR + "B28.jpg", 0.5)),
            (CTA8, CTA_EN, bg(BR + "B38.jpg", 0.5)),
            (OUTRO8, OUTRO8_EN, card(OUTRO_CARD, BR + "B47.jpg", 0.9)),
        ],
    },
}



# ---- Ep 9 TV era (Doordarshan / BPL / Onida) teasers: never reveal the answer; CTA = "linked video" only ----
TV = "D:/Claude Project/Pinnani/ep09-tv-era/flow/"
RELATED9 = "Ep 9: Doordarshan / BPL / Onida TV-era long video (ep09-tv-era.mp4)"


def pack9(slug):
    t = open(f"D:/Claude Project/Pinnani/ep09-tv-era/shorts/{slug}/UPLOAD_PACK.txt", encoding="utf-8-sig").read()
    t = t.replace("\r\n", "\n")
    title = re.search(r"^\* \d+\. (.+?)\s+\[\d+ chars\]\s*$", t, re.M).group(1)
    desc_all = t.split("\n-----\n")[1].strip()
    lines = desc_all.split("\n")
    hashtags = lines[-1].strip()
    assert hashtags.startswith("#Pinnani"), slug
    desc = "\n".join(lines[:-1]).strip()
    tags = t.split("(comma separated, paste as is):\n")[1].split("\n")[0].strip().split(",")
    pin = t.split("PINNED COMMENT (question, post right after upload and pin):\n")[1].split("\n\n")[0].strip()
    assert len(title) <= 100 and 25 <= len(tags) <= 27, slug
    return {"related": RELATED9, "title": title, "desc": desc, "hashtags": "#Shorts " + hashtags, "tags": tags, "pin": pin}


def paras9(slug):
    t = open(f"D:/Claude Project/Pinnani/ep09-tv-era/shorts/{slug}/narration_ta.txt", encoding="utf-8-sig").read()
    return [p.strip().lstrip("!").replace("\n", " ") for p in t.replace("\r\n", "\n").split("\n\n")
            if p.strip() and not p.strip().startswith("#")]


def cues9(slug, spec):
    ps = paras9(slug)
    out = []
    for idx, en, vis in spec:
        text = " ".join(ps[i] for i in idx)
        out.append((text, en, vis))
    assert sorted(i for idx, _, _ in spec for i in idx) == list(range(len(ps))), slug  # every line voiced once
    return out


SHORTS.update({
    "pinnani-tv-street": {
        **pack9("pinnani-tv-street"),
        "cover": {"image": TV + "S1.jpg", "bias_x": 0.5, "y": 1060, "kicker": "டிவி கதை",
                  "lines": [("தெருவே ஒரே", "yellow", 170), ("வீட்டுல", "slash", 190), ("?!", "yellow", 240)]},
        "cues": cues9("pinnani-tv-street", [
            ([0], "Sunday morning. The whole street is silent. But outside just one house, a hundred pairs of slippers!",
             card("தெருவே ஒரே வீட்டுல?!", TV + "S1.jpg", 1.2, 0.5)),
            ([1, 2], "Why? Inside the hall, forty people sit on the floor, staring at one wooden-shuttered box.", bg(TV + "C02.jpg", 0.5)),
            ([3], "The father of that house saved for years and went to the shop. The shopkeeper showed three names. BPL. Onida. Videocon.", bg(TV + "C05.jpg", 0.5)),
            ([4], "The father said: \"If this box comes to our house, our boys will see the whole world.\"", bg(TV + "C04.jpg", 0.5)),
            ([5], "That day the antenna went up on the roof. When the signal dropped, a boy would run up.", bg(TV + "C06.jpg", 0.5)),
            ([6, 7, 8], "The mother brings water for everyone. Neighbours, old men, children, all on one floor. That one box did not bring together just one family. It held a whole street together! In those days, having a TV was a pride.", bg(TV + "C07.jpg", 0.5)),
            ([9, 10, 11], "But here is a strange thing! By one count, in nineteen eighty-seven India had only nine million TVs. By ninety-four, forty-seven million. In just seven years, five times!", bg(TV + "C11.jpg", 0.5)),
            ([12, 13], "December ninety-five. One brand sold forty-five thousand TVs in a single month. Look for that name in a TV shop today.", bg(TV + "C21.jpg", 0.5)),
            ([14, 15, 16], "What made people buy those TVs was not the TV companies' talent. It was something else. What? And when it vanished, what happened to those brands? There is one year, ninety-one. After it, change came to that hall, one by one.", bg(TV + "C28.jpg", 0.5)),
            ([17], CTA_EN, bg(TV + "C30.jpg", 0.5)),
            ([18], OUTRO8_EN, card(OUTRO_CARD, TV + "C29.jpg", 1.2, 0.9)),
        ]),
    },
    "pinnani-tv-devil": {
        **pack9("pinnani-tv-devil"),
        "cover": {"image": TV + "S2.jpg", "bias_x": 0.5, "y": 1060, "kicker": "டிவி கதை",
                  "lines": [("பிசாசு", "yellow", 210), ("விளம்பரமா", "slash", 150), ("?!", "yellow", 240)]},
        "cues": cues9("pinnani-tv-devil", [
            ([0, 1, 2], "A green devil in a TV ad! With horns, grinning! Would any company do this? Onida did.",
             card("பிசாசு விளம்பரமா?!", TV + "S2.jpg", 1.2, 0.5)),
            ([3, 4, 5], "In those days other brands all spoke the same way. \"So many watts, so many circuits.\" Onida's line was different. \"Neighbour's Envy, Owner's Pride!\" The neighbour envious. You proud.", bg(TV + "C13.jpg", 0.5)),
            ([6], "Imagine. A family saves for years and buys a TV. The father says, smiling: \"Let the neighbour see!\" This is only an example, but that is the feeling the line touched.", bg(TV + "C15.jpg", 0.5)),
            ([7, 8, 9, 10], "But what did the agency's research reportedly say? Nearly half of people disliked the devil! Even so, they kept it. That is a big risk in business. But that risk put them in another place.", bg(TV + "C16.jpg", 0.5)),
            ([11, 12], "By a former CEO's account, Onida's share in eighty-one was five to six percent. In ninety-five, nineteen, twenty percent! An ad half the people disliked, so how did it sell so many TVs?", bg(TV + "C17.jpg", 0.5)),
            ([13, 14], "But the story does not end here. Years went by. One day the devil retired. Then a \"God\" came! Then the devil came back!", bg(TV + "C25.jpg", 0.5)),
            ([15], "Why does a brand change its own face? What did it do to them?", bg(TV + "C24.jpg", 0.5)),
            ([16], CTA_EN, bg(TV + "C29.jpg", 0.5)),
            ([17], OUTRO8_EN, card(OUTRO_CARD, TV + "C30.jpg", 1.2, 0.9)),
        ]),
    },
    "pinnani-bpl-palakkad": {
        **pack9("pinnani-bpl-palakkad"),
        "cover": {"image": TV + "S3.jpg", "bias_x": 0.5, "y": 1060, "kicker": "டிவி கதை",
                  "lines": [("2,500 கோடி", "yellow", 170), ("எங்கே", "slash", 190), ("?!", "yellow", 240)]},
        "cues": cues9("pinnani-bpl-palakkad", [
            ([0, 1, 2], "Palakkad, Kerala. A small factory. What it made was not TVs! Meters for the army. Medical equipment! The man who started it, T. P. G. Nambiar.",
             card("2,500 கோடி எங்கே?!", TV + "S3.jpg", 1.2, 0.5)),
            ([3, 4], "The name that came from there later filled India's halls. BPL! In the eighties it is said to have partnered with Japan's Sanyo. Factories in Palakkad and Bengaluru. Not just TVs, video players too!", bg(TV + "C18.jpg", 0.5)),
            ([5], "For example, a father says in the shop: \"I want BPL only!\"", bg(TV + "C05.jpg", 0.5)),
            ([6, 7, 8], "December ninety-five. In a single month, forty-five thousand sets! Videocon thirty-six thousand. Onida twenty-nine thousand. BPL on top! At that time all three companies had the same belief. This run will not stop!", bg(TV + "C21.jpg", 0.5)),
            ([9], "The group's revenue, by one account, went up to twenty-five hundred crore rupees!", bg(TV + "C23.jpg", 0.5)),
            ([10, 11, 12], "But the listed BPL company's sales in the twenty twenty-three to twenty twenty-four financial year were about seventy-two crore! This is not the old group's full account. But it shows how much the scale has changed.", bg(TV + "C27.jpg", 0.5)),
            ([13, 14], "How did that number one brand end up here? The Palakkad brand faced two big turns over the next fifteen years. One came from outside. The other from within.", bg(TV + "C26.jpg", 0.5)),
            ([15, 16], "Two years matter in this story. Ninety-one. Two thousand five. What happened in those two years?", bg(TV + "C28.jpg", 0.5)),
            ([17], CTA_EN, bg(TV + "C29.jpg", 0.5)),
            ([18], OUTRO8_EN, card(OUTRO_CARD, TV + "C30.jpg", 1.2, 0.9)),
        ]),
    },
})


# ---------- cover (reference: Mr.Tamilan "Nirma" thumbnail: emotional face, stacked yellow/white-on-red
# headline on black brush strokes, red "?") ----------

def font(size):
    f = ImageFont.truetype(os.path.join(ROOT, "fonts", "BalooThambi2-Variable.ttf"), size,
                           layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_name("ExtraBold")
    return f


def fit(text, max_w, size):
    while size > 50 and font(size).getbbox(text, stroke_width=8)[2] > max_w:
        size -= 4
    return font(size)


def brush(im, box, rng):
    """A rough black brush stroke behind a headline line: jagged ends, a slight tilt, soft edges."""
    x0, y0, x1, y1 = box
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    pts = []
    for i in range(13):  # top edge, left to right
        pts.append((x0 + (x1 - x0) * i / 12, y0 + rng.uniform(-10, 8) - (x1 - x0) * i / 12 * 0.02))
    for j in range(7):  # ragged right end
        pts.append((x1 + rng.uniform(0, 34), y0 + (y1 - y0) * j / 6))
    for i in range(12, -1, -1):  # bottom edge, right to left
        pts.append((x0 + (x1 - x0) * i / 12, y1 + rng.uniform(-8, 10) - (x1 - x0) * i / 12 * 0.02))
    for j in range(6, -1, -1):  # ragged left end
        pts.append((x0 - rng.uniform(0, 34), y0 + (y1 - y0) * j / 6))
    d.polygon(pts, fill=225)
    m = m.filter(ImageFilter.GaussianBlur(3))
    im.paste((8, 8, 8), (0, 0), m)


def make_cover(slug, c, out):
    src = Image.open(img(c["image"])).convert("RGB")
    s = H / src.height
    src = src.resize((round(src.width * s), H), Image.LANCZOS)
    x = round((src.width - W) * c["bias_x"])
    im = src.crop((x, 0, x + W, H))
    im = ImageEnhance.Color(im).enhance(1.35)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Brightness(im).enhance(1.06)
    shade = Image.new("L", (W, H), 0)  # darken the lower half under the headline
    sd = ImageDraw.Draw(shade)
    for yy in range(H):
        sd.line([(0, yy), (W, yy)], fill=int(max(0.0, (yy - H * 0.45) / (H * 0.55)) * 170))
    im = Image.composite(Image.new("RGB", (W, H), INK), im, shade)
    d = ImageDraw.Draw(im)
    rng = random.Random(slug)
    y = c["y"]
    if c.get("kicker"):
        f = font(54)
        l, t, r, b = d.textbbox((0, 0), c["kicker"], font=f)
        bx = (W - (r - l)) // 2
        d.rounded_rectangle([bx - 30, y - 14, bx + (r - l) + 30, y + (b - t) + 22], 40, fill=RED, outline=WHITE, width=4)
        d.text((bx - l, y - t + 2), c["kicker"], font=f, fill=WHITE)
        y += (b - t) + 62
    for text, style, size in c["lines"]:
        f = fit(text, W - 150, size)
        l, t, r, b = d.textbbox((0, 0), text, font=f, stroke_width=8)
        tx = (W - (r - l)) // 2 - l
        if style == "slash":
            pad = 30
            d.polygon([(tx + l - pad + 22, y + t - 14), (tx + r + pad + 22, y + t - 14),
                       (tx + r + pad - 22, y + b + 10), (tx + l - pad - 22, y + b + 10)], fill=RED)
            d.text((tx, y), text, font=f, fill=WHITE, stroke_width=7, stroke_fill=INK)
        else:
            brush(im, (tx + l - 26, y + t - 16, tx + r + 26, y + b + 14), rng)
            d = ImageDraw.Draw(im)
            q = re.search(r"\?!?$", text)
            body = text[:q.start()] if q else text
            d.text((tx, y), body, font=f, fill=YELLOW, stroke_width=8, stroke_fill=INK)
            if q:  # the question mark in red, like the reference
                qx = tx + d.textlength(body, font=f)
                d.text((qx, y), q.group(), font=f, fill=(255, 40, 30), stroke_width=8, stroke_fill=WHITE)
        y += (b - t) + 30
    if c.get("note"):  # honesty chip (e.g. flying-car picture), top centre
        d = ImageDraw.Draw(im)
        f = font(40)
        l, t, r, b = d.textbbox((0, 0), c["note"], font=f)
        bx = (W - (r - l)) // 2
        d.rounded_rectangle([bx - 24, 150, bx + (r - l) + 24, 150 + (b - t) + 30], 24, fill=(0, 0, 0), outline=WHITE, width=3)
        d.text((bx - l, 150 + 12 - t), c["note"], font=f, fill=WHITE)
    im.save(out, quality=93)
    return out


def cover():
    for slug, sh in SHORTS.items():
        if ONLY and not slug.startswith(ONLY):
            continue
        os.makedirs(f"output/{slug}", exist_ok=True)
        print(make_cover(slug, sh["cover"], f"output/{slug}/{slug}.thumb.jpg"))


def brief():
    for slug, sh in SHORTS.items():
        if ONLY and not slug.startswith(ONLY):
            continue
        cues = []
        for i, (text, en, d) in enumerate(sh["cues"]):
            v = d["visual"]
            assert os.path.exists(v.get("src") or v["bg"]), (slug, i)
            cues.append({"id": f"s{i:02d}", "text": text, "en": en, **json.loads(json.dumps(d)), "pause_after": 0.15})
        cues[-1]["pause_after"] = 1.2
        vo = sh.get("voice", VOICE)
        b = {"slug": slug, "title": sh["title"], "description": sh["desc"], "format": "short",
             "voice": vo["voice"], "style": None, "rate": vo["rate"], "pitch": vo["pitch"], "voice_fx": vo["fx"],
             "music": r"D:\Claude Project\Pinnani\music\pinnani_bed.wav", "music_duck": True,
             "music_credit": "Original Pinnani music bed.", "source": "Sources listed in the linked long video.",
             "tags": sh["tags"], "photo_credits": ["AI-generated images (Google Flow)."],
             "thumbnail": {"image": img(sh["cover"]["image"]), "text": sh["cover"]["lines"][-1][0],
                           "bias_x": sh["cover"]["bias_x"], "bias_y": 0.35},
             "cues": cues}
        json.dump(b, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(slug, len(cues), "cues")


def upload():
    for slug, sh in SHORTS.items():
        if ONLY and not slug.startswith(ONLY):
            continue
        mp4 = f"output/{slug}/{slug}.mp4"
        if not os.path.exists(mp4):
            continue
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                                   capture_output=True, text=True).stdout)
        tags = ", ".join(sh["tags"])
        assert len(sh["title"]) <= 100 and len(tags) <= 500
        txt = f"""TITLE ({len(sh['title'])} chars):
{sh['title']}

DESCRIPTION:
{sh['desc']}

பின்னணி – ஒவ்வொரு வெற்றிக்கும், ஒவ்வொரு வீழ்ச்சிக்கும் ஒரு பின்னணி உண்டு.

ℹ️ {sh.get('ai_note', 'AI குரல்; AI-generated illustrations (Google Flow), not real footage.')}

{sh['hashtags']}

TAGS ({len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
{sh['pin']}

LINK IT: YouTube Studio -> Content -> Shorts -> this Short -> Details -> "Related video" -> {sh.get('related', RELATED)} -> Save.

UPLOAD SETTINGS:
- Video: {slug}.mp4 (vertical, {dur:.0f}s) | Cover: {slug}.thumb.jpg
- Subtitles: {slug}.ta.srt (Tamil) and {slug}.en.srt (English)
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
"""
        open(f"output/{slug}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
        if os.path.exists(f"output/{slug}/youtube.txt"):
            os.remove(f"output/{slug}/youtube.txt")
        print(slug, f"{dur:.0f}s")


if __name__ == "__main__":
    os.chdir(ROOT)
    ONLY = sys.argv[2] if len(sys.argv) > 2 else ""
    {"cover": cover, "brief": brief, "upload": upload}[sys.argv[1]]()
