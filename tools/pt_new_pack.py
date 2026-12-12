r"""UPLOAD_PACK.txt for the 4 new Parthasarathy Shorts (titles, 2.4-3k description, 25-27 tags, pinned question) per UPLOAD_STANDARD.md."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from pt_new_shorts_data import SHORTS  # noqa: E402

PERU = r"D:\Claude Project\Perumal"
PLACE = ("திருவல்லிக்கேணி பார்த்தசாரதி கோயில், சென்னை. நூற்று எட்டு திவ்ய தேசங்களில் ஒன்று. மூலவர் வெங்கடகிருஷ்ணன்; அர்ஜுனனின் தேரோட்டியாக நிற்கும் கோலம். "
         "பேயாழ்வார், திருமழிசையாழ்வார், திருமங்கையாழ்வார் ஆகிய மூவர் பாடிய தலம். எட்டாம் நூற்றாண்டில் பல்லவர்களால் கட்டப்பட்டதாகச் சொல்கிறார்கள். கோயிலின் முன்னால் கைரவிணி குளம் இருக்கிறது.")
FULL = ("முழு வீடியோவில் (இரண்டு பகுதிகள்) தல புராணம், கோயில் மரபு, வரலாறு ஆகியவற்றைத் தனித்தனியாகச் சொல்லியிருக்கிறோம்: மீசை வைத்த பெருமாள், முகத்தில் தழும்புகள், "
        "நாக்கு இல்லாத மணிகள், பறக்கத் தயாராக நிற்கும் பெருமாள், ராமனுடன் மூன்று சகோதரர்கள், ஒரே கோயிலில் ஐந்து பெருமாள்கள், அவர்களை இணைக்கும் ரகசிய இழை.")
OUTRO = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய... எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
DISC = ("குறிப்பு: இந்த Short ஒரு முன்னோட்டம். இங்கே சொல்லப்படுபவை கோயில் மரபு, தல புராணம் மற்றும் கோயில் குறிப்புகள் சொல்வதாகவே சொல்லப்படுகின்றன. "
        "காட்சிகள் அனைத்தும் கலைஞரின் கற்பனை (AI உதவியுடன் உருவாக்கப்பட்ட ஓவியக் காட்சிகள்), உண்மையான புகைப்படங்கள் அல்ல; குரலும் AI மூலம் உருவாக்கப்பட்டது.")
BASE = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "parthasarathy temple", "parthasarathy perumal", "triplicane temple", "thiruvallikeni",
        "perumal temple tamil", "108 divya desam", "chennai temples", "tamilnadu temples", "famous temples in tamilnadu", "temple stories tamil", "kovil varalaru",
        "temple mystery tamil", "tamil shorts", "shorts", "tamil devotional", "divya desam tamil", "vishnu temples tamilnadu"]
HASH = "#ParthasarathyTemple #Thiruvallikeni #Triplicane #Perumal #ChennaiTemples #TamilShorts #TempleMystery #KovilVaralaru #AscensionTheSacredJourney"

META = {
    1: dict(titles=[SHORTS[1]["title"],
                    "மகாகவி பாரதிக்கு திருவல்லிக்கேணியில் என்ன நடந்தது? | Bharathiyar Triplicane #Shorts",
                    "கோயில் யானை கல்யாணி... பாரதியின் கடைசி நாட்கள் | Parthasarathy Temple #Shorts"],
            tags=["bharathiyar", "subramania bharati", "bharathiyar story tamil", "bharathiyar elephant kalyani", "bharathiyar death story"],
            paras=["பாடல்களால் ஒரு தேசத்தையே எழுப்பியவர், மகாகவி சுப்பிரமணிய பாரதி. அவர் வாழ்ந்தது திருவல்லிக்கேணி பார்த்தசாரதி கோயிலுக்கு அருகில். அவரை வீழ்த்தியது யார்? இந்த Short அந்தக் கதையைச் சொல்கிறது.",
                   "தினமும் காலையில் கோயில் யானை கல்யாணிக்குப் பழமும் தேங்காயும் கொடுப்பது அவர் வழக்கம். ஆயிரத்துத் தொள்ளாயிரத்து இருபத்தொன்றாம் ஆண்டின் ஒரு காலை, அந்த யானை மதம் கொண்டிருந்தது; பாரதியைத் தள்ளிவிட்டது. அவர் உயிர் பிழைத்தார், ஆனால் உடல்நலம் மீளவே இல்லை; சில மாதங்களில் இளம் வயதில் மறைந்தார் என்று சொல்கிறார்கள்.",
                   "அவரது இறுதி ஊர்வலத்தில் விரல்விட்டு எண்ணக்கூடிய சிலரே வந்தார்கள் என்று சொல்வார்கள். இன்று அதே தெருவில் அவர் பெயர் தேசமெங்கும் ஒலிக்கிறது. இந்த ஊரின் பெயரே ஒரு மலரிலிருந்து வந்தது; எந்த மலர் என்பதை முழு வீடியோவில் பாருங்கள்."],
            topics=["பாரதியும் கோயில் யானை கல்யாணியும்", "அல்லிக்கேணி என்ற பெயர்", "மீசை வைத்த பெருமாள்", "முகத்தில் தழும்புகள்"],
            pin="பாரதியின் பாடல்களில் உங்களுக்கு மிகவும் பிடித்த வரி எது? கமெண்டில் எழுதுங்கள்! 👇"),
    2: dict(titles=[SHORTS[2]["title"],
                    "விவேகானந்தர் திருவல்லிக்கேணி வந்தார்! சுவரில் பொறித்த கடிதம் | Vivekananda Triplicane #Shorts",
                    "சிகாகோ மாநாட்டுக்கு முன் சென்னையில் ஒரு கோயில்... ஏன்? | Parthasarathy Temple #Shorts"],
            tags=["swami vivekananda", "vivekananda chicago", "vivekananda in chennai", "vivekananda triplicane", "vivekananda letter"],
            paras=["சிகாகோவில் உலகத்தையே திரும்பிப் பார்க்க வைத்த துறவி, சுவாமி விவேகானந்தர். அதற்கு முன் அவர் எங்கே போனார்? சென்னை திருவல்லிக்கேணிக் கோயிலுக்கு வந்து வணங்கினார் என்று கோயில் குறிப்புகள் சொல்கின்றன.",
                   "பிறகு அமெரிக்காவிலிருந்து எழுதிய கடிதத்தில், 'திருவல்லிக்கேணி பார்த்தசாரதியை வணங்குங்கள். ஏழைகளை உயர்த்த உறுதி எடுங்கள்' என்று எழுதியதாகவும் சொல்கிறார்கள். அந்த வரிகள் கோயில் சுவரிலும் பொறிக்கப்பட்டிருக்கின்றன.",
                   "அவர் வணங்கிய இறைவன் கையில் ஆயுதம் இல்லை; முகத்தில் மீசை. இந்தக் கோயில் சென்னை என்ற நகரம் பிறப்பதற்கு முன்பே இருந்தது; ஆயிரத்து முந்நூறு ஆண்டுகளுக்கு முன்பே பாடல்களில் வாழ்ந்தது. ஒரு மன்னனின் கனவில் தொடங்கிய அதன் கதையை முழு வீடியோவில் பாருங்கள்."],
            topics=["விவேகானந்தரும் திருவல்லிக்கேணியும்", "கோயில் சுவரில் பொறித்த வரிகள்", "ஆழ்வார்களின் பாசுரங்கள்", "மன்னன் சுமதியின் கனவு"],
            pin="விவேகானந்தரின் எந்த வார்த்தை உங்கள் வாழ்க்கையை மாற்றியது? கமெண்டில் சொல்லுங்கள்! 👇"),
    3: dict(titles=[SHORTS[3]["title"],
                    "பகலும் இல்லை, இரவும் இல்லை! நரசிம்மர் வரத்தை எப்படி வென்றார்? | Hiranyakashipu Story #Shorts",
                    "இரணியன் வரத்தின் புதிர்... திருவல்லிக்கேணி நரசிம்மர் | Triplicane Narasimha #Shorts"],
            tags=["narasimha story tamil", "hiranyakashipu boon", "narasimha avatar", "prahladha story tamil", "yoga narasimha"],
            paras=["மனிதனால் சாகக்கூடாது; மிருகத்தாலும் சாகக்கூடாது; பகலிலும் இரவிலும் சாகக்கூடாது; வீட்டுக்குள்ளும் வெளியிலும் சாகக்கூடாது. இது இரணியன் பெற்ற வரம். இந்தப் புதிரை இறைவன் எப்படி வென்றார்? இந்த Short சொல்கிறது.",
                   "மனிதனும் இல்லாத, மிருகமும் இல்லாத வடிவம் எடுத்து, அந்திப் பொழுதில், வாசற்படியில், தன் மடியில் வைத்து இரணியனை முடித்தார் என்கிறது புராணம். அந்த உக்கிரம்தான் நரசிம்மர்.",
                   "ஆனால் பிரகலாதனைக் காத்த பிறகும் அவர் சினம் அடங்கவில்லை; தேவர்களும் முனிவர்களும் அருகில் போகவே நடுங்கினார்கள். அந்தச் சினத்தை அடக்க ஒரு முனிவர் என்ன வேண்டினார்? இன்று திருவல்லிக்கேணியில் அவர் யோகத்தில் அமர்ந்திருக்கிறார். முழு விடையை முழு வீடியோவில் பாருங்கள்."],
            topics=["இரணியனின் வரம்", "நரசிம்ம அவதாரம்", "அமைதியான யோக நரசிம்மர்", "பிருகு முனிவரின் தவம்"],
            pin="இறைவன் வரத்தின் புதிரை வென்ற இந்த வழி உங்களுக்குத் தெரிந்திருந்ததா? கமெண்டில் சொல்லுங்கள்! 👇"),
    4: dict(titles=[SHORTS[4]["title"],
                    "ஒரே கல்லில் செதுக்கிய யாளிகள்! மூன்று பேரரசுகள் கட்டிய கோயில் | Triplicane #Shorts",
                    "கோயில் விமானத்தில் 'ஓம்' வடிவம்? திருவல்லிக்கேணி | Pranava Vimanam #Shorts"],
            tags=["yali pillars", "temple architecture tamil", "pranava vimanam", "pallava temple", "vijayanagara architecture"],
            paras=["இந்தக் கோயிலின் தூண்களில் இருந்து யாரோ உங்களை உற்றுப் பார்க்கிறார்கள்: சிங்க உடலும் யானைத் தலையும் கொண்ட யாளிகள், ஒவ்வொன்றும் ஒரே கல்லிலிருந்து செதுக்கப்பட்டவை என்று சொல்கிறார்கள்.",
                   "பல்லவர்கள் எட்டாம் நூற்றாண்டில் தொடங்கினார்கள், சோழர்கள் கல் கருவறைகளைக் கட்டினார்கள், விஜயநகரப் பேரரசு தூண் மண்டபங்களையும் கோபுரங்களையும் எழுப்பியது. ஒரு கோயிலுக்கு ஒரே கோபுரம்; ஆனால் இங்கே இரண்டு. கருவறைகளின் மேல் இரண்டு விமானங்கள்; அவற்றில் ஒன்று ஓம் என்ற எழுத்தின் வடிவில் என்று சொல்வார்கள்.",
                   "கிழக்குக் கோபுரம் ஒரு பெருமாளை நோக்கி அழைக்கிறது, மேற்குக் கோபுரம் இன்னொருவரை நோக்கி. அவர்கள் யார்? ஒரே குளக்கரையில் ஐந்து பெருமாள்கள், அவர்களை இணைக்கும் ஒரு ரகசிய இழை என்ன என்பதை முழு வீடியோவில் பாருங்கள். நீங்கள் போனால் தூண்களில் எத்தனை யாளிகள் என்று எண்ணிக் கமெண்டில் சொல்லுங்கள்."],
            topics=["யாளி தூண்கள்", "இரண்டு கோபுரங்கள், இரண்டு விமானங்கள்", "பல்லவர், சோழர், விஜயநகரம்", "ஐந்து பெருமாள்களின் ரகசிய இழை"],
            pin="நீங்கள் திருவல்லிக்கேணிக்குப் போயிருக்கிறீர்களா? தூண்களில் எத்தனை யாளிகள் பார்த்தீர்கள்? 👇"),
}


def main():
    for n, m in META.items():
        S = SHORTS[n]
        slug = S["slug"]
        tags = BASE + m["tags"]
        tags_s = ", ".join(tags)
        en = "; ".join(e for _, e, _ in S["lines"][:6])
        desc = (f"{S['cover']} 🔥 {S['title']}\n\n" + "\n\n".join(m["paras"]) + "\n\n" + PLACE + "\n\n" + FULL + "\n\n"
                "முக்கிய தலைப்புகள்:\n" + "\n".join("• " + t for t in m["topics"]) + "\n\n"
                "▶️ முழு வீடியோ (இந்த Short-க்குக் கீழே இணைக்கப்பட்டுள்ளது): [LONG VIDEO LINK]\n\n"
                "👉 Subscribe செய்யுங்கள் | Like | Comment | Share\n\n" + OUTRO + "\n\n" + DISC + "\n\n"
                "🌐 English: " + en + "\n\n" + HASH + "\n")
        real = len(desc) + (43 - len("[LONG VIDEO LINK]"))
        assert all(len(t) <= 100 for t in S and m["titles"]), [len(t) for t in m["titles"]]
        assert 25 <= len(tags) <= 27, len(tags)
        assert 2400 <= len(desc) <= 3000, (n, len(desc))
        out = [f"# UPLOAD PACK - Parthasarathy {slug}: {S['cover']}", "",
               f"FILES: {slug}.mp4 | {slug}.ta.srt | {slug}.en.srt | cover_{slug}_1080x1920.jpg", "",
               "TITLES (<= 100 chars; #1 matches the cover hook)"] + [f"  {i}. {t}   [{len(t)} chars]" for i, t in enumerate(m["titles"], 1)] + [
               "", f"DESCRIPTION ({len(desc)} chars)", "-" * 40, desc, "-" * 40, "",
               f"TAGS ({len(tags)} tags, {len(tags_s)} chars)", tags_s, "",
               "PINNED COMMENT (post, then Pin)", m["pin"] + "\n▶️ முழு வீடியோ: [LONG VIDEO LINK]", "",
               "TEASER CHECK: tells one mini-story from the long video (Part %d); does NOT answer the secrets it teases. CTA = linked long video + subscribe." % S["part"],
               "STUDIO CHECKLIST: set the Part %d long video as the Related video. Altered/synthetic content = YES (AI voice + AI visuals). Language Tamil. Upload .ta.srt and .en.srt. Set the cover as the Shorts thumbnail. Replace [LONG VIDEO LINK]. Have a native Tamil speaker check the wording." % S["part"], ""]
        open(os.path.join(PERU, slug, "UPLOAD_PACK.txt"), "w", encoding="utf-8").write("\n".join(out))
        print(n, len(desc), real, len(tags), [len(t) for t in m["titles"]])


if __name__ == "__main__":
    main()
