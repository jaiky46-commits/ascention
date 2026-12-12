"""Sri Nageswaraswamy Temple, Kumbakonam: 15-min long-form + 5 Shorts.
Each cue carries Tamil narration ("text") and an English translation ("en") used by
tools/make_en_srt.py for the English subtitle track. Photo credits are rebuilt from
assets/images/ng_credits.json; ng_u_* photos are user-provided (source unknown).

    .venv\\Scripts\\python tools\\ng_briefs.py
"""
import html
import json
import os

I = "assets/images/"
FX = "bass=g=3:f=120,aecho=0.8:0.75:45|85|140:0.28|0.18|0.10"
MUSIC = "Original tanpura-style drone (D / Sa-Pa), synthesized for this channel with ffmpeg -- no external source."
SOURCE = ("Sri Nageswaraswamy Temple (Kudanthai Keezhkottam), Kumbakonam. Documented: built in the 9th century under Aditya Chola I "
          "(c. 886 CE commonly cited); inscriptions record Chola, Thanjavur Nayak and Maratha contributions and provisions for teachers "
          "and students (Purva Mimamsa); J.C. Harle counts it among the four early extant Chola temples; Nayak-period gopurams; "
          "Paadal Petra Sthalam; one of 12 Mahamaham-linked Shiva temples; administered by Tamil Nadu HR&CE. Legends (Adisesha at "
          "Kuvivanam, Takshaka/Karkotaka, King Nala) and the sunlight-on-the-deity belief (sources differ: Chithirai vs Panguni) are "
          "presented as tradition. Refs: Wikipedia 'Nageswaraswamy Temple' and its sources (Harle 1958; Rajarajan 2008; HR&CE lists).")
CRED = {}
if os.path.exists(I + "ng_credits.json"):
    CRED = {c["file"]: c for c in json.load(open(I + "ng_credits.json", encoding="utf-8"))}


def Q(id, ta, en, show, bg):
    return {"id": id, "text": ta, "en": en, "quote": {"text": show}, "visual": {"kind": "quote", "bg": I + bg}}


def C(id, ta, en, bg):
    return {"id": id, "text": ta, "en": en, "visual": {"kind": "chapter", "bg": I + bg}}


def B(id, ta, en, src, **kw):
    return {"id": id, "text": ta, "en": en, "visual": dict({"kind": "bg", "src": I + src, "darken": 0.1}, **kw)}


def brief(slug, title, desc, rate, tags, thumb, cues, fmt=None):
    used = []
    for c in cues + [{"visual": {"src": thumb["image"]}}]:
        for k in ("src", "bg"):
            u = c["visual"].get(k)
            if u and u not in used:
                used.append(u)
    credits = ["Photos via Wikimedia Commons (cropped, resized, slow zoom). Licences as listed per photo."]
    for u in used:
        if u in CRED:
            c = CRED[u]
            credits.append(f"{html.unescape(c['author'])} -- {c['license']} -- {c['page']}")
    if any("/ng_u_" in u for u in used):
        credits.append("Some photos were supplied by the channel (sources to be confirmed).")
    if any("/gen_" in u for u in used):
        credits.append("Sky / water scenes are AI-generated illustrative art, not photographs.")
    missing = [u for u in used if not os.path.exists(u)]
    b = {"slug": slug, "title": title, "description": desc, "source": SOURCE,
         "voice": "ta-IN-ValluvarNeural", "rate": rate, "pitch": "-14Hz", "voice_fx": FX, "music_credit": MUSIC,
         "tags": tags, "photo_credits": credits, "thumbnail": thumb, "cues": cues}
    if fmt:
        b["format"] = fmt
    json.dump(b, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{slug}: {len(cues)} cues, {sum(len(c['text'].split()) for c in cues)} ta words, "
          f"{sum(len(c['en'].split()) for c in cues)} en words, title {len(title)}" + (f"  MISSING: {missing}" if missing else ""))


# ======================================================================= 15-min long-form
brief("nageswaraswamy-temple",
 "1100 ஆண்டு சோழர் கோயில் | நாகேஸ்வரசுவாமி கோயில், கும்பகோணம் | Nageswaraswamy Temple – Chola Heritage",
 "கும்பகோணம் ஸ்ரீ நாகேஸ்வரசுவாமி கோயில் – ஒன்பதாம் நூற்றாண்டு சோழர் கலையின் அரிய சாட்சி. மனித உயரச் சிற்பங்கள், கல் தேர், கல்வி மையமாக இருந்ததைச் சொல்லும் கல்வெட்டுகள், நாகேஸ்வரர் மரபுக் கதைகள், சித்திரைச் சூரிய ஒளி – எது வரலாறு, எது மரபு.",
 "-20%",
 ["நாகேஸ்வரசுவாமி கோயில்", "நாகேஸ்வரன் கோயில்", "கும்பகோணம்", "சோழர் கோயில்", "குடந்தைக் கீழ்க்கோட்டம்", "ஆதித்த சோழன்",
  "Nageswaraswamy Temple", "Nageswaraswamy Temple Kumbakonam", "Kumbakonam temples", "Chola temples", "Tamil Nadu temples",
  "Ancient Indian temples", "Shiva temples", "Tamil temple architecture", "South Indian temple architecture"],
 {"image": I + "ng_figure_a.jpg", "text": "1100 ஆண்டு சோழர் கலை", "kicker": "நாகேஸ்வரசுவாமி கோயில்"},
 [
  # 1 — OPENING HOOK
  B("a01", "கும்பகோணம். அதிகாலை. நகரம் இன்னும் முழுமையாக விழிக்கவில்லை.", "Kumbakonam. Dawn. The town has not fully woken.", "ng_u_gopuram_wide.jpg", darken=0.15),
  B("a02", "ஆனால், இந்தக் கற்கள், ஆயிரம் ஆண்டுகளுக்கும் மேலாக விழித்தே இருக்கின்றன.", "But these stones have been awake for more than a thousand years.", "ng_gopuram_east.jpg", bias_y=0.2, motion="zoom_out"),
  B("a03", "இங்கே, சுவர்களில், கிட்டத்தட்ட மனித உயரத்தில் செதுக்கப்பட்ட உருவங்கள், அமைதியாக நம்மைப் பார்த்துக்கொண்டிருக்கின்றன.", "Here, figures carved almost life-size stand in the walls, quietly watching us.", "ng_figure_a.jpg", bias_y=0.3),
  B("a04", "ஒரு கல் தேர். அதை இழுத்துச் செல்லும் கல் குதிரைகள்.", "A chariot of stone, drawn by horses of stone.", "ng_chariot_wheel_horse.jpg", motion="zoom_out"),
  B("a05", "ஆண்டின் ஒரு குறிப்பிட்ட காலத்தில், சூரிய ஒளி கருவறைக்குள் நுழைவதாக, ஒரு மரபு சொல்கிறது.", "And a tradition says that, at one time each year, sunlight enters the sanctum.", "ng_u_sanctum_deity_lamps.jpg", bias_y=0.35),
  Q("a06", "சோழர்களின் தொடக்க காலத்திலிருந்து, இன்றுவரை நிற்கும் ஒரு கோயில். இந்தக் கற்கள், நம்மிடம் என்ன சொல்ல வருகின்றன?",
    "A temple standing since the early days of the Cholas. What are these stones trying to tell us?", "நாகேஸ்வரசுவாமி கோயில், கும்பகோணம்", "ng_gopuram_night.jpg"),

  # 2 — THE GOPURAM
  C("b00", "ஒன்று. கோபுரம்.", "Part one. The Gopuram.", "ng_u_gopuram_front.jpg"),
  B("b01", "கோயிலை நெருங்கும்போது, முதலில் நம்மை வரவேற்பது, இந்த நுழைவாயில் கோபுரம்.", "As we approach, the first thing to greet us is this gateway tower, the gopuram.", "ng_u_gopuram_front.jpg", motion="zoom_out"),
  B("b02", "கோயிலுக்கு, கிழக்கு, மேற்கு, தெற்கு என, மூன்று திசைகளில் கோபுரங்கள் உள்ளன.", "The temple has gateway towers on three sides: east, west and south.", "ng_u_gopuram_street.jpg"),
  B("b03", "ஆனால், ஒரு சுவாரஸ்யமான உண்மை. இந்த உயர்ந்த கோபுரங்கள், கோயிலின் மிகப் பழைய பகுதி அல்ல. அவை, பதினாறாம் நூற்றாண்டில், தஞ்சாவூர் நாயக்கர் காலத்தில் சேர்க்கப்பட்டவை என்று வரலாற்றாசிரியர்கள் கருதுகிறார்கள்.",
    "But here is an interesting fact. These tall towers are not the oldest part of the temple. Historians attribute them to the Thanjavur Nayak period, in the sixteenth century.", "ng_gopuram_street.jpg", bias_y=0.3, motion="zoom_out"),
  B("b04", "அடுக்கடுக்காக உயரும் நிலைகள். ஒவ்வொன்றிலும் வண்ணச் சுதைச் சிற்பங்கள். தெய்வங்கள், காவலர்கள், புராணக் காட்சிகள்.",
    "Tier upon tier, each crowded with painted stucco figures: deities, guardians, scenes from the Puranas.", "ng_u_shrine_tower_colour.jpg", bias_y=0.3),
  B("b05", "மேலே செல்லச் செல்ல, கோபுரம் மெல்லக் குறுகுகிறது. அதனால், கீழே நின்று பார்ப்பவருக்கு, அது இன்னும் உயரமாகத் தோன்றுகிறது.",
    "As it rises, the tower gently narrows, so to someone standing below it seems even taller.", "ng_u_gopuram_south.jpg", bias_y=0.2, motion="zoom_out"),
  B("b06", "ஆனால், உண்மையான புதையல், இந்தக் கோபுரத்துக்குப் பின்னால் இருக்கிறது. அதைவிடப் பல நூற்றாண்டுகள் பழமையான, ஒரு சிறிய கற்கோயில்.",
    "But the real treasure lies beyond this tower: a small stone temple, centuries older.", "ng_gate_view.jpg", bias_y=0.4),

  # 3 — THE CHOLA CONNECTION
  C("c00", "இரண்டு. சோழர்களின் தொடக்கம்.", "Part two. Where the Cholas began.", "ng_vimana.jpg"),
  B("c01", "ஒன்பதாம் நூற்றாண்டு. தஞ்சாவூரை மையமாகக் கொண்டு, சோழர்கள் மீண்டும் எழுச்சி பெறும் காலம்.",
    "The ninth century. Centred on Thanjavur, the Cholas are rising again.", "ng_vimana.jpg", bias_y=0.3, motion="zoom_out"),
  B("c02", "காவிரிக் கரையில் அமைந்த கும்பகோணம், அந்தச் சோழர் இதயப் பகுதியின் நடுவில் இருந்தது. அருகிலுள்ள பழையாறை, சோழர்களின் தலைநகரங்களில் ஒன்றாக இருந்ததாக வரலாறு கூறுகிறது.",
    "Kumbakonam, on the Kaveri, lay at the centre of that Chola heartland. Nearby Pazhayarai is remembered as one of their capitals.", "ng_u_courtyard_gopuram.jpg"),
  B("c03", "அந்தக் காலத்தில், ஆதித்த சோழன் இந்தக் கோயிலைக் கட்டியதாக வரலாறு சொல்கிறது. பல ஆதாரங்கள், இதன் தொடக்கத்தை, பொது ஆண்டு எண்ணூற்று எண்பத்தாறு என்று குறிப்பிடுகின்றன.",
    "History credits Aditya Chola the First with building this temple. Many sources date its beginning to around 886 CE.", "ng_vimana_side.jpg", bias_y=0.3, motion="zoom_out"),
  Q("c04", "ஒரு சிறிய காலக்கோடு. ஒன்பதாம் நூற்றாண்டில், சோழர் கற்கோயில். பதினாறாம் நூற்றாண்டில், நாயக்கர் கோபுரங்கள். பின்னர், மராட்டியர் காலப் பங்களிப்புகள்.",
    "A short timeline. Ninth century: the Chola stone temple. Sixteenth century: the Nayak gateway towers. Later: contributions from the Maratha period.",
    "9-ஆம் நூற்றாண்டு: சோழர். 16-ஆம் நூற்றாண்டு: நாயக்கர். பின்னர்: மராட்டியர்.", "ng_vimana_wall.jpg"),
  B("c05", "கோயிலில் உள்ள பல கல்வெட்டுகள், சோழர்கள், தஞ்சாவூர் நாயக்கர்கள், மராட்டியர்கள் என, பல காலங்களின் கொடைகளைப் பதிவு செய்திருக்கின்றன.",
    "Many inscriptions in the temple record gifts from the Cholas, the Thanjavur Nayaks and the Marathas.", "ng_inscription_wall.jpg", bias_y=0.4),
  B("c06", "இன்னொரு வியப்பான தகவல். அந்தக் கல்வெட்டுகளின்படி, இந்தக் கோயில் ஒரு காலத்தில் கல்வி மையமாகவும் இருந்தது. பூர்வ மீமாம்சை போன்ற பாடங்கள் இங்கே கற்பிக்கப்பட்டன. ஆசிரியர்களுக்கும் மாணவர்களுக்கும், உணவும் பராமரிப்பும் வழங்கப்பட்டன.",
    "Another surprise. According to those inscriptions, the temple was once a centre of learning. Subjects such as Purva Mimamsa were taught here, and teachers and students were given food and upkeep.", "ng_figures_pair.jpg", bias_y=0.35, motion="zoom_out"),
  B("c07", "கலை வரலாற்றாசிரியர் ஜேம்ஸ் ஹார்லே, இதைச் சோழப் பேரரசின் தொடக்க காலத்தில், இன்றும் நிற்கும் நான்கு கோயில்களில் ஒன்றாகக் குறிப்பிடுகிறார்.",
    "The art historian James Harle counted it among the four early Chola temples still standing.", "ng_vimana_figures.jpg"),
  B("c07b", "மற்ற மூன்று கோயில்கள், சீனிவாசநல்லூர் கோரங்கநாதர் கோயில், கொடும்பாளூர் மூவர் கோயில், புள்ளமங்கை பிரம்மபுரீஸ்வரர் கோயில். நான்குமே, அளவில் சிறியவை. ஆனால், கலையில் பெரியவை.",
    "The other three are the Koranganatha Temple at Srinivasanallur, the Moovar Koil at Kodumbalur and the Brahmapureeswarar Temple at Pullamangai. All four are small in size, but great in art.", "ng_vimana_side.jpg", bias_y=0.3),
  B("c08", "அதனால்தான், தென்னிந்தியக் கோயில் கட்டடக் கலை எப்படி வளர்ந்தது என்பதைப் புரிந்துகொள்ள விரும்புபவர்களுக்கு, இந்தக் கோயில் ஒரு முக்கியமான பக்கம்.",
    "That is why, for anyone who wants to understand how South Indian temple architecture grew, this temple is an important page.", "ng_courtyard.jpg", motion="zoom_out"),

  # 4 — SCULPTURES
  C("d00", "மூன்று. கல்லில் உயிர்.", "Part three. Life in stone.", "ng_figure_b.jpg"),
  B("d01", "கருவறையின் வெளிச்சுவரைப் பாருங்கள். அதில், மாடங்கள் எனப்படும் சிறிய பிறைகள். ஒவ்வொன்றிலும், ஒரு சிற்பம்.",
    "Look at the outer wall of the sanctum. It is lined with small niches, and each holds a sculpture.", "ng_vimana_wall.jpg", motion="zoom_out"),
  B("d02", "இந்த மாடங்களில், அர்த்தநாரீஸ்வரர், பிரம்மா, தட்சிணாமூர்த்தி போன்ற தெய்வ உருவங்கள் இடம்பெற்றிருக்கின்றன.",
    "In these niches stand deities such as Ardhanarishvara, Brahma and Dakshinamurthy.", "ng_niche_front.jpg", bias_y=0.4),
  B("d03", "ஆனால், பலரை வியக்க வைப்பது, மாடங்களுக்கு இடையே நிற்கும் இந்த உருவங்கள். கிட்டத்தட்ட மனித உயரம்.",
    "But what astonishes many visitors are these figures standing between the niches, almost life-size.", "ng_figure_b.jpg", bias_y=0.3, motion="zoom_out"),
  B("d04", "இவர்கள் யார்? கோயிலுக்குக் கொடை அளித்தவர்களா? அக்கால இளவரசர்களும் இளவரசிகளுமா? ஆய்வாளர்கள் அப்படிக் கருதுகிறார்கள். ஆனால், யாராலும் உறுதியாகச் சொல்ல முடியாது.",
    "Who are they? Donors to the temple? Princes and princesses of that age? Scholars have suggested so, but no one can say for certain.", "ng_figure_c.jpg", bias_y=0.3),
  B("d05", "மெல்லிய உடல் வளைவு. அமைதியான முகம். ஆடையின் மடிப்புகள் கூட, கல்லில் தெரிகின்றன.",
    "A gentle curve of the body. A calm face. Even the folds of cloth show in the stone.", "ng_figure_d.jpg", bias_y=0.3, motion="zoom_out"),
  B("d06", "கீழே, அடித்தளத்தில், சிறிய புடைப்புச் சிற்பங்களில், இதிகாசக் காட்சிகள் செதுக்கப்பட்டிருக்கின்றன.",
    "Lower down, on the base, scenes from the epics are carved in low relief.", "ng_carving_frieze.jpg"),
  Q("d07", "ஆயிரம் ஆண்டுகள் கடந்தும், இந்த முகங்களில் இன்னும் உயிர் இருக்கிறது.",
    "A thousand years on, these faces still feel alive.", "ஆயிரம் ஆண்டுகள். இன்னும் உயிருள்ள முகங்கள்.", "ng_figure_a.jpg"),

  # 5 — ENTERING THE TEMPLE
  C("e00", "நான்கு. உள்ளே.", "Part four. Crossing the threshold.", "ng_entrance.jpg"),
  B("e01", "வெளியே, நகரத்தின் ஓசை. வாகனங்கள். குரல்கள்.", "Outside, the noise of the town. Vehicles. Voices.", "ng_u_courtyard_gopuram.jpg", motion="zoom_out"),
  B("e02", "வாசலைக் கடக்கிறோம்.", "We cross the threshold.", "ng_entrance.jpg", bias_y=0.4),
  B("e03", "ஒரு அடி. இரண்டு அடி. ஓசை, மெல்லக் குறைகிறது.", "One step. Two. The noise slowly fades.", "ng_gate_view.jpg", bias_y=0.5, motion="zoom_out"),
  B("e04", "கற்தரையின் குளிர்ச்சி. தூரத்தில், ஒரு மணி ஓசை.", "The coolness of the stone floor. A bell, far away.", "ng_mandapam.jpg"),
  B("e05", "உள்ளே, திறந்த பிராகாரம். சுற்றுப் பாதை. நடுவில், பழமையான கருவறை.", "Inside, the open courtyard, the path around the shrine, and at its centre, the ancient sanctum.", "ng_courtyard.jpg", motion="zoom_out"),
  B("e06", "நந்தி, அமைதியாகக் காத்திருக்கிறார். கருவறையை நோக்கியபடி.", "Nandi waits quietly, facing the sanctum.", "ng_u_nandi_mandapam.jpg"),

  # 6 — THE MANDAPAM
  C("f00", "ஐந்து. மண்டபம்.", "Part five. The Mandapam.", "ng_painted_ceiling.jpg"),
  B("f01", "மண்டபம் என்பது, தூண்கள் தாங்கும் ஒரு கூடம். பக்தர்கள் கூடவும், விழாக்கள் நடத்தவும் உருவானது.",
    "A mandapam is a hall carried on pillars, where devotees gather and festivals unfold.", "ng_mandapam.jpg", motion="zoom_out"),
  B("f02", "வரிசை வரிசையாகத் தூண்கள். ஒரே இடைவெளி. ஒரே உயரம். நம் கண்கள், தாமாகவே உள்ளே இழுக்கப்படுகின்றன.",
    "Row after row of pillars, evenly spaced, of equal height. The eye is drawn inward on its own.", "ng_mandapam_b.jpg"),
  B("f03", "இப்போது, மேலே பாருங்கள். வண்ண ஓவியங்கள் நிறைந்த கூரை.", "Now look up. A ceiling filled with painted colour.", "ng_u_ceiling_painted_hall.jpg", bias_y=0.2, motion="zoom_out"),
  B("f04", "எண்கோண வடிவில் விரியும் ஒரு மலர் போல, மையத்திலிருந்து வெளிப்புறமாக, வண்ணங்கள் பரவுகின்றன.",
    "Like a flower opening in eight directions, colour radiates outward from the centre.", "ng_painted_ceiling.jpg"),
  B("f05", "இந்த வண்ண ஓவியங்கள், பிற்காலத்தில் சேர்க்கப்பட்டவையாக இருக்கலாம். ஆனால், பழைய கல்லும் புதிய வண்ணமும், இங்கே ஒன்றாகக் கலந்து நிற்கின்றன.",
    "These paintings are probably later additions, but here old stone and newer colour stand together.", "ng_u_ceiling_detail.jpg", motion="zoom_out"),
  B("f06", "தூண்களின் தாளம். ஒளியும் நிழலும். இது, கல்லால் எழுதப்பட்ட ஒரு இசை போல.",
    "The rhythm of pillars. Light and shadow. Like music written in stone.", "ng_u_mandapam_nandi_view.jpg"),

  # 7 — UNIQUE ARCHITECTURE
  C("g00", "ஆறு. கல் தேர்.", "Part six. The stone chariot.", "ng_chariot_wheel_horse.jpg"),
  B("g01", "இப்போது, ஒரு விவரத்தை நெருங்கிப் பார்ப்போம். பல பார்வையாளர்கள், இதைக் கவனிக்காமல் கடந்து சென்றுவிடுவார்கள்.",
    "Now let us look closer at one detail that many visitors walk straight past.", "ng_chariot_side.jpg", motion="zoom_out"),
  B("g02", "இதோ, ஒரு பெரிய கல் சக்கரம். அருகில், பாய்ந்து செல்லும் ஒரு குதிரை.", "Here is a great stone wheel. Beside it, a leaping horse.", "ng_chariot_wheel_horse.jpg"),
  Q("g03", "உற்றுப் பாருங்கள். சக்கரத்தின் ஆரங்கள். குதிரையின் தசைகள். அதன் கால்களின் அசைவு.",
    "Look closer. The spokes of the wheel. The muscles of the horse. The movement in its legs.", "உற்றுப் பாருங்கள்", "ng_chariot_wheel_horse.jpg"),
  B("g04", "நடராஜர் சன்னதி, குதிரைகள் இழுக்கும், சக்கரங்கள் கொண்ட ஒரு தேரின் வடிவில் அமைக்கப்பட்டிருக்கிறது.",
    "The Nataraja shrine is built in the form of a chariot on wheels, drawn by horses.", "ng_chariot_side.jpg", bias_x=0.3),
  B("g05", "இதே கருத்தை, தாராசுரம் ஐராவதேஸ்வரர் கோயிலிலும், சாரங்கபாணி கோயிலிலும் காணலாம். கோயிலையே ஒரு தெய்வீகத் தேராகக் காணும் ஒரு அழகான கற்பனை.",
    "The same idea appears at the Airavatesvara Temple in Darasuram and at the Sarangapani Temple: the temple imagined as a divine chariot.", "ng_vimana.jpg", motion="zoom_out"),
  B("g06", "இன்னொரு சிறப்பு. பழைய கருவறையும், அதன் முன் மண்டபமும், சுற்றியுள்ள தரையை விடச் சற்றுத் தாழ்வாக அமைந்திருக்கின்றன. தொடக்ககாலச் சோழர் கோயில்களில் காணப்படும் ஒரு பண்பு இது.",
    "Another feature: the old sanctum and its porch sit slightly below the surrounding ground, a trait of early Chola temples.", "ng_vimana_side.jpg", bias_y=0.5),
  Q("g06b", "இன்னும் ஒரு முறை, உற்றுப் பாருங்கள். கருவறையின் அடித்தளத்தில், தாமரை இதழ்கள் போன்ற வளைவுகள். பத்மோபானம் எனப்படும் இந்த அடித்தளம், மிகுந்த உயிரோட்டத்துடன் செதுக்கப்பட்டிருப்பதாக ஆய்வாளர்கள் குறிப்பிடுகிறார்கள்.",
    "Look closer once more. At the base of the sanctum, curves like lotus petals. Scholars note that this lotus base, the padmopana, is carved with remarkable vitality.",
    "உற்றுப் பாருங்கள்: தாமரை அடித்தளம்", "ng_vimana_side.jpg"),
  B("g07", "தஞ்சைப் பெரிய கோயில் போல, பிரம்மாண்டமானது அல்ல இது. சிறியது. ஆனால், அந்தப் பெருங்கோயில்களுக்கு முன், சோழக் கலை எப்படி வளர்ந்தது என்பதை, இந்தச் சிறிய கோயில் காட்டுகிறது.",
    "It is not vast like the great temple of Thanjavur. It is small. But it shows how Chola art was growing, before those great temples rose.", "ng_shrine_tower.jpg", bias_y=0.3, motion="zoom_out"),

  # 8 — SHIVA SHRINE
  C("h00", "ஏழு. நாகேஸ்வரர்.", "Part seven. Nageswarar.", "ng_naga_hood.jpg"),
  B("h01", "கருவறையில், சிவபெருமான், நாகேஸ்வரர் என்ற திருப்பெயரில், லிங்க வடிவில் வழிபடப்படுகிறார்.",
    "In the sanctum, Shiva is worshipped as Nageswarar, in the form of the linga.", "ng_u_sanctum_deity_lamps.jpg", bias_y=0.4, motion="zoom_out"),
  B("h02", "நாகேஸ்வரர் என்றால், நாகங்களின் ஈசன். சைவ மரபில், சிவன் பாம்புகளை அணிகலன்களாக அணிந்தவர். நாகம், காலத்தையும் புத்துயிர்ப்பையும் குறிப்பதாகப் பலர் பொருள் கொள்கிறார்கள்.",
    "Nageswara means Lord of the serpents. In Shaiva tradition Shiva wears serpents as ornaments, and many read the serpent as a sign of time and renewal.", "ng_naga_hood.jpg"),
  B("h03", "இறைவியின் திருப்பெயர், பெரியநாயகி.", "The Goddess here is Periyanayagi.", "ng_niche_deity.jpg", bias_y=0.4),
  B("h04", "திருஞானசம்பந்தர், திருநாவுக்கரசர், சுந்தரர் ஆகிய நாயன்மார்கள், இந்தத் தலத்தைத் தேவாரப் பாடல்களில் போற்றியதாகக் குறிப்பிடப்படுகிறது. அவற்றில், இது குடந்தைக் கீழ்க்கோட்டம் என்று அழைக்கப்படுகிறது.",
    "The Nayanar saints Sambandar, Appar and Sundarar are said to have praised this shrine in the Tevaram hymns, where it is called Kudanthai Keezhkottam.", "ng_door_deity.jpg", bias_y=0.4, motion="zoom_out"),
  B("h05", "அதனால், இது இருநூற்று எழுபத்தைந்து பாடல் பெற்ற தலங்களில் ஒன்றாகப் போற்றப்படுகிறது.",
    "It is therefore counted among the two hundred and seventy-five Paadal Petra Sthalams.", "ng_vimana_figures.jpg"),
  B("h05b", "கோயிலில், பிரளயம் காத்த நாதருக்கு ஒரு சன்னதியும் உண்டு. கங்கை விநாயகர் என்று அழைக்கப்படும் ஒரு விநாயகர் சிலை, வங்காளத்தின் பால கலைப் பாணியில் அமைந்ததாகக் குறிப்பிடப்படுகிறது. தமிழ் மண்ணில், ஒரு தொலைதூரக் கலைப் பாணியின் சுவடு.",
    "The temple also has a shrine to Pralayamkathanathar. A Ganesha image known as Gangai Vinayagar is described as being in the Pala style of Bengal: a trace of a distant art tradition on Tamil soil.", "ng_door_deity.jpg", bias_y=0.3),
  B("h05c", "பங்குனி மாதப் பிரம்மோற்சவம், மகா சிவராத்திரி, பிரதோஷம் என, ஆண்டு முழுவதும் இங்கே விழாக்கள் நடைபெறுகின்றன.",
    "Through the year there are festivals here: the Brahmotsavam in Panguni, Maha Shivaratri, and Pradosham.", "ng_vahana_elephant.jpg", bias_y=0.4, motion="zoom_out"),
  B("h06", "மகாமகத் திருவிழாவுடன் தொடர்புடைய, பன்னிரண்டு சிவன் கோயில்களிலும் இதுவும் ஒன்று.",
    "It is also one of the twelve Shiva temples connected with the Mahamaham festival.", "ng_u_shrine_tower_colour.jpg", bias_y=0.3, motion="zoom_out"),

  # 9 — TEMPLE LEGENDS
  C("i00", "எட்டு. மரபுக் கதைகள்.", "Part eight. Legends of the temple.", "gen_starfield_ridge.png"),
  Q("i01", "இனி வருவது, வரலாறு அல்ல. பக்தர்களின் மனதில் வாழும், மரபுக் கதைகள்.",
    "What follows is not history, but legends that live in the hearts of devotees.", "மரபுக் கதை", "gen_starfield_ridge.png"),
  B("i02", "முதல் கதை. உலகையே தலையில் தாங்கும், ஆதிசேஷன் என்ற பெரும் நாகம். ஒரு காலத்தில், அந்தப் பாரத்தால் அவன் சோர்ந்தான் என்கிறது மரபு.",
    "The first legend. Adisesha, the great serpent who bears the world. Once, tradition says, he grew weary under its weight.", "gen_wave_pause.png", motion="zoom_out"),
  B("i03", "அவன், அக்காலத்தில் குவிவனம் என்று அழைக்கப்பட்ட இந்த இடத்தில், தவம் செய்தான். பார்வதி தேவி அவனுக்குக் காட்சி தந்து, மீண்டும் வலிமை அருளினாள், என்பது அந்தக் கதை.",
    "He did penance here, at a place then called Kuvivanam, and Goddess Parvati appeared and restored his strength. So the story goes.", "ng_naga_hood.jpg", motion="zoom_out"),
  B("i04", "தக்ஷன், கார்க்கோடகன் போன்ற புராண நாகங்களும், இங்கே சிவனை வழிபட்டதாக மரபு சொல்கிறது. அதனால்தான், இறைவன், நாகேஸ்வரர்.",
    "Tradition also says that serpents of myth, such as Takshaka and Karkotaka, worshipped Shiva here. And so the Lord is Nageswarar.", "ng_vimana_wall.jpg"),
  B("i05", "கோயிலின் புனித நீர்நிலை, நாக தீர்த்தம் என்று அழைக்கப்படுகிறது.", "The temple's sacred water is called the Naga Theertham.", "ng_courtyard.jpg", motion="zoom_out"),
  B("i06", "இரண்டாவது, சூரியனைப் பற்றியது. சூரிய ஒளி இறைவன் மீது விழுவதை, சூரியனே சிவனை வழிபடுவதாகப் பக்தர்கள் கருதுகிறார்கள். அதனால், இந்தக் கோயில் சூரியக் கோட்டம் என்றும் அழைக்கப்படுவதாகக் குறிப்பிடப்படுகிறது.",
    "The second concerns the Sun. Devotees see sunlight falling on the deity as the Sun himself worshipping Shiva, and the temple is also referred to as Surya Kottam.", "gen_open_sky_dawn.png"),
  B("i07", "மூன்றாவது. திருநள்ளாறு போலவே, நள மன்னனும் இங்கே சிவனை வழிபட்டதாக, ஒரு மரபு உண்டு.",
    "Third, a tradition holds that King Nala worshipped Shiva here too, as at Thirunallar.", "ng_u_gopuram_south.jpg", bias_y=0.3, motion="zoom_out"),
  B("i08", "இன்றும், நாக தோஷம் நீங்க வேண்டி, ஒரே நாளில், காலையில் குடந்தை நாகேஸ்வரர், மதியம் திருநாகேஸ்வரம், மாலையில் திருப்பாம்புரம், இரவில் நாகூர் என, நான்கு தலங்களை வழிபடும் ஒரு பக்தி மரபும் சொல்லப்படுகிறது.",
    "Even today a devotional practice is described: to worship, in a single day, Kudanthai Nageswarar in the morning, Thirunageswaram at noon, Thirupamburam in the evening and Nagore at night.", "ng_u_courtyard_gopuram.jpg"),
  Q("i09", "கதைகள் மாறலாம். நம்பிக்கை நிலைக்கிறது.", "Stories may change. Faith endures.", "கதைகள் மாறலாம். நம்பிக்கை நிலைக்கிறது.", "ng_naga_hood.jpg"),

  # 10 — CHITHIRAI SUN
  C("j00", "ஒன்பது. சித்திரைச் சூரியன்.", "Part nine. The Chithirai sun.", "gen_open_sky_dawn.png"),
  B("j01", "இப்போது, இந்தக் கோயிலைப் பற்றி அதிகம் பேசப்படும் ஒரு கூற்றை, கவனமாகப் பார்ப்போம்.",
    "Now let us look carefully at the claim most often made about this temple.", "ng_gopuram_east.jpg", bias_y=0.3, motion="zoom_out"),
  B("j02", "சித்திரை மாதத்தின் முதல் சில நாட்களில், காலைச் சூரியனின் ஒளி, வாசல் வழியாக நுழைந்து, கருவறையில் இறைவன் மீது விழுகிறது, என்று சொல்லப்படுகிறது.",
    "It is said that in the first days of the Tamil month of Chithirai, the morning sun enters through the gateway and falls on the deity in the sanctum.", "ng_u_sanctum_deity_lamps.jpg", bias_y=0.3),
  Q("j03", "ஆனால், இதில் எது உறுதியானது? எது மரபு?", "But what here is documented, and what is tradition?", "எது உறுதியானது? எது மரபு?", "gen_open_sky_dawn.png"),
  B("j04", "பல தென்னிந்தியக் கோயில்கள், கிழக்கு நோக்கி, வாசல் முதல் கருவறை வரை, ஒரே நேர்கோட்டில் அமைக்கப்படுகின்றன. அப்படி அமைந்தால், ஆண்டின் சில நாட்களில், உதயச் சூரிய ஒளி உள்ளே வருவது, இயல்பாகவே சாத்தியம்.",
    "Many South Indian temples are laid out facing east, from gateway to sanctum in one straight line. With such a layout, it is naturally possible for the rising sun to reach inside on certain days of the year.", "ng_gate_view.jpg", bias_y=0.4, motion="zoom_out"),
  B("j05", "ஆனால், ஆதாரங்களே வேறுபடுகின்றன. சில குறிப்புகள், சித்திரை மாதம் என்கின்றன. இன்னொரு குறிப்பு, இதைப் பங்குனி மாத விழாவோடு தொடர்புபடுத்துகிறது. இது எவ்வளவு துல்லியமானது என்பதை அளந்த, உறுதியான ஆய்வு எதுவும் எங்களுக்குக் கிடைக்கவில்லை.",
    "But the sources themselves differ. Some say Chithirai; another links it to the festival in Panguni. We found no firm study that measures how precise it is.", "ng_mandapam_b.jpg"),
  B("j06", "எனவே, இதை நாம் இப்படிச் சொல்லலாம். இது, பக்தர்கள் பல தலைமுறைகளாகக் கொண்டாடும் ஒரு மரபு. சூரிய ஒளி இறைவனைத் தொடுவதை, சூரியனின் வழிபாடாகவே அவர்கள் காண்கிறார்கள்.",
    "So we can put it this way: it is a tradition devotees have celebrated for generations. They see the sunlight touching the deity as the Sun's own act of worship.", "ng_vimana.jpg", motion="zoom_out"),
  Q("j07", "சித்திரை மாதத்தில் நீங்கள் அங்கே சென்றால், அந்த ஒளியை நீங்களே பாருங்கள். பார்த்தவர்கள், உங்கள் அனுபவத்தைக் கமெண்டில் பகிருங்கள்.",
    "If you are there in Chithirai, watch for the light yourself. And if you have seen it, share your experience in the comments.", "சித்திரையில் நீங்களே சென்று பாருங்கள்", "ng_gopuram_east.jpg"),

  # 11 — CLOSING
  C("k00", "நிறைவாக.", "In closing.", "ng_gopuram_night.jpg"),
  B("k01", "மாலை. விளக்குகள் ஏற்றப்படுகின்றன.", "Evening. The lamps are lit.", "ng_gopuram_night.jpg", bias_y=0.3, motion="zoom_out"),
  B("k02", "ஆயிரம் ஆண்டுகளுக்கு முன், பெயர் தெரியாத சிற்பிகள், இந்தக் கற்களைச் செதுக்கினார்கள்.",
    "A thousand years ago, sculptors whose names we do not know carved these stones.", "ng_u_gopuram_wide.jpg"),
  B("k03", "அவர்களின் பெயர்கள் மறைந்துவிட்டன. ஆனால், அவர்களின் கைவண்ணம், இன்றும் இங்கே நிற்கிறது.",
    "Their names are lost. Their craft still stands.", "ng_figure_a.jpg", bias_y=0.3, motion="zoom_out"),
  B("k04", "அரசுகள் மாறின. நகரம் மாறியது. ஆனால், ஒவ்வொரு காலையிலும், இங்கே ஒரு விளக்கு ஏற்றப்படுகிறது.",
    "Kingdoms changed. The town changed. Yet every morning, a lamp is lit here.", "ng_u_nandi_mandapam.jpg"),
  Q("k05", "காலம் கடந்து நிற்பது, கல் மட்டுமல்ல. நம்பிக்கையும்தான்.", "What outlasts time is not stone alone. It is faith, too.",
    "காலம் கடந்து நிற்பது கல் மட்டுமல்ல. நம்பிக்கையும்தான்.", "ng_gopuram_night.jpg"),
  B("k06", "கும்பகோணத்தின் ஆதி கும்பேஸ்வரர், சாரங்கபாணி கோயில்களின் பயணங்களும், எங்கள் சேனலில் உள்ளன. இந்தப் பயணம் பிடித்திருந்தால், இந்தியாவின் பழம்பெரும் கோயில்களுக்குள் இன்னும் பல பயணங்களுக்கு, அசென்ஷன் சேனலைப் பின்தொடருங்கள்.",
    "Our journeys through Kumbakonam's Adi Kumbeswarar and Sarangapani temples are on the channel too. If this journey spoke to you, subscribe to Ascension for more journeys into India's ancient temples.", "ng_vimana.jpg", bias_y=0.3, motion="zoom_out"),
  C("k07", "அடுத்த புனிதப் பயணம் வரை. ஓம் நமசிவாய.", "Until the next sacred journey. Om Namah Shivaya.", "ng_u_gopuram_front.jpg"),
 ])

# ======================================================================= Shorts
TAIL_TA = "முழுக் கதை, பதினைந்து நிமிட வீடியோவில். லிங்க் கீழே. இதுபோன்ற பயணங்களுக்கு, அசென்ஷன் சேனலைப் பின்தொடருங்கள்."
TAIL_EN = "The full story is in the fifteen-minute video, link below. Follow Ascension for more journeys like this."
TAIL_CARD = "முழு வீடியோ: லிங்க் கீழே"
SH_TAGS = ["நாகேஸ்வரசுவாமி கோயில்", "கும்பகோணம்", "சோழர் கோயில்", "Nageswaraswamy Temple", "Kumbakonam", "Chola temples", "Shorts"]

brief("nageswaraswamy-hidden-temple-short",
 "கும்பகோணத்தில் மறைந்திருக்கும் 1100 ஆண்டு சோழர் கோயில் 🛕 நாகேஸ்வரசுவாமி கோயில் #Shorts",
 "பரபரப்பான கும்பகோணம் தெருக்களுக்கு நடுவே, ஒன்பதாம் நூற்றாண்டு சோழர் கற்கோயில்.", "-10%", SH_TAGS + ["ஆதித்த சோழன்", "Chola heritage"],
 {"image": I + "ng_vimana.jpg", "text": "1100 ஆண்டு சோழர் கோயில்", "kicker": "கும்பகோணம்", "bias_x": 0.5, "bias_y": 0.3},
 [Q("s1a", "கும்பகோணத்தின் பரபரப்பான தெருக்களுக்கு நடுவே, ஆயிரம் ஆண்டுகளுக்கும் மேலான ஒரு சோழர் கோயில் மறைந்திருக்கிறது!",
    "Hidden among Kumbakonam's busy streets is a Chola temple more than a thousand years old!", "1100 ஆண்டு சோழர் கோயில்!", "ng_u_courtyard_gopuram.jpg"),
  B("s1b", "இதுதான், நாகேஸ்வரசுவாமி கோயில்.", "This is the Nageswaraswamy Temple.", "ng_u_gopuram_front.jpg", bias_x=0.5),
  B("s1c", "இந்த உயர்ந்த கோபுரம், பதினாறாம் நூற்றாண்டு நாயக்கர் காலத்தது என்று கருதப்படுகிறது.", "This tall tower is attributed to the sixteenth-century Nayak period.", "ng_gopuram_street.jpg", bias_x=0.5, motion="zoom_out"),
  B("s1d", "ஆனால் அதற்குப் பின்னால், ஒன்பதாம் நூற்றாண்டில், ஆதித்த சோழன் காலத்தில் கட்டப்பட்ட, ஒரு சிறிய கற்கோயில்.", "But behind it stands a small stone temple built in the ninth century, under Aditya Chola.", "ng_vimana.jpg", bias_x=0.5),
  B("s1e", "கலை வரலாற்றாசிரியர் ஹார்லே, இதைச் சோழர்களின் தொடக்க காலத்தில் இன்றும் நிற்கும் நான்கு கோயில்களில் ஒன்றாகக் குறிப்பிடுகிறார்.", "Art historian Harle counted it among the four early Chola temples still standing.", "ng_vimana_side.jpg", bias_x=0.5, motion="zoom_out"),
  B("s1f", "அதன் சுவர்களில், மனித உயரச் சிற்பங்கள். ஒரு காலத்தில், இது ஒரு கல்வி மையமாகவும் இருந்ததாகக் கல்வெட்டுகள் சொல்கின்றன.", "Life-size sculptures on its walls. Inscriptions say it was once a centre of learning, too.", "ng_figure_a.jpg", bias_x=0.5),
  Q("s1g", TAIL_TA, TAIL_EN, TAIL_CARD, "ng_gopuram_night.jpg")], fmt="short")

brief("nageswaraswamy-sculptures-short",
 "இந்தச் சோழர் சிற்பங்களை உற்றுப் பாருங்கள் 👀 1100 ஆண்டு கல் முகங்கள் | நாகேஸ்வரசுவாமி கோயில் #Shorts",
 "நாகேஸ்வரசுவாமி கோயிலின் மனித உயரச் சோழர் சிற்பங்கள் – இவர்கள் யார்?", "-10%", SH_TAGS + ["சோழர் சிற்பங்கள்", "Chola sculpture"],
 {"image": I + "ng_figure_a.jpg", "text": "இவர்கள் யார்?", "kicker": "சோழர் சிற்பங்கள்", "bias_x": 0.5, "bias_y": 0.25},
 [Q("s2a", "இந்த முகங்களை உற்றுப் பாருங்கள். இவை, ஆயிரம் ஆண்டுகளுக்கு முன் செதுக்கப்பட்டவை!", "Look closely at these faces. They were carved over a thousand years ago!", "இந்த முகங்களை உற்றுப் பாருங்கள்!", "ng_figure_a.jpg"),
  B("s2b", "கும்பகோணம் நாகேஸ்வரசுவாமி கோயிலின் சுவர்களில், கிட்டத்தட்ட மனித உயர உருவங்கள்.", "On the walls of Kumbakonam's Nageswaraswamy Temple stand almost life-size figures.", "ng_figure_b.jpg", bias_x=0.5),
  B("s2c", "மெல்லிய உடல் வளைவு. அமைதியான முகம். ஆடையின் மடிப்புகள் கூட, கல்லில் தெரிகின்றன.", "A gentle curve of the body. A calm face. Even the folds of cloth show in the stone.", "ng_figure_d.jpg", bias_x=0.5, motion="zoom_out"),
  B("s2d", "இவர்கள் யார்? கொடையாளர்களா? அக்கால இளவரசிகளா? ஆய்வாளர்கள் அப்படிக் கருதுகிறார்கள். ஆனால், உறுதியாகத் தெரியாது.", "Who are they? Donors? Princesses of that age? Scholars suggest so, but no one knows for sure.", "ng_figure_c.jpg", bias_x=0.5),
  B("s2e", "அருகிலுள்ள மாடங்களில், அர்த்தநாரீஸ்வரர், பிரம்மா, தட்சிணாமூர்த்தி.", "In the niches nearby: Ardhanarishvara, Brahma, Dakshinamurthy.", "ng_vimana_wall.jpg", bias_x=0.5, motion="zoom_out"),
  Q("s2f", "நீங்கள் என்ன நினைக்கிறீர்கள்? இவர்கள் யார்? கமெண்டில் சொல்லுங்கள்!", "What do you think: who are they? Tell us in the comments!", "இவர்கள் யார்? கமெண்டில் சொல்லுங்கள்!", "ng_figures_pair.jpg"),
  Q("s2g", TAIL_TA, TAIL_EN, TAIL_CARD, "ng_gopuram_night.jpg")], fmt="short")

brief("nageswaraswamy-legend-short",
 "உலகைத் தாங்கும் நாகம் சோர்ந்தபோது… 🐍 நாகேஸ்வரர் பெயருக்குப் பின்னால் உள்ள மரபுக் கதை #Shorts",
 "ஆதிசேஷன் வலிமை பெற்ற தலம் – கும்பகோணம் நாகேஸ்வரசுவாமி கோயிலின் மரபுக் கதை.", "-10%", SH_TAGS + ["ஆதிசேஷன்", "நாகேஸ்வரர்", "நாக தோஷம்"],
 {"image": I + "ng_naga_hood.jpg", "text": "நாகேஸ்வரர் கதை", "kicker": "மரபுக் கதை", "bias_x": 0.5, "bias_y": 0.3},
 [Q("s3a", "உலகையே தலையில் தாங்கும் பெரும் நாகம், ஒரு நாள் சோர்ந்துபோனால்?", "What if the great serpent who carries the world grew tired one day?", "உலகைத் தாங்கும் நாகம் சோர்ந்தால்?", "ng_naga_hood.jpg"),
  B("s3b", "இது ஒரு மரபுக் கதை. ஆதிசேஷன், உலகின் பாரத்தால் சோர்ந்தான்.", "This is a legend. Adisesha grew weary under the weight of the world.", "gen_wave_pause.png", bias_x=0.5),
  B("s3c", "அவன், கும்பகோணத்தில், அன்று குவிவனம் என்று அழைக்கப்பட்ட இடத்தில் தவம் செய்தான்.", "He did penance in Kumbakonam, at a place then called Kuvivanam.", "ng_vimana.jpg", bias_x=0.5, motion="zoom_out"),
  B("s3d", "பார்வதி தேவி காட்சி தந்து, அவனுக்கு மீண்டும் வலிமை அருளினாள் என்கிறது மரபு.", "Tradition says Goddess Parvati appeared and restored his strength.", "gen_open_sky_dawn.png", bias_x=0.5),
  B("s3e", "தக்ஷன், கார்க்கோடகன் போன்ற நாகங்களும் இங்கே வழிபட்டதாகச் சொல்லப்படுகிறது. அதனால், இறைவன் நாகேஸ்வரர்.", "Serpents like Takshaka and Karkotaka are also said to have worshipped here. So the Lord is Nageswarar.", "ng_vimana_wall.jpg", bias_x=0.5, motion="zoom_out"),
  B("s3f", "இன்றும், ஒரே நாளில் நான்கு நாகத் தலங்களை வழிபடும் ஒரு பக்தி மரபு, இந்தக் கோயிலில் தொடங்குகிறது.", "Even today, a one-day pilgrimage to four serpent shrines begins at this temple.", "ng_u_gopuram_front.jpg", bias_x=0.5),
  Q("s3g", TAIL_TA, TAIL_EN, TAIL_CARD, "ng_gopuram_night.jpg")], fmt="short")

brief("nageswaraswamy-chithirai-sun-short",
 "சித்திரையில் சூரிய ஒளி கருவறைக்குள் நுழைகிறதா? ☀️ நாகேஸ்வரசுவாமி கோயில் – உண்மை என்ன? #Shorts",
 "சித்திரைச் சூரிய ஒளி – எது உறுதி, எது மரபு? நாகேஸ்வரசுவாமி கோயில், கும்பகோணம்.", "-10%", SH_TAGS + ["சித்திரை", "சூரிய ஒளி", "Chithirai sun"],
 {"image": I + "ng_gopuram_east.jpg", "text": "சூரிய ஒளி உண்மையா?", "kicker": "சித்திரை", "bias_x": 0.5, "bias_y": 0.2},
 [Q("s4a", "சித்திரை மாதத்தில், சூரிய ஒளி ஒரு கோயிலின் கருவறைக்குள் நுழைகிறதா?", "Does sunlight really enter this temple's sanctum in the month of Chithirai?", "சூரிய ஒளி கருவறைக்குள் நுழைகிறதா?", "gen_open_sky_dawn.png"),
  B("s4b", "கும்பகோணம், நாகேஸ்வரசுவாமி கோயில். சித்திரையின் முதல் சில நாட்களில், காலைச் சூரிய ஒளி இறைவன் மீது விழுவதாகச் சொல்லப்படுகிறது.", "Nageswaraswamy Temple, Kumbakonam. It is said that in the first days of Chithirai, the morning sun falls on the deity.", "ng_gopuram_east.jpg", bias_x=0.5),
  B("s4c", "பல கோயில்கள், கிழக்கு நோக்கி, வாசல் முதல் கருவறை வரை ஒரே நேர்கோட்டில் அமைக்கப்படுகின்றன. அதனால், இது இயல்பாகவே சாத்தியம்.", "Many temples are laid out facing east, gateway to sanctum in one line, so it is naturally possible.", "ng_gate_view.jpg", bias_x=0.5, motion="zoom_out"),
  B("s4d", "ஆனால், ஆதாரங்கள் வேறுபடுகின்றன. சில சித்திரை என்கின்றன. இன்னொன்று பங்குனி என்கிறது. அளந்த ஆய்வு எதுவும் எங்களுக்குக் கிடைக்கவில்லை.", "But sources differ: some say Chithirai, another says Panguni, and we found no measured study.", "ng_mandapam_b.jpg", bias_x=0.5),
  B("s4e", "எனவே, இது பக்தர்கள் பல தலைமுறைகளாகக் கொண்டாடும் ஒரு அழகான மரபு.", "So it is a beautiful tradition, celebrated by devotees for generations.", "ng_u_sanctum_deity_lamps.jpg", bias_x=0.5, motion="zoom_out"),
  Q("s4f", "நீங்கள் அந்த ஒளியைப் பார்த்திருக்கிறீர்களா? கமெண்டில் சொல்லுங்கள்!", "Have you seen that light yourself? Tell us in the comments!", "நீங்கள் பார்த்திருக்கிறீர்களா?", "gen_open_sky_dawn.png"),
  Q("s4g", TAIL_TA, TAIL_EN, TAIL_CARD, "ng_gopuram_night.jpg")], fmt="short")

brief("nageswaraswamy-stone-chariot-short",
 "பெரும்பாலானோர் கடந்து செல்லும் ஒரு விவரம் 👀 கல் சக்கரம், கல் குதிரை | நாகேஸ்வரசுவாமி கோயில் #Shorts",
 "நாகேஸ்வரசுவாமி கோயிலின் நடராஜர் சன்னதி – குதிரைகள் இழுக்கும் கல் தேர்.", "-10%", SH_TAGS + ["கல் தேர்", "நடராஜர் சன்னதி", "temple architecture"],
 {"image": I + "ng_chariot_wheel_horse.jpg", "text": "இதைக் கவனித்தீர்களா?", "kicker": "கல் தேர்", "bias_x": 0.55, "bias_y": 0.4},
 [Q("s5a", "இந்தக் கோயிலுக்குச் செல்லும் பெரும்பாலானோர், இந்த விவரத்தைக் கவனிக்காமல் கடந்து செல்கிறார்கள்!", "Most people who visit this temple walk right past this detail!", "இதைக் கவனித்தீர்களா?", "ng_chariot_side.jpg"),
  B("s5b", "ஒரு பெரிய கல் சக்கரம்.", "A great stone wheel.", "ng_chariot_wheel_horse.jpg", bias_x=0.75),
  B("s5c", "அருகில், பாய்ந்து செல்லும் ஒரு கல் குதிரை.", "Beside it, a leaping horse of stone.", "ng_chariot_wheel_horse.jpg", bias_x=0.2, motion="zoom_out"),
  B("s5d", "கும்பகோணம் நாகேஸ்வரசுவாமி கோயிலின் நடராஜர் சன்னதி, குதிரைகள் இழுக்கும் ஒரு தேரின் வடிவில் அமைக்கப்பட்டிருக்கிறது.", "The Nataraja shrine of Kumbakonam's Nageswaraswamy Temple is shaped like a chariot drawn by horses.", "ng_chariot_side.jpg", bias_x=0.5),
  B("s5e", "தாராசுரத்திலும், சாரங்கபாணி கோயிலிலும், இதே கருத்தைக் காணலாம். கோயிலே, ஒரு தெய்வீகத் தேர்.", "The same idea appears at Darasuram and at Sarangapani Temple: the temple itself as a divine chariot.", "ng_vimana.jpg", bias_x=0.5, motion="zoom_out"),
  Q("s5f", "அடுத்த முறை செல்லும்போது, இதைத் தேடிப் பாருங்கள்!", "Next time you visit, look for it!", "அடுத்த முறை தேடிப் பாருங்கள்!", "ng_chariot_wheel_horse.jpg"),
  Q("s5g", TAIL_TA, TAIL_EN, TAIL_CARD, "ng_gopuram_night.jpg")], fmt="short")
