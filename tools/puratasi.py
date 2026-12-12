"""Puratasi – "புரட்டாசி மாதம் ஏன் பெருமாளுக்கு மிகவும் சிறப்பு?" (user script, 2026-10-01)
15-min video + 5 Shorts, narration verbatim from the user's script (Kumar storyteller).
Only change: the closing "subscribe for a new devotional video every day" line is replaced
by the channel outro (CHANNEL_OUTRO.md) — the channel doesn't post daily.

Visuals: Tirumala photos (output/Photos of Puratasi, Commons) + Perumal-temple / lamp /
Vishnu images already in the project; on-screen text cards from the script's "திரை எழுத்து".

    .venv\\Scripts\\python tools\\puratasi.py              (writes 6 briefs)
    .\\mv.cmd --config config_doc.json all briefs\\puratasi-perumal.json
    .\\mv.cmd --config config_shorts.json all briefs\\puratasi-short-N.json
"""
import json
import os
import re

IMG = "assets/images/"
T = "output/Photos of Puratasi/01_tirumala/"
TIR = {k: T + v for k, v in {
    "front": "01_001_Tirumala_Venkateswara_temple_entrance_09062015.jpg", "front2": "01_002_Tirumala_090615.jpg",
    "view": "01_003_A_View_of_Tirumala_Venkateswara_Temple.jpg", "night": "01_006_Tirumala_Venkateswara_Temple_Tirupati_24255769711_.jpg",
    "court": "01_007_Tirumala_Venkateswara_Temple_Tirupati_24255760451_.jpg", "fest": "01_009_Tirumala_Venkateswara_Temple_Tirupati_24338270335_.jpg",
    "float": "01_010_Tirumala_Venkateswara_Temple_Tirupati_24042695400_.jpg", "hills": "01_011_Sapthagiri_hills_Tirumala_Tirupati.jpg",
    "hills2": "01_012_Sapthagiri_Hills_Tirumala.jpg", "hills3": "01_013_Morning_view_of_Tirumala_hills_from_SV_Zoo_Park_Road.jpg",
}.items()}
UPD = "output/Photos of Uppiliappan/01_temple/"
OUTRO = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
         "எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
OUTRO_TEXT = """இப்படிப்பட்ட கோயில் வரலாறுகள்,
சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய…

எங்கள் சேனலை Subscribe செய்யுங்கள்!

ஒவ்வொரு கோயிலும் ஒரு கதை."""
TRAD = "நம்பிக்கை"
# the full channel outro shown on the end card ("Subscribe" written in Tamil: the card font is Tamil-only)
OUTRO_CARD = "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை."
ILL = "ILLUSTRATIVE"


def p(path, **kw):
    return {"kind": "bg", "src": path, "darken": 0.06, **kw}


def a(name, **kw):
    return p(IMG + name, **kw)


def card(text, bg, scale=1.0, label=None, kind="quote"):
    v = {"kind": kind, "bg": bg, "motion": "still", "_text": text}
    if scale != 1.0:
        v["scale"] = scale
    if label:
        v["label"] = label
    return v


LAMP, LAMP2, FLAME, BELL = IMG + "nk_l_lamp1.jpg", IMG + "nk_l_lamp3.jpg", IMG + "gen_candle_flame.png", IMG + "gen_temple_bell.png"
DAWN, LOTUS, LEAF, POTS = IMG + "gen_open_sky_dawn.png", IMG + "gen_lotus_pond_dawn.png", IMG + "gen_dewdrop_macro.png", IMG + "gen_two_pots_pond.png"

# ---- the 15-min film: (chapter title, opening card text, card bg, [paragraphs], [visual pool]) ----
CH = [
    ("இந்த மாதம் ஏன் தமிழ்நாடே மாறுகிறது", "புரட்டாசி ஏன் பெருமாளின் மாதம்?", TIR["night"], [
        "ஒவ்வொரு ஆண்டும், ஒரு மாதம் மட்டும், தமிழ்நாட்டின் லட்சக்கணக்கான வீடுகளில் ஒரு மாற்றம் நடக்கிறது. சமையலறையில் இருந்து அசைவம் மறைகிறது. சனிக்கிழமைகள் திருவிழாவாக மாறுகின்றன. பெருமாள் முன் மாவிளக்குகள் ஒளிர்கின்றன. தெருக்களெல்லாம் கோவிந்தா, கோவிந்தா என்ற நாமம் ஒலிக்கிறது.",
        "அந்த மாதம்தான் புரட்டாசி. இந்த வீடியோவில், புரட்டாசி ஏன் பெருமாளுக்கு இவ்வளவு சிறப்பு, அதன் பழங்கால காரணங்கள், இரண்டு அழகான கதைகள், இந்த வழக்கங்களுக்குப் பின்னால் உள்ள நடைமுறைக் காரணங்கள், சொல்ல வேண்டிய மந்திரங்கள், பெருமாளுக்கு என்ன படைக்க வேண்டும், வீட்டிலேயே புரட்டாசி சனிக்கிழமை பூஜை செய்வது எப்படி என்று அனைத்தையும் பார்க்கப் போகிறோம். கடைசி வரை பாருங்கள், ஏனென்றால் நிறைவில் நாம் அனைவரும் சேர்ந்து ஒரு சிறிய பிரார்த்தனை சொல்லப் போகிறோம்."],
     [p(TIR["front"]), (a("nk_l_lamp1.jpg"), None), p(TIR["fest"]), a("gen_temple_bell.png"), p(TIR["view"]), a("sp_shrine_lamps.jpg")]),
    ("புரட்டாசி என்றால் என்ன?", "புரட்டாசி = செப்டம்பர் நடு முதல் அக்டோபர் நடு வரை", DAWN, [
        "புரட்டாசி தமிழ் வருடத்தின் ஆறாவது மாதம். சூரியன் கன்னி ராசியில் பிரவேசிக்கும் போது, செப்டம்பர் மாத நடுவில் தொடங்கி, அக்டோபர் மாத நடு வரை இருக்கிறது.",
        "வைணவ பக்தர்களுக்கு இது சாதாரண மாதம் அல்ல. இது பெருமாளின் சொந்த மாதம் என்று அழைக்கப்படுகிறது. வெங்கடேசர், சீனிவாச பெருமாள், ரங்கநாதர் என அனைத்து பெருமாள் கோயில்களிலும், குறிப்பாக சனிக்கிழமைகளில், அலைமோதும் கூட்டம். குடும்பங்கள் நேர்த்திக்கடன் செலுத்துகிறார்கள், விரதம் இருக்கிறார்கள், கோயிலுக்கு நடந்து செல்கிறார்கள், பலர் மாதம் முழுவதும் சைவமாக இருக்கிறார்கள்.",
        "புரட்டாசியில் இன்னும் சிறப்புகள் உண்டு. முன்னோர்களை நினைவுகூரும் மகாளய பட்சமும், பெரும்பாலும் அம்பிகையின் நவராத்திரியும் இந்த மாதத்திலேயே வருகின்றன. தொடக்கம் முதல் இறுதி வரை இது பக்தியின் மாதம்."],
     [a("gen_open_sky_dawn.png"), a("sp_gopuram_golden.jpg"), p(TIR["court"]), a("sp_hall_devotees.jpg"), a("nk_nk13.jpg", bias_y=0.15),
      p(UPD + "01_004_Uppiliappan_koil3.jpg"), a("nk_l_lamp3.jpg"), a("gen_lotus_pond_dawn.png")]),
    ("பழங்கால காரணங்கள்", "4 பழங்கால காரணங்கள்", TIR["front2"], [
        "ஏன் பெருமாள், ஏன் இந்த மாதம்? நம் முன்னோர்கள் நான்கு காரணங்களைச் சொல்கிறார்கள்.",
        "முதல் காரணம்: வெங்கடேச பெருமாள் புரட்டாசி மாதம், திருவோண நட்சத்திரத்தில் பூமியில் அவதரித்ததாக நம்பப்படுகிறது. அதனால்தான் திருமலையில் பிரம்மோற்சவம் இந்தக் காலத்தில் கொண்டாடப்படுகிறது. ஐந்தாம் நாள் கருட சேவை. பெருமாள் கருட வாகனத்தில் எழுந்தருள, அவரை ஒரு கணம் தரிசிக்க லட்சக்கணக்கான பக்தர்கள் கூடுகிறார்கள்.",
        "இரண்டாவது காரணம் நட்சத்திரங்களில் இருக்கிறது. புரட்டாசியில் சூரியன் கன்னி ராசிக்குச் செல்கிறார். கன்னி ராசியின் அதிபதி புதன். புதனின் அதிதேவதை மகாவிஷ்ணுவே. எனவே இந்த மாதம் முழுவதும் பெருமாளின் அருள் நிறைந்திருப்பதாகவும், இம்மாதம் அவரை வழிபடுவது சிறப்பான பலன் தரும் என்றும் நம்பப்படுகிறது.",
        "மூன்றாவது காரணம் சனிக்கிழமை. சனிக்கிழமை சனி பகவானுக்கு உரிய நாள். புரட்டாசி சனிக்கிழமைகளில் பெருமாளை வழிபட்டால் சனியின் தொல்லைகள் குறையும் என்பது நம் நம்பிக்கை. அதனால்தான் புரட்டாசி சனிக்கிழமைகள் அனைத்து நாட்களிலும் மிகவும் சக்தி வாய்ந்தவை.",
        "நான்காவது காரணம் மகாளய பட்சம். இந்தப் பதினைந்து நாட்களில் நம் முன்னோர்கள் நம் அருகில் வருவதாக நம்பப்படுகிறது. குடும்பங்கள் அவர்கள் நினைவாக தர்ப்பணமும் அன்னதானமும் செய்கிறார்கள். இக்காலத்தில் வீட்டைத் தூய்மையாகவும் சைவமாகவும் வைத்திருப்பது அவர்களுக்குச் செய்யும் மரியாதை."],
     [p(TIR["front"], bias_y=0.3), p(TIR["float"]), (a("nk_g_vahanam.jpg", bias_y=0.3), "ILLUSTRATIVE · GARUDA VAHANAM"), p(TIR["fest"]),
      a("gen_starfield_ridge.png"), (a("nk_v_thanjavur1.jpg", bias_y=0.2), ILL), a("gen_temple_ridge_distant.png"), p(TIR["night"]),
      a("nk_l_lamp1.jpg", bias_x=0.3), a("gen_lotus_pond_dawn.png", motion="zoom_out"), a("nk_k_river.jpg")]),
    ("கதை: களிமண் பூக்களை ஏற்ற பெருமாள்", "குயவனும் அரசனும்", POTS, [
        "ஏழுமலையானைப் பற்றி ஒரு அழகான கதை சொல்லப்படுகிறது.",
        "முன்னொரு காலத்தில், தொண்டைமான் என்ற அரசன் வெங்கடேச பெருமாளின் பெரும் பக்தராக இருந்தார். தினமும் தூய தங்கத்தால் செய்த பூக்களை பெருமாளுக்குச் சாற்றுவார். ஒரு நாள் அவர் ஒரு விசித்திரத்தைக் கண்டார். அவருடைய தங்கப் பூக்களுக்கு அருகில், பெருமாள் மீது களிமண்ணால் செய்த பூக்கள் இருந்தன.",
        "அரசன் குழம்பினார். தன் கோயிலில் களிமண் பூக்களை வைத்தது யார்? அன்றிரவு பெருமாள் அவர் கனவில் தோன்றி சொன்னார்: ஒரு சிறிய கிராமத்தில் பீமன் என்ற ஏழைக் குயவன் வாழ்கிறான். அவனால் என்னைக் காண வர முடியாது. எனவே தினமும், பானை செய்து மீதமான களிமண்ணில் பூக்கள் செய்து, முழு மனதோடு எனக்குச் சமர்ப்பிக்கிறான். உன் தங்கத்தை ஏற்கும் அதே மகிழ்ச்சியோடு அவன் பூக்களையும் நான் ஏற்கிறேன்.",
        "அரசன் அந்தக் கிராமத்திற்குச் சென்று பீமனைக் கண்டார். பெருமாள் தன்னைக் கவனித்ததே தெரியாத ஒரு எளிய மனிதர் அவர். அரசன் அவரை வணங்கினார்.",
        "இதன் செய்தி எளிமையானது. பெருமாள் நம் காணிக்கையின் விலையை அளப்பதில்லை. அதிலுள்ள அன்பை அளக்கிறார். அதனால்தான் புரட்டாசியில், மிக ஏழையான பக்தர் கூட ஒரு எளிய மாவிளக்கை ஏற்றலாம், அது பெருமாளைச் சென்றடையும்."],
     [(a("gen_two_pots_pond.png"), "கதை"), (p(TIR["hills"]), None), (a("nk_v_samasthanaka.jpg", bias_y=0.25), ILL), (a("gen_ashram_courtyard.png"), "கதை"),
      (a("gen_two_pots_pond.png", motion="zoom_out"), "கதை"), (a("gen_open_sky_dawn.png"), "கதை"), (a("gen_hall_empty_dawn.png"), "கதை"),
      (a("nk_l_lamp3.jpg"), None), (a("gen_candle_flame.png"), None)]),
    ("கதை: சீனிவாசர், பத்மாவதி, குபேரன் கடன்", "திருப்பதி உண்டியலில் ஏன் காணிக்கை போடுகிறோம்?", TIR["night"], [
        "இரண்டாவது கதை, ஒவ்வொரு திருப்பதி பக்தரும் செய்யும் ஒரு செயலை விளக்குகிறது.",
        "ஆகாச ராஜனின் மகளான பத்மாவதியை மணக்க சீனிவாசர் விரும்பியபோது, பிரம்மாண்டமான திருமணத்திற்கு அவருக்குப் பெரும் செல்வம் தேவைப்பட்டது. எனவே தேவர்களின் பொருளாளரான குபேரனிடம் கடன் வாங்கி, அதைத் திருப்பித் தருவதாக வாக்களித்தார்.",
        "இந்த யுகம் முடியும் வரை பெருமாள் அந்தக் கடனைத் திருப்பிச் செலுத்திக் கொண்டிருப்பதாக நம்பப்படுகிறது. பக்தர்கள் திருமலை உண்டியலில் காணிக்கை செலுத்தும்போது, பெருமாள் கடனைத் தீர்க்க உதவுகிறார்கள். அதற்குப் பதிலாக அவர் அவர்களின் தேவைகளைக் கவனித்துக் கொள்கிறார்.",
        "புரட்டாசியில் திருமலையில் கூட்டம் உச்சத்தை எட்டுகிறது. பயணம் செய்ய முடியாத பல குடும்பங்கள் வீட்டிலேயே ஒரு சிறிய உண்டியல் வைத்து, மாதம் முழுவதும் காசுகள் சேர்த்து, பின்னர் பெருமாளுக்குச் செலுத்துகிறார்கள்."],
     [(a("nk_g_lakshmi_narayan.jpg", bias_y=0.3), ILL), (p(TIR["float"]), None), (a("nk_g_lakshmi_narayan.jpg", bias_y=0.55, motion="zoom_out"), ILL),
      (p(TIR["view"]), None), (p(TIR["court"]), None), (p(TIR["fest"]), None), (a("nk_l_lamp1.jpg"), None)]),
    ("அறிவியல் மற்றும் நடைமுறைக் காரணங்கள்", "புரட்டாசியின் நடைமுறைப் பக்கம்", IMG + "nk_k_river.jpg", [
        "நம் முன்னோர்கள் இந்த வழக்கங்களில் நடைமுறை அறிவையும் சேர்த்து வைத்தார்கள். பொதுவாகச் சொல்லப்படும் காரணங்கள் இவை, அவற்றில் சில இன்று நாம் அறிந்தவற்றோடு ஒத்துப்போகின்றன.",
        "முதலாவது, பருவநிலை. புரட்டாசி ஒரு பருவ மாற்றக் காலம். கோடை வெயில் குறைந்து, மேகமூட்டமும் வரவிருக்கும் வடகிழக்குப் பருவமழையும் தொடங்குகின்றன. இத்தகைய மாற்றங்களின் போது செரிமானம் பலவீனமாகும், நோய்த்தொற்றுகள் எளிதில் பரவும். எளிய, புதிய சைவ உணவு வயிற்றுக்கு இலகுவானது. எனவே கனமான அசைவ உணவில்லாத ஒரு மாதம் உடல்நலத்துக்கு ஏற்றதாக இருந்தது.",
        "இரண்டாவது, இயற்கைக்கு ஓய்வு. இந்தக் காலத்தில் மீன்களும் பிற உயிரினங்களும் இனப்பெருக்கம் செய்வதாகவும், அசைவம் தவிர்ப்பது அவை வளர நேரம் தருகிறது என்றும் பலர் சொல்கிறார்கள். இதுதான் உண்மையான காரணமோ இல்லையோ, நம் பாரம்பரியம் முழுவதும் ஓடும் இயற்கை மீதான மரியாதையை இது காட்டுகிறது.",
        "மூன்றாவது, விரதம். பல பக்தர்கள் சனிக்கிழமைகளில் விரதம் இருக்கிறார்கள் அல்லது ஒருவேளை மட்டும் உண்கிறார்கள். உடலுக்கு முறையாக ஓய்வு தருவது பற்றி நவீன ஆய்வுகள் கவனமாக ஆராய்ந்து வருகின்றன. பலர் இது கட்டுப்பாட்டையும் மன ஒருமைப்பாட்டையும் வளர்ப்பதாக உணர்கிறார்கள். உங்களுக்கு ஏதேனும் உடல்நலப் பிரச்சினை இருந்தால், விரதம் இருப்பதற்கு முன் மருத்துவரிடம் ஆலோசனை பெறுங்கள்.",
        "நான்காவது, துளசி. துளசி பெருமாளுக்கு மிகவும் பிரியமானது. பாரம்பரிய மருத்துவத்திலும் இது மதிப்புமிக்க மூலிகை, இந்தப் பருவத்தில் அதிகம் வரும் இருமல், சளிக்கு பயன்படுத்தப்படுகிறது.",
        "இறுதியாக, தீபம். நெய் விளக்கின் முன் அமைதியாக அமர்ந்து பெருமாளின் நாமத்தைச் சொல்வது மனதை அமைதிப்படுத்துகிறது. நம் நம்பிக்கை எதுவாக இருந்தாலும், தினமும் சில நிமிட அமைதி மனதுக்கும் உடலுக்கும் நல்லது."],
     [p(TIR["hills2"]), p(TIR["hills3"]), a("nk_k_river.jpg", bias_x=0.3), a("gen_water_ripple.png"), a("gen_lotus_pond_dawn.png"),
      a("gen_dewdrop_macro.png"), a("gen_breath_dawn.png"), a("gen_candle_flame.png"), a("nk_l_lamp3.jpg")]),
    ("புரட்டாசியில் சொல்ல வேண்டிய மந்திரங்கள்", "சேர்ந்து சொல்லுங்கள்", LAMP, [
        "இப்போது புரட்டாசியில் என்ன சொல்ல வேண்டும் என்று பார்ப்போம். நீண்ட ஸ்லோகங்கள் தெரிய வேண்டியதில்லை. பெருமாளின் நாமமே போதும்.",
        "MANTRA|கோவிந்தா, கோவிந்தா|GOVINDA GOVINDA|மிக எளிமையானதும் அனைவருக்கும் பிரியமானதும்: கோவிந்தா, கோவிந்தா.",
        "MANTRA|ஏடுகொண்டலவாடா வெங்கடரமணா கோவிந்தா கோவிந்தா!|YEDUKONDALAVADA VENKATARAMANA GOVINDA GOVINDA|திருமலையில் பக்தர்கள் ஏடுகொண்டலவாடா வெங்கடரமணா கோவிந்தா கோவிந்தா! என்று முழங்குவதைக் கேட்கலாம். அதன் பொருள்: ஏழுமலைகளின் தலைவனே, வெங்கடரமணா, கோவிந்தா, கோவிந்தா!",
        "MANTRA|ஓம் நமோ வேங்கடேசாய|OM NAMO VENKATESAYA · 108 TIMES|இரண்டாவது மந்திரம்: ஓம் நமோ வேங்கடேசாய. புரட்டாசி சனிக்கிழமைகளில் இதை நூற்றெட்டு முறை சொல்லுங்கள்.",
        "MANTRA|ஓம் நமோ நாராயணாய|OM NAMO NARAYANAYA · ASHTAKSHARA|மூன்றாவது: ஓம் நமோ நாராயணாய. இது அஷ்டாக்ஷர மந்திரம், எட்டெழுத்து மந்திரம், அனைத்து வைணவ பக்தர்களுக்கும் புனிதமானது.",
        "MANTRA|ஸ்ரீனிவாசா கோவிந்தா, ஸ்ரீ வெங்கடேசா கோவிந்தா|SRINIVASA GOVINDA · SRI VENKATESA GOVINDA|நான்காவது: ஸ்ரீனிவாசா கோவிந்தா, ஸ்ரீ வெங்கடேசா கோவிந்தா. தமிழ்நாட்டில் ஒவ்வொரு குழந்தைக்கும் தெரிந்த பஜனை.",
        "இன்னும் நேரம் இருந்தால், விஷ்ணுவின் ஆயிரம் நாமங்களான விஷ்ணு சகஸ்ரநாமத்தைப் பாராயணம் செய்யுங்கள், அல்லது காலையில் கேளுங்கள். புரட்டாசி சனிக்கிழமைகளில் இதைச் சொல்வது மிகவும் சிறப்பானதாகக் கருதப்படுகிறது.",
        "MANTRA|அன்போடு, கவனத்தோடு, தொடர்ந்து|SAY IT WITH LOVE|விதி எளிமையானது: அன்போடு சொல்லுங்கள், கவனத்தோடு சொல்லுங்கள், தொடர்ந்து சொல்லுங்கள்."],
     [a("nk_l_lamp1.jpg"), p(TIR["night"]), a("sp_shrine_lamps.jpg"), a("gen_temple_bell.png")]),
    ("பெருமாளுக்கு படைக்க வேண்டியவை", "பெருமாளுக்கு என்ன படைக்கலாம்?", LAMP2, [
        "புரட்டாசியில் பெருமாளுக்கு என்ன படைக்கலாம்? பாரம்பரியமான நைவேத்தியங்கள் இதோ.",
        "CARD|துளசி|TULASI|துளசி. ஒரு துளசி இலை அல்லது துளசி மாலை, விஷ்ணுவுக்கு மிக உயர்ந்த காணிக்கை. துளசி இல்லாமல் பெருமாள் வழிபாடு முழுமையடையாது என்பார்கள்.",
        "CARD|மாவிளக்கு|MAAVILAKKU|மாவிளக்கு. அரிசி மாவு, வெல்லம், ஏலக்காய் கலந்து செய்த விளக்கு, நடுவில் நெய் திரி. இது புரட்டாசி சனிக்கிழமைகளின் சிறப்புக் காணிக்கை.",
        "CARD|தளிகை|THALIGAI|தளிகை. பெருமாளுக்குப் படைக்கும் முழு விருந்து. பொதுவாக சர்க்கரைப் பொங்கல், புளியோதரை, தயிர் சாதம், வடை, பாயசம், சுண்டல் இருக்கும். பூஜைக்குப் பிறகு குடும்பத்துடன் பிரசாதமாகப் பகிர்ந்து கொள்ளப்படுகிறது.",
        "CARD|பூக்கள்|FLOWERS|பூக்கள். மஞ்சள் மற்றும் வெள்ளைப் பூக்கள், மல்லிகை, தாமரை பொதுவாகச் சாற்றப்படுகின்றன.",
        "CARD|இனிப்பும் பழங்களும்|SWEETS & FRUITS|இனிப்பும் பழங்களும். புகழ்பெற்ற திருப்பதி லட்டுவை நினைவூட்டும் லட்டு, அதோடு வாழைப்பழம், தேங்காய், பருவகாலப் பழங்கள்.",
        "CARD|தூய்மையான மனம்|A PURE HEART|எல்லாவற்றிலும் முக்கியமான காணிக்கை, குயவன் பீமன் நமக்குக் கற்றுத் தந்தது: தூய்மையான மனம். ஒரு இலை, ஒரு பூ, சிறிது தண்ணீர் கூட, அன்போடு படைத்தால், பெருமாள் ஏற்றுக் கொள்கிறார்."],
     [a("gen_dewdrop_macro.png"), a("nk_l_lamp3.jpg"), a("gen_lotus_pond_dawn.png"), a("nk_l_lamp1.jpg")]),
    ("வீட்டில் புரட்டாசி சனிக்கிழமை பூஜை", "வீட்டில் புரட்டாசி சனிக்கிழமை பூஜை", LAMP, [
        "கோயிலுக்குச் செல்ல முடியாவிட்டால், வீட்டிலேயே எளிய புரட்டாசி சனிக்கிழமை பூஜை செய்வது எப்படி என்று பார்ப்போம்.",
        "CARD|படி 1|STEP 1 · BATHE & CLEAN|படி ஒன்று: அதிகாலையில் எழுந்து, நீராடி, பூஜை அறையைச் சுத்தம் செய்யுங்கள்.",
        "CARD|படி 2|STEP 2 · DECORATE|படி இரண்டு: பெருமாள் அல்லது வெங்கடேசர் படத்தை துளசி மாலையாலும் பூக்களாலும் அலங்கரியுங்கள். உங்கள் குடும்ப வழக்கம் என்றால் நாமம் இடுங்கள்.",
        "CARD|படி 3|STEP 3 · MAAVILAKKU|படி மூன்று: மாவிளக்கு தயார் செய்யுங்கள். அரிசி மாவுடன் வெல்லமும் சிறிது ஏலக்காயும் கலந்து, சிறிய கிண்ணம் போல வடிவமைத்து, நடுவில் நெய் திரி வைத்து, பெருமாள் முன் ஏற்றுங்கள்.",
        "CARD|படி 4|STEP 4 · NAIVEDYAM|படி நான்கு: தளிகை அல்லது எளிய நைவேத்தியத்தைப் பழங்கள் மற்றும் வெற்றிலைப் பாக்குடன் படையுங்கள்.",
        "CARD|படி 5|STEP 5 · CHANT & AARTI|படி ஐந்து: ஓம் நமோ வேங்கடேசாய அல்லது கோவிந்தா, கோவிந்தா என்று சொல்லி, கற்பூர ஆரத்தி காட்டுங்கள்.",
        "CARD|படி 6|STEP 6 · SHARE|படி ஆறு: பூஜைக்குப் பிறகு மாவிளக்கையும் பிரசாதத்தையும் குடும்பத்தினருடனும் அக்கம்பக்கத்தினருடனும் பகிருங்கள். பல குடும்பங்கள் புரட்டாசி சனிக்கிழமைகளில் ஏழைகளுக்கு அன்னதானமும் செய்கிறார்கள், இது பெருமாளுக்கு மிகவும் உகந்ததாக நம்பப்படுகிறது."],
     [a("nk_l_lamp1.jpg"), a("gen_candle_flame.png"), a("nk_l_lamp3.jpg"), a("gen_temple_bell.png")]),
    ("நிறைவு பிரார்த்தனை", "கோவிந்தா கோவிந்தா", TIR["night"], [
        "ஏழுமலையான் எப்போதும் நமக்காகக் காத்திருக்கிறார் என்பதை புரட்டாசி நமக்கு நினைவூட்டுகிறது. அரசனின் தங்கமும் குயவனின் களிமண்ணும், அன்போடு படைக்கப்படும் போது, அவரை ஒரே மாதிரி சென்றடைகின்றன.",
        "இந்தப் புரட்டாசியில், ஒரு விளக்கேற்றுங்கள், அவர் நாமத்தைச் சொல்லுங்கள், தேவைப்படும் ஒருவருடன் உணவைப் பகிருங்கள்.",
        "MANTRA|கோவிந்தா, கோவிந்தா|SRINIVASA GOVINDA · OM NAMO VENKATESAYA|நாம் சேர்ந்து நிறைவு செய்வோம். என்னுடன் சொல்லுங்கள்: கோவிந்தா, கோவிந்தா. ஸ்ரீனிவாசா கோவிந்தா, ஸ்ரீ வெங்கடேசா கோவிந்தா. ஓம் நமோ வேங்கடேசாய.",
        "இந்த வீடியோ உங்களுக்கு மன அமைதி தந்திருந்தால், உங்கள் குடும்பத்துடன் பகிருங்கள். கோவிந்தா, கோவிந்தா.",
        "OUTRO"],
     [p(TIR["front"], motion="zoom_out"), p(TIR["night"]), p(TIR["hills"], motion="zoom_out"), a("nk_l_lamp1.jpg")]),
]


def sentences(par, max_words=24):
    """Split a paragraph into cue-sized chunks (whole sentences, <= ~max_words)."""
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+", par) if s.strip()]
    out, cur = [], ""
    for s in parts:
        if cur and len((cur + " " + s).split()) > max_words:
            out.append(cur)
            cur = s
        else:
            cur = (cur + " " + s).strip()
    if cur:
        out.append(cur)
    return out


def _vis(item):
    if isinstance(item, tuple):
        return json.loads(json.dumps(item[0])), item[1]
    return json.loads(json.dumps(item)), None


def film_cues():
    cues, n = [], 0
    for ci, (title, ctext, cbg, pars, pool) in enumerate(CH):
        n += 1
        # chapter opener: the script's on-screen text, read aloud by the chapter title
        cues.append({"id": f"c{ci:02d}", "text": f"{title}." if ci else ctext, "chapter": title,
                     "quote": {"text": ctext}, "visual": {"kind": "chapter", "bg": cbg, "motion": "still",
                                                          "label": "புரட்டாசி"}, "pause_after": 0.4})
        k = 0
        for par in pars:
            if par == "OUTRO":
                cues.append({"id": f"p{ci:02d}z", "text": OUTRO, "quote": {"text": "ஒவ்வொரு கோயிலும் ஒரு கதை."},
                             "visual": {"kind": "quote", "bg": TIR["front"], "motion": "still", "scale": 1.6, "label": "SUBSCRIBE"}})
                continue
            if par.startswith(("MANTRA|", "CARD|")):
                kind, big, label, spoken = par.split("|", 3)
                k += 1
                bg = pool[k % len(pool)]
                bgp = (bg[0] if isinstance(bg, tuple) else bg)["src"]
                cues.append({"id": f"p{ci:02d}{k:02d}", "text": spoken, "quote": {"text": big},
                             "visual": {"kind": "quote", "bg": bgp, "motion": "still", "label": label,
                                        "scale": 1.6 if len(big) < 14 else 1.15}, "pause_after": 0.3})
                continue
            for s in sentences(par):
                k += 1
                vis, tag = _vis(pool[(k - 1) % len(pool)])
                c = {"id": f"p{ci:02d}{k:02d}", "text": s, "visual": vis, "pause_after": 0.2}
                if tag:
                    c["tag"] = tag
                cues.append(c)
        cues[-1]["pause_after"] = cues[-1].get("pause_after", 0) + 0.8
    return cues


# ---- 5 Shorts (user's scripts) ----
SHORTS = [
    ("puratasi-short-1", "புரட்டாசி ஏன் பெருமாளின் புனித மாதம்? 🙏 #Shorts", "புரட்டாசியில் ஏன் அசைவம் இல்லை?", TIR["night"],
     ("புரட்டாசி ரகசியம்", "பெருமாளின் புனித மாதம்", TIR["front"]),
     ["லட்சக்கணக்கான குடும்பங்கள் ஒரு மாதம் முழுவதும் அசைவம் சாப்பிடாதது ஏன்?",
      "ஏனென்றால் புரட்டாசி பெருமாளின் மாதம். வெங்கடேச பெருமாள் இம்மாதம், திருவோண நட்சத்திரத்தில் அவதரித்ததாக நம்பப்படுகிறது.",
      "சூரியன் கன்னி ராசியில் நுழைகிறார். கன்னியின் அதிபதி புதன், புதனின் அதிதேவதை மகாவிஷ்ணுவே.",
      "சனிக்கிழமைகள் மிகச் சக்தி வாய்ந்தவை. புரட்டாசி சனிக்கிழமைகளில் பெருமாளை வழிபட்டால் சனியின் தொல்லைகள் நீங்கும் என்பது நம்பிக்கை.",
      "இந்த சனிக்கிழமை ஒரு விளக்கேற்றி கோவிந்தா என்று சொல்லுங்கள். முழு வீடியோ கீழே."],
     [p(TIR["front"]), a("gen_starfield_ridge.png"), p(TIR["fest"]), a("nk_l_lamp1.jpg")]),
    ("puratasi-short-2", "புரட்டாசி சிறப்புக்கு 4 பழங்கால காரணங்கள் 🔱 #Shorts", "4 பழங்கால காரணங்கள்", TIR["front2"],
     ("4 காரணங்கள்!", "புரட்டாசி ஏன் சிறப்பு?", TIR["front2"]),
     ["புரட்டாசி புனிதமானதற்கு ஒரு காரணம் அல்ல, நான்கு காரணங்கள்.",
      "CARD|1|REASON 1|ஒன்று: வெங்கடேச பெருமாள் இம்மாதம் அவதரித்தார். அதனால்தான் திருமலை பிரம்மோற்சவம் இப்போது நடக்கிறது.",
      "CARD|2|REASON 2|இரண்டு: சூரியன் கன்னி ராசியில் நுழைகிறார். அதன் அதிபதி புதன், புதனின் அதிதேவதை விஷ்ணு.",
      "CARD|3|REASON 3|மூன்று: சனிக்கிழமை சனி பகவானுக்கு உரியது. புரட்டாசி சனிக்கிழமைகளில் பெருமாளை வணங்கினால் சனியின் தொல்லை குறையும்.",
      "CARD|4|REASON 4|நான்கு: முன்னோர்களை நினைவுகூரும் மகாளய பட்சம் இம்மாதத்தில் வருகிறது.",
      "குயவனும் அரசனும் கதையுடன் முழு வீடியோவைப் பாருங்கள். லிங்க் கீழே. கோவிந்தா கோவிந்தா."],
     [p(TIR["float"]), a("gen_starfield_ridge.png"), p(TIR["night"]), a("gen_lotus_pond_dawn.png"), p(TIR["front"])]),
    ("puratasi-short-3", "புரட்டாசி சைவ மாதத்தின் பின்னால் உள்ள அறிவியல் 🌿 #Shorts", "புரட்டாசி + அறிவியல்", IMG + "nk_k_river.jpg",
     ("புரட்டாசி + அறிவியல்", "சைவ மாதத்தின் ரகசியம்", TIR["hills2"]),
     ["புரட்டாசியில் சைவம் சாப்பிடுவதற்கு நம் முன்னோர்களுக்கு நடைமுறைக் காரணம் இருந்தது.",
      "இது பருவ மாற்றக் காலம். வெயில் குறைந்து, மேகமும் வரவிருக்கும் பருவமழையும் வருகின்றன, செரிமானம் பலவீனமாகும். எளிய சைவ உணவு உடலுக்கு இலகுவானது.",
      "இயற்கை மீதான மரியாதையால், மீன்களும் உயிரினங்களும் இனப்பெருக்கம் செய்து வளர நேரம் கிடைக்கிறது என்றும் பலர் சொல்கிறார்கள்.",
      "பெருமாளுக்குப் பிரியமான துளசி, இந்தப் பருவத்தில் அதிகம் வரும் இருமல், சளிக்கு மதிப்புமிக்க மூலிகை.",
      "நெய் விளக்கின் முன் சில நிமிடம் அமைதியாக அமர்ந்து நாமம் சொல்வது மனதை அமைதிப்படுத்துகிறது.",
      "நம்பிக்கையும் அறிவும் சேர்ந்தது. முழு வீடியோ கீழே."],
     [p(TIR["hills2"]), a("gen_water_ripple.png"), a("gen_dewdrop_macro.png"), a("gen_candle_flame.png"), a("nk_l_lamp3.jpg")]),
    ("puratasi-short-4", "பெருமாள் அருள் பெற புரட்டாசியில் இதைச் சொல்லுங்கள் 🙏 #Shorts", "சேர்ந்து சொல்லுங்கள்", IMG + "nk_l_lamp1.jpg",
     ("இதைச் சொல்லுங்கள்!", "புரட்டாசி மந்திரங்கள்", IMG + "nk_l_lamp1.jpg"),
     ["இந்தப் புரட்டாசியில் நீண்ட ஸ்லோகங்கள் வேண்டாம். இந்த மந்திரங்கள் போதும்.",
      "CARD|கோவிந்தா, கோவிந்தா|YEDUKONDALAVADA VENKATARAMANA GOVINDA|கோவிந்தா, கோவிந்தா. ஏடுகொண்டலவாடா வெங்கடரமணா கோவிந்தா கோவிந்தா!",
      "CARD|ஓம் நமோ வேங்கடேசாய|OM NAMO VENKATESAYA · 108 TIMES|ஓம் நமோ வேங்கடேசாய. புரட்டாசி சனிக்கிழமைகளில் நூற்றெட்டு முறை சொல்லுங்கள்.",
      "CARD|ஓம் நமோ நாராயணாய|OM NAMO NARAYANAYA|ஓம் நமோ நாராயணாய, புனிதமான எட்டெழுத்து மந்திரம்.",
      "CARD|ஸ்ரீனிவாசா கோவிந்தா|SRINIVASA GOVINDA · SRI VENKATESA GOVINDA|ஸ்ரீனிவாசா கோவிந்தா, ஸ்ரீ வெங்கடேசா கோவிந்தா.",
      "இதை சேவ் செய்து ஒவ்வொரு சனிக்கிழமையும் சொல்லுங்கள். முழு வீடியோ கீழே."],
     [a("nk_l_lamp1.jpg"), p(TIR["night"]), a("gen_temple_bell.png"), a("nk_l_lamp3.jpg")]),
    ("puratasi-short-5", "புரட்டாசியில் பெருமாளுக்கு என்ன படைக்கலாம்? 🪔 #Shorts", "இவற்றைப் படையுங்கள்", IMG + "nk_l_lamp3.jpg",
     ("என்ன படைக்கலாம்?", "புரட்டாசி நைவேத்தியம்", IMG + "nk_l_lamp3.jpg"),
     ["இந்தப் புரட்டாசியில் பெருமாளுக்கு என்ன படைக்க வேண்டும்?",
      "CARD|துளசி|TULASI|துளசி. ஒரு துளசி இலையே விஷ்ணுவுக்கு மிக உயர்ந்த காணிக்கை.",
      "CARD|மாவிளக்கு|MAAVILAKKU|மாவிளக்கு. அரிசி மாவும் வெல்லமும் கலந்து, நெய் திரியுடன், புரட்டாசி சனிக்கிழமைகளின் சிறப்புக் காணிக்கை.",
      "CARD|தளிகை|THALIGAI|தளிகை. சர்க்கரைப் பொங்கல், புளியோதரை, தயிர் சாதம், வடை, பாயசம், படைத்து பிரசாதமாகப் பகிருங்கள்.",
      "CARD|பூக்கள், லட்டு, பழங்கள்|FLOWERS · LADDU · FRUITS|பூக்கள், லட்டு, வாழைப்பழம், தேங்காய்.",
      "ஆனால் எல்லாவற்றையும் விட, தூய்மையான மனம். களிமண் பூக்களை பெருமாள் விரும்பிய குயவனின் கதையைப் பாருங்கள். லிங்க் கீழே."],
     [a("gen_dewdrop_macro.png"), a("nk_l_lamp1.jpg"), a("gen_two_pots_pond.png"), a("gen_lotus_pond_dawn.png"), p(TIR["front"])]),
]


def short_cues(slug, hook, hook_bg, lines, pool):
    cues = [{"id": "s00", "text": lines[0], "quote": {"text": hook},
             "visual": {"kind": "quote", "bg": hook_bg, "motion": "still", "scale": 1.3}, "pause_after": 0.2}]
    k = 0
    for ln in lines[1:]:
        if ln.startswith("CARD|"):
            _, big, label, spoken = ln.split("|", 3)
            k += 1
            bg = pool[k % len(pool)]["src"]
            cues.append({"id": f"s{len(cues):02d}", "text": spoken, "quote": {"text": big},
                         "visual": {"kind": "quote", "bg": bg, "motion": "still", "label": label,
                                    "scale": 4.0 if len(big) <= 2 else (1.6 if len(big) < 12 else 1.1)}, "pause_after": 0.2})
            continue
        for s in sentences(ln, 14):  # Shorts: cut more often
            k += 1
            cues.append({"id": f"s{len(cues):02d}", "text": s, "visual": json.loads(json.dumps(pool[k % len(pool)])),
                         "pause_after": 0.15})
    cues.append({"id": f"s{len(cues):02d}", "text": OUTRO, "quote": {"text": OUTRO_CARD},
                 "visual": {"kind": "quote", "bg": TIR["front"], "motion": "still", "scale": 0.9, "label": "SUBSCRIBE"},
                 "pause_after": 1.5})
    return cues


COMMON = {
    "music": "none",
    "music_credit": "No music bed (voice only).",
    "source": "User's Puratasi script (2026-10-01). Beliefs and legends (Venkatesa's Puratasi Thiruvonam avatar, Kanni/Budha, "
              "Saturday & Shani, Mahalaya Paksha, Thondaiman and the potter Bhima, Kubera's loan) are worded as belief.",
    "tags": ["புரட்டாசி", "புரட்டாசி சனிக்கிழமை", "பெருமாள்", "வெங்கடேசர்", "திருப்பதி", "கோவிந்தா", "மாவிளக்கு", "தளிகை",
             "புரட்டாசி விரதம்", "Purattasi", "Puratasi", "Purattasi Saturday", "Perumal", "Venkateswara", "Tirupati"],
    "photo_credits": ["All illustrations drawn for this channel (original artwork, no external images)."],
}


# ---- user (2026-10-01): "render new images, do not use the old images, use illustrated images,
# make it more lively" -> every picture is swapped for a scene drawn by tools/draw_illustrations.py.
DRAWN = "output/Puratasi illustrations/drawn/"
REMAP = {
    "01_001_Tirumala": ["hills_sunrise", "namam"], "01_002_Tirumala": ["namam", "hills_sunrise"],
    "01_003_A_View": ["hills_sunrise"], "24255769711": ["hills_night"], "24255760451": ["kolam"],
    "24338270335": ["procession"], "24042695400": ["procession", "garuda_wings"], "01_011_Sapthagiri": ["hills_sunrise"],
    "01_012_Sapthagiri": ["rain"], "01_013_Morning": ["hills_sunrise"],
    "nk_l_lamp1": ["diyas", "maavilakku"], "nk_l_lamp3": ["maavilakku", "diyas"], "gen_candle_flame": ["maavilakku"],
    "gen_temple_bell": ["pooja_shelf", "garland"], "gen_open_sky_dawn": ["hills_sunrise"], "gen_lotus_pond_dawn": ["lotus"],
    "gen_dewdrop_macro": ["tulasi"], "gen_two_pots_pond": ["potter"], "gen_ashram_courtyard": ["potter"],
    "gen_hall_empty_dawn": ["garland"], "gen_starfield_ridge": ["kanni_stars"], "gen_temple_ridge_distant": ["hills_night"],
    "gen_water_ripple": ["rain"], "gen_breath_dawn": ["lotus"], "nk_k_river": ["rain"],
    "sp_": ["kolam", "procession", "garland"], "nk_nk13": ["procession"], "Uppiliappan": ["kolam"],
    "nk_g_vahanam": ["garuda_wings"], "nk_g_lakshmi_narayan": ["wedding_mandapam", "kubera_treasure", "hundi"],
    "nk_v_": ["namam"],
}
_turn = {}


def drawn(path, vertical):
    for key, names in REMAP.items():
        if key in path:
            i = _turn.get(key, 0)
            _turn[key] = i + 1
            return DRAWN + names[i % len(names)] + ("_v.png" if vertical else "_h.png")
    raise KeyError(path)


def to_drawn(cues, vertical):
    for c in cues:
        v = c["visual"]
        for k in ("src", "bg"):
            if v.get(k):
                v[k] = drawn(v[k], vertical)
        if c.get("tag", "").startswith(("ILLUSTRATIVE", "VISHNU", "LAKSHMI")):
            c.pop("tag")
    return cues


# ---- v2 (user: "more illustrated images matching what is spoken, hooks in many parts, viral") ----
D = "output/Puratasi illustrations/drawn/"
# illustration sequence per chapter, in the order things are spoken (cycled if a chapter has more cues)
SEQ = {
    0: ["diyas", "thaligai", "procession", "maavilakku", "namam", "month_wheel", "hills_sunrise", "kolam", "garuda_wings", "aarti"],
    1: ["month_wheel", "kanni_stars", "namam", "hills_sunrise", "procession", "sharing", "thaligai", "crow_offering", "golu", "diyas"],
    2: ["hills_sunrise", "hills_night", "procession", "garuda_wings", "procession", "kanni_stars", "month_wheel", "namam",
        "shani_lamp", "shani_lamp", "diyas", "crow_offering", "sharing", "kolam"],
    3: ["hills_night", "gold_flowers", "gold_flowers", "gold_vs_clay", "dream", "dream", "potter", "potter", "gold_vs_clay",
        "potter", "maavilakku", "diyas"],
    4: ["wedding_mandapam", "wedding_mandapam", "kubera_treasure", "kubera_treasure", "hundi", "hundi", "procession", "hundi"],
    5: ["rain", "rain", "rain", "thaligai", "fish_river", "fish_river", "lotus", "lotus", "pooja_shelf", "japa_mala",
        "tulasi", "tulasi", "maavilakku", "diyas"],
    6: ["japa_mala", "namam", "hills_night", "japa_mala", "namam", "aarti", "hills_sunrise", "diyas"],
    7: ["thaligai", "tulasi", "maavilakku", "pongal", "garland", "laddu", "gold_vs_clay", "fruits"],
    8: ["pooja_shelf", "kolam_2", "garland", "maavilakku", "fruits", "aarti", "sharing"],
    9: ["hills_sunrise", "gold_vs_clay", "diyas", "namam", "hills_night", "hills_sunrise"],
}
COLD_OPEN = [
    ("புரட்டாசியில் அசைவம் ஏன் கூடாது?", "புரட்டாசியில் அசைவம் ஏன் சாப்பிடக்கூடாது?", "thaligai"),
    ("திருப்பதி உண்டியலின் ரகசியம்?", "திருப்பதி உண்டியலில் நாம் ஏன் காசு போடுகிறோம்?", "hundi"),
    ("தங்கத்தை வென்ற களிமண் பூ!", "ஒரு அரசனின் தங்கத்தையே வென்ற, ஒரு குயவனின் களிமண் பூ!", "gold_vs_clay"),
    ("கடைசி வரை பாருங்கள்…", "இந்த வீடியோ முடிவதற்குள், எல்லாக் கேள்விகளுக்கும் பதில்.", "diyas"),
]
# a teaser at the end of each chapter, pulling the viewer into the next one
HOOK_AFTER = {
    1: ("ஏன் இந்த மாதம்? 4 ரகசியங்கள்…", "ஆனால் ஏன் பெருமாளுக்கு இந்த மாதம்? அதற்குப் பின்னால் நான்கு ரகசியங்கள் இருக்கின்றன.", "kanni_stars"),
    2: ("ஒரு குயவனின் கதை…", "இப்போது, ஒரு அரசனின் தங்கத்தையே தோற்கடித்த, ஒரு ஏழைக் குயவனின் கதை.", "potter"),
    3: ("உண்டியலின் ரகசியம்?", "ஆனால் திருப்பதி உண்டியலில் நாம் ஏன் காசு போடுகிறோம் தெரியுமா? அதற்குப் பின்னால் ஒரு கடன் கதை இருக்கிறது!", "hundi"),
    4: ("அறிவியல் என்ன சொல்கிறது?", "சரி, இவை நம்பிக்கைகள். ஆனால் அறிவியல் என்ன சொல்கிறது? புரட்டாசியில் அசைவம் தவிர்ப்பதற்கு நடைமுறைக் காரணமும் இருக்கிறது.", "rain"),
    5: ("சேவ் செய்யுங்கள்!", "இப்போது மிக முக்கியமான பகுதி. இந்தப் புரட்டாசியில் சொல்ல வேண்டிய மந்திரங்கள். இந்த வீடியோவைச் சேவ் செய்து வைத்துக்கொள்ளுங்கள்!", "japa_mala"),
    6: ("பெருமாளுக்கு எது பிடிக்கும்?", "மந்திரம் சொன்னோம். இப்போது, பெருமாளுக்கு எதைப் படைத்தால் அவருக்கு மிகவும் பிடிக்கும்?", "laddu"),
    7: ("6 படிகளில் வீட்டுப் பூஜை", "கோயிலுக்குப் போக முடியவில்லையா? கவலை வேண்டாம். ஆறே படிகளில், வீட்டிலேயே புரட்டாசி சனிக்கிழமை பூஜை.", "pooja_shelf"),
}


def film_cues_v2():
    cues = []
    for i, (big, spoken, img) in enumerate(COLD_OPEN):
        cues.append({"id": f"h{i:02d}", "text": spoken, "quote": {"text": big},
                     "visual": {"kind": "quote", "bg": D + img + "_h.png", "motion": "still", "scale": 1.5}, "pause_after": 0.25})
    for ci, (title, ctext, cbg, pars, pool) in enumerate(CH):
        seq = SEQ[ci]
        k = 0

        def nxt():
            nonlocal k
            name = seq[k % len(seq)]
            k += 1
            return D + name + "_h.png"
        cues.append({"id": f"c{ci:02d}", "text": f"{title}." if ci else ctext, "chapter": title, "quote": {"text": ctext},
                     "visual": {"kind": "chapter", "bg": D + seq[0] + "_h.png", "motion": "still", "label": "புரட்டாசி"},
                     "pause_after": 0.4})
        for par in pars:
            if par == "OUTRO":
                cues.append({"id": f"p{ci:02d}z", "text": OUTRO, "quote": {"text": OUTRO_CARD},
                             "visual": {"kind": "quote", "bg": D + "hills_sunrise_h.png", "motion": "still", "scale": 0.95, "label": "SUBSCRIBE"},
                             "pause_after": 2.5})
                continue
            if par.startswith(("MANTRA|", "CARD|")):
                _, big, label, spoken = par.split("|", 3)
                cues.append({"id": f"p{ci:02d}{len(cues):03d}", "text": spoken, "quote": {"text": big},
                             "visual": {"kind": "quote", "bg": nxt(), "motion": "still", "label": label,
                                        "scale": 1.6 if len(big) < 14 else 1.15}, "pause_after": 0.3})
                continue
            for snt in sentences(par, 13):  # a new picture every ~6-8 s
                cues.append({"id": f"p{ci:02d}{len(cues):03d}", "text": snt, "visual": p(nxt(), darken=0.0), "pause_after": 0.2})
        if ci in HOOK_AFTER:
            big, spoken, img = HOOK_AFTER[ci]
            cues.append({"id": f"k{ci:02d}", "text": spoken, "quote": {"text": big},
                         "visual": {"kind": "quote", "bg": D + img + "_h.png", "motion": "still", "scale": 1.4}, "pause_after": 0.4})
        cues[-1]["pause_after"] = cues[-1].get("pause_after", 0) + 0.6
    return cues


SHORT_SEQ = {
    "puratasi-short-1": ["thaligai", "namam", "kanni_stars", "month_wheel", "shani_lamp", "diyas", "maavilakku"],
    "puratasi-short-2": ["hills_sunrise", "procession", "kanni_stars", "shani_lamp", "crow_offering", "gold_vs_clay"],
    "puratasi-short-3": ["rain", "thaligai", "fish_river", "tulasi", "maavilakku", "lotus"],
    "puratasi-short-4": ["japa_mala", "namam", "hills_night", "aarti", "diyas", "japa_mala"],
    "puratasi-short-5": ["thaligai", "tulasi", "maavilakku", "pongal", "laddu", "gold_vs_clay", "potter"],
}


def short_v2(slug, cues):
    seq = SHORT_SEQ[slug]
    for i, c in enumerate(cues):
        name = seq[i % len(seq)] if i < len(cues) - 1 else "hills_sunrise"
        v = c["visual"]
        v["src" if v["kind"] == "bg" else "bg"] = D + name + "_v.png"
        v.pop("_text", None)
        if v["kind"] == "bg":
            v["darken"] = 0.0
    return cues


FLOW = "output/Puratasi illustrations/flow/"


def prefer_flow(cues, vertical):
    """Use the user's Google Flow image for a scene when one has been saved (FLOW_PROMPTS.md),
    else keep the drawn illustration. Shorts take <name>_v.* if present, else the landscape one."""
    for c in cues:
        v = c["visual"]
        for k in ("src", "bg"):
            path = v.get(k)
            if not path or "/drawn/" not in path:
                continue
            name = os.path.basename(path).rsplit("_", 1)[0]
            cands = ([f"{name}_v"] if vertical else []) + [name]
            for base in cands:
                hit = next((FLOW + base + ext for ext in (".png", ".jpg", ".jpeg", ".webp") if os.path.exists(FLOW + base + ext)), None)
                if hit:
                    v[k] = hit
                    break
    return cues


def fill_shorts(cues):
    """Flow images are 16:9; in a Short crop them to fill the vertical frame instead of letterboxing."""
    for c in cues:
        v = c["visual"]
        if v.get("kind") == "bg" and "/flow/" in v.get("src", ""):
            v["fill"] = True
    return cues


def write():
    b = {"slug": "puratasi-perumal",
         "title": "புரட்டாசி மாதம் ஏன் பெருமாளுக்கு மிகவும் சிறப்பு? | ஆன்மீக காரணங்கள், அறிவியல், மந்திரங்கள், நைவேத்தியம்",
         "description": "புரட்டாசி மாதத்தில் லட்சக்கணக்கான பக்தர்கள் ஏன் விரதம் இருக்கிறார்கள், அசைவம் தவிர்க்கிறார்கள், பெருமாளை வழிபடுகிறார்கள்?",
         **COMMON,
         "thumbnail": {"image": FLOW + "maavilakku.jpg", "text": "புரட்டாசி ரகசியங்கள்", "kicker": "பெருமாளின் புனித மாதம்", "bias_x": 0.5, "bias_y": 0.4},
         "cues": prefer_flow(film_cues_v2(), False)}
    for c in b["cues"]:
        c["visual"].pop("_text", None)
    json.dump(b, open("briefs/puratasi-perumal.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"puratasi-perumal: {len(b['cues'])} cues, {sum(len(c['text'].split()) for c in b['cues'])} words")
    for slug, title, hook, hook_bg, (ttext, tkick, timg), lines, pool in SHORTS:
        s = {"slug": slug, "title": title, "description": title, "format": "short", **COMMON,
             "thumbnail": {"image": prefer_flow([{"visual": {"kind": "bg", "src": drawn(timg, True)}}], True)[0]["visual"]["src"],
                           "text": ttext, "kicker": tkick, "bias_x": 0.5, "bias_y": 0.35},
             "cues": fill_shorts(prefer_flow(short_v2(slug, short_cues(slug, hook, hook_bg, lines, pool)), True))}
        json.dump(s, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"{slug}: {len(s['cues'])} cues, {sum(len(c['text'].split()) for c in s['cues'])} words")
    # ---- the "without Flow" set: same script, drawn illustrations only ----
    b2 = json.loads(json.dumps(b))
    b2["slug"] = "puratasi-perumal-illustrated"
    b2["cues"] = film_cues_v2()
    b2["thumbnail"]["image"] = DRAWN + "maavilakku_h.png"
    b2["photo_credits"] = ["All illustrations drawn for this channel (original artwork, no external images)."]
    json.dump(b2, open("briefs/puratasi-perumal-illustrated.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for slug, title, hook, hook_bg, (ttext, tkick, timg), lines, pool in SHORTS:
        s2 = {"slug": slug + "-illustrated", "title": title, "description": title, "format": "short", **COMMON,
              "photo_credits": ["All illustrations drawn for this channel (original artwork, no external images)."],
              "thumbnail": {"image": drawn(timg, True), "text": ttext, "kicker": tkick, "bias_x": 0.5, "bias_y": 0.35},
              "cues": short_v2(slug, short_cues(slug, hook, hook_bg, lines, pool))}
        json.dump(s2, open(f"briefs/{slug}-illustrated.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    missing = set()
    for f in ["puratasi-perumal", "puratasi-perumal-illustrated"] + [x[0] for x in SHORTS] + [x[0] + "-illustrated" for x in SHORTS]:
        for c in json.load(open(f"briefs/{f}.json", encoding="utf-8"))["cues"]:
            path = c["visual"].get("src") or c["visual"].get("bg")
            if path and not os.path.exists(path):
                missing.add(path)
    print("missing images:", sorted(missing))


if __name__ == "__main__":
    write()
