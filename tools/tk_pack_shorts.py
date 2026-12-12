r"""UPLOAD_PACK.txt for each Thirukkadaiyur Short (titles, 2.4-3k description, 25-27 tags, pinned question) per UPLOAD_STANDARD.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tk_shorts_data import SHORTS  # noqa: E402

P = r"D:\Claude Project\Perumal\thirukkadaiyur"
PLACE = ("திருக்கடையூர் (பழைய பெயர் திருக்கடவூர்) மயிலாடுதுறையிலிருந்து கிழக்கே, கடலுக்கு அருகில், காவிரியின் தென்கரையில் இருக்கும் சிவத் தலம். "
         "அப்பர், சம்பந்தர், சுந்தரர் ஆகிய தேவார மூவரும் பாடிய கோயில். சிவன் தீயவர்களை அடக்கிய எட்டு அட்ட வீரட்டானத் தலங்களில் ஒன்று. "
         "மூலவர் அமிர்தகடேஸ்வரர்; அம்மன் அபிராமி.")
FULL = ("முழு வீடியோவில் இந்தக் கோயிலின் ஏழு அதிசயங்களையும், ஒவ்வொன்றும் மரபா, கல்வெட்டுச் சான்றா, இன்றும் நடப்பதா என்று பிரித்துச் சொல்லியிருக்கிறோம்: "
        "மறைந்திருக்கும் எமன், லிங்கத்தின் மேல் தழும்பு, எமன் இல்லாத உலகம், கல்லில் எழுதிய வணிகரின் பெயர், கோயில் பெயரிலேயே ஒரு ரகசியம், "
        "அமாவாசையில் நிலவு, இன்றும் தொடரும் அறுபதாம் கல்யாணம்.")
OUTRO = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய... எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
DISC = ("குறிப்பு: இந்த Short ஒரு முன்னோட்டம். மரபுக் கதைகள் \"மரபு\" என்றும், பதிப்புகள் வேறுபடும் இடங்கள் \"பதிப்புகள்\" என்றும் குறிக்கப்பட்டுள்ளன. "
        "காட்சிகள் AI சித்தரிப்பு (கலைஞரின் கற்பனை); நிஜப் படங்கள் Wikimedia Commons. குரல் AI. முழு விளக்கம் முழு வீடியோவில்.")
BASE_TAGS = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "thirukkadaiyur", "thirukkadavur", "thirukadaiyur temple",
             "amirthaghateswarar temple", "abirami amman", "shiva temple tamil", "tamilnadu temples", "famous temples in tamilnadu", "temple documentary tamil",
             "kovil varalaru", "tamil spiritual", "mayiladuthurai temples", "temple mystery tamil", "tamil shorts", "tamil devotional", "shiva temples of tamilnadu", "திருக்கடையூர்"]
HASH = "#Shorts #Thirukkadaiyur #திருக்கடையூர் #AmirthaghateswararTemple #ShivaTemple #TamilTemples #KovilVaralaru #TempleMystery #AscensionTheSacredJourney #TamilSpiritual"

META = {
    1: dict(line2="Thirukkadaiyur Markandeya story: a 16-year-old boy, Yama's noose and a lingam. Tradition and stone evidence kept separate; watch the full video linked below.",
            titles=["எமன் வந்தான்... சிறுவன் ஓடவில்லை! அடுத்த நொடி? | Thirukkadaiyur Markandeya",
                    "பதினாறு வயது சிறுவன்... எமனுக்கு அஞ்சவில்லை! 😱 | Thirukkadaiyur Markandeya",
                    "லிங்கத்தைக் கட்டிப்பிடித்த சிறுவன்... எமன் வீசிய கயிறு எங்கே? | Markandeya Story"],
            tags=["markandeya story", "kalasamharamurthy", "yama and shiva story", "markandeyan story in tamil"],
            paras=["ஒரு சிறுவன். வயது பதினாறு. இன்றிரவு எமன் வருவான் என்பது அவனுக்கே தெரியும். ஆனாலும் அவன் ஓடவில்லை; ஒரு லிங்கத்தின் முன் அமர்ந்திருந்தான். இந்தச் சிறிய முன்னோட்டத்தில், மார்க்கண்டேயன் கதையின் தொடக்கத்தை மரபு சொல்கிறபடி சொல்லியிருக்கிறோம்.",
                   "பெற்றோரிடம் கேட்கப்பட்ட ஒரு கேள்வி, அவர்கள் தேர்ந்தெடுத்த பதில், பதினாறாவது வயதின் நாள் எப்படித் தீர்மானமானது என்பதெல்லாம் இங்கே ஒரு சுருக்கமாக வருகிறது. கதையின் உச்சத்தில், எமன் வீசிய கயிறு எங்கே விழுந்தது, அடுத்த நொடி என்ன நடந்தது என்பதை, முழு வீடியோவில் பாருங்கள்.",
                   "கிட்டத்தட்ட ஆயிரம் ஆண்டு பழைய கல்வெட்டிலும் இந்தச் சிறுவன் பெயரில் ஒரு மடம் இருந்தது. எது கதை, எது கல்லில் எழுதிய உண்மை என்பதை முழு வீடியோவில் தனித்தனியாகப் பிரித்துச் சொல்லியிருக்கிறோம்."],
            topics=["மார்க்கண்டேயன் கதை", "காலசம்ஹார மூர்த்தி என்ற பெயர்", "பதினாறு வயதும் எமனும்", "மரபும் கல்வெட்டும்"],
            pin="எமன் வீசிய அந்தக் கயிறு எங்கே போய் விழுந்திருக்கும்? உங்கள் ஊகத்தைக் கமெண்டில் சொல்லுங்கள்! 👇"),
    2: dict(titles=["இந்தக் கோயில் பெயருக்குள் ஒரு குடம்! அதில் என்ன? | Amirthaghateswarar Thirukkadaiyur",
                    "அமிர்தகடேஸ்வரர் பெயரில் ஒரு ரகசியம்! 😱 திருக்கடையூர் | Amirtha Kudam",
                    "அமுதக் குடம் இங்கே எப்படி வந்தது? இரண்டு பதிப்புகள் | Thirukkadaiyur Temple"],
            tags=["amirthaghateswarar", "amrit kudam story", "vinayagar nectar pot", "milk ocean churning story", "ayush temple tamil"],
            paras=["இந்தக் கோயிலின் இறைவன் பெயருக்குள்ளேயே ஒரு குடம் ஒளிந்திருக்கிறது! அமிர்தம் என்றால் அமுதம்; கடம் என்றால் குடம். அமிர்தகடேஸ்வரர் என்ற பெயரின் பொருள் இந்த Short-இல் ஒரு முன்னோட்டமாக வருகிறது.",
                   "மரபின்படி, பாற்கடலைக் கடைந்தபோது வெளிவந்த அமுதக் குடத்தை விநாயகர் இங்கே கொண்டு வந்தார் என்கிறார்கள். அதன் பிறகு என்ன நடந்தது என்பதில் கதை இரண்டு பதிப்புகளாகப் பிரிகிறது. ஒரு பதிப்பை இங்கே சொல்லியிருக்கிறோம்; இன்னொன்றையும், இந்தக் கதைகள் ஒரே செய்தியைச் சொல்கின்றனவா என்பதையும் முழு வீடியோவில் பாருங்கள்.",
                   "அமுதமும் இங்கே, மரணத்தை உதைத்த கதையும் இங்கே. இரண்டும் ஒரே கோயிலில் இருப்பது ஏன்? இந்தக் கோயில் ஆயுளுக்கான தலமாக ஏன் கருதப்படுகிறது? முழு வீடியோவில் விளக்கம் உண்டு."],
            topics=["அமிர்தகடேஸ்வரர் பெயரின் பொருள்", "அமுதக் குடமும் விநாயகரும்", "இரண்டு பதிப்புகள்", "ஆயுளுக்கான தலம்"],
            pin="இந்த இரண்டு கதைகளும் சொல்லும் ஒரே செய்தி என்ன? ஊகிக்க முடிகிறதா? கமெண்டில் எழுதுங்கள்! 👇"),
    3: dict(titles=["அமாவாசை இரவில் \"இன்று பௌர்ணமி\" என்ற பூசாரி! 😱 திருக்கடையூர் | Abirami Anthadhi",
                    "எழுபத்தொன்பதாவது பாடல்... வானத்தில் என்ன நடந்தது? | Abirami Bhattar Thirukkadaiyur",
                    "உறியில் அமர்ந்து பாடிய பட்டர்... அந்த இரவு என்ன ஆனது? | Abirami Anthadhi Story"],
            tags=["abirami anthadhi", "abirami bhattar", "abirami bhattar story", "abirami anthadhi story in tamil", "amavasai pournami story"],
            paras=["அன்று அமாவாசை. வானம் கும்மிருட்டு. ஆனால் ஒரு கோயில் பூசாரி, தஞ்சை மன்னருக்கு முன்னால், \"இன்று பௌர்ணமி\" என்று சொல்லிவிட்டார்! இது அபிராமி பட்டரின் மரபுக் கதையின் முன்னோட்டம்.",
                   "மன்னரின் கோபம், தண்டனை என்ன என்பதில் வேறுபடும் பதிப்புகள், தீக்குழிக்கு மேல் கட்டப்பட்ட உறி, ஒவ்வொரு பாடல் முடியும்போதும் அறுபடும் கயிறு, ஒரு பாடலின் கடைசிச் சொல் அடுத்த பாடலின் முதல் சொல்லாக வரும் அந்தாதி அமைப்பு என்று கதை படிப்படியாக வளர்கிறது.",
                   "எழுபத்தொன்பதாவது பாடல் வந்தபோது வானத்தில் என்ன நடந்தது? அந்த இரவு என்ன காட்டியது? முழு வீடியோவில் பாருங்கள். அந்த நிலவு வரலாற்றுப் பதிவா, மரபுக் கதையா, அந்த நூறு பாடல்கள் உண்மையா என்பதையும் தெளிவாகச் சொல்லியிருக்கிறோம்."],
            topics=["அபிராமி பட்டர் கதை", "அபிராமி அந்தாதி", "அமாவாசை இரவு", "மரபுக் கதையும் உண்மையும்"],
            pin="எழுபத்தொன்பதாவது பாடலில் வானில் என்ன நடந்திருக்கும்? உங்கள் ஊகத்தைச் சொல்லுங்கள்! 👇"),
    4: dict(titles=["ஆயிரம் ஆண்டு கல்வெட்டு... அந்த வணிகரின் இன்னொரு பெயர் என்ன? | Thirukkadaiyur Inscription",
                    "தஞ்சைப் பெரிய கோயிலுக்கும் முன்... கல்லில் ஒரு வணிகர்! 😱 | Chola Inscription",
                    "உதய சந்திரன் அமுதகன்... அவருக்கு இன்னொரு பெயர்? | Thirukkadaiyur Temple"],
            tags=["chola inscriptions", "tamil inscriptions", "rajaraja chola inscription", "udaya chandiran amudhagan", "temple inscription tamil"],
            paras=["ஆயிரம் ஆண்டுகளுக்கு முன், ஒரு வணிகர் திருக்கடையூர் கோயில் சுவரில் தன் பெயரைக் கல்லில் எழுதிவைத்தார். அது தஞ்சைப் பெரிய கோயில் எழுவதற்கும் முன்பு! அந்த வணிகரின் பெயர் உதய சந்திரன் அமுதகன். இந்த Short அந்தக் கல்வெட்டுகளின் முன்னோட்டம்.",
                   "அவர் வாங்கிய நிலம், ஊர்ச்சபை நீக்கிய வரி, ஆண்டுதோறும் கோயிலுக்கு நெல், மூன்று விளக்குகள், அதே சுவரில் பதினேழு பேருக்கு உணவு தரும் இன்னொரு கல்வெட்டு, ஒரு சிறுவனின் பெயரில் ஒரு மடம் என்று கல்லில் பல தகவல்கள் இருக்கின்றன.",
                   "அவருக்கு இருந்த இன்னொரு பெயர் என்ன, அதற்குள் ஒரு கடவுளின் பெயர் எப்படி மறைந்திருக்கிறது, இந்தக் கல்வெட்டுகள் எதை நிரூபிக்கின்றன, எதை நிரூபிக்கவில்லை என்பதை முழு வீடியோவில் நேர்மையாகச் சொல்லியிருக்கிறோம்."],
            topics=["திருக்கடையூர் கல்வெட்டுகள்", "ராஜராஜ சோழன் காலம்", "வணிகர் கொடுத்த நிலமும் விளக்குகளும்", "கதை எது, சான்று எது"],
            pin="அந்த வணிகரின் இன்னொரு பெயர் என்னவாக இருக்கும்? ஊகியுங்கள்! 👇"),
}


def main():
    for n, m in META.items():
        S = SHORTS[n]
        tags = BASE_TAGS + m["tags"]
        tags_s = ", ".join(tags)
        desc = (f"{S['cover']} 🔥 {S['title']}\n"
                f"{m['line2'] if m.get('line2') else 'Thirukkadaiyur Temple teaser: ' + m['titles'][0].split('|')[-1].strip() + '. Full explanation, story and evidence kept separate: watch the full video linked below.'}\n\n"
                + "\n\n".join(m["paras"]) + "\n\n" + PLACE + "\n\n" + FULL + "\n\n"
                "முக்கிய தலைப்புகள்:\n" + "\n".join("• " + t for t in m["topics"]) + "\n\n"
                "▶️ முழு வீடியோ (இந்த Short-க்குக் கீழே இணைக்கப்பட்டுள்ளது): [LONG VIDEO LINK]\n\n"
                "👉 Subscribe செய்யுங்கள் | Like | Comment | Share\n\n" + OUTRO + "\n\n"
                "Keywords: Thirukkadaiyur temple, Thirukkadavur, Amirthaghateswarar temple, Abirami Anthadhi, Markandeya story, Chola inscriptions, Mayiladuthurai temples, Tamil temple story\n\n"
                + HASH + "\n\n" + DISC + "\n")
        out = [f"# UPLOAD PACK - Thirukkadaiyur Short {n}: {S['cover']}", "",
               f"FILES: thirukkadaiyur-short-{n}.mp4 | thirukkadaiyur-short-{n}.ta.srt | thirukkadaiyur-short-{n}.en.srt | cover_short-{n}_1080x1920.jpg", "",
               "TITLES (<= 100 chars; pick one)"] + [f"  {i}. {t}   [{len(t)} chars]" for i, t in enumerate(m["titles"], 1)] + [
               "", f"DESCRIPTION ({len(desc)} chars)", "-" * 40, desc, "-" * 40, "",
               f"TAGS ({len(tags)} tags, {len(tags_s)} chars)", tags_s, "",
               "PINNED COMMENT (post, then Pin)", m["pin"] + "\n▶️ முழு வீடியோ: [LONG VIDEO LINK]", "",
               "STUDIO CHECKLIST: set the long video as this Short's Related video. Altered/synthetic content = YES (AI voice + AI images). Language Tamil. Upload the .ta.srt and .en.srt. Replace [LONG VIDEO LINK] after the long video is published.", ""]
        open(os.path.join(P, f"short-{n}", "UPLOAD_PACK.txt"), "w", encoding="utf-8").write("\n".join(out))
        print(n, len(desc), len(tags), len(tags_s), [len(t) for t in m["titles"]])


if __name__ == "__main__":
    main()
