import json, re
B = "D:/Claude Project/Perumal/"
OUT = "C:/Users/Radhika/Mana_Vizhippunarvu/output/Ascention/"
LBL = {
1: ["கோயிலின் அடியில் ஆறு ரகசிய அறைகள்", "உச்சநீதிமன்றத்தின் விசித்திர உத்தரவு", "இருட்டுக்குள் இறங்கிய ஏழு பேர் குழு", "விளக்கொளியில் மின்னிய தங்கம்", "பேசவே இல்லாத குழு", "ஒரே ஒரு அறையின் முன்", "தள்ளினார்கள், இழுத்தார்கள்", "கதவின் பின்னால் என்ன?", "ஒரு கதவு, இரண்டு நாகங்கள்", "முழு விடை நீண்ட வீடியோவில்", "சப்ஸ்கிரைப் செய்யுங்கள்"],
2: ["ஒரு லட்சம் கோடி மதிப்பு?", "பதினெட்டு அடித் தங்கச் சங்கிலி", "ஐநூறு கிலோ தங்க அடுக்கு", "இரண்டாயிரம் ஆண்டு பழைய நாணயங்கள்", "தங்கத் தேங்காய் ஓடு, கிரீடங்கள்", "எடை போடப்பட்டுப் பதிவு செய்யப்பட்டது", "\"நாங்கள் வெறும் காவலர்கள்\"", "அதிகாரப்பூர்வக் கணக்கு அல்ல", "எங்கிருந்து வந்த செல்வம்?", "இதைவிடப் பெரிய மர்மம்", "முழு விடை நீண்ட வீடியோவில்", "சப்ஸ்கிரைப் செய்யுங்கள்"],
3: ["பூட்டு இல்லை, தாழ்ப்பாள் இல்லை", "B அறையை நோக்கி", "இரும்புக் கம்பிக் கதவு", "மரக்கதவு", "மூன்றாவது இரும்புக் கதவு", "இரண்டு நாகங்கள்", "யார் மூடினார்கள்?", "கதவை உடைக்கலாமா?", "உச்சநீதிமன்ற உத்தரவு", "இன்றுவரை திறக்கப்படவில்லை", "முழு விடை நீண்ட வீடியோவில்", "சப்ஸ்கிரைப் செய்யுங்கள்"],
}
D = {
1: dict(
 hook="திருவனந்தபுரம் பத்மநாபசுவாமி கோயிலின் அடியில் ஆறு ரகசிய அறைகள்! 2011-இல் உச்சநீதிமன்றம் உத்தரவிட்டது: \"உள்ளே என்ன இருக்கிறது? முதலில், பட்டியல் எடுங்கள்!\" ஆனால் ஆறு அறைகளில் ஒன்றின் கதவு மட்டும் இம்மியளவும் அசையவில்லை. ஏன்?",
 en="Padmanabhaswamy Temple, Thiruvananthapuram: six secret chambers, a Supreme Court order and one door that would not move. A Short; the full answer is in the linked long video.",
 sees="உச்சநீதிமன்றம் இட்ட \"பட்டியல் எடுங்கள்\" உத்தரவு; விளக்குகளுடன் இருட்டுக்குள் இறங்கிய ஏழு பேர் குழு; விளக்கொளியில் மின்னிய தங்கம்; ஆறு அறைகளில் ஒன்றின் முன் அவர்கள் அப்படியே நின்றது; தள்ளியும் இழுத்தும் அசையாத கதவு.",
 tease="கதை அங்கே முடியவில்லை. அந்தக் கதவின் பின்னால் என்ன இருக்கிறது? ஏன் நீதிமன்றமே நிறுத்தியது? ஒரு கதவு, இரண்டு நாகங்கள், பூட்டே இல்லை. இந்த மர்மம் இன்றும் தீரவில்லை. முழு விடை நீண்ட வீடியோவில் இருக்கிறது.",
 bullets=["2011 உச்சநீதிமன்ற உத்தரவு: \"உள்ளே என்ன இருக்கிறது? பட்டியல் எடுங்கள்!\"", "ஏழு பேர் குழு இருட்டுக்குள் இறங்கிய காட்சி", "ஆறு அறைகளில், இம்மியளவும் அசையாத ஒரே ஒரு கதவு", "இரண்டு நாகங்கள், பூட்டே இல்லை என்ற மர்மம்"],
 q="அந்தக் கதவின் பின்னால் என்ன இருக்கும்? ஏன் நீதிமன்றமே நிறுத்தியது என்று நினைக்கிறீர்கள்? கீழே எழுதுங்கள்",
 enlong="Six secret chambers lie beneath the temple. In 2011 the Supreme Court ordered a list of what is inside. A seven-member team went down with lamps and found gold, but one door would not move however hard they pushed. Two cobras, no lock. This Short only raises the questions; the answers are in the linked long video (Padmanabhaswamy Temple, Part 1). Tamil with English subtitles: turn on CC.",
 kw="padmanabhaswamy temple, thiruvananthapuram, vault b, six chambers, supreme court 2011, tamil shorts",
 tags="Padmanabhaswamy Temple, Sree Padmanabhaswamy, பத்மநாபசுவாமி கோயில், திருவனந்தபுரம், Thiruvananthapuram, Trivandrum temple, Padmanabhaswamy temple vault, Vault B, Kallara B, six secret chambers, Supreme Court 2011 temple, temple treasure, Travancore royal family, Anantha Padmanabha, Vishnu temple, Tamil temple stories, Ascension The Sacred Journey, 108 Divya Desam, Kerala temples, temple mystery Tamil, கோயில் ரகசியம், Hindu temple history, ancient India mystery, Tamil devotional documentary, Shorts, Tamil Shorts, Padmanabhaswamy Mystery",
 check="Never answers: nothing is said about what is behind the door or why the court stopped it; only the questions and the two cobras on the door."),
2: dict(
 hook="ஒரு கோயிலின் அடியில் இருந்த பொக்கிஷத்தின் மதிப்பு, ஊடகங்களின்படி ஒரு லட்சம் கோடிக்கும் மேல்! பதினெட்டு அடி நீளத் தங்கச் சங்கிலி, மாணிக்கம் பதித்த தங்கத் தேங்காய் ஓடு... இவை யாருடைய செல்வம்? அரச குடும்பம் சொன்னது: \"நாங்கள் வெறும் காவலர்கள்!\"",
 en="Padmanabhaswamy Temple, Thiruvananthapuram: an 18-foot gold chain, a ruby-set gold coconut shell, and a royal family that says it is not theirs. Full answer: linked long video.",
 sees="பதினெட்டு அடித் தங்கச் சங்கிலி; ஐநூறு கிலோ தங்க அடுக்கு; பொன் நாணயங்கள்; மாணிக்கம் பதித்த தங்கத் தேங்காய் ஓடு; கிரீடங்கள்.",
 tease="அரச குடும்பம் சொன்னது: \"இது எங்கள் செல்வம் அல்ல. இது பத்மநாபனின் சொத்து. நாங்கள் வெறும் காவலர்கள்!\" உண்மையான மதிப்பு இன்றும் வெளிவரவில்லை. இவ்வளவு செல்வம் எங்கிருந்து வந்தது? யார் கொடுத்தார்கள்? இதைவிடப் பெரிய மர்மம்: ஆறு அறைகளில் ஒன்றை மட்டும் யாராலும் திறக்க முடியவில்லை. முழு விடை நீண்ட வீடியோவில்.",
 bullets=["பதினெட்டு அடி நீளத் தங்கச் சங்கிலி, ஐநூறு கிலோ தங்க அடுக்கு", "அரச குடும்பம்: \"நாங்கள் வெறும் காவலர்கள்!\""],
 q="இவ்வளவு செல்வம் ஒரு கோயிலுக்கு எப்படிச் சேர்ந்திருக்கும்? யார் கொடுத்திருப்பார்கள்? உங்கள் யூகத்தைக் கீழே எழுதுங்கள்",
 enlong="The team found an 18-foot gold chain, a 500-kilo layer of gold, ancient coins and a ruby-set gold coconut shell. Media put the value above one lakh crore rupees (not official). The royal family says: 'We are mere guardians.' The answers are in the linked long video (Padmanabhaswamy Temple, Part 1). Tamil with English subtitles: turn on CC.",
 kw="padmanabhaswamy temple treasure, 18 feet gold chain, thiruvananthapuram, travancore royal family, tamil shorts",
 tags="Padmanabhaswamy Temple, Sree Padmanabhaswamy, பத்மநாபசுவாமி கோயில், திருவனந்தபுரம், Thiruvananthapuram, Trivandrum temple, Padmanabhaswamy temple treasure, 18 feet gold chain, gold coconut shell, 2000 year old coins, one lakh crore treasure, temple treasure, Travancore royal family, Anantha Padmanabha, Vishnu temple, Tamil temple stories, Ascension The Sacred Journey, 108 Divya Desam, Kerala temples, temple mystery Tamil, கோயில் ரகசியம், Hindu temple history, ancient India mystery, Tamil devotional documentary, Shorts, Tamil Shorts, Padmanabhaswamy",
 check="Never answers: where the wealth came from and what is behind the sealed door are only raised as questions. The value is stated as a media estimate, not official."),
3: dict(
 hook="பூட்டு இல்லை. தாழ்ப்பாள் இல்லை. திருகாணி கூடத் தெரியவில்லை. ஆனாலும் பத்மநாபசுவாமி கோயிலின் B அறைக் கதவு திறக்கவே இல்லை! இரும்புக் கம்பிக் கதவு, மரக்கதவு, பிறகு இரண்டு நாகங்கள் கொண்ட மூன்றாவது கதவு. அதை மூடியது எது?",
 en="Padmanabhaswamy Temple, Thiruvananthapuram: three doors to chamber B, two cobras, no lock, and a Supreme Court stay. A Short; the full answer is in the linked long video.",
 sees="B அறைக்குச் செல்லும் மூன்று கதவுகள்: இரும்புக் கம்பிக் கதவு, மரக்கதவு, பிறகு தள்ளியும் இழுத்தும் அசையாத இரும்புக் கதவு; அந்தக் கதவில் இரண்டு நாகங்கள்; கதவை உடைக்கலாமா என்று குழு யோசித்தது; அப்போது வந்த உச்சநீதிமன்ற உத்தரவு.",
 tease="அப்படியானால், அதை மூடியது எது? யார் மூடினார்கள்? எப்போது? உச்சநீதிமன்றம் உத்தரவிட்டது: \"B அறையைத் திறப்பது, மறு உத்தரவு வரும் வரை நிறுத்தி வைக்கப்படுகிறது!\" அன்று மூடிய கதவு, இன்றுவரை திறக்கப்படவில்லை. முழு விடை நீண்ட வீடியோவில்.",
 bullets=["மூன்று கதவுகள்: இரும்புக் கம்பி, மரம், இரும்பு", "இம்மியளவும் அசையாத மூன்றாவது கதவு", "கதவில் இரண்டு நாகங்கள்; பூட்டு, தாழ்ப்பாள், திருகாணி எதுவும் தெரியவில்லை", "உச்சநீதிமன்றத்தின் தடை உத்தரவு"],
 q="பூட்டே இல்லாத கதவை யார் எப்படி மூடியிருப்பார்கள் என்று நினைக்கிறீர்கள்? கீழே எழுதுங்கள்",
 enlong="Three doors lead to chamber B: an iron-bar gate, a wooden door, and a third iron door that did not budge when pushed and pulled. On it, two cobras; no lock, latch or screw visible. As the team considered breaking it, the Supreme Court stayed the opening until further orders, and it has not been opened since. Who closed it? The answers are in the linked long video (Padmanabhaswamy Temple, Part 1). Tamil with English subtitles: turn on CC.",
 kw="padmanabhaswamy temple vault b, two cobras door, thiruvananthapuram, supreme court stay, tamil shorts",
 tags="Padmanabhaswamy Temple, Sree Padmanabhaswamy, பத்மநாபசுவாமி கோயில், திருவனந்தபுரம், Thiruvananthapuram, Trivandrum temple, Padmanabhaswamy temple vault, Vault B, Kallara B, two cobras door, door without lock, Supreme Court stay temple, temple treasure, Travancore royal family, Anantha Padmanabha, Vishnu temple, Tamil temple stories, Ascension The Sacred Journey, 108 Divya Desam, Kerala temples, temple mystery Tamil, கோயில் ரகசியம், Hindu temple history, ancient India mystery, Tamil devotional documentary, Shorts, Tamil Shorts",
 check="Never answers: who closed the door, what the cobras mean and what is inside are only questions. Court order and door details use news-report wording."),
}


def mmss(t):
    t = int(t)
    return f"{t // 60:02d}:{t % 60:02d}"


for n in (1, 2, 3):
    slug = f"padmanabhaswamy-part1-short-{n}"
    d = D[n]
    old = open(B + slug + "/UPLOAD_PACK.txt.bak_v1", encoding="utf-8-sig").read()
    titles = re.search(r"TITLES.*?(?=\n\nDESCRIPTION)", old, re.S).group(0)
    L = json.load(open(OUT + slug + "/voice/timing_ledger.json", encoding="utf8"))["cues"]
    assert len(L) == len(LBL[n]), (n, len(L))
    chap = "\n".join(f"{mmss(c['start_s'])} {l}" for c, l in zip(L, LBL[n]))
    bl = "\n".join("• " + b for b in d["bullets"])
    GOLD = 'தங்கத்தின் மதிப்பு ஊடக மதிப்பீடு மட்டுமே, அதிகாரப்பூர்வக் கணக்கு அல்ல. ' if n == 2 else ''
    desc = f"""{d['hook']}
{d['en']}

இந்தக் குறும்படத்தில் நீங்கள் காண்பவை: {d['sees']}

{d['tease']}

⏱ இந்த வீடியோவில்:
{chap}

🔥 இந்தக் குறும்படத்தில் என்ன இருக்கிறது?
{bl}

▶️ முழு வீடியோ (கீழே உள்ள இணைப்பு): {{LONG_LINK}}

💬 உங்கள் கருத்து: {d['q']}

📌 இந்தக் குறும்படம் ஒரு முன்னோட்டம் மட்டுமே. முழு விடைக்கு நீண்ட வீடியோவைப் பாருங்கள்; எங்கள் சேனலைச் சப்ஸ்கிரைப் செய்யுங்கள்.

📖 நம்பிக்கை எது, ஆதாரம் எது?
இங்கே சொல்லப்படுபவை செய்தி அறிக்கைகள், நீதிமன்றப் பதிவுகள், கோயில் மரபு ஆகியவற்றை அடிப்படையாகக் கொண்டவை; மரபு மரபாகவே சொல்லப்படுகிறது. {GOLD}B அறைக்குள் என்ன இருக்கிறது என்பது யாருக்கும் தெரியாது; இங்கே எதுவும் உறுதியாகக் கூறப்படவில்லை. காட்சிகள் அனைத்தும் கலைஞரின் கற்பனை (AI உதவியுடன் உருவாக்கப்பட்ட ஓவியக் காட்சிகள்), உண்மையான புகைப்படங்கள் அல்ல; குரலும் AI மூலம் உருவாக்கப்பட்டது.

இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.

🌐 English: {d['enlong']}

Keywords: {d['kw']}

#PadmanabhaswamyTemple #Thiruvananthapuram #Padmanabhaswamy #TempleMystery #TamilShorts #Ascension"""
    nt = len(d["tags"].split(", "))
    txt = f"""UPLOAD PACK, {slug}  (Ascension - The Sacred Journey; Tamil teaser Short, companion to the Padmanabhaswamy Part 1 long video; narration v2 2026-11-02)
============================================================
FILES (this folder)
  Video     : {slug}.mp4   (1080x1920, burned Tamil captions; voice + light music bed ONLY, NO sound effects)
  Subtitles : {slug}.ta.srt  and  {slug}.en.srt  (upload BOTH)
  Cover     : see THUMBNAIL.md (Part 1)

{titles}
  Alternates #2 / #3 are for a title test. Shorts title differs from the long video's title on purpose.

DESCRIPTION ({len(desc)} characters)
------------------------------------------------------------
{desc}
------------------------------------------------------------

TAGS ({nt} tags, {len(d['tags'])} characters)
{d['tags']}

PINNED COMMENT (post, then Pin)
இன்றைய கேள்வி: {d['q']} 👇
▶️ முழு வீடியோ: {{LONG_LINK}}

TEASER CHECK
  - {d['check']}
  - End of the Short (spoken + end card): "watch the linked long video" + "subscribe". Description says the same. No other video is linked.
  - Every claim in title, description and tags is in this Short's spoken text (NARRATION.md) or is the plain identity of the temple.
  - Honest labels: pictures are artist's imagination (AI), voice is AI; both stated in the description.

UPLOAD CHECKLIST (manual in YouTube Studio)
  [ ] Replace {{LONG_LINK}} (description + pinned comment) with the Part 1 long video URL after it is uploaded.
  [ ] Tick "Altered or synthetic content" (AI voice + AI visuals).
  [ ] Language: Tamil (title/description and audio). Upload .ta.srt (Tamil) and .en.srt (English) as subtitles.
  [ ] Post the pinned comment, pin it.
  [ ] Before upload, ask a native Tamil speaker to check the wording.
"""
    open(B + slug + "/UPLOAD_PACK.txt", "w", encoding="utf-8-sig").write(txt)
    print(slug, len(desc), nt, "tags", len(d["tags"]), "chars", "OK" if 2400 <= len(desc) <= 3000 and 25 <= nt <= 27 else "CHECK")
