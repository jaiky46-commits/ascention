"""Shiva 108 -- FAST version (user 2026-10-10): male voice, ~3 min hook narration + 108 x Om Namah Shivaya,
voice 90% faster than the 30-min version (-14% x 1.9 -> +63%). Same format as sm108_script.py."""

SLUG = "shiva-108-fast"
VOICE, RATE, PITCH = "ta-LK-KumarNeural", "+63%", "+0Hz"
CHANT_TEXT = "ஓம் நமசிவாய."
CHANT_TAKES = [("+50%", "+0Hz"), ("+55%", "-2Hz"), ("+45%", "+0Hz")]
CHANT_PERIOD = 2.6
QUARTER_GAP = 4.0
CHANT_FADE = False
TARGET_S = None

SCRIPT = [
    ("__BELL__", 2.5),
    ("நூற்றியெட்டு. இந்த ஒரு எண்ணுக்குள், ஒரு பெரிய ரகசியம் இருக்கிறது.", 1.2,
     "One hundred and eight. Inside this one number, there is a great secret."),
    ("ஜபமாலையில் ஏன் சரியாக நூற்றியெட்டு மணிகள்? நூறு அல்ல. ஆயிரம் அல்ல. ஏன் நூற்றியெட்டு?", 1.2,
     "Why does a japa mala have exactly 108 beads? Not 100. Not 1,000. Why 108?"),
    ("இருபத்தேழு நட்சத்திரங்கள். ஒவ்வொன்றுக்கும் நான்கு பாதங்கள். இருபத்தேழு நான்கு, நூற்றியெட்டு. இது ஜோதிட மரபு.", 1.2,
     "[tradition] Twenty-seven stars, four quarters each. Twenty-seven fours: 108. That is the astrological tradition."),
    ("இன்னொன்று கேளுங்கள். பூமியிலிருந்து சூரியனுக்கு உள்ள தூரம், சூரியனின் விட்டத்தைப் போல, ஏறக்குறைய நூற்றியெட்டு மடங்கு.", 0.8,
     "Listen to this: the distance from Earth to the Sun is roughly 108 times the Sun's diameter."),
    ("சந்திரனுக்கு உள்ள தூரமும், சந்திரனின் விட்டத்தைப் போல, ஏறக்குறைய நூற்றியெட்டு மடங்குதான்.", 1.0,
     "And the distance to the Moon is roughly 108 times the Moon's diameter."),
    ("தற்செயலா? தெரியாது. ஆனால் நம் முன்னோர்கள், இந்த எண்ணை, மனதை ஒருமுகப்படுத்தும் எண்ணாக வைத்தார்கள்.", 1.5,
     "Coincidence? We don't know. But our ancestors kept this number as the number that focuses the mind."),
    ("இப்போது, இன்னொரு கேள்வி. ஒரு மனிதனைக் கல்லில் கட்டி, கடலில் வீசினால், என்ன நடக்கும்?", 1.2,
     "Now another question. If a man is tied to a stone and thrown into the sea, what happens?"),
    ("திருநாவுக்கரசருக்கு அதுதான் நடந்தது என்கிறது தேவார மரபு.", 0.8,
     "[tradition] Thevaram tradition says that is exactly what happened to Thirunavukkarasar."),
    ("அவர் அப்போது பாடியது, ஐந்தே எழுத்துகள். ந, ம, சி, வா, ய.", 1.0,
     "What he sang then was just five syllables. Na, ma, shi, vaa, ya."),
    ("கற்றுணைப் பூட்டியோர் கடலிற் பாய்ச்சினும், நற்றுணை ஆவது நமச்சிவாயவே.", 1.2,
     "'Even if they bind me to a stone and cast me into the sea, my true companion is Namachivaya.'"),
    ("கல் மிதந்தது என்கிறது மரபு. அந்த ஐந்தெழுத்தைத்தான், இப்போது நாம் நூற்றியெட்டு முறை சொல்லப் போகிறோம்.", 1.5,
     "[tradition] Tradition says the stone floated. Those five syllables are what we will now say 108 times."),
    ("இந்த ஐந்தெழுத்து, புதிதல்ல. வேதத்தின் ஸ்ரீ ருத்ரத்திலேயே, நமஃ சிவாய என்று ஒலிக்கிறது.", 1.0,
     "These five syllables are not new. They already sound in the Sri Rudram of the Veda: namah shivaya."),
    ("மாணிக்கவாசகர், சிவபுராணத்தின் முதல் வரியையே, நமச்சிவாய வாழ்க என்றுதான் தொடங்குகிறார்.", 1.0,
     "Manikkavasagar opens the very first line of the Sivapuranam with 'Namachivaya vaazhga'."),
    ("கும்பகோணம் என்ற பெயரே, ஒரு அமுதக் குடத்திலிருந்து வந்தது என்கிறது கோயில் மரபு.", 1.0,
     "[tradition] Temple tradition says the very name Kumbakonam came from a pot of nectar."),
    ("அந்தக் குடம் போல, உங்கள் மனமும் ஒரு குடம். அதற்குள், அமைதி ஏற்கனவே இருக்கிறது. அதைத் திறக்கும் சாவி, இந்த ஐந்தெழுத்து.", 1.5,
     "Like that pot, your mind is a vessel. Peace is already inside it. These five syllables are the key that opens it."),
    ("கும்பகோணம், ஆதி கும்பேஸ்வரர் கோயிலின் கல் மண்டபத்தில் அமர்ந்திருப்பதாக நினைத்துக்கொள்ளுங்கள்.", 1.0,
     "Imagine you are seated in the stone mandapam of Adi Kumbeswarar Temple, Kumbakonam."),
    ("நிமிர்ந்து அமருங்கள். கண்களை மூடுங்கள்.", 1.5, "Sit up straight. Close your eyes."),
    ("ஒரு ஆழ்ந்த மூச்சு உள்ளே. மெதுவாக வெளியே.", 2.5, "One deep breath in. Slowly out."),
    ("திரையில், ஒவ்வொரு ஓம் நமசிவாயவுக்கும், மாலையில் ஒரு மணி நகரும். ஒவ்வொரு இருபத்தேழுக்கும், ஒரு மணி ஒலிக்கும்.", 1.0,
     "On screen, one bead of the mala moves with every Om Namah Shivaya. After every 27, a bell rings."),
    ("என்னுடன் சேர்ந்து, மனதுக்குள் சொல்லுங்கள். தொடங்குவோம்.", 1.0, "Say it within, along with me. Let us begin."),
    ("__BELL__", 3.0),
    ("__CHANT108__", 2.5),
    ("__BELL__", 5.0),
    ("நூற்றியெட்டு. இப்போது, சில நொடிகள் அமைதியாக இருங்கள்.", 10.0,
     "One hundred and eight. Now, stay silent for a few seconds."),
    ("அந்த அமைதி, வெளியிலிருந்து வந்தது அல்ல. அது உங்களுக்குள்ளேயே இருந்தது.", 1.5,
     "That calm did not come from outside. It was within you."),
    ("நூற்றியெட்டையும் முடித்தீர்களா? கமெண்ட்டில், ஓம் நமசிவாய என்று எழுதுங்கள்.", 1.0,
     "Did you finish all 108? Write Om Namah Shivaya in the comments."),
    ("முப்பது நிமிட முழுத் தியானம் வேண்டுமா? அதையும் கமெண்ட்டில் சொல்லுங்கள்.", 1.0,
     "Would you like a full 30-minute meditation? Tell us that in the comments too."),
    ("மனம் அமைதி இழக்கும் ஒவ்வொரு முறையும், இங்கே திரும்பி வாருங்கள்.", 0.8,
     "Every time your mind loses its calm, come back here."),
    ("அமைதியான மனம் வேண்டுமென்றால், தியானம் செய்ய வேண்டுமென்றால், எப்போது வேண்டுமானாலும், இங்கே கிளிக் செய்து, தியானம் செய்யலாம்.", 1.0,
     "Whenever you need a calm mind and want to meditate, you can always click here and meditate."),
    ("இதைச் சேமித்து வையுங்கள். ஓம் நமசிவாய.", 2.0, "Save this. Om Namah Shivaya."),
    ("__BELL__", 7.0),
]

SECTIONS = [
    ("__START__", ["gen_temple_bell.png", "gen_hands_mudra.png"]),
    ("இருபத்தேழு நட்சத்திரங்கள்", ["gen_starfield_ridge.png", "gen_open_sky_dawn.png"]),
    ("இப்போது, இன்னொரு கேள்வி", ["gen_water_ripple.png", "gen_wave_pause.png"]),
    ("கும்பகோணம், ஆதி", ["wm_corridor_ceiling.jpg", "gen_breath_dawn.png"]),
    ("__CHANT__", ["gen_candle_flame.png"]),
    ("நூற்றியெட்டு. இப்போது", ["gen_open_sky_dawn.png", "gen_temple_bell.png"]),
]

SHORT_CTA_TA = ("நூற்றியெட்டு முறை ஓம் நமசிவாய. முழு தியான வீடியோவை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிறோம். "
                "மனம் அமைதி இழக்கும்போதெல்லாம், அந்த லிங்கைத் தொட்டு, தியானம் செய்யுங்கள்.")
SHORT_CTA_EN = ["Om Namah Shivaya, 108 times.", "The full meditation is linked below this video.",
                "Whenever your mind loses its calm, tap that link and meditate."]
SHORT_CARD = "108 முறை ஓம் நமசிவாய|முழு தியானம்|லிங்க் கீழே".replace("|", chr(10))
