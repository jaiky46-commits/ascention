# -*- coding: utf-8 -*-
import json, os
A = r"D:\Claude Project\Ascension"
FOOT = ("\n\n👉 Subscribe செய்யுங்கள் | Like | Comment | Share\n\n"
        "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.\n")
NOTE = "\n\nகுறிப்பு: \"மரபு\", \"ஒரு வாசிப்பு\" எனக் குறிக்கப்பட்டவை நம்பிக்கைகள்/விளக்கங்கள், வரலாற்று உண்மைகள் அல்ல. படங்கள், குரல்: AI."

def mmss(t): return f"{int(t)//60}:{int(t)%60:02d}"

def chapters():
    led = json.load(open(os.path.join(A, "murugan-thirukalyanam", "voice_pallavi", "timing.json"), encoding="utf8"))
    raw = open(os.path.join(A, "murugan-thirukalyanam", "NARRATION.md"), encoding="utf8").read().splitlines()
    raw = raw[next(k for k, l in enumerate(raw) if l.startswith("## ")):]
    names = {"HOOK": "தினைப்புனத்தில் வேடன்", "VALLI": "வள்ளி யார்?", "NARADA": "நாரதர் வருகை", "TURN 1 HUNTER AND TREE": "வேடன், வேங்கை மரம்",
             "TURN 2 OLD MAN": "முதிய துறவி", "TURN 3 ELEPHANT": "காட்டு யானை", "TURN 4 THE SECRET": "முருகனின் ரகசியம்",
             "CLIFFHANGER": "முதல் மனைவிக்குத் தெரியுமா?", "THE FIRST WEDDING": "திருப்பரங்குன்றம் திருமணம்", "NARADAS WARNING": "நாரதரின் எச்சரிக்கை",
             "WHERE": "வள்ளி திருமணம் எங்கே?", "TODAY": "திருத்தணி திருவிழா", "WHY TWO": "இரண்டு மனைவிகள் ஏன்?", "CLOSE": "நான்கு உருவங்களின் பொருள்"}
    out, chap, i, seen = [], None, 0, set()
    for l in raw:
        l = l.strip()
        if l.startswith("## "): chap = l[3:].strip()
        elif l and not l.startswith("#"):
            if chap not in seen:
                seen.add(chap); out.append((0.0 if not out else led[i]["start"], names[chap]))
            i += 1
    return out

def build(title_line, titles, files, settings, desc, tags, pin, honesty, out):
    d = desc
    assert 2400 <= len(d) <= 3000, ("description length", len(d))
    t = tags if isinstance(tags, list) else [x.strip() for x in tags.split(",")]
    assert 25 <= len(t) <= 27, ("tags", len(t))
    s = [f"# UPLOAD PACK - {title_line}", "", "FILES: " + files, "SETTINGS: " + settings, "", "TITLES (<= 100 chars; pick one)"]
    for k, x in enumerate(titles, 1): s.append(f"  {k}. {x}   [{len(x.split(' [')[0])} chars]" + ("   RECOMMENDED" if k == 1 else ""))
    s += ["", f"DESCRIPTION ({len(d)} chars)", "-" * 40, d, "-" * 40, "", f"TAGS ({len(t)}; {len(', '.join(t))} chars)", ", ".join(t), "", "PINNED COMMENT (post, then Pin)", pin, "", "HONESTY CHECK: " + honesty, ""]
    open(out, "w", encoding="utf8").write("\n".join(s)); print("wrote", out, len(d), "chars,", len(t), "tags")

ch = chapters()
CH = "\n".join(f"{mmss(t)} {n}" for t, n in ch)

# ---------------------------------------------------------------- Thirukalyanam long
L = ("முருகன் ஏன் வேடனாக, மரமாக, முதியவராக, யானையாக மாறி ஒரு தினைப்புனத்துப் பெண்ணை அணுகினார்? வள்ளி திருமணத்தின் மரபுக் கதையையும், அதில் மரபுகள் வேறுபடும் இடங்களையும் ஒவ்வொன்றாகப் பிரித்துச் சொல்கிறேன்.\n"
     "Murugan and Valli: why did the god who defeated Surapadman take four forms (hunter, vengai tree, old ascetic, wild elephant) for a girl guarding a millet field? The Valli Thirukalyanam legend, where traditions differ (Thiruthani vs Vellimalai), the Thiruparankundram wedding with Deivanai, and three readings of why Murugan has two consorts.\n\n"
     "வள்ளிமலைத் தினைப்புனம், நம்பிராஜன் வளர்த்த வள்ளி, நாரதர் கொண்டுவந்த செய்தி, வேடன்-வேங்கை மரம்-முதிய துறவி-காட்டு யானை என நான்கு உருவங்கள் என்று மரபு சொல்கிறது. அந்த யானையாக வந்தவர் விநாயகர் என்கிறது மரபு. முதியவரிடம் அடைக்கலம் புகுந்த வள்ளி, அவர் முருகன் என்று உணர்கிறாள்.\n\n"
     "ஆனால் இதில் ஒரு ரகசியம் உண்டு: சூரபத்மனை வென்றபின் திருப்பரங்குன்றத்தில் முருகனுக்குத் தெய்வானையுடன் திருமணம் நடந்துவிட்டது. தெய்வானை இந்திரனின் தெய்வ யானையால் வளர்க்கப்பட்டவள் என்கிறது மரபு. முதல் மனைவிக்கு இது தெரிந்ததா? நாரதர் என்ன எச்சரித்தார்? ஒரு கோயில் மரபு இதைக் காந்தர்வத் திருமணம் என்கிறது; எல்லா வடிவங்களும் இதை ஏற்பதில்லை.\n\n"
     "வள்ளி திருமணம் நடந்த இடம் திருத்தணியா, வெள்ளிமலையா என்பதிலும் மரபுகள் பிரிகின்றன; இவற்றில் ஒன்றை நிரூபிக்கும் சான்றை நான் காணவில்லை. திருத்தணி பிரம்மோற்சவத்தில் இந்தக் கதை நடித்துக் காட்டப்படுகிறது என்று சொல்கிறார்கள்; வாகன நாட்கள், சந்நிதி அமைப்பு கோயிலுக்குக் கோயில் மாறலாம். புறப்படும் முன் கோயிலின் அதிகாரப்பூர்வ அறிவிப்பைப் பாருங்கள்.\n\n"
     "இரண்டு மனைவிகள் ஏன்? மூன்று விளக்கங்கள்: சமூகப் பார்வை (வேடர் குலத்துப் பெண் இறைவனின் துணைவி ஆகிறாள்), ஆன்மிகப் பார்வை (ஜீவாத்மா பரமாத்மாவைச் சேர்வது), இச்சா-கிரியா-ஞான சக்தி விளக்கம். இவை விளக்கங்கள், வரலாற்று உண்மைகள் அல்ல.\n\n"
     "CHAPTERS\n" + CH + "\n\nஅடுத்த வீடியோ: இன்னொரு முருகன் கோயில்; அதன் அருகிலிருந்த சிவன் கோயில் ஏன் பாதியில் நின்றது?\n\n"
     "நீங்கள் எந்த விளக்கத்தை ஏற்கிறீர்கள்? கமெண்ட்டில் சொல்லுங்கள்." + FOOT +
     "\nKeywords: murugan valli thirukalyanam, valli kalyanam, murugan valli story, vallimalai, thiruthani, thiruparankundram, deivanai, narada, vengai tree, ganesha elephant valli, murugan two wives, tamil temple story, thiruthani brahmotsavam, kandha puranam\n\n"
     "#murugan #valli #thirukalyanam #thiruthani #vallimalai #tamiltemple #muruganstory #ascension #deivanai #thiruparankundram #tamilhistory" + NOTE)
build("Murugan Thirukalyanam (long video): வேடன்? மரம்? யானை?!",
      ["வேடன், மரம், முதியவர், யானை! வள்ளிக்காக முருகன் எடுத்த 4 உருவங்கள் | Murugan Valli Thirukalyanam",
       "முருகன் ஏற்கெனவே திருமணமானவரா? வள்ளி திருமணத்தின் ரகசியம் | Valli Kalyanam Story Tamil",
       "வள்ளியை மிரட்டிய யானை யார்? திருத்தணி வள்ளி கதை | Murugan Valli Thiruthani Legend"],
      "murugan-thirukalyanam.mp4 (14:25 min) | murugan-thirukalyanam.ta.srt | murugan-thirukalyanam.en.srt | murugan-thirukalyanam.thumb.jpg (primary) | murugan-thirukalyanam.thumb.alt1.jpg",
      "tick the synthetic/altered-content box (AI voice + AI images); caption tracks ta + en; related video: the Short 'யானையான கணபதி?!' links here.",
      L,
      ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "murugan", "murugan valli thirukalyanam", "valli kalyanam", "valli thirumanam", "murugan valli story", "murugan two wives",
       "vallimalai", "thiruthani", "thiruthani murugan temple", "thiruparankundram", "deivanai", "narada", "vengai tree", "ganesha elephant valli", "thiruthani brahmotsavam", "arupadai veedu", "kanda puranam",
       "tamil temple story", "tamil mythology", "temple documentary tamil", "முருகன்", "வள்ளி திருமணம்"],
      "நான்கு உருவங்களில் (வேடன், மரம், முதியவர், யானை) எது வள்ளிக்கு அதிகம் பயம் தந்திருக்கும்? உங்கள் விளக்கத்தைச் சொல்லுங்கள்! 👇",
      "every legend line is marked 'tradition says'; the wedding place (Thiruthani vs Vellimalai), shrine arrangement, festival details and the 'Gandharva marriage' tradition are flagged as differing; the four-forms reading and 'two wives' explanations are labelled readings, not history; no verdict on the disguise question. Do not add claims beyond this.",
      os.path.join(A, "murugan-thirukalyanam", "UPLOAD_PACK.txt"))

# ---------------------------------------------------------------- Thirukalyanam Short 1
S1 = ("சூரபத்மனையே வென்ற முருகன், ஒரு தினைப்புனத்துப் பெண்ணைப் பார்த்து நடுங்கினார் என்கிறது மரபு! வள்ளியை நெருங்க முருகன் வேடனாக வந்தார், வேங்கை மரமாக நின்றார், முதிய துறவியாக மாறினார்; கடைசியில் தன் அண்ணன் விநாயகரையே காட்டு யானையாக வரச் சொன்னார் என்கிறது மரபு. பயந்த வள்ளி ஓடிச் சென்று அடைக்கலம் புகுந்தது யாரிடம்?\n"
      "Murugan, Valli and the four forms: hunter, vengai tree, old ascetic and a wild elephant. A 55-second teaser of the Valli Thirukalyanam legend, told as tradition tells it. The full 14-minute story is in the linked video.\n\n"
      "இதில் ஒரு ரகசியம்: வள்ளியை அடையும் முன்பே, திருப்பரங்குன்றத்தில் முருகனுக்குத் தெய்வானையுடன் திருமணம் நடந்துவிட்டது. முதல் மனைவிக்கு இது தெரிந்ததா? இதில் மரபுகள் வேறுபடுகின்றன. நாரதர் என்ன சொன்னார்? வள்ளி திருமணம் எங்கே நடந்தது, திருத்தணியிலா வெள்ளிமலையிலா? ஒவ்வொரு கேள்விக்கும் மரபு ஒரே பதிலைச் சொல்வதில்லை.\n\n"
      "இந்த Short ஒரு முன்னோட்டம் மட்டுமே. முழுக் கதை, நாரதரின் எச்சரிக்கை, திருத்தணி பிரம்மோற்சவத்தில் இந்தக் கதை நடித்துக்காட்டப்படுவது, இரண்டு மனைவிகள் ஏன் என்பதற்கான மூன்று விளக்கங்கள் ஆகியவை இணைக்கப்பட்ட நீண்ட வீடியோவில் உள்ளன. கதையின் ஒவ்வொரு வடிவத்தையும் \"மரபு சொல்கிறது\" என்றே சொல்கிறோம்; எது வரலாறு, எது விளக்கம் என்று பிரித்துக் காட்டுகிறோம்.\n\n"
      "கடவுள் இப்படி மாறுவேடம் போட்டு ஒரு பெண்ணின் சம்மதம் வாங்கலாமா என்ற கேள்வி இந்தக் கதையில் மிகவும் விவாதிக்கப்படும் பகுதி. பக்தர்கள் இதைத் திருவிளையாடல் என்கிறார்கள்; விமர்சகர்கள் இன்றைய பார்வையில் கேள்வி எழுப்புகிறார்கள். இரண்டு பார்வைகளையும் நீண்ட வீடியோவில் தீர்ப்பு சொல்லாமல் வைத்திருக்கிறோம்.\n\n"
      "வள்ளிமலை, திருத்தணி, திருப்பரங்குன்றம் ஆகிய மூன்று இடங்களும் இந்தக் கதையோடு பிணைந்தவை. தெய்வானைக்குத் திருப்பரங்குன்றம், வள்ளிக்குத் திருத்தணி மற்றும் வள்ளிமலை என்று ஒவ்வொரு மனைவிக்கும் ஒரு மலை என்கிறது மரபு. அடுத்த முறை அங்கே போகும்போது இந்தக் கதையை நினைவில் வைத்துப் பாருங்கள்.\n\n"
      "நான்கு உருவங்களில் எது வள்ளியை அதிகம் பயமுறுத்தியிருக்கும்? கமெண்ட்டில் சொல்லுங்கள்.\n\n▶ முழு வீடியோ: (இணைக்கப்பட்ட வீடியோ - Murugan Valli Thirukalyanam)" + FOOT +
      "\nKeywords: murugan valli story, valli thirukalyanam, murugan hunter vengai tree, ganesha elephant valli, deivanai, thiruparankundram, thiruthani, vallimalai, tamil temple story shorts\n\n"
      "#shorts #murugan #valli #thirukalyanam #ganesha #deivanai #tamiltemple #muruganstory #ascension #vengaitree" + NOTE)
build("Murugan Thirukalyanam - Short 1: யானையான கணபதி?!",
      ["வேடனாக வந்த முருகன்! வள்ளிக்காக யானையான கணபதி? | Murugan Valli #shorts",
       "முருகன் வேங்கை மரமாக மாறியது ஏன்? வள்ளியின் கதை | Murugan Valli Story #shorts",
       "முதல் மனைவிக்குத் தெரிந்ததா? முருகனின் ரகசியம் | Murugan Deivanai Valli #shorts"],
      "murugan-thirukalyanam-short-1.mp4 (56 s, 1080x1920) | murugan-thirukalyanam-short-1.ta.srt | murugan-thirukalyanam-short-1.en.srt | cover_short-1_1080x1920.jpg",
      "tick synthetic/altered-content box; caption tracks ta + en; add the long video 'Murugan Thirukalyanam' as the related video; the cover never reveals the answer.",
      S1,
      ["tamil temple", "murugan", "murugan valli", "valli thirukalyanam", "valli kalyanam", "murugan story", "murugan hunter", "vengai tree", "ganesha elephant", "deivanai", "thiruparankundram",
       "thiruthani", "vallimalai", "narada", "murugan two wives", "tamil mythology", "tamil temple story", "temple mystery tamil", "ascension the sacred journey", "ascension tamil",
       "tamil shorts", "kanda puranam", "arupadai veedu", "முருகன்", "வள்ளி", "கணபதி"],
      "நான்கு உருவங்களில் (வேடன், மரம், முதியவர், யானை) எது வள்ளியை அதிகம் பயமுறுத்தியிருக்கும்? 👇",
      "teaser: ends on the unanswered 'did the first wife know?' question; 'tradition says' kept on every legend line; no claim beyond the long video.",
      os.path.join(A, "murugan-thirukalyanam-short-1", "UPLOAD_PACK.txt"))

# ---------------------------------------------------------------- Yali Short 1
Y1 = ("மதுரை மீனாட்சி கோயில் தூணில் சிங்க உடம்பு, யானைத் தும்பிக்கை, குதிரை முகம், பாம்பு வால் கொண்ட ஒரு மிருகம். அதன் பெயர் யாளி. சங்கப் பாடல்கள் ஆளியைக் கண்டு வரிப்புலியே நடுங்கும், யானை பயத்தில் தன் துணையை அணைத்துக்கொள்ளும் என்று சொல்வதாகக் கூறுகிறார்கள். புலிக்கும் யானைக்கும் பயம் வரும் ஒரு விலங்கு உண்மையிலேயே காட்டில் வாழ்ந்ததா?\n"
      "Yali (Vyala, Aali) in 55 seconds: the Sangam poems say even the tiger trembles at the Aali, yet not a single Yali bone has ever been found. Is it a lion, an imagined creature, or something else? The full story is in the linked video.\n\n"
      "இன்றுவரை யாளி வாழ்ந்ததற்கு ஒரு எலும்புகூடக் கிடைக்கவில்லை. ஆனால் ஆயிரம் ஆண்டுகளாகச் சிற்பிகள் அதைச் செதுக்கி வருகிறார்கள். ஆளி ஒரு சிங்கம்தான் என்று சில ஆய்வாளர்கள் சொல்கிறார்கள்; மற்றவர்கள் அது பல விலங்குகள் சேர்ந்த கற்பனை உயிரினம் என்கிறார்கள். இந்த விவாதம் இன்னும் முடியவில்லை.\n\n"
      "இது ஒரு முன்னோட்டம் மட்டுமே. அகநானூற்றில் ஆளி பற்றிய குறிப்புகள், சிம்ம-கஜ-அஸ்வ-நர-ஸ்வான வகைகள், முதல் யாளி எங்கே என்ற கேள்வி, யாளி யானையை விடப் பெரிதாக இருந்தால் என்ன சாப்பிடும் என்ற கற்பனைக் கணக்கு (இது சிந்தனைப் பரிசோதனை மட்டுமே), யாளியை வாகனமாக வைத்தவர் யார் என்ற கேள்வி ஆகியவை நீண்ட வீடியோவில் உள்ளன. எது தெரிந்தது, எது தெரியாதது என்று தெளிவாகப் பிரித்துச் சொல்கிறோம்.\n\n"
      "யாளியைக் கோயில் வாசலிலும் மண்டபத் தூணிலும் காவலுக்கு வைத்தார்கள் என்பது பரவலான விளக்கம். உங்கள் ஊர் கோயிலில் யாளி இருக்கிறதா? அடுத்த முறை போகும்போது தலையைப் பாருங்கள்: சிங்கமா, யானையா, குதிரையா?\n\n"
      "உலகம் முழுவதும் கோயில், அரண்மனை வாசல்களில் பாதி விலங்கு, பாதி விலங்கு கலந்த காவல் உருவங்கள் உண்டு: அசிரியாவின் சிறகுள்ள காளை, எகிப்தின் ஸ்பிங்க்ஸ், கிரேக்கத்தின் கிரிஃபின். ஒவ்வொரு நாகரிகமும் தனியாக இந்த யோசனைக்கு வந்ததா, இல்லை கதைகள் பயணித்தனவா என்பதற்கும் உறுதியான விடை இல்லை. நம் யாளியோ ஒவ்வொரு தூணுக்கும் ஒரு புதிய முகம் தருகிறது.\n\n"
      "உங்கள் ஊர் கோயில் திருவிழாவில் யாளி வாகனம் பார்த்திருக்கிறீர்களா? கமெண்ட்டில் ஊர் பெயரைச் சொல்லுங்கள்.\n\n▶ முழு வீடியோ: (இணைக்கப்பட்ட வீடியோ - Yali Mystery Explained)" + FOOT +
      "\nKeywords: yali, yaali, vyala, aali, yali meaning, yali temple sculpture, sangam literature, akananuru, madurai meenakshi temple, tamil temple mystery, temple guardian, tamil shorts\n\n"
      "#shorts #yali #yaali #vyala #tamiltemple #madurai #sangamliterature #templesculpture #mythicalcreature #ascension" + NOTE.replace("\"மரபு\", \"ஒரு வாசிப்பு\"", "\"கற்பனைச் சிந்தனை\""))
build("Yali Part 1 - Short 1: புலியே நடுங்கும்?!",
      ["புலியே நடுங்கும் மிருகம்! யாளி உண்மையில் இருந்ததா? | Yali Mystery #shorts",
       "கோயில் தூணில் இருக்கும் யாளி யார்? எலும்பே கிடைக்கவில்லை! | Yali Temple #shorts",
       "சங்கப் பாடல் சொன்ன ஆளி! சிங்கமா? கற்பனையா? | Yali Aali #shorts"],
      "yali-part1-short-1.mp4 (about 1 min, 1080x1920) | yali-part1-short-1.ta.srt | yali-part1-short-1.en.srt | cover_short-1_1080x1920.jpg",
      "tick synthetic/altered-content box; caption tracks ta + en; add 'Yali Mystery Explained' as the related video; the cover never reveals the answer.",
      Y1,
      ["tamil temple", "yali", "yaali", "vyala", "aali", "yali meaning", "yali temple sculpture", "yali mythical creature", "yali real or myth", "madurai meenakshi temple", "sangam literature",
       "akananuru", "tamilnadu temples", "temple guardian", "temple mystery tamil", "nayak sculpture", "pallava sculpture", "ascension the sacred journey", "ascension tamil", "tamil shorts",
       "tamil history", "kovil varalaru", "mythical creature", "யாளி", "ஆளி"],
      "யாளி ஒரு உண்மையான விலங்கா, இல்லை சிற்பிகளின் கற்பனையா? உங்கள் ஊர் கோயிலில் யாளி எந்தத் தலையுடன் இருக்கிறது? 👇",
      "teaser: no answer is given because none exists (no bone found); 'said to' kept on the Sangam songs; the lion-or-imagination debate stated as open; no claim beyond the long video.",
      os.path.join(A, "yali-part1-short-1", "UPLOAD_PACK.txt"))
