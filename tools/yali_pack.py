# -*- coding: utf-8 -*-
r"""UPLOAD_PACK.txt for yali-part1 (titles, description with chapters from the real cue clock, tags, hashtags, pinned comment).
    set OMNI_CACHE=omni_cache_fast115 ;  .venv\Scripts\python tools\yali_pack.py      (chapters = same clock as the render; no intro bumper)"""
import os, sys
os.environ.setdefault("OMNI_CACHE", "omni_cache_fast115")
sys.argv = ["ascension_render.py", "yali-part1", "--plan"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascension_render as R

cues, _, total = R.build_ledger()
first = {}
for c in cues:
    first.setdefault(c["chapter"], c["start_s"])
CH = [("HOOK", "மதுரைத் தூணில் ஒரு மிருகம்"), ("PROMISE", "மூன்று கேள்விகள்"), ("POETS", "சங்கப் பாடல்களில் ஆளி"),
      ("LION", "ஆளி சிங்கமா?"), ("TYPES", "யாளியின் வகைகள்"),
      ("WHERE", "முதல் யாளி எங்கே?"), ("GUARD", "கோயில் வாசலில் ஏன் யாளி?"),
      ("SIZE", "யானையை விடப் பெரிதா? (கற்பனை)"), ("EAT", "யாளி என்ன சாப்பிட்டிருக்கும்?"),
      ("WORLD", "உலகின் காவல் மிருகங்கள்"), ("RIDER", "யாளியை வாகனமாக வைத்தவர் யார்?"), ("KNOW", "தெரிந்ததும் தெரியாததும்"),
      ("END", "அடுத்த பாகம்: விமானம்")]


def mmss(t):
    t = int(t); return f"{t // 60}:{t % 60:02d}"


chapters = "\n".join(f"{mmss(0 if i == 0 else first[k])} {lab}" for i, (k, lab) in enumerate(CH))
TITLES = [
    "யாளி உண்மையில் வாழ்ந்த விலங்கா? யானையை விடப் பெரிதா? 😱 | Yali Mystery Explained",
    "கோயில் தூணில் இருக்கும் யாளி கற்பனையா? சங்கப் பாடல் சொல்வது என்ன? | Yali Temple Guardian",
    "யாளி என்ன சாப்பிடும்? அது யாருடைய வாகனம்? | Yali Real or Myth? Tamil Temple Mystery",
]
DESC = f"""யாளி உண்மையில் வாழ்ந்த ஒரு விலங்கா, அல்லது சிற்பிகளின் கற்பனையா? மதுரை மீனாட்சி அம்மன் கோயில் தூணிலிருந்து சங்கப் பாடல்கள் வரை ஒரு தேடல்.
Yali (Vyala, Aali): real animal or myth? A look at the Sangam poems, the sculptures of Tamil Nadu temples, the five kinds of Yali, and a clearly labelled thought experiment: how big would a Yali be next to an elephant, and what would it eat?

கோயில் தூண்களில் சிங்க உடம்பு, யானைத் தும்பிக்கை, பாம்பு வால் கொண்ட ஒரு மிருகத்தை நாம் பார்த்திருப்போம். அதன் பெயர் யாளி. இன்றுவரை யாளி வாழ்ந்ததற்கு ஒரு எலும்புகூடக் கிடைக்கவில்லை. ஆனால் சிற்பங்கள் இருக்கின்றன, கவிஞர்கள் பாடியிருக்கிறார்கள்.

சங்க இலக்கியத்தில் இந்த விலங்கு "ஆளி" என்று அழைக்கப்படுகிறது. அகநானூற்றின் 78, 252, 381 ஆகிய பாடல்களில் ஆளியைப் பற்றிய குறிப்புகள் உள்ளன என்று சொல்லப்படுகிறது. ஆளியைக் கண்டு யானை அஞ்சும், புலி நடுங்கும் என்று பாடல்கள் சொல்வதாகக் கூறுகிறார்கள். ஆளி ஒரு சிங்கம்தான் என்று சில ஆய்வாளர்கள் சொல்கிறார்கள்; மற்றவர்கள் அது பல விலங்குகள் சேர்ந்த கற்பனை உயிரினம் என்கிறார்கள். இந்த விவாதம் இன்னும் முடியவில்லை.

சிம்ம, கஜ, அஸ்வ, நர, ஸ்வான என்று தலையை வைத்து யாளிகள் பிரிக்கப்படுகின்றன. தொடக்கம் பல்லவர் காலமா, சோழர் காலமா என்பதில் ஆதாரங்கள் ஒத்துப்போகவில்லை; நாயக்கர் காலத்தில் யாளிகள் பெருகின. மதுரை, திருவண்ணாமலை, ஹம்பி, புவனேஸ்வரம் சிற்பங்களைப் பற்றிப் பேசுகிறோம்.

"யாளி இருந்திருந்தால்?" என்ற பகுதி வெறும் சிந்தனைப் பரிசோதனை: யானை, சிங்கத்தின் எடை, உயரத்தை வைத்த தோராயக் கணக்கு. இவை மதிப்பீடுகள் மட்டுமே; யாளி வாழ்ந்ததற்கு ஆதாரம் இல்லை. யாளியை நிரந்தர வாகனமாகக் கொண்ட பெரிய தெய்வம் யாரென்று எந்த நூலிலும் உறுதியாகக் காணவில்லை என்பதையும் நேர்மையாகச் சொல்கிறோம்.

முக்கிய தலைப்புகள்:
• சிம்ம, கஜ, அஸ்வ, நர, ஸ்வான யாளிகள்; மகரம்
• யாளியின் அளவு, உணவு: ஒரு கற்பனைக் கணக்கு
• யாளி வாகனம்: தெரிந்தது, தெரியாதது

CHAPTERS
{chapters}

அடுத்த பாகம்: தெய்வங்கள் வானத்தில் பறந்த விமானங்கள் உண்மையில் இருந்தனவா?

👉 Subscribe செய்யுங்கள் | Like | Comment | Share
உங்கள் ஊர் கோயில் திருவிழாவில் யாளி வாகனம் பார்த்திருக்கிறீர்களா? கமெண்ட்டில் ஊர் பெயரைச் சொல்லுங்கள்.

இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.

Keywords: yali, yaali, vyala, aali, yali meaning, yali temple sculpture, yali vs elephant, sangam literature, akananuru, tamil temple mystery, madurai meenakshi temple, nayak sculpture, temple guardian, tamil nadu temples

#yali #yaali #vyala #tamiltemple #madurai #tamilhistory #sangamliterature #templesculpture #mythicalcreature #ascension #tamilnadutemples #kovil #mystery

குறிப்பு: "ஒரு மரபு", "கற்பனைச் சிந்தனை" எனக் குறிக்கப்பட்டவை நம்பிக்கைகள்/மதிப்பீடுகள். படங்கள், குரல்: AI.
"""
TAGS = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "yali", "yaali", "vyala", "aali", "yali meaning",
        "yali temple sculpture", "yali mythical creature", "yali vs elephant", "madurai meenakshi temple", "thousand pillar hall",
        "tamilnadu temples", "famous temples in tamilnadu", "tamil temple mystery", "sangam literature", "akananuru", "pallava", "nayak sculpture",
        "temple guardian", "temple documentary tamil", "kovil varalaru", "tamil spiritual", "யாளி", "ஆளி"]
PIN = "யாளி ஒரு உண்மையான விலங்கா, இல்லை சிற்பிகளின் கற்பனையா? உங்கள் ஊர் கோயிலில் யாளி வாகனம் பார்த்திருந்தால் ஊர் பெயரைச் சொல்லுங்கள்! 👇"

for t in TITLES:
    assert len(t) <= 100, (len(t), t)
assert 2400 <= len(DESC) <= 3000, len(DESC)
assert 25 <= len(TAGS) <= 27, len(TAGS)
body = f"""# UPLOAD PACK - Yali Part 1 (long video): யாளி உண்மையா?!

FILES: yali-part1.mp4 ({mmss(total)} min) | yali-part1.ta.srt | yali-part1.en.srt | Thumbnail\\yali-part1.thumb.jpg (primary) | Thumbnail\\yali-part1.thumb.alt1.jpg | alt2.jpg
SETTINGS: tick the synthetic/altered-content box (AI voice + AI images); caption tracks ta + en; Related/end screen: none yet (Part 2 not made).

TITLES (<= 100 chars; pick one)
""" + "\n".join(f"  {i}. {t}   [{len(t)} chars]{'   RECOMMENDED' if i == 1 else ''}" for i, t in enumerate(TITLES, 1)) + f"""
  Why 1: the question the viewer wants answered (real animal? bigger than an elephant?), English transliteration at the end, matches the primary thumbnail "யாளி உண்மையா?!".

DESCRIPTION ({len(DESC)} chars)
----------------------------------------
{DESC}----------------------------------------

TAGS ({len(TAGS)}; {len(", ".join(TAGS))} chars)
{", ".join(TAGS)}

PINNED COMMENT (post, then Pin)
{PIN}

HONESTY CHECK: the video labels Sangam poems as "said to", the size/diet section as a thought experiment, the stone-ball-in-mouth and Nayak horsemen pictures as "they say", and says plainly that no deity with the Yali as a permanent vahana was found. Do not add claims beyond this.
"""
open(os.path.join(R.PROJ, "UPLOAD_PACK.txt"), "w", encoding="utf-8").write(body)
print("wrote UPLOAD_PACK.txt;", len(DESC), "chars description;", mmss(total), "narration; chapters:")
print(chapters)
