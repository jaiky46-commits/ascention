r"""Writes UPLOAD_PACK.txt for the two Parthasarathy Part 2 Shorts (teasers). usage: pt2_short_pack.py"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
OUTRO = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
BASE_TAGS = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "parthasarathy temple", "parthasarathy perumal",
             "triplicane temple", "thiruvallikeni", "perumal temple tamil", "lord vishnu temple tamil", "108 divya desam", "chennai temples",
             "tamilnadu temples", "famous temples in tamilnadu", "temple stories tamil", "kovil varalaru", "tamil shorts", "shorts"]

P = {
"1": dict(
 titles=["நாக்கு இல்லாத மணிகள்?! திருவல்லிக்கேணி நரசிம்மர் சந்நிதி | Parthasarathy Temple #Shorts",
         "ஒலிக்காத மணிகள்! சிங்கப் பெருமாளின் அமைதிக் கண்கள் | Silent Bells Triplicane #Shorts",
         "மேற்குச் சந்நிதியில் யாரும் பேசுவதில்லை ஏன்? | Triplicane Temple Mystery #Shorts"],
 cover="cover_short1_1080x1920.jpg",
 hook="நாக்கு இல்லாத மணிகள்?!",
 d1="ஒரு கோயில், இரண்டு கோபுரங்கள். மேற்குச் சந்நிதிக்குள் போனால் அங்கே யாரும் பேசுவதில்லை. வெளியே தொங்கும் வெண்கல மணிகளுக்கு நாக்கே இல்லை! உள்ளே, உலகையே நடுங்க வைத்த சிங்கம், ஆனால் கண்கள் அமைதியாக. ஏன்? திருவல்லிக்கேணி பார்த்தசாரதி கோயில் புதிர்.",
 body=["இந்தக் குறும்படத்தில் நீங்கள் காண்பவை: இரண்டு கோபுரங்களைக் கொண்ட ஒரு கோயில், ஒரு கோபுரம் கிழக்கே, இன்னொன்று மேற்கே; மேற்குச் சந்நிதிக்குள் யாரும் பேசாத விசித்திரம்; வெளியே தொங்கும் வெண்கல மணிகள், உள்ளே பார்த்தால் நாக்கே இல்லை; ஒரே இடத்தில் ஐந்து பெருமாள்கள், ஆனால் இந்தச் சந்நிதிக்கு மட்டும் ஒரு தனி விதி; உலகையே நடுங்க வைத்த சிங்கம், இங்கே அமைதியான கண்களுடன் அமர்ந்திருக்கும் காட்சி.",
       "அவர் சினம் எப்படி அடங்கியது? ஒரு முனிவர் என்ன வேண்டினார்? அந்த மணிகள் ஏன் ஒலிக்கக்கூடாது? இந்தக் குறும்படம் கேள்விகளை மட்டுமே எழுப்புகிறது; விடையை நாங்கள் இங்கே சொல்லவில்லை. அந்த விடை முழு வீடியோவில் இருக்கிறது."],
 cues=["ஒரு கோயில், இரண்டு கோபுரங்கள்", "மேற்குச் சந்நிதியில் மௌனம்", "நாக்கு இல்லாத மணிகள்", "ஒரே இடத்தில் ஐந்து பெருமாள்கள்", "அமைதியான சிங்கத்தின் கண்கள்", "சினம் எப்படி அடங்கியது?", "முனிவரின் வேண்டுதல், மணிகள் ஏன் ஒலிக்கக்கூடாது?", "விடை, முழு வீடியோவில்"],
 bullets=["ஒரு கோபுரம் கிழக்கே, இன்னொன்று மேற்கே", "மேற்குச் சந்நிதிக்குள் யாரும் பேசுவதில்லை", "வெண்கல மணிகள், ஆனால் உள்ளே நாக்கே இல்லை", "உலகை நடுங்க வைத்த சிங்கம், அமைதியான கண்களுடன்"],
 comment_q="இன்றைய கேள்வி: மேற்குச் சந்நிதியில் தொங்கும் மணிகளுக்கு நாக்கே இல்லை. அவை ஏன் ஒலிக்கக்கூடாது என்று நீங்கள் நினைக்கிறீர்கள்? உங்கள் யூகத்தை எழுதுங்கள் 👇",
 en="A temple with two gopurams. In the western sanctum no one speaks, and the bronze bells hang with no tongue inside. Within sits the lion who made the world tremble, yet his eyes are calm. How did his fury fade? What did a sage ask for? Why must the bells never ring? This Short only asks; the answer is in the linked full video (Parthasarathy Temple, Thiruvallikeni, Chennai, Part 2). Tamil with English subtitles: turn on CC.",
 extra_tags=["tongueless bell", "silent bells temple", "narasimha temple chennai", "yoga narasimha", "narasimha calm eyes", "western sanctum", "five perumal", "temple mystery tamil"],
 tail="",
 hashtags="#ParthasarathyTemple #Thiruvallikeni #Triplicane #Narasimha #Perumal #TamilShorts #ChennaiTemples #Ascension #TempleMystery"),
"2": dict(
 titles=["பறக்கத் தயாரான பெருமாள்?! திருவல்லிக்கேணி கருடன் மர்மம் | Parthasarathy Temple #Shorts",
         "ஆயிரம் ஆண்டு இழுபறி! யானை கதறிய ஒரே பெயர் | Gajendra Moksham Triplicane #Shorts",
         "மின்னலை விட வேகமாக இறங்கிய இறைவன்! | Perumal Ready to Fly #Shorts"],
 cover="cover_short2_1080x1920.jpg",
 hook="பறக்கத் தயாரான பெருமாள்?!",
 d1="ஒரு தடாகம், ஒரு தாமரை, ஒரு யானை. திடீரென்று ஒரு பிடி! ஆயிரம் ஆண்டு இழுபறி என்கிறது புராணம். யானை ஒரே ஒரு பெயரைக் கதறியது, வானம் பிளந்தது. இன்றும் சென்னை திருவல்லிக்கேணியில் ஒரு பெருமாள் புறப்படத் தயாராக நிற்கிறார். யாருக்காக?",
 body=["இந்தக் குறும்படத்தில் நீங்கள் காண்பவை: ஒரு தடாகம், ஒரு தாமரை, ஒரு யானை; திடீரென்று ஒரு பிடி, ஆயிரம் ஆண்டுகள் நீடித்த இழுபறி என்கிறது புராணம்; தன் பலமும் கூட்டமும் அகங்காரமும் தீர்ந்தபோது, அந்த யானை ஒரே ஒரு பெயரைக் கதறிய தருணம்; வானம் பிளந்து, மின்னலை விட வேகமாக இறைவன் இறங்கி வந்த காட்சி; சென்னை திருவல்லிக்கேணிக் கோயிலில் இன்றும் அதே கோலத்தில் புறப்படத் தயாராக நிற்கும் ஒரு பெருமாள்; அந்த ஒரு நொடியைக் காண, காட்டில் தவம் இருந்த ஒரு முனிவர்.",
       "இறைவன் அந்த முனிவருக்கு என்ன காட்டினார்? அவர் யாருக்காக அப்படி நிற்கிறார்? இந்தக் குறும்படம் கேள்விகளை மட்டுமே எழுப்புகிறது; விடையை இங்கே சொல்லவில்லை. அது முழு வீடியோவில் இருக்கிறது."],
 cues=["தடாகம், தாமரை, யானை", "திடீரென்று ஒரு பிடி", "ஒரே ஒரு பெயர்", "வானம் பிளந்தது", "புறப்படத் தயாரான பெருமாள்", "முனிவரின் தவம்", "யாருக்காக நிற்கிறார்?"],
 bullets=["தடாகம், தாமரை, யானை, திடீர்ப் பிடி", "யானை கதறிய ஒரே ஒரு பெயர்", "வானம் பிளந்து இறங்கி வந்த இறைவன்", "திருவல்லிக்கேணியில் இன்றும் புறப்படத் தயாராக நிற்கும் பெருமாள்", "தவம் இருந்த முனிவர்"],
 comment_q="இன்றைய கேள்வி: திருவல்லிக்கேணிக் கோயிலில் ஒரு பெருமாள் புறப்படத் தயாராக நிற்கிறார். அவர் யாருக்காக அப்படி நிற்கிறார் என்று நினைக்கிறீர்கள்? உங்கள் யூகத்தை எழுதுங்கள் 👇",
 en="A pond, a lotus, an elephant. Suddenly, a grip: the legend speaks of a struggle lasting a thousand years. When his strength, his herd and his pride were spent, the elephant cried out one name, and the sky split open. Even today, at the Thiruvallikeni temple in Chennai, a Perumal stands ready to depart in that very pose. For whom? This Short only asks; the answer is in the linked full video (Parthasarathy Temple, Part 2). Tamil with English subtitles: turn on CC.",
 extra_tags=["gajendra moksham", "elephant and crocodile story", "garuda perumal", "perumal ready to fly", "lotus elephant legend", "marichi penance", "thousand year struggle", "temple mystery tamil"],
 tail="",
 hashtags="#ParthasarathyTemple #Thiruvallikeni #Triplicane #Perumal #Garuda #GajendraMoksham #TamilShorts #ChennaiTemples #Ascension #TempleMystery"),
}


def build(sid):
    p = P[sid]
    D = f"output/Ascention/parthasarathy-part2-short-{sid}"
    L = json.load(open(f"{D}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
    def ts(t):
        return f"{int(t // 60):02d}:{int(t % 60):02d}"
    chap = "\n".join(f"{ts(c['start_s'])} {n}" for c, n in zip(L, p["cues"]))
    desc = f"""{p['d1']}
Parthasarathy Temple, Triplicane (Thiruvallikeni), Chennai: a teaser Short. The answer is in the linked video.

""" + "\n\n".join(p["body"]) + f"""

⏱ இந்த வீடியோவில்:
{chap}

🔥 இந்தக் குறும்படத்தில் என்ன இருக்கிறது?
""" + "\n".join("• " + b for b in p["bullets"]) + f"""

▶️ முழு வீடியோ (கீழே உள்ள இணைப்பு): {{LONG_LINK}}

💬 உங்கள் கருத்து: {p['comment_q'].split(': ', 1)[1].replace(' உங்கள் யூகத்தை எழுதுங்கள் 👇', '')} உங்கள் யூகத்தை, கீழே கமெண்டில் சொல்லுங்கள்.

📖 நம்பிக்கை எது, ஆதாரம் எது?
இங்கே சொல்லப்படுபவை கோயில் மரபு மற்றும் தலபுராணமாகச் சொல்லப்படும் கதைகள்; அவை மரபாகவே சொல்லப்படுகின்றன. காட்சிகள் அனைத்தும் கலைஞரின் கற்பனை (AI உதவியுடன் உருவாக்கப்பட்ட ஓவியக் காட்சிகள்), உண்மையான புகைப்படங்கள் அல்ல; குரலும் AI மூலம் உருவாக்கப்பட்டது.

{OUTRO}

🔔 சப்ஸ்கிரைப் செய்து, பெல் ஐகானை அழுத்தினால், அடுத்த கதை வந்தவுடன் உங்களுக்குத் தெரியும்.

🌐 English: {p['en']}

Keywords: parthasarathy temple, triplicane temple, thiruvallikeni,{{KW108}} chennai temples, perumal temple tamil, tamil shorts

{p['hashtags']}"""
    desc = desc.replace("{KW108}", " 108 divya desam,")
    base = list(BASE_TAGS)
    tags = base[:-1] + p["extra_tags"][: 27 - len(BASE_TAGS) + 1 - 0] + ["shorts"]
    tags = tags[:27]
    assert 25 <= len(tags) <= 27, len(tags)
    n = len(desc)
    # YouTube counts the placeholder as the real link (~43 chars); keep the length inside 2,400-3,000 either way
    n_real = n + 2 * (43 - len("{LONG_LINK}"))
    print("LEN", n); assert 2400 <= n <= 3000 and 2400 <= n_real <= 3000, (sid, n, n_real)
    tag_chars = sum(len(t) for t in tags) + 2 * len(tags)
    txt = f"""UPLOAD PACK, parthasarathy-part2-short-{sid}  (Ascension - The Sacred Journey; Tamil Short, teaser of the Part 2 long video)
============================================================
FILES (this folder)
  Video     : parthasarathy-part2-short-{sid}.mp4   (1080x1920, burned Tamil captions; SFX + music bed)
  Backup    : parthasarathy-part2-short-{sid}_nosfx.mp4 (no sound effects, only if wanted)
  Subtitles : parthasarathy-part2-short-{sid}.ta.srt  and  parthasarathy-part2-short-{sid}.en.srt  (upload BOTH)
  Cover     : ..\\parthasarathy-part2\\{p['cover']}  (made by the cover agent; not built here)

TITLES (100 characters or fewer; #1 matches the cover hook "{p['hook']}")
""" + "\n".join(f"  {i}. {t}   [{len(t)}]" for i, t in enumerate(p["titles"], 1)) + f"""
  Alternates #2 / #3 are for a title test. Shorts title differs from the long video's title on purpose.

DESCRIPTION ({n} characters)
------------------------------------------------------------
{desc}
------------------------------------------------------------

TAGS ({len(tags)} tags, {tag_chars} characters)
{", ".join(tags)}

PINNED COMMENT (post, then Pin)
{p['comment_q']}
▶️ முழு வீடியோ: {{LONG_LINK}}

TEASER CHECK
  - Never answers: no reason for the tongueless bells, no account of how the fury faded, not the sage's request (Short 1); not the name the elephant called, not for whom the Perumal stands ready, not what the sage was shown (Short 2).
  - CTA wording = "linked video" only (spoken + description). No other video is linked.
  - Every claim in title, description and tags is in the Short's own spoken text (SHORTS.md cues (Part 2)) or is the plain identity of the temple (Parthasarathy, Thiruvallikeni) already used by the cover.
  - Honest labels: pictures are artist's imagination (AI), voice is AI; both stated in the description.

UPLOAD CHECKLIST (manual in YouTube Studio)
  [ ] Replace {{LONG_LINK}} (description + pinned comment) with the Part 2 long video URL after it is uploaded.
  [ ] Tick "Altered or synthetic content" (AI voice + AI visuals).
  [ ] Language: Tamil (title/description and audio). Upload .ta.srt (Tamil) and .en.srt (English) as subtitles.
  [ ] Shorts have no custom thumbnail in the app: the cover is the feed image / first-frame reference; use the file above where Studio allows it.
  [ ] Post the pinned comment, pin it.
  [ ] Before upload, ask a native Tamil speaker to check the wording.
"""
    open(f"{D}/UPLOAD_PACK.txt", "w", encoding="utf-8").write(txt)
    print(sid, "desc", n, n_real, "tags", len(tags), "titles", [len(t) for t in p["titles"]])


for s in ("1", "2"):
    build(s)
