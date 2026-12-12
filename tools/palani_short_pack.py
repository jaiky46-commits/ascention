# -*- coding: utf-8 -*-
r"""Writes UPLOAD_PACK.txt for the 4 Palani Part 1 Shorts (~90 s versions, UPLOAD_STANDARD.md).  Run:  .venv\Scripts\python tools\palani_short_pack.py
Text matches the NEW narrations (palani-part1-short-N\NARRATION.md) only.  v2_55s version: palani_short_pack.py.bak_55s"""
import os

A = r"D:\Claude Project\Ascension"
EMO = "\U0001F631"

LOC = ("பழனி, தமிழ்நாட்டின் திண்டுக்கல் மாவட்டத்தில் உள்ள ஒரு மலைக் கோயில் நகரம். அங்குள்ள மலையின் மேல் தண்டாயுதபாணி என்ற பெயரில் முருகன் "
       "வழிபடப்படுகிறார். இந்தக் கோயிலில் முருகன் அலங்காரமில்லாத துறவிக் கோலத்தில் நிற்கிறார் என்பது இதன் தனித்தன்மை. மலை மேல் செல்ல படிகள் உண்டு; "
       "பக்தர்கள் அந்தப் படிகளில் ஏறிச் செல்வது வழக்கம்.")
SUB = ("இப்படிப்பட்ட கோயில் கதைகள், மரபுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் வரலாற்றுப் பதிவுகளை அறிய... எங்கள் சேனலை Subscribe செய்யுங்கள்! "
       "ஒவ்வொரு கோயிலும் ஒரு கதை. ஒவ்வொரு கதையிலும் மரபு எது, பதிவு எது என்று பிரித்துச் சொல்வதே எங்கள் முயற்சி.")
NOTE = ("குறிப்பு: இந்த Short ஒரு முன்னோட்டம். கதைகள் மரபு அல்லது நம்பிக்கை என்று சொல்லப்பட்டவை; அவை அறிவியல் சான்று என்று இங்கே கூறப்படவில்லை. "
        "காட்சிகள் AI சித்தரிப்பு (ஓவியம் - கலைஞரின் கற்பனை); குரலும் AI. முழு விளக்கம் முழு வீடியோவில்.")
COMMON_TAGS = ["palani", "palani temple", "palani murugan", "dhandayuthapani temple", "murugan temple tamil", "arupadai veedu", "tamil temple",
               "tamilnadu temples", "ascension the sacred journey", "ascension tamil", "tamil shorts", "temple story tamil", "tamil spiritual",
               "kovil varalaru", "temple mystery tamil", "famous temples in tamilnadu", "பழனி"]

S = {
 1: dict(
  hook="கோபித்துக்கொண்ட கடவுள்?!", en="Palani Murugan Temple",
  titles=[f"எல்லாக் கடவுளுக்கும் கிரீடம்... பழனி முருகன் மட்டும் துறவி! ஏன்? {EMO} | Palani Murugan Temple",
          "ஞானப்பழம் யாருக்கு? கோபித்துக்கொண்ட முருகன் வந்த மலை | Palani Story",
          "பழனி முருகன் சிலை கல்லால் ஆனது அல்ல என்கிறார்களே? | Palani Dhandayuthapani Temple"],
  lead=("எல்லாக் கடவுள்களும் கிரீடம் அணிவார்கள். ஆனால் பழனியில் முருகன் ஒரு துறவி! இங்கே வேல் இல்லை, மயில் இல்லை, அரசர் கோலமும் இல்லை; கையில் தண்டம் மட்டும்! ஏன் இந்தக் கடவுளுக்கு அலங்காரமே இல்லை? 🔥\n"
        "Palani Murugan temple teaser: why is Murugan an ascetic at Palani? The story as tradition tells it. Full answer in the linked video below."),
  paras=[
   "இது மரபுக் கதை என்று இந்த Short தொடங்குகிறது. ஒருநாள் நாரதர் சிவனிடம் ஒரு அபூர்வ ஞானப்பழத்தைக் கொண்டு வந்தார். \"உலகை மூன்று முறை சுற்றி வருபவனுக்கே பழம்!\" என்றார் சிவன். முருகன் உடனே தன் மயில் மேல் ஏறி, மலைகள், கடல்கள், காடுகள் என உலகம் முழுவதும் பறந்தார் என்கிறது இந்தக் கதை.",
   "ஆனால் விநாயகர் தன் பெற்றோரையே மூன்று முறை சுற்றி வந்தார். \"அவர்களே என் உலகம்!\" என்றார். ஒருவர் உலகைச் சுற்றினார்; இன்னொருவர் உலகத்தையே தன் பெற்றோரில் கண்டார். முருகன் திரும்பி வந்தபோது, பழம் விநாயகர் கையில் இருந்தது!",
   "அவமானம், கோபம்! எல்லா அலங்காரங்களையும் கழற்றி எறிந்த முருகன், ஒரு தண்டத்தை மட்டும் எடுத்துக்கொண்டு தென் திசையில் சிவகிரி என்ற மலைக்கு வந்து நின்றார் என்று கதை தொடர்கிறது. அதுதான் பழனி! \"பழம் நீ\" என்பதே பழனி ஆனது என்பது நாட்டுப்புற விளக்கம்; ஆராய்ச்சியாளர்கள் அதை உறுதி செய்யவில்லை. இந்த விளக்கத்தை நாங்கள் ஒரு மரபாகவே குறிப்பிடுகிறோம், வரலாற்றுப் பதிவாக அல்ல.",
   "இந்த முன்னோட்டத்தின் முடிவில் இன்னொரு கேள்வி வருகிறது: அங்கே இருக்கும் சிலை கல்லால் ஆனது அல்ல என்கிறார்கள்! அது எதனால் ஆனது? அதைச் செய்தவர் யார்? அந்தச் சித்தர் எந்தக் காலத்தவர்? இந்தக் கேள்விகளுக்கான முழு விடையை, இந்த Short-க்குக் கீழே இணைக்கப்பட்ட நீண்ட வீடியோவில் பாருங்கள்.",
  ],
  topics=["கோபித்துக்கொண்ட முருகன் கதை (மரபு)", "ஞானப்பழப் போட்டி: நாரதர், சிவன், விநாயகர்", "பழனி ஏன் துறவிக் கோலம்?", "\"பழம் நீ\" என்ற நாட்டுப்புற விளக்கம்", "சிலை கல்லால் ஆனது அல்ல என்ற நம்பிக்கை"],
  kw="Palani Murugan temple, Palani temple story, Murugan ascetic, Dhandayuthapani, gnana pazham story, Narada Ganesha Murugan fruit story, Palani hill temple, Tamil temple story",
  tags=["gnana pazham story", "murugan ganesha fruit story", "narada fruit story", "murugan ascetic", "palani hill", "palani dandayuthapani", "murugan story tamil",
        "palani statue mystery", "temple mystery tamil shorts"],
  tagsx=["murugan"],
  hash="#Shorts #Palani #பழனி #Murugan #முருகன் #PalaniMurugan #TamilTemples #TempleStory #AscensionTheSacredJourney #TamilSpiritual",
  pinned="இந்தக் கதையில் உங்கள் பார்வையில் யார் செய்தது சரி - பழத்தைப் பெற்ற விநாயகரா, உலகைச் சுற்றிய முருகனா? கமெண்டில் சொல்லுங்கள்! 👇",
  credits="",
 ),
 2: dict(
  hook="காவடி எப்படிப் பிறந்தது?!", en="Palani Kavadi Story",
  titles=[f"ஒரு அசுரன் இரண்டு மலைகளைச் சுமந்தான்... காவடி பிறந்த கதை! {EMO} | Palani Kavadi Story",
          "இடும்பன் இறக்கி வைத்த மலை... அந்தச் சிறுவன் இறங்கவில்லை! | Palani Idumban Story",
          "தைப்பூசக் காவடி எங்கிருந்து பிறந்தது என்கிறார்கள்? | Palani Thaipusam Kavadi"],
  lead=("ஒரு அசுரன் இரண்டு மலைகளைத் தோளில் சுமந்தால் என்ன ஆகும்? பழனியின் காவடி மரபு இங்கிருந்துதான் பிறந்தது என்கிறார்கள்! 🔥\n"
        "Palani kavadi teaser: the Idumban story as tradition tells it. The boy on the hill did not come down. Full answer in the linked video below."),
  paras=[
   "இது ஒரு மரபுக் கதை. அகத்திய முனிவர் இடும்பனிடம், \"கைலாயத்திலிருந்து சிவகிரி, சக்திகிரி என்ற இரண்டு மலைகளைத் தெற்கே கொண்டு வா!\" என்றார். இடும்பன் ஒரு பக்கம் ஒரு மலை, மறுபக்கம் இன்னொரு மலை என்று அவற்றைக் காவடியாகத் தோளில் சுமந்தான்.",
   "நீண்ட தூரம் நடந்து களைத்த இடும்பன், ஓரிடத்தில் மலைகளை இறக்கி வைத்தான். மீண்டும் தூக்கப் பார்த்தான்; முடியவில்லை! மேலே ஏறிப் பார்த்தபோது, அங்கே ஒரு சிறுவன் தண்டத்தோடு நிற்கிறான். \"யார் நீ? இறங்கு!\" என்றான் இடும்பன். ஆனால் அந்தச் சிறுவன் இறங்கவில்லை! இடும்பன் சண்டைக்குப் போனான், தோற்றான் என்று இந்தக் கதை சொல்கிறது. இது கோயில் மரபாகச் சொல்லப்படும் கதை; நாங்கள் இதை நம்பிக்கையாகவே குறிப்பிடுகிறோம்.",
   "அந்தக் கதை ஒரு பழக்கமாக இன்றும் உயிரோடு இருக்கிறது. நாற்பத்தெட்டு நாட்கள் விரதம், செருப்பில்லாமல் நடை, தோளில் காவடி. தீர்த்தக் காவடியில் புனித நீர்; பால் காவடியில் அபிஷேகப் பால். தைப்பூசத்தில் லட்சக்கணக்கானோர் இந்த மலையை நோக்கி நடக்கிறார்கள். ஒவ்வொரு காவடியும் ஒரு வேண்டுதல்; தோற்ற அசுரனின் சுமை இன்று லட்சக்கணக்கான தோள்களில்!",
   "அந்தச் சிறுவன் யார்? தோற்ற இடும்பன் என்ன உணர்ந்தான்? இந்தக் கேள்விகளுக்கான முழு விடையை, இந்த Short-க்குக் கீழே இணைக்கப்பட்ட நீண்ட வீடியோவில் பாருங்கள்.",
  ],
  topics=["இடும்பன் கதை (மரபு)", "சிவகிரி, சக்திகிரி மலைகள்", "காவடி மரபின் தொடக்கம் என்று சொல்லப்படும் கதை", "தீர்த்தக் காவடி, பால் காவடி", "தைப்பூசமும் நாற்பத்தெட்டு நாள் விரதமும்"],
  kw="Palani kavadi, Idumban story, Sivagiri Saktigiri, Thaipusam Palani, kavadi origin, Agastya Idumban, Palani Murugan temple, Tamil temple story",
  tags=["kavadi", "palani kavadi", "kavadi origin story", "idumban story", "idumban murugan", "agastya idumban", "sivagiri saktigiri", "thaipusam palani", "thaipusam kavadi"],
  tagsx=["murugan story tamil"],
  hash="#Shorts #Palani #பழனி #Kavadi #காவடி #Idumban #Thaipusam #Murugan #TamilTemples #AscensionTheSacredJourney",
  pinned="அந்தச் சிறுவன் ஏன் இறங்கவில்லை என்று நினைக்கிறீர்கள்? உங்கள் ஊகத்தைக் கமெண்டில் சொல்லுங்கள்! 👇",
  credits="",
 ),
 3: dict(
  hook="போகர் எப்போது வாழ்ந்தார்?!", en="Palani Bogar Siddhar",
  titles=[f"போகர் எப்போது வாழ்ந்தார்? மூன்று வெவ்வேறு விடைகள்! {EMO} | Palani Bogar Siddhar",
          "ஒரே சித்தர்... மூன்று காலங்கள்? பழனி போகர் மர்மம் | Siddhar Bogar Mystery",
          "போகர் சன்னிதியிலிருந்து குகைக்கு ஒரு சுரங்கப் பாதையா? | Palani Bogar Cave"],
  lead=("ஒரு சித்தர் மூன்று வெவ்வேறு காலங்களில் வாழ்ந்திருக்க முடியுமா? பழனி சிலையைச் செய்தவர் போகர் என்கிறது மரபு! 🔥\n"
        "Palani Bogar teaser: three different answers to when Bogar lived. Full answer in the linked video below."),
  paras=[
   "பழனி சிலையைச் செய்தவர் போகர் என்கிறது மரபு. ஆனால் அவர் எந்தக் காலத்தில் வாழ்ந்தார் என்று கேட்டால் மூன்று விடைகள் வருகின்றன. ஒரு மரபு, ஐயாயிரம் ஆண்டுகளுக்கு முன் பிறந்தார் என்கிறது. இன்னொரு மரபு, கி.பி. இருநூற்றுப் பதினொன்றில் கதிர்காமத்தில் இருந்தார் என்கிறது. ஒரு ஆராய்ச்சியாளர், பதினாறாம் நூற்றாண்டு என்கிறார். இந்த மூன்றும் ஒரே மனிதருக்குப் பொருந்தாது!",
   "பழனி கோயிலின் தென்மேற்கு மூலையில் போகருக்குத் தனிச் சன்னிதி இருக்கிறது. அங்கிருந்து மலைக்குள் ஒரு குகைக்குச் சுரங்கப் பாதை போகிறது என்கிறது கோயில் மரபு. அந்தக் குகையில் அவர் இன்றும் தியானம் செய்கிறார் என்று பக்தர்கள் நம்புகிறார்கள். இது நம்பிக்கை, சான்று அல்ல; இதற்கு அறிவியல் சான்று இருப்பதாக நாங்கள் கூறவில்லை.",
   "மூலவரை வைத்தவராக எந்த அரசரின் பெயரும் வரவில்லை என்பதையும் இந்த Short குறிப்பிடுகிறது. போகர் பெயரில் ஏராளமான நூல்கள் உண்டு; ஆனால் அவை எல்லாம் அவர் எழுதியவையா என்பது ஆய்வாளர்களுக்கே தெரியவில்லை. அவர் காலங்கி நாதரின் சீடர், வைகாவூரில் பிறந்தவர் என்றும் கதைகள் உண்டு; கல்வெட்டு அதை உறுதி செய்யவில்லை.",
   "வருவது ஒரு சித்தரின் பெயர் மட்டுமே! அந்தப் போகர் ஒரு தனி மனிதரா, அல்லது ஒரு சித்தர் பரம்பரையா? இந்தக் கேள்விக்கான முழு விளக்கத்தை, இந்த Short-க்குக் கீழே இணைக்கப்பட்ட நீண்ட வீடியோவில் பாருங்கள்.",
  ],
  topics=["போகர் யார் என்ற கேள்வி", "மூன்று வெவ்வேறு காலக் கணிப்புகள்", "போகருக்குத் தனிச் சன்னிதி", "குகைக்குச் செல்லும் பாதை பற்றிய மரபு", "ஒரு மனிதரா, ஒரு பரம்பரையா?"],
  kw="Bogar siddhar, Palani Bogar, Bogar shrine Palani, Bogar cave, Bogar timeline, Palani Murugan temple, Tamil siddhars, Kalangi Nathar",
  tags=["bogar", "bogar siddhar", "palani bogar", "bogar shrine palani", "bogar cave palani", "bogar history", "siddhar tamil", "18 siddhars", "siddhar mystery tamil"],
  tagsx=["murugan story tamil"],
  hash="#Shorts #Palani #பழனி #Bogar #போகர் #Siddhar #சித்தர் #Murugan #TamilTemples #AscensionTheSacredJourney",
  pinned="போகர் ஒரு தனி மனிதரா, அல்லது ஒரு பரம்பரையா? நீங்கள் என்ன நினைக்கிறீர்கள்? கமெண்டில் சொல்லுங்கள்! 👇",
  credits=("Photo credits (Wikimedia Commons): \"Palm-leaf manuscript.jpg\" by Anton Croos, CC BY-SA 3.0 (https://commons.wikimedia.org/wiki/File%3APalm-leaf_manuscript.jpg); "
           "\"Palani Hill.JPG\" by SivRami, public domain (https://commons.wikimedia.org/wiki/File%3APalani_Hill.JPG)."),
 ),
 4: dict(
  hook="நச்சு மருந்தாகுமா?!", en="Palani Navapashanam",
  titles=[f"ஒன்பது நச்சு... அதுவே மருந்தாகுமா? {EMO} பழனி நவபாஷாணம் | Palani Navapashanam",
          "பழனி ராக்கால சந்தனம் பிரசாதம்... சிலை தேய்ந்துவிடாதா? | Palani Navapashanam",
          "நவபாஷாணம் என்றால் என்ன? சித்த மருத்துவ மரபின் நம்பிக்கை | Palani Murugan Idol"],
  lead=("ஒன்பது நச்சுப் பொருட்களால் செய்த சிலை. அதன் மேல் ஊற்றிய பொருள் மருந்தாகிறதா? பழனியில் இதைத்தான் நம்புகிறார்கள்! 🔥\n"
        "Palani Navapashanam teaser: a nine-mineral idol, a traditional belief about medicine, and a worry about wear. Full answer in the linked Part 1 video below."),
  paras=[
   "இந்தச் சிலையின் கலவையின் பெயர் நவபாஷாணம். நவ என்றால் ஒன்பது; பாஷாணம் என்றால் நச்சுக் கனிமம். சித்த மருத்துவ மரபு, ஒன்பதையும் சரியான அளவில் கலந்தால் அது மருந்தாக மாறும் என்கிறது. இது மரபு நம்பிக்கை; மருத்துவ ஆலோசனை அல்ல. யாரும் இதைத் தாங்களாகச் சோதிக்கவோ உட்கொள்ளவோ வேண்டாம்.",
   "இந்தக் கோயிலில் தினமும் நான்கு பூசைகள் நடக்கின்றன: விழா பூசை, உச்சிக்காலம், சாயரட்சை, ராக்காலம். நூற்றாண்டுகளாக இந்தச் சிலையை ஒவ்வொரு நாளும் தொடுகிறார்கள், நீராட்டுகிறார்கள். இரவில் கோயில் மூடும் முன் சிலையின் தலையில் சந்தனம் பூசப்படுகிறது; அது இரவு முழுவதும் சிலையின் மேல் இருக்கிறது.",
   "காலையில் அந்தச் சந்தனத்தை எடுத்து, ராக்கால சந்தனம் என்று பிரசாதமாகக் கொடுக்கிறார்கள். அதற்குச் சிறப்புச் சக்தி உண்டு என்பது நம்பிக்கை; அறிவியல் இதை நிரூபிக்கவில்லை. ஆனால் நூற்றாண்டுகளாக இதைச் செய்தால் அந்தச் சிலை தேய்ந்துவிடாதா? பூசாரிகள், தேய்மானம் தெரியவில்லை என்று சொல்கிறார்கள்.",
   "இந்தச் சிலையை நிறுவியவர் போகர் என்ற சித்தர் என்கிறது மரபு. அவர் எந்தக் காலத்தவர் என்று கேட்டால், மூன்று வெவ்வேறு விடைகள் வருகின்றன! இதற்கான முழு விடையை, இணைக்கப்பட்ட Part 1 நீண்ட வீடியோவில் பாருங்கள்.",
   "மருத்துவ / ஊட்டச்சத்து எச்சரிக்கை: இந்த Short கோயில் மரபில் சொல்லப்படுவதை மட்டுமே தெரிவிக்கிறது. நவபாஷாணம் அல்லது அதிலிருந்து வந்ததாகச் சொல்லப்படும் எந்தப் பொருளும் மருந்து, உணவு அல்லது சிகிச்சை என்று நாங்கள் பரிந்துரைக்கவில்லை. நச்சுக் கனிமங்களைச் சுயமாகத் தயாரிக்கவோ உட்கொள்ளவோ வேண்டாம். உடல்நலம் பற்றிய கேள்விகளுக்குத் தகுதி பெற்ற மருத்துவரை அணுகுங்கள்.",
  ],
  topics=["நவபாஷாணம் என்றால் என்ன", "சித்த மருத்துவ மரபின் நம்பிக்கை", "சிலை தேய்ந்துவிடாதா என்ற கேள்வி"],
  kw="Navapashanam, Palani Navapashanam idol, Palani sandal prasadam, Rakkala sandanam, Siddha tradition, Palani Murugan temple, Bogar",
  tags=["navapashanam", "navapashanam idol", "palani navapashanam", "nava bhashanam murugan", "palani sandal prasadam", "rakkala sandanam", "palani idol wear",
        "siddha medicine tradition", "palani abhishekam"],
  tagsx=["murugan story tamil"],
  hash="#Shorts #Palani #பழனி #Navapashanam #நவபாஷாணம் #Murugan #Siddha #TamilTemples #TempleMystery #AscensionTheSacredJourney",
  pinned="நூற்றாண்டுகளாகச் சந்தனம் பூசினால் சிலை தேய்ந்துவிடும் என்கிறீர்களா, அல்லது இல்லை என்கிறீர்களா? கமெண்டில் சொல்லுங்கள்! 👇",
  credits="",
 ),
}


def build(n):
    d = S[n]
    slug = f"palani-part1-short-{n}"
    body = [d["lead"], ""]
    for p in d["paras"]:
        body += [p, ""]
    body += [LOC, "",
             "முக்கிய தலைப்புகள்:"] + ["• " + t for t in d["topics"]] + ["",
             "▶️ முழு Part 1 வீடியோ (இந்த Short-க்குக் கீழே இணைக்கப்பட்டுள்ளது): [LONG VIDEO LINK]", "",
             "👉 Subscribe செய்யுங்கள் | Like | Comment | Share", "", SUB, "",
             "Keywords: " + d["kw"], "", d["hash"], "", NOTE]
    if d["credits"]:
        body += ["", d["credits"]]
    desc = "\n".join(body)
    assert 2400 <= len(desc) <= 3000, (n, len(desc))
    tags = d["tags"] + d["tagsx"] + COMMON_TAGS
    seen, out = set(), []
    for t in tags:
        if t not in seen:
            seen.add(t); out.append(t)
    assert 25 <= len(out) <= 27, (n, len(out))
    tagline = ", ".join(out)
    t = [f"# UPLOAD PACK - Palani Part 1 Short {n} (~90 s): {d['hook']}", "",
         f"FILES: {slug}.mp4 | {slug}.ta.srt | {slug}.en.srt | cover_short-{n}_1080x1920.jpg", "",
         "TITLES (<= 100 chars; pick one)"]
    for i, ti in enumerate(d["titles"], 1):
        assert len(ti) <= 100, (n, i, len(ti))
        t.append(f"  {i}. {ti}   [{len(ti)} chars]")
    t += ["", f"DESCRIPTION ({len(desc)} chars)", "-" * 40, desc, "-" * 40, "",
          f"TAGS ({len(out)} tags, {len(tagline)} chars)", tagline, "",
          "PINNED COMMENT (post, then Pin)", d["pinned"], "▶️ முழு Part 1 வீடியோ: [LONG VIDEO LINK]", ""]
    if d["credits"]:
        t += ["PICTURE CREDITS: AI-generated Flow stills (labelled on screen: ஓவியம் – கலைஞரின் கற்பனை) plus two licensed Wikimedia Commons photos. " + d["credits"]
              + " The credit lines are already in the description above.", ""]
    else:
        t += ["PICTURE CREDITS: none required. Every picture is an AI-generated Flow still (labelled on screen: ஓவியம் – கலைஞரின் கற்பனை). No Wikimedia Commons photo is used in this Short.", ""]
    t += ["STUDIO CHECKLIST: set the Part 1 long video as this Short's Related video. Altered/synthetic content = YES (AI voice + AI images). Language Tamil. "
          "Upload the .ta.srt and the .en.srt as the two caption tracks. Replace [LONG VIDEO LINK] after the long video is published. "
          + ("Medical/nutrition disclaimer is in the narration and the description; keep it. " if n == 4 else "")
          + "No upload was done by the pipeline."]
    open(os.path.join(A, slug, "UPLOAD_PACK.txt"), "w", encoding="utf-8").write("\n".join(t) + "\n")
    return len(desc), len(out), len(tagline)


if __name__ == "__main__":
    for n in S:
        print(n, build(n))
