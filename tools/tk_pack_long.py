import re
P = r"D:\Claude Project\Perumal\thirukkadaiyur"
TITLES = [
 "மரணத்தை உதைத்த கடவுள்? 😱 திருக்கடையூர் 7 அதிசயங்கள் | Thirukkadaiyur Temple Mystery",
 "திருக்கடையூர்: கதை எது? கல்வெட்டு எது? | Thirukkadaiyur Amirthaghateswarar Temple",
 "16 வயதில் எமன் வந்தால்? மார்க்கண்டேயன் & 1000 ஆண்டு கல்வெட்டு | Thirukkadaiyur",
]
CHAPTERS = [("0:00", "ஒரு சிறுவனுக்காக மரணத்தையே உதைத்த கடவுள்"), ("0:34", "திருக்கடையூர் எங்கே இருக்கிறது?"),
            ("1:02", "அதிசயம் 1: மறைந்திருக்கும் எமன்"), ("2:19", "அதிசயம் 2: லிங்கத்தின் மேல் தழும்பு"),
            ("2:46", "அதிசயம் 3: எமன் இல்லாத உலகம்"), ("3:44", "அதிசயம் 4: கல்லில் எழுதிய பெயர்"),
            ("6:13", "அதிசயம் 5: கோயில் பெயரிலேயே ஒரு ரகசியம்"), ("6:52", "அதிசயம் 6: அமாவாசையில் நிலவு"),
            ("9:01", "அதிசயம் 7: இன்றும் தொடரும் கல்யாணம்"), ("9:30", "அந்த இரண்டுக்கும் நடுவில் நம் வாழ்க்கை")]
TAGS = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "thirukkadaiyur", "thirukkadavur", "thirukadaiyur temple",
        "amirthaghateswarar temple", "abirami amman", "abirami anthadhi", "markandeya story", "kalasamharamurthy", "yama and shiva story",
        "shiva temple tamil", "tamilnadu temples", "famous temples in tamilnadu", "temple documentary tamil", "kovil varalaru",
        "tamil spiritual", "chola inscriptions", "60th birthday temple", "sashtiabdapoorthi", "sathabhishekam", "mayiladuthurai temples",
        "திருக்கடையூர்", "அபிராமி அந்தாதி"]
HASH = "#Thirukkadaiyur #திருக்கடையூர் #AmirthaghateswararTemple #AbiramiAnthadhi #Markandeya #ShivaTemple #TamilTemples #KovilVaralaru #CholaInscriptions #AscensionTheSacredJourney #TamilSpiritual"
PIN = ("உங்களுக்கு மிகவும் பிடித்த அதிசயம் எது? எண் மட்டும் எழுதுங்கள்: 1 மறைந்திருக்கும் எமன், 2 லிங்கத் தழும்பு, 3 எமன் இல்லாத உலகம், "
       "4 கல்லில் எழுதிய பெயர், 5 கோயில் பெயரின் ரகசியம், 6 அமாவாசையில் நிலவு, 7 இன்றும் தொடரும் கல்யாணம். "
       "நீங்கள் திருக்கடையூர் சென்றிருக்கிறீர்களா? அங்கே கண்டதை கமெண்டில் சொல்லுங்கள்! 👇")
DESC = f"""ஒரு சிறுவனுக்காக மரணத்தையே காலால் உதைத்த கடவுள் - இது வெறும் கதையா? அல்லது கல்லில் எழுதிய வரலாறா? 🔥
Thirukkadaiyur Amirthaghateswarar Temple: 7 wonders, the Markandeya story, Abirami Anthadhi and 1000-year-old Chola inscriptions, story and evidence kept separate.

மயிலாடுதுறையிலிருந்து கிழக்கே, கடலுக்கு அருகில் இருக்கும் திருக்கடையூர் - பழைய பெயர் திருக்கடவூர். காவிரியின் தென்கரைத் தலம். அப்பர், சம்பந்தர், சுந்தரர் என்ற தேவார மூவரும் பாடிய கோயில். சிவன் தீயவர்களை அடக்கிய எட்டு அட்ட வீரட்டானத் தலங்களில் ஒன்று.

ஒரு சிறுவன். பதினாறு வயது. இன்றிரவு எமன் வருவான் என்று அவனுக்கே தெரியும். அவன் ஓடவில்லை; ஒரு லிங்கத்தை இறுகக் கட்டிப்பிடித்தான். அடுத்த நொடி என்ன நடந்தது? அதனால்தான் இங்கே இறைவனுக்குக் காலசம்ஹார மூர்த்தி என்ற பெயர் வந்தது என்கிறது மரபு.

ஏழு அதிசயங்கள்: ஒவ்வொன்றும் மரபா, கல்வெட்டுச் சான்றா, இன்றும் நடப்பதா என்று பிரித்துச் சொல்லியிருக்கிறோம். எமன் இல்லாத உலகம் என்ன ஆனது? ராஜராஜ சோழன் காலத்து வணிகரின் கல்வெட்டு எதைச் சொல்கிறது? அமாவாசை இரவில் அபிராமி பட்டர் பாடிய நூறு பாடல்களின் கதை என்ன? ஏன் இன்றும் அறுபது, எண்பது வயது கொண்டாட்டத்துக்கு இங்கே கூட்டம் கூடுகிறது?

நாங்கள் தெளிவாகச் சொல்வது: எமன் உதைபட்டான் என்பது நம்பிக்கை. அதற்குக் கல்வெட்டு இல்லை. ஆனால், இந்த நம்பிக்கை ஆயிரம் ஆண்டுகளுக்கு மேல் பழையது என்பதற்கும், அந்தப் பெயரைத் தன் பெயராக வைத்துக்கொண்ட ஒரு வணிகர் வாழ்ந்தார் என்பதற்கும் கல்லில் ஆதாரம் இருக்கிறது.

முக்கிய தலைப்புகள்:
• திருக்கடையூர் அமிர்தகடேஸ்வரர் கோயில் வரலாறு, தல புராணம்
• மார்க்கண்டேயன் கதை, காலசம்ஹார மூர்த்தி, எமன் இல்லாத உலகம்
• உதய சந்திரன் அமுதகன் கல்வெட்டுகள்
• அபிராமி பட்டர், அபிராமி அந்தாதி, அமாவாசை நிலவு
• அறுபதாம் கல்யாணம், சதாபிஷேகம்

⏱️ CHAPTERS
""" + "\n".join(f"{t} {n}" for t, n in CHAPTERS) + f"""

👉 Subscribe செய்யுங்கள் | Like | Comment | Share

இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய... எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.

Keywords: Thirukkadaiyur temple history, Thirukkadavur, Amirthaghateswarar temple, Abirami Anthadhi, Markandeya and Yama story, Chola inscriptions, Mayiladuthurai temples, Tamil temple documentary

{HASH}

குறிப்பு: இந்த வீடியோவில் மரபுச் செய்திகள் "மரபு" என்றும், கல்வெட்டுச் சான்றுகள் "கல்வெட்டு" என்றும் தனியாகக் குறிக்கப்பட்டுள்ளன. பதிப்புகள் வேறுபடும் இடங்களைச் சொல்லியிருக்கிறோம். காட்சிகள் AI சித்தரிப்பு (கலைஞரின் கற்பனை), நிஜப் படங்கள் Wikimedia Commons (திரையில் காட்டப்பட்ட credit படி). குரல் AI. ஆதாரம்: பாலசுப்பிரமணியம் (Middle Chola Temples), கோயில் கல்வெட்டுகள், தேவாரம்.
"""
tags_s = ", ".join(TAGS)
out = ["# UPLOAD PACK - Thirukkadaiyur long video (thirukkadaiyur_long.mp4, 10:06)", "",
       "TITLES (pick one; <= 100 chars each)"] + [f"  {i}. {t}   [{len(t)} chars]" for i, t in enumerate(TITLES, 1)] + [
       "", "THUMBNAIL: thirukkadaiyur_long.thumb.jpg (1280x720) - boy gripping the lingam, rope glowing; hook 'மரணத்தை உதைத்தவர்?!' + badge 'திருக்கடையூர்'", "",
       f"DESCRIPTION ({len(DESC)} chars)", "-" * 40, DESC, "-" * 40, "",
       f"TAGS ({len(TAGS)} tags, {len(tags_s)} chars)", tags_s, "",
       "PINNED COMMENT (post, then Pin)", PIN + "\n▶️ [RELATED VIDEO LINK]", "",
       "SUBTITLES: upload thirukkadaiyur_long.ta.srt and thirukkadaiyur_long.en.srt in Studio > Subtitles. Timings come from speech recognition of your video, text corrected against the on-screen captions: NEEDS a native Tamil proofread before upload.", "",
       "NOTES: (1) the video says \"the same question we asked in our Shorts\" at 2:46 (wonder 3): check that Short exists and is still public. (2) on-screen date at 6:12 reads 1279 CE for the end of Chola rule; the speech recognition heard 1299: please confirm against your script. (3) the 1958 print caption near 7:30: please confirm the year.", "",
       "STUDIO CHECKLIST: Altered/synthetic content = YES (AI voice + AI images). Language Tamil. Category: Education or People & Blogs. Add the 4 Shorts as related videos after they are published.", ""]
open(P + r"\UPLOAD_PACK_long.txt", "w", encoding="utf-8").write("\n".join(out))
print(len(DESC), len(tags_s), [len(t) for t in TITLES])
