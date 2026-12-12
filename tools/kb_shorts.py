r"""Kakabhushundi teaser Shorts (3): writes briefs/kakabhushundi-short-1..3.json
    .venv\Scripts\python tools\ps_shorts.py
Voice = config_shorts.json (Kumar storyteller). Stills = the long video's Flow images; no answer is revealed."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
P = "output/Ascention/kakabhushundi-crow-sage/"
F = P + "flow/"
CHIP = "Artistic imagination - not a photograph"
OUTRO = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
OUTRO_CARD = OUTRO.replace("Subscribe", "சப்ஸ்கிரைப்")
OUTRO_EN = "For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story."
CTA = "முழு வீடியோவை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிறோம். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள்."
CTA_EN = "The full video is linked below this one. Tap that link and watch it now."


def f(n):
    return F + f"kb_{n:02d}.jpg"


def bg(n, tag=CHIP):
    return {"visual": {"kind": "bg", "src": f(n), "darken": 0.04, "fill": True}, "tag": tag}


def card(text, n, scale=1.4, label=None):
    assert not re.search(r"[A-Za-z&·]", text), text
    v = {"kind": "quote", "bg": f(n), "motion": "still", "scale": scale}
    if label:
        v["label"] = label
    return {"visual": v, "quote": {"text": text}}


def tags(extra):
    base = ("tamil temple, ascension the sacred journey, ascension tamil, kakabhushundi, kakabhusundi, kagapujandar, kagabujandar siddhar, "
            "18 siddhars, siddhar tamil, ramcharitmanas, yoga vasistha, lord rama, garuda, tamil spiritual, temple stories tamil, "
            "tamil legends, tamil shorts, காகபுசுண்டி, காகபுஜண்டர்").split(", ")
    return base + extra + ["shorts"]



def S(lines):
    out = []
    for t, en, n, mode, sc in lines:
        out.append((t, en, bg(n) if mode == "bg" else card(t_card[t] if t in t_card else "", n, sc)))
    return out


t_card = {}
def B(t, en, n):
    return (t, en, bg(n))
def C(t, en, n, text, sc=1.4):
    return (t, en, card(text, n, sc))


s1 = [
    B("இந்த உலகம் அழிவதை, ஒருவர் பலமுறை பார்த்திருக்கிறார்!", "One being has watched this world end many times!", 2),
    B("அவர் ஒரு முனிவர். ஆனால் இருப்பது... ஒரு காகத்தின் உடலில்!", "A sage, but living in the body of a crow!", 1),
    C("மயில் இல்லை. அன்னம் இல்லை. கருடனும் இல்லை. ஒரு சாதாரண காகம்!", "Not a peacock. Not a swan. Not Garuda. An ordinary crow!", 3, "ஏன் காகம்?!", 1.3),
    B("அவர் பெயர், காகபுசுண்டி.", "His name is Kakabhushundi.", 3),
    B("அவர் பிறந்தது அயோத்தியில். சிவனின் தீவிர பக்தனாக.", "Born in Ayodhya as an ardent devotee of Shiva.", 4),
    B("ஆனால் ஒரு தவறு செய்தார். ஒரே ஒரு தவறு.", "But he made one mistake. Just one.", 5),
    B("அந்தத் தவறுக்கு, ஆயிரம் பிறவிகள் சாபம் கிடைத்தது!", "For it, he was cursed with a thousand births!", 6),
    B("இன்னொரு முனிவரிடம் வாதாடினார். அங்கே இன்னொரு சாபம்.", "He argued with another sage. Another curse.", 9),
    B("அதன் பிறகு, அவர் காகமானார்.", "After that, he became a crow.", 10),
    C("ஆனால், அந்தச் சாபம்தான், அவரை இறைவனிடம் கொண்டு சென்றது!", "But that very curse led him to God!", 11, "சாபம் வரமா?!", 1.4),
    C("அது எப்படி? விடை, இணைக்கப்பட்ட முழு வீடியோவில்.", "How? The answer is in the linked full video.", 3, "அது எப்படி?", 1.4),
    (CTA, CTA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", 11, 1.5)),
    (OUTRO, OUTRO_EN, card(OUTRO_CARD, 25, 0.9, "SUBSCRIBE")),
]
s2 = [
    B("ஒரு காகம், ஒரு குழந்தையைத் துரத்திப் பறந்தது.", "A crow flew chasing a child.", 12),
    B("அந்தக் குழந்தை, அயோத்தியின் குட்டி ராமன்!", "That child was little Rama of Ayodhya!", 12),
    C("காகத்துக்கு ஒரு சந்தேகம். இவன் குழந்தை. இவன் எப்படி இறைவனாக இருக்க முடியும்?", "The crow doubted: he is a child, how can he be God?", 12, "இவன் இறைவனா?", 1.3),
    B("குழந்தை ராமன் சிரித்தபடி, காகத்தைப் பிடிக்க வந்தான்.", "Little Rama came laughing to catch the crow.", 13),
    B("காகம் பறந்தது. வானத்தில், மேகங்களைத் தாண்டி, உலகத்தின் எல்லை வரை!", "The crow flew through the sky, past the clouds, to the edge of the world!", 13),
    B("எங்கே பறந்தாலும், அந்த ஒரு கை, அருகிலேயே இருந்தது!", "Wherever it flew, that one hand was right beside it!", 13),
    B("பயந்து போன காகம், திரும்பி வந்தது.", "The frightened crow came back.", 15),
    B("அப்போது, குழந்தை ராமன், மெதுவாக வாயைத் திறந்தான்.", "Then little Rama slowly opened his mouth.", 14),
    C("அந்த வாய்க்குள் காகம் கண்டது... அது என்ன?", "Inside that mouth the crow saw... what?", 14, "வாய்க்குள் என்ன?!", 1.4),
    B("அதைப் பார்த்த காகம், மோட்சத்தையே வேண்டாம் என்றது!", "Seeing it, the crow refused even liberation!", 15),
    C("ஏன்? விடை, இணைக்கப்பட்ட முழு வீடியோவில்!", "Why? The answer is in the linked full video!", 14, "ஏன்?", 1.4),
    (CTA, CTA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", 14, 1.5)),
    (OUTRO, OUTRO_EN, card(OUTRO_CARD, 25, 0.9, "SUBSCRIBE")),
]
s3 = [
    B("தமிழ்நாட்டில், ஒரு சித்தர் இருக்கிறார். பெயர், காகபுஜண்டர்.", "In Tamil Nadu there is a siddhar named Kagapujandar.", 23),
    B("பதினெட்டுச் சித்தர்களில் ஒருவர்.", "One of the eighteen Siddhars.", 23),
    C("அவருக்கு, எங்கே சமாதி?", "Where is his samadhi?", 23, "எங்கே சமாதி?", 1.3),
    B("கள்ளக்குறிச்சி மாவட்டம், தென்பொன்பரப்பியில், ஒரு சிவாலயத்தில் என்கிறார்கள்.", "Some say in a Shiva temple at Thenponparappi, Kallakurichi district.", 22),
    B("சென்னை கொரட்டூரில், இன்னொன்று என்கிறார்கள்.", "Others say another at Koratur, Chennai.", 22),
    B("திருவண்ணாமலையில், ஒரு காக ஆசிரமம்.", "At Thiruvannamalai, a crow ashram.", 24),
    C("ஒரு தமிழ்க் கட்டுரை சொல்கிறது, பதினேழுக்கும் மேற்பட்ட இடங்கள்!", "One Tamil article lists more than seventeen places!", 24, "17 இடங்கள்?!", 1.4),
    B("ஒருவருக்கு, எப்படிப் பல சமாதிகள்?", "How can one person have so many samadhis?", 21),
    B("இதற்கு, ஒரு விசித்திரமான காரணம் இருக்கிறது.", "There is a strange reason for this.", 20),
    C("அந்தக் காரணத்தில்தான், இந்தக் கதையின் முழு ரகசியமும் இருக்கிறது.", "In that reason lies the whole secret of this story.", 21, "என்ன காரணம்?", 1.4),
    C("அதை, இணைக்கப்பட்ட முழு வீடியோவில் சொல்கிறேன்.", "I tell it in the linked full video.", 21, "முழு வீடியோவில்!", 1.4),
    (CTA, CTA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", 21, 1.5)),
    (OUTRO, OUTRO_EN, card(OUTRO_CARD, 25, 0.9, "SUBSCRIBE")),
]
BRIEFS = {
    "kakabhushundi-short-1": ("காகத்தின் உடலில் ஒரு முனிவர்?! ஏன் காகம்? | Kakabhushundi the Crow Sage #Shorts", s1, 1, "காகத்தில் முனிவர்?!",
        "பிரபஞ்சம் அழிவதைப் பலமுறை பார்த்த முனிவர், ஏன் ஒரு காகத்தின் உடலில்? காகபுசுண்டி கதை. விடை, இணைக்கப்பட்ட முழு வீடியோவில்.\nWhy is a sage who watched the universe end many times living in a crow? The answer is in the linked full video.",
        ["kakabhushundi story", "crow sage", "shiva curse", "lomasha"]),
    "kakabhushundi-short-2": ("குழந்தை ராமனின் வாய்க்குள் என்ன இருந்தது?! காகம் கண்ட காட்சி | Kakabhushundi #Shorts", s2, 14, "வாய்க்குள் என்ன?!",
        "குழந்தை ராமனைத் துரத்திய காகம், அவன் வாய்க்குள் என்ன கண்டது? ராமசரிதமானஸ் கதை. விடை, இணைக்கப்பட்ட முழு வீடியோவில்.\nWhat did the crow see in baby Rama's mouth? The answer is in the linked full video.",
        ["baby rama", "ramcharitmanas story", "crow and rama"]),
    "kakabhushundi-short-3": ("ஒரு சித்தருக்குப் பதினேழு சமாதிகளா?! காகபுஜண்டர் | Kagapujandar Siddhar #Shorts", s3, 23, "17 சமாதிகளா?!",
        "பதினெட்டுச் சித்தர்களில் ஒருவரான காகபுஜண்டருக்கு, பல இடங்களில் சமாதி என்கிறார்கள். ஏன்? விடை, இணைக்கப்பட்ட முழு வீடியோவில்.\nWhy do so many places claim Kagapujandar's samadhi? The answer is in the linked full video.",
        ["jeeva samadhi", "thenponparappi", "nadi astrology"]),
}
for slug, (title, cues_, timg, text, desc, extra) in BRIEFS.items():
    cues = []
    for i, (t, en, d) in enumerate(cues_):
        assert os.path.exists(d["visual"].get("src") or d["visual"]["bg"]), (slug, i)
        cues.append({"id": f"s{i:02d}", "text": t, "en": en, **json.loads(json.dumps(d)), "pause_after": 0.1})
    cues[-1]["pause_after"] = 1.5
    out = {"slug": slug, "title": title, "description": desc, "format": "short", "music": "none",
           "music_credit": "No music bed (voice only).",
           "source": "Ramcharitmanas, Yoga Vasishtha, Tamil Siddhar tradition (Wikipedia Kakabhushundi, Kaagapujandar); told as legend; the answer is deliberately not told.",
           "tags": tags(extra), "photo_credits": ["AI-generated images (Google Flow)."],
           "thumbnail": {"image": f(timg), "text": text, "kicker": "", "bias_x": 0.5, "bias_y": 0.35}, "cues": cues}
    json.dump(out, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(slug, len(cues), "cues")
