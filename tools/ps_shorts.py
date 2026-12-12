r"""Pathala Srinivasan teaser Shorts (3): writes briefs/pathala-short-1..3.json
    .venv\Scripts\python tools\ps_shorts.py
Voice = config_shorts.json (Kumar storyteller). Stills = the long video's Flow images; no answer is revealed."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
P = "output/Ascention/sarangapani-pathala-srinivasan/"
F = P + "flow/"
CHIP = "Artistic imagination - not a photograph"
OUTRO = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
OUTRO_CARD = OUTRO.replace("Subscribe", "சப்ஸ்கிரைப்")
OUTRO_EN = "For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story."
CTA = "முழு வீடியோவை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிறோம். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள்."
CTA_EN = "The full video is linked below this one. Tap that link and watch it now."


def f(n):
    return F + f"ps_{n:02d}.jpg"


def bg(n, tag=CHIP):
    return {"visual": {"kind": "bg", "src": f(n), "darken": 0.04, "fill": True}, "tag": tag}


def card(text, n, scale=1.4, label=None):
    assert not re.search(r"[A-Za-z&·]", text), text
    v = {"kind": "quote", "bg": f(n), "motion": "still", "scale": scale}
    if label:
        v["label"] = label
    return {"visual": v, "quote": {"text": text}}


def tags(extra):
    base = ("tamil temple, temples, ascension the sacred journey, ascension tamil, sarangapani temple, sarangapani temple kumbakonam, "
            "pathala srinivasan, kumbakonam, kumbakonam temples, lord vishnu, lord vishnu temple tamil, perumal temple, divya desam, "
            "tamilnadu temples, famous temples in tamilnadu, temple stories tamil, kovil varalaru, tamil spiritual, tamil shorts, "
            "சாரங்கபாணி, கும்பகோணம்").split(", ")
    return base + extra + ["shorts"]


s1 = [
    ("உலகைக் காக்கும் இறைவன்... ஓடி ஒளிந்தார்!", "The Lord who protects the world... ran and hid!", bg(2)),
    ("யாரிடமிருந்து தெரியுமா?", "Do you know from whom?", card("யாரிடமிருந்து?", 2, 1.3)),
    ("தன் மனைவியிடமிருந்து!", "From his own wife!", bg(15)),
    ("அதுவும் எங்கே? பூமிக்கு அடியில்!", "And where? Under the earth!", bg(1)),
    ("கும்பகோணம் சாரங்கபாணி கோயிலுக்குள் இன்றும் ஒரு சந்நிதி இருக்கிறது. அதன் பெயர், பாதாள சீனிவாசன்.", "Inside the Kumbakonam Sarangapani temple there is still a shrine, named Pathala Srinivasan.", bg(16)),
    ("அதே கோயிலில், அதே பெருமாளுக்கு, மேடான இடத்தில் இன்னொரு சந்நிதி.", "In the same temple, for the same Perumal, another shrine on raised ground.", bg(20)),
    ("ஒரே பெருமாள். ஒரு சந்நிதி பூமிக்குக் கீழே. இன்னொன்று மேலே.", "One Perumal. One shrine below the earth. Another above.", card("கீழே… மேலே…", 21, 1.3)),
    ("இந்த இரண்டுக்கும் நடுவே, என்ன நடந்தது?", "Between these two, what happened?", bg(14)),
    ("அவர் யாரைக் கண்டு பயந்தார்? அல்லது... அது ஒரு விளையாட்டா?", "Whom did he fear? Or... was it a game?", card("பயமா? விளையாட்டா?", 18, 1.4)),
    ("விடை, இணைக்கப்பட்ட முழு வீடியோவில்.", "The answer is in the linked full video.", bg(17)),
    ("அதுவரை, உங்கள் யூகத்தைக் கருத்தில் எழுதுங்கள்!", "Until then, write your guess in the comments!", card("உங்கள் யூகம் என்ன?", 15, 1.4)),
    (CTA, CTA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", 16, 1.5)),
    (OUTRO, OUTRO_EN, card(OUTRO_CARD, 25, 0.9, "SUBSCRIBE")),
]
s2 = [
    ("வைகுண்டத்தில் ஒரு நாள்... ஒரு முனிவர், இறைவனின் மார்பில் உதைத்தார்!", "One day in Vaikuntha... a sage kicked the Lord on his chest!", bg(4)),
    ("உலகை ஆளும் இறைவனை!", "The Lord who rules the world!", card("உதைத்தார்?!", 4, 1.4)),
    ("எல்லோரும் உறைந்து நின்றார்கள்.", "Everyone stood frozen.", bg(3)),
    ("ஆனால் விஷ்ணு? அவர் கோபப்படவில்லை. புன்னகைத்தார்.", "But Vishnu? He did not get angry. He smiled.", bg(4)),
    ("அதைவிட ஆச்சரியம்.", "What came next was even more astonishing.", card("அதைவிட ஆச்சரியம்!", 3, 1.3)),
    ("அந்த உதையால், ஒருவருக்கு மட்டும் மனம் உடைந்தது.", "Because of that kick, one person's heart broke.", bg(5)),
    ("அவள் யாரிடமும் சொல்லாமல், வைகுண்டத்தை விட்டுப் புறப்பட்டாள்!", "Telling no one, she left Vaikuntha!", bg(6)),
    ("சிம்மாசனம் வெறுமையானது.", "The throne stood empty.", bg(7)),
    ("அவள் எங்கே போனாள்? அவளை மீட்க, இறைவன் எடுத்த பயணம் என்ன?", "Where did she go? What journey did the Lord take to win her back?", card("அவள் எங்கே போனாள்?", 7, 1.4)),
    ("உதைத்தவரும், உதை வாங்கியவரும், பிறகு ஒரு விசித்திர உறவில் இணைந்தார்கள்.", "The one who kicked and the one who was kicked later joined in a strange bond.", bg(8)),
    ("அந்த உறவு என்ன? விடை, இணைக்கப்பட்ட முழு வீடியோவில்!", "What was that bond? The answer is in the linked full video!", card("அந்த உறவு என்ன?", 8, 1.4)),
    (CTA, CTA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", 4, 1.5)),
    (OUTRO, OUTRO_EN, card(OUTRO_CARD, 25, 0.9, "SUBSCRIBE")),
]
s3 = [
    ("வைணவக் கோயில்களில், வைகுண்ட ஏகாதசியன்று சொர்க்கவாசல் திறக்கும்.", "In Vaishnava temples, the heaven gate opens on Vaikuntha Ekadashi.", bg(23)),
    ("ஆனால் கும்பகோணத்தில் ஒரு திவ்ய தேசத்தில்... சொர்க்கவாசலே இல்லை!", "But in one Divya Desam in Kumbakonam... there is no heaven gate at all!", card("சொர்க்கவாசலே இல்லை!", 23, 1.3)),
    ("ஏன்?", "Why?", bg(6)),
    ("வைகுண்டத்துக்குப் போக வழியே வேண்டாமா?", "Does one not need a way to Vaikuntha?", bg(23)),
    ("அதற்குப் பதிலாக, இங்கே இரண்டு வாசல்கள். ஒன்று திறந்திருந்தால், மற்றது பூட்டியிருக்கும்.", "Instead, here are two gates. When one is open, the other is shut.", bg(6)),
    ("இன்னொரு விந்தை.", "Another wonder.", card("இன்னொரு விந்தை!", 20, 1.3)),
    ("எல்லாக் கோயில்களிலும் முதலில் பெருமாள். இங்கே முதலில் தாயார்!", "In every temple the Perumal comes first. Here, Thayar comes first!", bg(20)),
    ("இந்த மூன்று மர்மங்களுக்கும், ஒரே காரணம் இருக்கிறது.", "All three mysteries have one single reason.", card("ஒரே காரணம்!", 22, 1.4)),
    ("அது ஒரு திருமணக் கதை.", "It is a wedding story.", bg(22)),
    ("அந்தக் கதை, இணைக்கப்பட்ட முழு வீடியோவில்.", "That story is in the linked full video.", card("அந்தக் கதை?", 12, 1.4)),
    (CTA, CTA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", 23, 1.5)),
    (OUTRO, OUTRO_EN, card(OUTRO_CARD, 25, 0.9, "SUBSCRIBE")),
]
BRIEFS = {
    "pathala-short-1": ("ஓடி ஒளிந்த இறைவன்?! மனைவியிடமிருந்து பூமிக்குள்! | Sarangapani Temple Kumbakonam #Shorts", s1, 2, "ஓடி ஒளிந்த இறைவன்?!",
                        "உலகைக் காக்கும் இறைவன் தன் மனைவியிடமிருந்து ஒளிந்தாரா? கும்பகோணம் சாரங்கபாணி கோயிலின் பாதாள சீனிவாசன் சந்நிதி. விடை, இணைக்கப்பட்ட முழு வீடியோவில்.\nDid the Lord hide from his wife? Pathala Srinivasan shrine, Sarangapani temple Kumbakonam. The answer is in the linked full video.",
                        ["pathala srinivasan", "underground shrine", "mettu srinivasan"]),
    "pathala-short-2": ("உதை வாங்கிய இறைவன்?! வைகுண்டம் வெறுமையானது | Sarangapani Temple Kumbakonam #Shorts", s2, 4, "உதை வாங்கிய இறைவன்?!",
                        "ஒரு முனிவர் இறைவனை உதைத்தார். பிறகு வைகுண்டமே வெறுமையானது. சாரங்கபாணி கோயில் தலபுராணம். விடை, இணைக்கப்பட்ட முழு வீடியோவில்.\nA sage kicked the Lord and Vaikuntha fell empty. The answer is in the linked full video.",
                        ["bhrigu maharishi", "goddess lakshmi", "komalavalli"]),
    "pathala-short-3": ("சொர்க்கவாசலே இல்லாத கோயில்?! கும்பகோணம் | Sarangapani Temple Kumbakonam #Shorts", s3, 23, "சொர்க்கவாசல் இல்லை?!",
                        "வைகுண்ட ஏகாதசி சொர்க்கவாசல் இல்லாத திவ்ய தேசம்! இரண்டு வாசல்கள், முதலில் தாயார். காரணம் என்ன? விடை, இணைக்கப்பட்ட முழு வீடியோவில்.\nA Divya Desam with no heaven gate, and Thayar worshipped first. The answer is in the linked full video.",
                        ["sorga vasal", "vaikunta ekadasi", "uttarayana dakshinayana gate"]),
}
for slug, (title, cues_, timg, text, desc, extra) in BRIEFS.items():
    cues = []
    for i, (t, en, d) in enumerate(cues_):
        assert os.path.exists(d["visual"].get("src") or d["visual"]["bg"]), (slug, i)
        cues.append({"id": f"s{i:02d}", "text": t, "en": en, **json.loads(json.dumps(d)), "pause_after": 0.1})
    cues[-1]["pause_after"] = 1.5
    out = {"slug": slug, "title": title, "description": desc, "format": "short", "music": "none",
           "music_credit": "No music bed (voice only).",
           "source": "Temple tradition (Dinamalar, TN Temples Project); told as legend; the answer is deliberately not told.",
           "tags": tags(extra), "photo_credits": ["AI-generated images (Google Flow)."],
           "thumbnail": {"image": f(timg), "text": text, "kicker": "", "bias_x": 0.5, "bias_y": 0.35}, "cues": cues}
    json.dump(out, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(slug, len(cues), "cues")
