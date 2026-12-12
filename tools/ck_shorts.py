r"""Chakrapani teaser Shorts (2): writes briefs/chakrapani-short-1.json and chakrapani-short-2.json.
    .venv\Scripts\python tools\ck_shorts.py
Voice = config_shorts.json (Kumar storyteller). Stills = the long video's Flow images; no answer is revealed."""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
from PIL import Image  # noqa: E402

P = "output/Ascention/chakrapani-kumbakonam/"
F = P + "flow/"
S = P + "shorts/"
os.makedirs(S, exist_ok=True)
CHIP = "Legend illustration - not a photograph"
IDOL = "Painted depiction, not the temple's actual idol"
OUTRO = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
OUTRO_CARD = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
OUTRO_EN = "For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story."
CTA = "முழு வீடியோவை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிறோம். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள்."
CTA_EN = "The full video is linked below this one. Tap that link and watch it now."


def crop(src, name, box):
    im = Image.open(F + src)
    w, h = im.size
    im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h))).save(S + name, quality=93)
    return S + name


def bg(src, tag=None):
    d = {"visual": {"kind": "bg", "src": src, "darken": 0.04, "fill": True}}
    if tag:
        d["tag"] = tag
    return d


def card(text, src, scale=1.4, label=None):
    assert not re.search(r"[A-Za-z&·]", text), text
    v = {"kind": "quote", "bg": src, "motion": "still", "scale": scale}
    if label:
        v["label"] = label
    return {"visual": v, "quote": {"text": text}}


def tags(extra):
    base = ("tamil temple, temples, ascension the sacred journey, ascension tamil, chakrapani temple, chakrapani temple kumbakonam, "
            "chakrapani perumal, sudarshana chakra, kumbakonam, kumbakonam temples, lord vishnu, lord vishnu temple tamil, perumal temple, "
            "tamilnadu temples, famous temples in tamilnadu, temple stories tamil, kovil varalaru, tamil spiritual, tamil shorts, "
            "சக்கரபாணி, கும்பகோணம்").split(", ")
    return base + extra + ["shorts"]


c1, c2 = F + "ck_01.jpg", F + "ck_02.jpg"
s1 = [
    ("உலகுக்கே ஒளி தருபவர் சூரியன்.", "The Sun gives light to the whole world.", bg(c1, CHIP)),
    ("அவரது ஒளியையே மங்கச் செய்ய யாரால் முடியும்?", "Who could dim even his light?", card("சூரியனை மங்கச் செய்தது யார்?!", c1, 1.3)),
    ("கும்பகோணத்தின் தலபுராணம் ஒன்று சொல்கிறது.", "A Kumbakonam temple legend tells of it.", bg(F + "ck_03.jpg", CHIP)),
    ("பாதாள உலகத்துக்குள் சென்ற ஒரு தெய்வீகச் சக்கரம்.", "A divine discus that went into the netherworld.", bg(c2, CHIP)),
    ("ஓர் அசுரனை அழித்ததாகக் கூறப்படுகிறது.", "It is said to have destroyed a demon.", bg(F + "ck_02.jpg", CHIP)),
    ("பிறகு, காவிரி வழியாக வெளிப்பட்டது.", "Then it emerged through the Kaveri.", bg(F + "ck_03.jpg", CHIP)),
    ("அந்த ஒளியைக் கண்டு, பிரம்மாவே வியந்தார் என்கிறது மரபு.", "Temple tradition says even Brahma marvelled at that radiance.", bg(F + "ck_04.jpg", CHIP)),
    ("அப்போது, சூரியனுக்கு என்ன நடந்தது?", "What happened to the Sun then?", card("அப்போது சூரியனுக்கு?", c1, 1.5)),
    (CTA, CTA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", F + "ck_03.jpg", 1.5)),
    (OUTRO, OUTRO_EN, card(OUTRO_CARD, c1, 0.9, "SUBSCRIBE")),
]
idol = F + "ck_07.jpg"
arms = crop("ck_07.jpg", "s2_arms.jpg", (0.28, 0.25, 0.72, 0.85))
brow = crop("ck_07.jpg", "s2_brow.jpg", (0.36, 0.08, 0.64, 0.45))
s2 = [
    ("மகாவிஷ்ணு என்றால், நான்கு கரங்கள்.", "Lord Vishnu means four arms.", bg(F + "ck_06.jpg", CHIP)),
    ("சங்கு, சக்கரம், கதை, தாமரை.", "Conch, discus, mace, lotus.", bg(F + "ck_06.jpg", CHIP)),
    ("ஆனால் கும்பகோணத்தில் ஒரு கோயில் இருக்கிறது.", "But there is a temple in Kumbakonam.", bg(idol, IDOL)),
    ("இங்கே பெருமாளுக்கு, எட்டு கரங்கள் என்று வர்ணிக்கிறார்கள்.", "Here the Lord is described with eight arms.", card("நான்கு அல்ல, எட்டு!", idol, 1.5)),
    ("ஒவ்வொரு கரத்திலும், தெய்வீக ஆயுதங்கள்!", "Divine weapons in every hand!", bg(arms, IDOL)),
    ("நெற்றியில், மூன்றாவது கண்ணும் உண்டு!", "And a third eye on the forehead!", bg(brow, IDOL)),
    ("மூன்றாவது கண் என்றால், சிவபெருமான் என்றுதானே நினைப்போம்?", "A third eye makes us think of Shiva, doesn't it?", card("மூன்றாவது கண்?!", brow, 1.5)),
    ("அப்படியென்றால், ஏன் இந்தத் திருக்கோலம்?", "Then why this form?", bg(idol, IDOL)),
    ("இதற்குப் பின்னால் இருக்கும் கதை என்ன?", "What is the story behind it?", card("ஏன் இந்தத் திருக்கோலம்?", arms, 1.4)),
    (CTA, CTA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", idol, 1.5)),
    (OUTRO, OUTRO_EN, card(OUTRO_CARD, idol, 0.9, "SUBSCRIBE")),
]
BRIEFS = {
    "chakrapani-short-1": dict(
        title="சூரியனையே மங்கச் செய்த ஆயுதம்?! கும்பகோணம் தலபுராணம் | Chakrapani Temple Kumbakonam #Shorts",
        thumb=(c1, "சூரியன் ஒளி எப்படி மங்கியது?!", ""), cues=s1,
        description="சூரியனின் ஒளியையே மங்கச் செய்தது யார்? கும்பகோணம் சக்கரபாணிக் கோயிலின் தலபுராணம் ஒரு கேள்வியுடன் தொடங்குகிறது. விடை, இணைக்கப்பட்ட முழு வீடியோவில்.\nWho dimmed the Sun's light? A Kumbakonam Chakrapani temple legend. The answer is in the linked full video.",
        tags=tags(["kaveri river", "sun god surya", "divine discus", "brahma"])),
    "chakrapani-short-2": dict(
        title="விஷ்ணுவுக்கு மூன்றாவது கண்?! எட்டு கரங்கள் கொண்ட பெருமாள் | Chakrapani Temple Kumbakonam #Shorts",
        thumb=(brow, "மூன்றாவது கண்?!", ""), cues=s2,
        description="நான்கு கரங்கள் அல்ல, எட்டு! நெற்றியில் மூன்றாவது கண்! கும்பகோணம் சக்கரபாணிக் கோயிலின் அபூர்வத் திருக்கோலம் ஏன்? விடை, இணைக்கப்பட்ட முழு வீடியோவில்.\nEight arms and a third eye on Vishnu? The answer is in the linked full video.",
        tags=tags(["eight armed vishnu", "third eye vishnu", "vishnu with three eyes"])),
}
for slug, b in BRIEFS.items():
    img, text, kick = b["thumb"]
    cues = []
    for i, (t, en, d) in enumerate(b["cues"]):
        assert os.path.exists(d["visual"].get("src") or d["visual"]["bg"]), (slug, i)
        cues.append({"id": f"s{i:02d}", "text": t, "en": en, **json.loads(json.dumps(d)), "pause_after": 0.1})
    cues[-1]["pause_after"] = 1.5
    out = {"slug": slug, "title": b["title"], "description": b["description"], "format": "short", "music": "none",
           "music_credit": "No music bed (voice only).",
           "source": "Wikipedia 'Chakrapani Temple'; TN Temples Project. Temple legend told as tradition; the answer is deliberately not told.",
           "tags": b["tags"], "photo_credits": ["AI-generated images (Google Flow)."],
           "thumbnail": {"image": img, "text": text, "kicker": kick, "bias_x": 0.5, "bias_y": 0.35}, "cues": cues}
    json.dump(out, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(slug, len(cues), "cues")
