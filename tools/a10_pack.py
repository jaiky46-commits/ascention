r"""UPLOAD_PACK.txt for Shorts 3-12 of the 10/12-Shorts batch (2026-11-06).  usage: a10_pack.py [N ...]
Description = hook + the Short's own story (from a10_data lines) + a temple-facts paragraph + bullets + links + notes (2.4-3k chars)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.stdout.reconfigure(encoding="utf-8")
from a10_data import NEW  # noqa: E402

PROJ = r"D:\Claude Project\Ascension\new-shorts-2026-11-06"
BASE_TAGS = ["ascension the sacred journey", "ascension tamil", "tamil temple story", "temple legend tamil", "kovil varalaru", "tamil spiritual",
             "temple mystery tamil", "tamil devotional", "tamil shorts", "famous temples in tamilnadu", "temple documentary tamil", "hindu temple history",
             "temple secrets"]
YT = "https://www.youtube.com/watch?v="
AI_NOTE = "படங்கள் AI சித்தரிப்பு (கலைஞரின் கற்பனை). குரல் AI."
PHOTO_NOTE = "படங்கள் உண்மையான புகைப்படங்கள் (விக்கிமீடியா காமன்ஸ் உள்ளிட்ட மூலங்கள்; முழுப் பட்டியல் நீண்ட வீடியோவின் விளக்கத்தில்). குரல் AI."

META = {
    3: dict(vid="NbIt77CaMmI", long="Tirumala Tirupati", en="Before Lord Venkateswara, who is honoured first at Tirumala? A traditional story of a promise, a loan and Tamil walls.",
            titles=["ஏழுமலையானுக்கு முன் முதல் பூஜை யாருக்கு?! 😱 திருமலை | Tirumala Tirupati Secret",
                    "இடம் கொடுத்தவருக்கே முதல் மரியாதை! திருப்பதி மரபுக் கதை | Tirupati Tradition",
                    "கலியுகம் முடியும் வரை வட்டி?! இறைவன் வாங்கிய கடன் | Tirupati Loan Story"],
            fact="திருமலை திருப்பதி வேங்கடேசர் கோயில், ஆந்திராவின் ஏழு மலைகளில் அமைந்த உலகப் புகழ் பெற்ற வைணவத் தலம். கோயில் சுவர்களில் சுமார் அறுநூற்று நாற்பது கல்வெட்டுகள் உள்ளன என்றும், அவற்றில் பெரும்பாலானவை தமிழில் என்றும் ஒரு பதிவு சொல்கிறது. ஆழ்வார்கள் திருவேங்கடத்தைப் பாடியிருக்கிறார்கள். கோயிலின் குளம் சுவாமி புஷ்கரிணி.",
            bullets=["சுவாமி புஷ்கரிணிக்கரையில் இருக்கும் தனிக் கோயில்", "சீனிவாசன் வாக்களித்த முதல் மரியாதை", "இறைவன் வாங்கிய கடன்", "சுவர்களில் தமிழ் கல்வெட்டுகள்"],
            kw="Tirumala Tirupati, Venkateswara, Srinivasa, Varaha, Swami Pushkarini, Kubera loan, Tirupati temple history, Tamil inscriptions, Vaishnava temple, Divya Desam",
            tags=["tirupati", "tirumala", "tirupati balaji", "tirupati temple history", "venkateswara swamy", "ezhumalaiyan", "srinivasa", "varaha swamy", "swami pushkarini", "kubera loan", "tirupati secrets", "tirupati mystery tamil", "திருப்பதி", "ஏழுமலையான்"],
            hashtags="#Shorts #Tirupati #Tirumala #திருப்பதி #Venkateswara #Perumal #TamilTemples #KovilVaralaru #TempleMystery #AscensionTheSacredJourney",
            pinned="திருமலையில் முதல் மரியாதை யாருக்கு என்று உங்களுக்குத் தெரியுமா? கமெண்டில் சொல்லுங்கள்! 👇", ai=True),
    4: dict(vid="WLwOtBQMIKw", long="Chakrapani Temple, Kumbakonam", en="The Chakrapani temple legend: a chakra from the netherworld, the Sun's dimmed light, and an eight-armed Vishnu with a third eye.",
            titles=["சூரியனின் ஒளியையே மங்கச் செய்தது எது?! 😱 சக்கரபாணி கோயில் | Chakrapani Temple Legend",
                    "விஷ்ணுவுக்கு எட்டுக் கரங்கள், மூன்றாவது கண்! கும்பகோணம் | Eight-Armed Vishnu",
                    "பாதாளத்திலிருந்து காவிரிக்கு வந்த சக்கரம் | Sudarshana Chakra Story"],
            fact="கும்பகோணம் சக்கரபாணித் திருக்கோயிலின் மூலவர் எட்டுக் கரங்களுடனும் நெற்றிக்கண்ணுடனும் காட்சியளிப்பதாகத் தலபுராணம் கூறுகிறது. சூரிய பகவான் வழிபட்டதால் இந்தப் பகுதி பாஸ்கர க்ஷேத்திரம் என்றும் அழைக்கப்படுகிறது; மாசி மகத்துடன் தொடர்புடைய மரபு உண்டு. மகாமகத்துடன் தொடர்புடைய ஐந்து முக்கிய வைணவக் கோயில்களில் இதுவும் ஒன்று.",
            bullets=["ஜலந்தாசுரனும் சுதர்சன சக்கரமும்", "பாதாளத்திலிருந்து காவிரி வழியாக வெளிப்பட்ட சக்கரம்", "சூரியனின் ஒளி மங்கிய கதை", "மூன்றாவது கண்ணின் கேள்வி"],
            kw="Chakrapani temple Kumbakonam, Sudarshana chakra, Jalandhara, Kaveri, Bhaskara kshetra, Masi Magam, Mahamaham temples, eight armed Vishnu, third eye Vishnu",
            tags=["chakrapani temple", "chakrapani kumbakonam", "kumbakonam temples", "sudarshana chakra", "sudarshana story tamil", "jalandhara", "kaveri legend", "bhaskara kshetra", "mahamaham temples", "eight armed vishnu", "vishnu third eye", "சக்கரபாணி கோயில்", "கும்பகோணம்"],
            hashtags="#Shorts #Chakrapani #Kumbakonam #சக்கரபாணி #Sudarshana #Perumal #TamilTemples #KovilVaralaru #TempleMystery #AscensionTheSacredJourney",
            pinned="விஷ்ணுவுக்கு மூன்றாவது கண் ஏன் என்று நினைக்கிறீர்கள்? கமெண்டில் சொல்லுங்கள்! 👇", ai=True),
    5: dict(vid="_llfF7x9yck", long="Chidambaram Nataraja Temple", en="Sages sent a tiger, a snake and a demon at Shiva. What came next? The Chidambaram legend of pride, a boon of tiger's feet and a dance contest.",
            titles=["சிவன் மேல் புலியை ஏவிய முனிவர்கள்?! 😱 சிதம்பரம் | Chidambaram Legend",
                    "வியாக்ரபாதர் ஏன் புலியின் கால்கள் கேட்டார்? | Vyaghrapada Story",
                    "சிவனுக்கும் காளிக்கும் நடனப் போட்டி! சிதம்பரம் தலபுராணம் | Shiva vs Kali Dance"],
            fact="சிதம்பரம் நடராஜர் கோயில், பஞ்ச பூதத் தலங்களில் ஆகாயத் தலம். தில்லை வனத்தில் இறைவன் நடனமாடியதால் தில்லை நடராஜர் என்றும், சிற்றம்பலம் என்றும் அழைக்கப்படுகிறது. இதே கோயில் வளாகத்தில், நூற்றெட்டு திவ்ய தேசங்களில் ஒன்றான திருச்சித்திரகூடம், கோவிந்தராஜப் பெருமாள் சந்நிதி உள்ளது.",
            bullets=["தாருகாவனத்து முனிவர்களின் செருக்கு", "புலி, பாம்பு, முயலகன்", "வியாக்ரபாதரின் வரம்", "சிவனுக்கும் காளிக்கும் நடனப் போட்டி"],
            kw="Chidambaram Nataraja temple, Darukavanam, Bhikshatana, Muyalakan, Vyaghrapada, Patanjali, Shiva Kali dance contest, Thillai, Govindaraja Perumal Chidambaram",
            tags=["chidambaram", "chidambaram temple", "nataraja temple", "thillai nataraja", "chidambaram temple story", "darukavanam", "bhikshatana", "muyalakan", "vyaghrapada", "patanjali", "shiva kali dance", "pancha bhoota temples", "சிதம்பரம்", "நடராஜர்"],
            hashtags="#Shorts #Chidambaram #Nataraja #சிதம்பரம் #Shiva #TamilTemples #KovilVaralaru #TempleMystery #PanchaBhoota #AscensionTheSacredJourney",
            pinned="வியாக்ரபாதர் ஏன் புலியின் கால்களைக் கேட்டார் என்று நினைக்கிறீர்கள்? கமெண்டில் சொல்லுங்கள்! 👇", ai=True),
    6: dict(vid="kCeSehUdKwY", long="Kanchipuram Varadaraja Perumal Temple", en="A chain carved from one single stone, golden and silver lizards, and a hunter couple: three wonders of the Kanchipuram Varadaraja temple.",
            titles=["ஒரே கல்லில் செதுக்கிய சங்கிலி! இணைப்பே இல்லை?! 😱 காஞ்சிபுரம் | Kanchi Varadaraja Temple",
                    "தங்கப் பல்லி, வெள்ளிப் பல்லி! காஞ்சி வரதராஜர் கோயில் | Kanchi Golden Lizard",
                    "இராமானுஜரைக் காப்பாற்றிய வேடுவத் தம்பதி யார்? | Kanchipuram Legend"],
            fact="காஞ்சிபுரம் வரதராஜப் பெருமாள் கோயில் சுமார் இருபத்து மூன்று ஏக்கரில் பரந்துள்ளது; முப்பதுக்கும் மேற்பட்ட சந்நிதிகள், ஏழு நிலை ராஜகோபுரம். நூறுகால் மண்டபம் விஜயநகர அரசர்களால் பதினான்காம், பதினைந்தாம் நூற்றாண்டுகளில் கட்டப்பட்டது. கோயிலில் சுமார் முந்நூற்றைம்பது கல்வெட்டுகள் உள்ளன. இது நூற்றெட்டு திவ்ய தேசங்களில் ஒன்று.",
            bullets=["ஒரே கல்லில் செதுக்கிய சங்கிலி", "நூறுகால் மண்டபத்தின் தூண்கள்", "கூரையில் தங்கப் பல்லி, வெள்ளிப் பல்லி", "வேடுவத் தம்பதியும் இராமானுஜரும்"],
            kw="Kanchipuram Varadaraja Perumal temple, hundred pillar hall, stone chain, golden lizard silver lizard, Ramanujar, Athi Varadar, Anantha Saras, Divya Desam",
            tags=["kanchipuram", "varadaraja perumal temple", "kanchi varadharaja perumal", "kanchipuram temples", "stone chain temple", "golden lizard kanchi", "hundred pillar hall", "ramanujar story", "athi varadar", "vijayanagara architecture", "divya desam", "காஞ்சிபுரம்", "வரதராஜர்"],
            hashtags="#Shorts #Kanchipuram #Varadaraja #காஞ்சிபுரம் #Perumal #TamilTemples #KovilVaralaru #TempleMystery #DivyaDesam #AscensionTheSacredJourney",
            pinned="குளத்துக்குள் மறைந்திருக்கும் அந்தப் பெருமாள் யார் என்று தெரியுமா? கமெண்டில் சொல்லுங்கள்! 👇", ai=False, photo=True),
    7: dict(vid="PVr4u5qefBg", long="Srirangam Ranganathaswamy Temple", en="A shrine for a Sultan's daughter inside a Perumal temple. Srirangam's Thulukka Nachiyar tradition, plus two more mysteries.",
            titles=["பெருமாள் கோயிலில் சுல்தானின் மகளுக்கு சந்நிதி?! 😱 ஸ்ரீரங்கம் | Srirangam Secret",
                    "துலுக்க நாச்சியார் யார்? ஸ்ரீரங்கம் மரபுக் கதை | Thulukka Nachiyar Story",
                    "ஆண்டுக்கு ஒரே ஒரு நாள் திறக்கும் வாசல்! ஸ்ரீரங்கம் | Srirangam Gate Mystery"],
            fact="ஸ்ரீரங்கம் ரங்கநாதசுவாமி கோயில், காவிரியும் கொள்ளிடமும் சூழ்ந்த தீவில் அமைந்துள்ளது. சுமார் நூற்று ஐம்பத்தாறு ஏக்கர் பரப்பு, ஏழு மதில்கள், இருபத்தொரு கோபுரங்கள் கொண்ட இது, வழிபாடு நடைபெறும் மிகப் பெரிய இந்துக் கோயில்களில் ஒன்று. நம்பெருமாள் என்பது உற்சவ மூர்த்தியின் திருநாமம்.",
            bullets=["நம்பெருமாளும் டெல்லிப் பயணமும் (மரபு)", "துலுக்க நாச்சியார் சந்நிதி", "ரஷ்ய வைரக் கதை (உறுதிப்படுத்தப்படவில்லை)", "ஆண்டுக்கு ஒரு நாள் திறக்கும் வாசல்"],
            kw="Srirangam temple, Thulukka Nachiyar, Namperumal, Ranganathaswamy temple, Orlov diamond legend, Paramapada Vasal, Vaikunta Ekadasi, Divya Desam",
            tags=["srirangam", "srirangam temple", "ranganathaswamy temple", "thulukka nachiyar", "namperumal", "srirangam secrets", "srirangam mystery", "srirangam history", "orlov diamond srirangam", "vaikunta ekadasi", "divya desam", "ஸ்ரீரங்கம்", "ரங்கநாதர்"],
            hashtags="#Shorts #Srirangam #ஸ்ரீரங்கம் #Ranganathar #Namperumal #Perumal #TamilTemples #KovilVaralaru #TempleMystery #AscensionTheSacredJourney",
            pinned="ஆண்டுக்கு ஒரே ஒரு நாள் திறக்கும் அந்த வாசல் எது தெரியுமா? கமெண்டில் சொல்லுங்கள்! 👇", ai=True),
    8: dict(vid="wigU8_B0HJk", long="Nachiyar Koil Kal Garudan", en="Five grooms at the ashram door, one condition, and a stone Garuda that gets heavier. The Nachiyar Koil story.",
            titles=["வாசலில் ஐந்து மாப்பிள்ளைகள்! ஐவருக்கும் ஒரே முகம்?! 😱 நாச்சியார் கோயில் | Nachiyar Koil",
                    "அவள் முன்னே, நீங்கள் பின்னே! முனிவரின் நிபந்தனை | Nachiyar Koil Condition",
                    "4 பேர் தூக்கிய கல் கருடன்... 64 பேர்? | Kal Garudan Mystery"],
            fact="திருநறையூர் என்ற நாச்சியார் கோயில், கும்பகோணம் அருகே உள்ள நூற்றெட்டு திவ்ய தேசங்களில் ஒன்று. இங்கே தாயார் வஞ்சுளவல்லி முன்னே செல்ல, பெருமாள் பின்னே வருவதாக மரபு. கோயிலின் கல் கருடன் சந்நிதி புகழ் பெற்றது; கல் கருட சேவை வருடாந்திர விழாவாகக் கொண்டாடப்படுகிறது.",
            bullets=["வஞ்சுள மரத்தடியில் கிடைத்த குழந்தை", "வாசலில் ஐந்து மாப்பிள்ளைகள்", "முனிவரின் நிபந்தனை", "கல் கருடனின் எடை மர்மம்"],
            kw="Nachiyar Koil, Thirunaraiyur, Kal Garudan, Vanjulavalli, Kal Garuda Sevai, Kumbakonam temples, Divya Desam, Pancha Vyuha",
            tags=["nachiyar koil", "nachiyar kovil", "thirunaraiyur", "kal garudan", "kal garuda sevai", "vanjulavalli", "nachiyar koil story", "kumbakonam temples", "garuda sevai", "divya desam", "perumal temple mystery", "நாச்சியார் கோயில்", "கல் கருடன்"],
            hashtags="#Shorts #NachiyarKoil #நாச்சியார்கோயில் #KalGarudan #Perumal #TamilTemples #KovilVaralaru #TempleMystery #DivyaDesam #AscensionTheSacredJourney",
            pinned="ஐந்து மாப்பிள்ளைகள் ஏன் ஒரே நேரத்தில் வந்தார்கள் என்று நினைக்கிறீர்கள்? கமெண்டில் சொல்லுங்கள்! 👇", ai=False, photo=True),
    9: dict(vid="NlpM74Sxljc", long="Uppiliappan Temple", en="One sentence from a sage, 'she can't even add salt', and a temple tradition that lasts to this day. The Uppiliappan story.",
            titles=["என் மகளுக்கு உப்பு போடத் தெரியாது! ஒரு வார்த்தை, ஒரு கோயில் மரபு?! 😱 | Uppiliappan Temple",
                    "வாசலில் வந்த முதியவர் யார்? உப்பிலியப்பன் கோயில் | Uppiliappan Old Man Story",
                    "தாயாருக்குத் தனிக் கருவறை இல்லை! ஏன்? | Thiruvinnagar Temple"],
            fact="உப்பிலியப்பன் கோயில், திருவிண்ணகர் என்றும் அழைக்கப்படுகிறது; கும்பகோணம் அருகே உள்ள நூற்றெட்டு திவ்ய தேசங்களில் ஒன்று. இங்கே பெருமாளுக்கான நைவேத்தியத்தில் உப்பு சேர்க்கப்படுவதில்லை என்றும், பூமிதேவி தாயார் பெருமாளுடன் ஒரே கருவறையில் எழுந்தருளியிருக்கிறார் என்றும் தல மரபு கூறுகிறது.",
            bullets=["மார்க்கண்டேயரின் வரம்", "துளசி அடியில் கிடைத்த குழந்தை", "வாசலில் வந்த முதியவர்", "உப்பு இல்லாத நைவேத்தியம்"],
            kw="Uppiliappan temple, Oppiliappan, Thiruvinnagar, Markandeya, Bhoomidevi, salt-free naivedyam, Kumbakonam Divya Desam, Venkatachalapathi",
            tags=["uppiliappan temple", "oppiliappan koil", "thiruvinnagar", "uppiliappan koil story", "no salt temple", "markandeya story", "bhoomidevi", "kumbakonam divya desam", "perumal temple mystery", "salt free prasadam", "divya desam", "உப்பிலியப்பன்", "திருவிண்ணகர்"],
            hashtags="#Shorts #Uppiliappan #உப்பிலியப்பன் #Thiruvinnagar #Perumal #TamilTemples #KovilVaralaru #TempleMystery #DivyaDesam #AscensionTheSacredJourney",
            pinned="அந்த முதியவர் உண்மையில் யார் என்று நினைக்கிறீர்கள்? கமெண்டில் சொல்லுங்கள்! 👇", ai=True),
    10: dict(vid="EgEhwDj9Pzk", long="Adi Kumbeswarar Temple, Kumbakonam", en="The legend of a broken pot of nectar and the birth of Kumbakonam, as told by the Adi Kumbeswarar temple tradition.",
             titles=["ஒரு குடம் உடைந்தது! ஒரு நகரமே பிறந்தது?! 😱 கும்பகோணம் | Kumbakonam Origin",
                     "அமுதக் குடத்தை உடைத்த வேடன்! ஆதி கும்பேஸ்வரர் | Kumbeswarar Legend",
                     "பிரளயத்தில் மிதந்த குடம்! கும்பகோணம் பிறந்த கதை | Kumbakonam Story"],
             fact="ஆதி கும்பேஸ்வரர் கோயில், கும்பகோணத்தின் மிகப் பழமையான சிவன் கோயில்; திருஞானசம்பந்தரும் திருநாவுக்கரசரும் பாடிய தேவாரத் தலம். கிழக்கு ராஜகோபுரம் பதினொரு நிலைகளுடன் சுமார் நூற்று இருபத்தெட்டு அடி உயரம். பன்னிரண்டு ஆண்டுகளுக்கு ஒருமுறை மகாமகம் இங்கே கொண்டாடப்படுகிறது.",
             bullets=["பிரளயமும் அமுதக் குடமும்", "கிராதமூர்த்தியின் அம்பு", "மண்ணாலான லிங்கம்", "நட்சத்திரங்கள் செதுக்கிய மண்டபம்"],
             kw="Kumbakonam, Adi Kumbeswarar temple, Kudamukku, Mahamaham, amrita kumbha, Kiratamurthy, Mangalambigai, Tevaram temple",
             tags=["kumbakonam", "adi kumbeswarar temple", "kumbeswarar temple", "kumbakonam temple history", "kumbakonam name story", "amrita kumbham legend", "mahamaham", "kiratamurthy", "kudamukku", "mangalambigai", "tevaram temples", "கும்பகோணம்", "கும்பேஸ்வரர்"],
             hashtags="#Shorts #Kumbakonam #கும்பகோணம் #Kumbeswarar #Mahamaham #Shiva #TamilTemples #KovilVaralaru #TempleMystery #AscensionTheSacredJourney",
             pinned="மகாமகத்துக்கு லட்சக்கணக்கானோர் ஏன் கூடுகிறார்கள் என்று தெரியுமா? கமெண்டில் சொல்லுங்கள்! 👇", ai=False, photo=True,
             credit="படங்கள்: Wikimedia Commons: Ssriram mt, Vinayaraj, Ms Sarah Welch (CC BY-SA 4.0); Wiele & Klein (பொதுக் கள உரிமை)."),
    11: dict(vid="wTk9q8y8BEE", long="Nathamuni and the 4000 hymns", en="One song sung twelve thousand times under a tree that never sleeps: Nathamuni's search for the lost hymns.",
             titles=["ஒரே பாடல், பன்னிரண்டாயிரம் முறை! ஏன்?! 😱 நாதமுனி | Nathamuni 12000 Times",
                     "தூங்காத புளியமரம்! நாதமுனியின் தவம் | Uranga Puli Story",
                     "காணாமல் போன நாலாயிரம் பாசுரங்கள் | Lost Divya Prabandham"],
             fact="நாதமுனி, ஸ்ரீவைஷ்ணவ மரபில் முதல் ஆசார்யராகப் போற்றப்படுகிறார். கும்பகோணம் சாரங்கபாணி கோயிலில் கேட்ட ஆராவமுதே பாடலிலிருந்து அவர் தேடல் தொடங்கியதாக மரபு சொல்கிறது. ஆழ்வார்திருநகரியில் உள்ள உறங்காப்புளி மரம் இன்றும் காணலாம். இது ஸ்ரீவைஷ்ணவ மரபின் நம்பிக்கைக் கதை; எப்படிப் புரிந்துகொள்வது என்பதை முழு வீடியோவில் விளக்கியுள்ளோம்.",
             bullets=["ஆராவமுதே பாடலின் கடைசி வரி", "பதினொரு பாடல்களின் ரகசியம்", "ஆழ்வார்திருநகரியும் உறங்காப்புளியும்", "பன்னிரண்டாயிரம் முறை"],
             kw="Nathamuni, Naalayira Divya Prabandham, Sarangapani temple, Aravamudhe, Kanninun Siruthambu, Madhurakavi Alvar, Nammalvar, Alwarthirunagari, Uranga Puli",
             tags=["nathamuni", "nathamuni story", "naalayira divya prabandham", "4000 pasurams", "divya prabandham history", "sarangapani temple", "aravamudhe", "madhurakavi alvar", "nammalvar", "alwarthirunagari", "uranga puli", "kanninun siruthambu", "நாதமுனி", "நாலாயிர திவ்ய பிரபந்தம்"],
             hashtags="#Shorts #Nathamuni #நாதமுனி #DivyaPrabandham #Nammalvar #SriVaishnava #TamilTemples #KovilVaralaru #Sarangapani #AscensionTheSacredJourney",
             pinned="பன்னிரண்டாயிரமாவது முறை பாடியபோது என்ன நடந்தது என்று நினைக்கிறீர்கள்? கமெண்டில் சொல்லுங்கள்! 👇", ai=True),
    12: dict(vid="wTk9q8y8BEE", long="Nathamuni and the 4000 hymns", en="A child who did not cry, sixteen years of silence in a tamarind hollow, and a riddle that broke it: the story of Nammalvar.",
             titles=["பதினாறு ஆண்டுகள் பேசாத குழந்தை! மரப்பொந்தில்?! 😱 நம்மாழ்வார் | Nammalvar Story",
                     "மதுரகவி கேட்ட புதிர்! முதல்முறை பேசிய நம்மாழ்வார் | Madhurakavi Riddle",
                     "வானில் தெரிந்த ஒளியைத் தொடர்ந்த மதுரகவி | Alwarthirunagari Story"],
             fact="நம்மாழ்வார் பன்னிரண்டு ஆழ்வார்களில் ஒருவர்; அவரது திருவாய்மொழியில் ஆயிரத்து நூற்றி இரண்டு பாடல்கள் உள்ளன. அவர் பிறந்த இடமாக நம்பப்படும் ஆழ்வார்திருநகரியில் (திருக்குருகூர்) உறங்காப்புளி மரம் உள்ளது. இது மரபுக் கதை; எப்படிப் புரிந்துகொள்வது என்பதை முழு வீடியோவில் விளக்கியுள்ளோம்.",
             bullets=["அழாத குழந்தையும் புளியமரப் பொந்தும்", "தெற்கு வானில் தெரிந்த ஒளி", "மதுரகவியின் புதிர்", "பதினாறு ஆண்டுகள் கழித்து முதல் பதில்"],
             kw="Nammalvar, Madhurakavi Alvar, Alwarthirunagari, Thirukkurugur, Uranga Puli, Thiruvaimozhi, Divya Prabandham, Nathamuni, Alvars",
             tags=["nammalvar", "nammalvar story", "madhurakavi alvar", "alwarthirunagari", "thirukkurugur", "uranga puli", "thiruvaimozhi", "alvars story tamil", "divya prabandham", "sri vaishnava history", "tamarind tree legend", "நம்மாழ்வார்", "மதுரகவி ஆழ்வார்"],
             hashtags="#Shorts #Nammalvar #நம்மாழ்வார் #Alwarthirunagari #DivyaPrabandham #SriVaishnava #TamilTemples #KovilVaralaru #Nathamuni #AscensionTheSacredJourney",
             pinned="மதுரகவியின் புதிருக்கு நம்மாழ்வார் சொன்ன பதிலின் பொருள் என்ன என்று நினைக்கிறீர்கள்? கமெண்டில் சொல்லுங்கள்! 👇", ai=True),
}


def build(n):
    N, M = NEW[n], META[n]
    L = [t for t, _, _ in N["lines"][:-2]]
    p1, p2, p3 = " ".join(L[0:3]), " ".join(L[3:8]), " ".join(L[8:])
    cover = N["cover"]
    link = "▶️ முழு வீடியோ (இந்த Short-க்குக் கீழே இணைக்கப்பட்டுள்ளது): " + YT + M["vid"]
    note = "குறிப்பு: இந்த Short ஒரு முன்னோட்டம். கதைகள் \"மரபு / தலபுராணம்\" என்று குறிக்கப்பட்டுள்ளன; வரலாற்று ஆதாரம் அல்ல. " + (AI_NOTE if M["ai"] else PHOTO_NOTE) + " முழு விளக்கம் முழு வீடியோவில்."
    parts = [f"{cover} 🔥 {L[0]}", f"{M['long']} teaser: {M['en']} Full story: watch the full video linked below.", "",
             p1, "", p2, "", p3, "", M["fact"], "", "இந்த Short-இல் வருவது:"] + ["• " + b for b in M["bullets"]] + \
            ["", link, "", "👉 Subscribe செய்யுங்கள் | Like | Comment | Share", "",
             "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய... எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.", "",
             "Keywords: " + M["kw"], "", M["hashtags"], "", note]
    if M.get("credit"):
        parts += ["", M["credit"]]
    desc = "\n".join(parts)
    tags = M["tags"] + BASE_TAGS
    tags = tags[:27]
    tl = "\n".join(f"  {i + 1}. {t}   [{len(t)} chars]" for i, t in enumerate(M["titles"]))
    assert all(len(t) <= 100 for t in M["titles"]), [len(t) for t in M["titles"]]
    out = f"""# UPLOAD PACK - {M['long']} Short: {cover}

FILES: {N['slug']}.mp4 | .ta.srt | .en.srt | cover_short-{n}_1080x1920.jpg

TITLES (<= 100 chars; pick one)
{tl}

DESCRIPTION ({len(desc)} chars)
----------------------------------------
{desc}

----------------------------------------

TAGS ({len(tags)} tags, {len(', '.join(tags))} chars)
{', '.join(tags)}

PINNED COMMENT (post, then Pin)
{M['pinned']}
{link}

STUDIO CHECKLIST: set the long video ({YT}{M['vid']}) as Related video. Altered/synthetic content = YES (AI voice{' + AI images' if M['ai'] else ''}). Language Tamil. Upload the .ta.srt and .en.srt.
"""
    p = os.path.join(PROJ, f"short-{n}", "UPLOAD_PACK.txt")
    open(p, "w", encoding="utf-8").write(out)
    return len(desc), len(tags), p


if __name__ == "__main__":
    ids = [int(a) for a in sys.argv[1:]] or sorted(META)
    for n in ids:
        d, t, p = build(n)
        print(f"Short {n}: description {d} chars, {t} tags -> {p}" + ("" if 2400 <= d <= 3000 else "   <-- LENGTH OUT OF 2400-3000"))
