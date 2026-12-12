"""Nachiyar Koil -- Kal Garudan 15-min documentary brief.

Narration is the user's script, read verbatim from the 🎙️ lines of
Downloads/Kal_Garudan_Script_v2.md (English subtitles from its 💬 lines), in
order. Only changes to the spoken text:
  - line 4 ("science cannot answer...") reworded as belief, per the user's
    production brief ("Do not state: Science cannot explain this")
  - line 22 (the five names) split into five cues so each name gets its own shot
  - a short spoken chapter title before each chapter (from the script's headings)

Visuals: the user's own temple photos (assets/images/kg_u_NN.jpg, from
output/Photos of Kaal Garudar) + Wikimedia Commons (nk_*.jpg, nk_credits.json).
The Commons "Thirunaraiyur" series is the village's Shiva temple, NOT Nachiyar
Koil -- never used here. Non-temple images carry a chip saying what they are.

Bottom timeline (brief "timeline", cue "tl" = lit stage) and honesty chips
(cue "tag") are drawn by visuals.make_overlay.

    .venv\\Scripts\\python tools\\nk_briefs.py
    .\\mv.cmd --config config_doc.json all briefs\\nachiyar-koil-kal-garudan.json
"""
import json
import re

SCRIPT = r"C:\Users\Radhika\Downloads\Kal_Garudan_Script_v2.md"
SLUG = "nachiyar-koil-kal-garudan"
IMG = "assets/images/"
TITLE = "4 பேர் தூக்கிய கருடன்… 64 பேர் ஆனது எப்படி? | நாச்சியார் கோயில் கல் கருடன் | Kal Garuda Mystery"

STAGES = ["PURANIC TRADITION", "TEMPLE LEGEND", "CHOLA TRADITION", "THIRUMANGAI ALWAR · c. 8th C",
          "KAL GARUDA SEVAI", "TODAY"]

TRAD, LEG, BELIEF = "TEMPLE TRADITION", "TEMPLE LEGEND", "DEVOTEES' BELIEF"
VIMANA = "VIMANA SCULPTURE · ILLUSTRATIVE"

LINE4 = ("அறிவியல் இதற்கு விளக்கம் தேடுகிறது… பக்தர்கள் இதில் இறைவனின் இருப்பை உணர்கிறார்கள்.",
         "Science looks for an explanation… devotees feel the Lord's presence in it.")


def u(n, **kw):
    return {"kind": "bg", "src": f"{IMG}kg_u_{n:02d}.jpg", "darken": 0.08, **kw}


def w(name, **kw):
    return {"kind": "bg", "src": f"{IMG}nk_{name}.jpg", "darken": 0.08, **kw}


def card(text, bg, scale=1.0, label=None):
    v = {"kind": "quote", "bg": bg if bg.startswith(IMG) else f"{IMG}{bg}.jpg", "motion": "still"}
    if scale != 1.0:
        v["scale"] = scale
    if label:
        v["label"] = label
    v["_text"] = text
    return {"visual": v, "quote": {"text": text}}


def card_text(v):
    return v.pop("_text")


def V(visual, **kw):
    return {"visual": visual, **kw}


# per script line: visual (+ optional tag / tl). tl carries forward in render.py.
PLAN = {
    0: V(u(25, darken=0.35), tl=4),
    1: V(w("g_patteeswaram", bias_y=0.3), tag="ILLUSTRATIVE · CHOLA GARUDA, PATTEESWARAM"),
    2: card("4… 8… 16… 32… 64", "kg_u_51", 1.6),
    3: V(w("garuda_delhi", bias_y=0.3, motion="zoom_out"), tag="DEVOTEES' BELIEF · ILLUSTRATIVE"),
    4: V(u(14, darken=0.2), tag=BELIEF),
    5: V(w("k_river", darken=0.1)),
    6: {"visual": {"kind": "chapter", "bg": IMG + "nk_g_patteeswaram.jpg", "label": "KAL GARUDA · A LIFE INSIDE THE STONE",
                   "motion": "still"}, "quote": {"text": "கல் கருடன் – கல்லுக்குள் ஒரு உயிர்"}},
    7: V(w("k_river", bias_x=0.7, motion="zoom_out"), tl=0, tag=TRAD),
    8: card("செல்வம் அல்ல… சொர்க்கம் அல்ல…", "nk_k_river"),
    9: card("மகாலட்சுமியே எனக்கு மகளாக!", "kg_u_10"),
    10: V(u(54), tag=TRAD),
    11: V(w("k_river", bias_x=0.3), tag=TRAD),
    12: card("வஞ்சுள மரத்தடியில்… ஒரு குழந்தையின் அழுகுரல்!", "nk_k_river"),
    13: V(u(8), tag=TRAD),
    14: V(u(10, bias_y=0.2), tag=TRAD),
    15: card("வஞ்சுளவல்லி", "kg_u_08", 2.2, "VANJULAVALLI"),
    16: V(w("nk2"), tag=TRAD),
    17: V(u(49, darken=0.3, motion="zoom_out"), tag=TRAD),
    18: card("ஒருவர் அல்ல… ஐவர்!", "kg_u_28", 1.8),
    19: V(u(28), tag=VIMANA),
    20: V(u(27), tag=VIMANA),
    21: V(w("v_ananta"), tag="VISHNU · CHOLA STONE, MUSEUM"),
    # 22 is split into the five names -- see FIVE below
    23: V(w("v_thanjavur2", bias_y=0.25), tag="VISHNU · CHOLA STONE, MUSEUM"),
    24: V(u(13), tag=TRAD),
    25: V(w("nk7", bias_y=0.4), tag=TRAD),
    26: V(u(54, motion="zoom_out"), tag=TRAD),
    27: card("ஆனால் ஒரு நிபந்தனை…", "kg_u_54"),
    28: card("அவள் முன்னே… நீங்கள் பின்னே!", "kg_u_46", 1.2, "THE BRIDE WALKS FIRST"),
    29: V(w("nk12"), tag=TRAD),
    30: card("அப்படியே ஆகட்டும்!", "kg_u_06"),
    31: V(u(46), tag=TRAD),
    32: card("நாச்சியார் கோயில்", "kg_u_02", 2.0, "THE BRIDE WALKS FIRST"),
    33: V(u(2)),
    34: V(w("g_lakshmi_narayan", bias_y=0.3), tag="LAKSHMI-NARAYANA ON GARUDA · MUSEUM"),
    35: V(w("garuda_delhi", bias_y=0.25), tag="GARUDA · MUSEUM SCULPTURE, NEW DELHI"),
    36: V(w("g_alagar_vishnu", bias_y=0.3), tag=TRAD),
    37: V(u(50), tag=TRAD),
    38: V(u(3), tag=BELIEF),
    39: V(w("nk13", bias_y=0.2)),
    40: card("கதையின் மிக மர்மமான பகுதி…", "kg_u_25"),
    41: V(u(21), tl=1, tag=LEG),
    42: V(u(16), tag=LEG),
    43: V(u(47), tag=LEG),
    44: card("சிறகுகள் அசைந்தன!", "nk_g_belur", 1.6),
    45: V(w("g_patteeswaram", bias_y=0.2, motion="zoom_out"), tag=LEG),
    46: V(u(43), tag=LEG),
    47: V(u(22), tag=LEG),
    48: card("அவன் உயிர் இன்னும் அந்தக் கல்லுக்குள்!", "nk_g_patteeswaram", 1.0, "LOCALS SAY"),
    49: V(u(11), tag=LEG),
    50: V(w("nk13", bias_y=0.15), tl=2, tag="HISTORICAL TRADITION"),
    51: card("முற்பிறவியில்… ஒரு சிலந்தி!", "kg_u_23", 1.6, "LEGEND OF KOCHENGANAN"),
    52: V(w("t_tvk", bias_y=0.3), tag="THIRUVANAIKAVAL · LEGEND OF KOCHENGANAN"),
    53: V(u(13), tag="LEGEND OF KOCHENGANAN"),
    54: card("மாடக்கோயில்", "kg_u_13", 2.2, "MAADAKOIL · THE RAISED SANCTUM"),
    55: V(w("nk12", motion="zoom_out")),
    56: V(u(45)),
    57: card("ஒரு வீரன்… ஒரு சிற்றரசன்… ஒரு கள்வன்?", "kg_u_34", 1.0, "c. 8TH CENTURY"),
    58: V(w("alvar_bronze", bias_y=0.2), tl=3, tag="THIRUMANGAI ALWAR · BRONZE"),
    59: V(w("alvar_fest", bias_y=0.25), tag=TRAD),
    60: card("இறைவனே குருவான தலம்!", "kg_u_12", 1.4),
    61: V(w("alvar_sculpt", bias_y=0.2), tag="ABOUT 100 HYMNS · TRADITION"),
    62: V(u(12), tag=BELIEF),
    63: V(w("nk4", darken=0.1), tl=4, tag="FESTIVAL AT NACHIYAR KOIL"),
    64: V(w("nk4", bias_x=0.7, motion="zoom_out"), tag="FESTIVAL AT NACHIYAR KOIL"),
    65: V(u(50), tag="FESTIVAL TRADITION"),
    66: V(w("g_vahanam", bias_y=0.3), tag="ILLUSTRATIVE · A GARUDA VAHANAM"),
    67: card("4", "kg_u_13", 5.0, "BEARERS"),
    68: card("8", "kg_u_12", 5.0, "BEARERS"),
    69: card("16", "kg_u_34", 5.0, "BEARERS"),
    70: card("32", "kg_u_40", 5.0, "BEARERS"),
    71: card("64", "kg_u_46", 5.0, "BEARERS"),
    72: V(w("nk4", bias_x=0.3), tag="FESTIVAL AT NACHIYAR KOIL"),
    73: V(w("g_vahanam", bias_y=0.25), tag=BELIEF),
    74: V(u(53), tag=BELIEF),
    75: V(u(14, darken=0.15), tag=BELIEF),
    76: card("தொடக்கத்தில் சொன்ன ரகசியம்…", "nk_g_belur"),
    77: V(u(13, motion="zoom_out"), tag="FESTIVAL TRADITION"),
    78: card("64… 32… 16… 8… 4", "kg_u_13", 1.6, "THE RETURN"),
    79: V(u(35), tag="FESTIVAL TRADITION"),
    80: V(u(41), tag=BELIEF),
    81: card("கமெண்ட்டில்: கோவிந்தா!", "kg_u_46", 1.4),
    82: V(w("nk13", bias_y=0.2), tl=5),
    83: V(w("garuda_delhi", bias_y=0.55), tag="ILLUSTRATIVE · GARUDA, NATIONAL MUSEUM"),
    84: card("வியாழக்கிழமை, கருட பஞ்சமி, கல் கருட சேவை", "kg_u_03", 1.0, "THURSDAYS · GARUDA PANCHAMI · KAL GARUDA SEVAI"),
    85: card("கும்பகோணம் – நாச்சியார் கோயில்: சுமார் 10 கி.மீ.", "kg_u_57", 1.0, "KUMBAKONAM → NACHIYAR KOIL · ABOUT 10 KM"),
    86: card("செல்வதற்கு முன் தேதியை உறுதி செய்யுங்கள்", "kg_u_02", 1.0, "FESTIVAL DATES CHANGE · CONFIRM WITH THE TEMPLE"),
    87: V(w("nk13", bias_y=0.1, motion="zoom_out")),
    88: V(u(13)),
    89: card("நாச்சியார் கோயில்", "nk_pano", 2.0, "HISTORY · TRADITION · DEVOTION"),
    90: V(u(46)),
    91: card("ஸ்ரீ கருடாய நமஹ", "nk_nk13", 1.6, "SUBSCRIBE FOR MORE · TEMPLES · HISTORY · LEGENDS · HERITAGE"),
}

PUR = "PURANIC STORY"

# Added narration (user: "the story is good -- add more content so it runs 15 minutes"),
# inserted AFTER the given script line, in the script's own storytelling voice; facts
# hedged the same way (tradition / devotees say / considered).
EXTRA = {
    6: [("x01", "கும்பகோணம் அருகே, திருநறையூர் என்ற சிறிய ஊர். ஆனால் இன்று எல்லோரும் அதை அன்புடன் அழைப்பது – நாச்சியார் கோயில்.",
         "Near Kumbakonam lies a small town called Thirunaraiyur. But today, everyone lovingly calls it Nachiyar Koil.",
         w("nk13", bias_y=0.2), None),
        ("x02", "நூற்றெட்டு வைணவ திவ்ய தேசங்களில் இதுவும் ஒன்று. இங்கே பெருமாளின் திருநாமம் திருநறையூர் நம்பி. தாயாரின் திருநாமம் வஞ்சுளவல்லி நாச்சியார்.",
         "It is one of the 108 Vaishnava Divya Desams. Here the Lord is Thirunaraiyur Nambi, and the Goddess is Vanjulavalli Nachiyar.",
         w("nk12"), None),
        ("x03", "அந்தப் பெயருக்குப் பின்னால் ஒரு அழகான கதை இருக்கிறது. வாருங்கள், தொடக்கத்திலிருந்து பார்ப்போம்.",
         "Behind that name lies a beautiful story. Come, let's start from the very beginning.",
         w("pano"), None)],
    16: [("x25", "வஞ்சுளவல்லி வளர வளர, அந்த ஆசிரமமே ஒளி பெற்றது என்கிறது மரபு. காட்டின் பறவைகளும் மான்களும் கூட, அவளைச் சுற்றியே இருந்தனவாம்.",
          "Tradition says that as Vanjulavalli grew, the whole hermitage glowed. Even the birds and deer of the forest stayed close to her.",
          w("k_river", bias_x=0.2, motion="zoom_out"), TRAD)],
    71: [("x26", "நான்கிலிருந்து அறுபத்து நான்கு வரை – ஒவ்வொரு வாசலிலும் இரண்டு மடங்கு! இதைக் காணவே ஆயிரக்கணக்கானோர் கூடுகிறார்கள்.",
          "From four to sixty-four – doubling at every doorway! Thousands gather just to witness this.",
          w("nk4", bias_x=0.6), "FESTIVAL AT NACHIYAR KOIL")],
    82: [("x27", "கோயிலுக்குள் நுழைந்தால் – உயர்ந்த ராஜகோபுரம், நீண்ட பிரகாரங்கள், வண்ணச் சிற்பங்கள் நிறைந்த விமானம். ஒவ்வொன்றும் பல நூற்றாண்டுகளின் கதை சொல்கின்றன.",
          "Step inside – the tall rajagopuram, long corridors, a vimana full of colourful sculptures. Each tells a story of centuries.",
          u(28), None)],
    90: [("x28", "அடுத்த மார்கழியிலோ பங்குனியிலோ, நீங்களும் அந்தக் கூட்டத்தில் ஒருவராக நின்று, 'கோவிந்தா' என்று முழங்குங்கள்.",
          "Next Margazhi or Panguni, stand in that crowd yourself and call out 'Govinda'.",
          w("nk4", bias_x=0.4, motion="zoom_out"), None)],
    32: [("x04", "இந்த மரபு இன்றும் கோயில் வழிபாட்டில் தொடர்கிறது என்கிறார்கள். பல பூஜைகளில், முதல் மரியாதை தாயாருக்கே.",
          "They say this custom still continues in the temple's worship. In many rituals, the first honour goes to the Goddess.",
          u(54), TRAD),
         ("x05", "இன்று உலகம் முழுவதும் பெண்களுக்கு மரியாதை பற்றிப் பேசுகிறோம். ஆனால் பல நூற்றாண்டுகளுக்கு முன்பே, ஒரு தமிழ்க் கோயில் அதைத் தன் பெயரிலேயே எழுதி வைத்திருக்கிறது!",
          "Today the whole world talks about respecting women. But centuries ago, a Tamil temple wrote it into its very name!",
          w("nk13", bias_y=0.1, motion="zoom_out"), None)],
    35: [("x06", "கருடன் யார்? புராணங்களின்படி, காசியப முனிவருக்கும் வினதைக்கும் பிறந்த மகன் அவன்.",
          "Who is Garuda? According to the puranas, he is the son of sage Kashyapa and Vinata.",
          w("g_patteeswaram", bias_y=0.25), PUR),
         ("x07", "அவன் தாய் வினதை, சூழ்ச்சியால் கத்ருவுக்கு அடிமையானாள். அவளை விடுவிக்க, தேவலோகத்திலிருந்து அமுதத்தையே கொண்டு வந்தான் கருடன்!",
          "His mother Vinata was tricked into slavery by Kadru. To free her, Garuda brought back the nectar of immortality itself from the heavens!",
          w("garuda_delhi", bias_y=0.2, motion="zoom_out"), PUR),
         ("x08", "தேவர்கள் தடுத்தும் அவன் பின்வாங்கவில்லை. ஆனால் அந்த அமுதத்தில் ஒரு துளியைக்கூட அவன் சுவைக்கவில்லை.",
          "The gods tried to stop him, but he never turned back. Yet he did not taste even a single drop of that nectar.",
          w("g_patteeswaram", bias_y=0.6), PUR),
         ("x09", "அந்த வீரத்தையும், தன்னலமற்ற மனத்தையும் கண்டு மகிழ்ந்த மகாவிஷ்ணு, 'எனக்கு வாகனமாக இரு' என்று அருளினார்.",
          "Pleased by his courage and selflessness, Lord Vishnu blessed him: 'Be my vehicle.'",
          w("g_alagar_vishnu", bias_y=0.3), PUR),
         ("x10", "அதனால்தான் வைணவர்கள் கருடனை அன்புடன் 'பெரிய திருவடி' என்று அழைக்கிறார்கள்.",
          "That is why Vaishnavas lovingly call Garuda 'Periya Thiruvadi'.",
          card("பெரிய திருவடி", "nk_g_patteeswaram", 2.0, "PERIYA THIRUVADI · GARUDA")["visual"], None)],
    48: [("x11", "இந்தக் கதை சொல்லும் செய்தி என்ன? ஒரு கலைஞன் தன் முழு உயிரையும் ஒரு படைப்பில் ஊற்றினால், அந்தப் படைப்பும் உயிர் பெறும்.",
          "What does this story tell us? When an artist pours his whole life into a creation, the creation itself comes alive.",
          u(22, motion="zoom_out"), LEG)],
    50: [("x12", "கோச்செங்கணான், சங்க காலச் சோழ மன்னனாகக் கருதப்படுகிறார். 'களவழி நாற்பது' என்ற பழந்தமிழ் நூல், அவருடைய போர் வெற்றியைப் பாடுகிறது.",
          "Kochenganan is considered a Chola king of the Sangam age. The ancient Tamil poem 'Kalavazhi Narpadhu' sings of his victory in battle.",
          w("nk13", bias_y=0.3, motion="zoom_out"), "HISTORICAL TRADITION")],
    54: [("x13", "மாடக்கோயில் என்றால், உயர்ந்த மேடையின் மேல் அமைந்த கருவறை. படிகள் ஏறித்தான் இறைவனைத் தரிசிக்க முடியும்.",
          "A maadakoil has its sanctum raised on a high platform. You must climb the steps to see the Lord.",
          u(13, motion="zoom_out"), None),
         ("x14", "சைவர்கள் கோச்செங்கணானை அறுபத்து மூன்று நாயன்மார்களில் ஒருவராகப் போற்றுகிறார்கள். ஆனால் அவர் கட்டியதாகச் சொல்லப்படும் இந்தக் கோயிலோ, ஒரு பெருமாள் கோயில்!",
          "Shaivas revere Kochenganan as one of the 63 Nayanmars. Yet this temple, said to have been built by him, is a Vishnu temple!",
          w("nk12", motion="zoom_out"), "HISTORICAL TRADITION"),
         ("x15", "அந்தச் சிவ பக்த மன்னனை, திருமங்கை ஆழ்வாரே தன் பாசுரங்களில் புகழ்ந்து பாடுகிறார் என்பது இன்னொரு அழகு.",
          "Another beauty: Thirumangai Alwar himself praises this Shiva-devotee king in his hymns.",
          u(42), None),
         ("x29", "ஆழ்வாரின் பாசுரங்களின்படி, கோச்செங்கணான் எழுபது மாடக்கோயில்களைக் கட்டினான். அவற்றில் ஒன்றுதான், இந்தத் திருநறையூர் மணிமாடம்!",
          "According to the Alwar's hymns, Kochenganan built seventy maadakoils – and this Thirunaraiyur Manimaadam is one of them!",
          card("எழுபது மாடக்கோயில்கள்", "nk_nk13", 1.6, "70 RAISED TEMPLES · PERIYA THIRUMOZHI")["visual"], "HISTORICAL TRADITION")],
    61: [("x16", "அந்தப் பாசுரங்களில், இந்தக் கோயில் 'திருநறையூர் மணிமாடம்' என்று போற்றப்படுகிறது. நாலாயிர திவ்ய பிரபந்தத்தில் இடம்பெற்ற அந்தப் பாடல்கள், இன்றும் இங்கே ஒலிக்கின்றன.",
          "In those hymns, the temple is praised as 'Thirunaraiyur Manimaadam'. Part of the Naalayira Divya Prabandham, those songs still echo here today.",
          w("alvar_fest", bias_y=0.3, motion="zoom_out"), "NAALAYIRA DIVYA PRABANDHAM")],
    66: [("x17", "ஊர்வலத்தில் முதலில் அன்ன வாகனத்தில் தாயார் புறப்படுகிறாள். அதன் பின்னரே, கல் கருடன் மீது பெருமாள் எழுந்தருளுகிறார் என்கிறார்கள் பக்தர்கள். இங்கேயும் – மணப்பெண் முன்னே!",
          "Devotees say the Goddess sets out first, on the swan vahana. Only then does the Lord follow, seated on the stone Garuda. Here too – the bride walks first!",
          w("nk4", bias_x=0.5, motion="zoom_out"), "FESTIVAL AT NACHIYAR KOIL")],
    75: [("x18", "அறிவியல் பார்வையில் சிலர் இதற்கு ஒரு விளக்கம் சொல்கிறார்கள் – குளிர்ந்த கல்லின் மேல், கூட்டத்தின் வெப்பமும் ஈரமும் படிகிறது என்று.",
          "Some offer a scientific view – that the warmth and moisture of the crowd condense on the cool stone.",
          card("அறிவியல் விளக்கம்?", "nk_g_vahanam", 1.4, "A SCIENTIFIC VIEW")["visual"], None),
         ("x19", "பக்தர்களுக்கோ, அது கருடனின் ஆனந்தக் கண்ணீர். எதை நம்புவது என்பது, உங்கள் பார்வையைப் பொறுத்தது.",
          "For devotees, it is Garuda's tears of joy. What to believe depends on how you choose to see it.",
          card("பக்தர்களுக்கு: ஆனந்தக் கண்ணீர்", "nk_nk4", 1.3, "A DEVOTEE'S VIEW")["visual"], None)],
    84: [("x20", "நாச்சியார் கோயில் இன்னொரு விஷயத்துக்கும் பெயர் பெற்றது – பித்தளைக் குத்துவிளக்குகள்!",
          "Nachiyar Koil is famous for one more thing – brass kuthuvilakku lamps!",
          w("l_lamp1"), None),
         ("x21", "இங்கே தலைமுறை தலைமுறையாகச் செய்யப்படும் நாச்சியார்கோயில் குத்துவிளக்கு, புவிசார் குறியீடு பெற்ற கைவினைப் பொருள்.",
          "The Nachiyarkoil kuthuvilakku, made here for generations, carries a Geographical Indication tag.",
          w("l_lamp1", bias_x=0.35, motion="zoom_out"), "GI-TAGGED CRAFT · IMAGE ILLUSTRATIVE"),
         ("x22", "தரிசனம் முடிந்ததும், ஒரு விளக்கை வீட்டுக்கு வாங்கிச் செல்பவர்களும் உண்டு.",
          "Some devotees take one home after darshan.",
          w("l_lamp3", bias_y=0.3), None)],
    85: [("x23", "படிகள் அதிகம் என்பதால், முதியவர்கள் மெதுவாக ஏறுவது நல்லது. அதிகாலையிலோ மாலையிலோ சென்றால், அமைதியான தரிசனம் கிடைக்கும்.",
          "There are many steps, so elders should climb slowly. Go early morning or in the evening for a peaceful darshan.",
          u(13), None)],
    89: [("x24", "இந்தக் கோயில் சொல்லும் பாடம் ஒன்று – மதிப்பைக் கொடுப்பவருக்கே மதிப்பு கிடைக்கும். மனைவிக்கு முதலிடம் தந்த இறைவன், அதனாலேயே இங்கே இன்னும் பெருமை பெறுகிறான்.",
          "This temple teaches one lesson – those who give respect receive respect. The Lord who gave his bride first place is honoured all the more for it.",
          w("nk2", motion="zoom_out"), None)],
}

# the story-timeline bar shows only on these five chapter openers (user request)
TIMELINE_SHOTS = ["ch1", "ch4", "ch5", "ch6", "ch7"]

FIVE = [("வாசுதேவன்.", "Vasudeva,", "v_thanjavur1"), ("சங்கர்ஷணன்.", "Sankarshana,", "v_samasthanaka"),
        ("பிரத்யும்னன்.", "Pradyumna,", "v_chola"), ("அநிருத்தன்.", "Aniruddha,", "v_rajendra"),
        ("புருஷோத்தமன்.", "Purushottama.", "v_thanjavur2")]

CHAPTER_TA = ["", "ஒன்று", "இரண்டு", "மூன்று", "நான்கு", "ஐந்து", "ஆறு", "ஏழு", "எட்டு"]


def parse():
    lines, chapters, ta, ch = [], [], None, -1
    for ln in open(SCRIPT, encoding="utf-8").read().splitlines():
        m = re.match(r"## (அத்தியாயம் (\d) – (.+?) \| (.+?) \(|நிறைவு)", ln)
        if m:
            ch += 1
            if m.group(1) == "நிறைவு":
                chapters.append((len(lines), "நிறைவு", "Closing"))
            else:
                chapters.append((len(lines), m.group(3).strip(), m.group(4).strip()))
        if ln.startswith("🎙️"):
            ta = ln[len("🎙️"):].strip()
        if ln.startswith("💬"):
            lines.append((ta, ln[len("💬"):].strip()))
    return lines, chapters


def build():
    lines, chapters = parse()
    assert len(lines) == 92, len(lines)
    starts = {i: (n, ta, en) for n, (i, ta, en) in enumerate(chapters)}
    cues = []
    for i, (ta, en) in enumerate(lines):
        if i in starts and starts[i][0] > 0:
            n, cta, cen = starts[i]
            spoken = f"{cta}." if cta == "நிறைவு" else f"அத்தியாயம் {CHAPTER_TA[n]}. {cta}."
            label = "CLOSING" if cta == "நிறைவு" else f"CHAPTER {n} · {cen.split('–')[-1].strip().upper()}"
            first = PLAN[i]["visual"]
            bg = first.get("src") or first.get("bg")
            cues.append({"id": f"ch{n}", "text": spoken, "en": cen,
                         "visual": {"kind": "chapter", "bg": bg, "label": label, "motion": "still"},
                         "quote": {"text": cta}, "chapter": cen})
        if i == 4:
            ta, en = LINE4
        if i == 22:
            for k, (nta, nen, photo) in enumerate(FIVE):
                cues.append({"id": f"n22{k}", "text": nta, "en": nen,
                             "visual": w(photo, bias_y=0.25), "tag": "VISHNU · CHOLA-ERA STONE, MUSEUM"})
            continue
        c = {"id": f"n{i:02d}", "text": ta, "en": en, **json.loads(json.dumps(PLAN[i]))}
        c["visual"].pop("_text", None)
        cues.append(c)
        for xid, xta, xen, xv, xtag in EXTRA.get(i, []):
            xv = json.loads(json.dumps(xv))
            x = {"id": xid, "text": xta, "en": xen}
            if xv["kind"] == "quote":
                x["quote"] = {"text": xv.pop("_text")}
            x["visual"] = xv
            if xtag:
                x["tag"] = xtag
            cues.append(x)
    return cues, chapters


def credits(cues):
    used = {c["visual"].get("src") or c["visual"].get("bg") for c in cues}
    rows = [r for r in json.load(open(IMG + "nk_credits.json", encoding="utf-8")) if r["file"] in used]
    return rows


def write():
    cues, _ = build()
    b = {
        "slug": SLUG,
        "title": TITLE,
        "description": "நாச்சியார் கோயில் கல் கருடன் – 4 பேர் தூக்கிய கருடன் 64 பேர் ஆனது எப்படி? வஞ்சுளவல்லி, ஐந்து வியூக வடிவங்கள், பறக்க முயன்ற கல், கோச்செங்கணான் மாடக்கோயில், திருமங்கை ஆழ்வார், கல் கருட சேவை.",
        "source": ("Narration: the channel's script 'Kal Garudan – A Life Inside the Stone' (v2). Nachiyar Koil / "
                   "Thirunaraiyur Nambi Temple, near Kumbakonam: Divya Desam; attributed to Kochengat Chola (maadakoil); "
                   "sung by Thirumangai Alvar; Kal Garuda Sevai in Margazhi and Panguni with bearers increasing 4 → 8 → 16 → 32 → 64 "
                   "(some accounts say up to 128). Legends (Medhavi / Vanjulavalli, the five vyuha forms, the flying stone, "
                   "Kochengat's spider birth) and beliefs (the sweating stone, marriage and Naga-dosha prayers) are "
                   "presented as tradition, not as documented history or scientific fact."),
        "music_credit": "Original tanpura-style drone (D / Sa-Pa), synthesized for this channel with ffmpeg -- no external source.",
        "timeline": STAGES,
        "timeline_shots": TIMELINE_SHOTS,
        "tags": ["நாச்சியார் கோயில்", "கல் கருடன்", "கல் கருட சேவை", "திருநறையூர் நம்பி", "வஞ்சுளவல்லி", "மாடக்கோயில்",
                 "திருமங்கை ஆழ்வார்", "கும்பகோணம் கோயில்கள்", "திவ்ய தேசம்", "Nachiyar Koil", "Kal Garudan", "Kal Garuda Sevai",
                 "Thirunaraiyur Nambi", "Kumbakonam temples", "Divya Desam", "stone Garuda", "Garuda", "Tamil temple history"],
        "photo_credits": ["Temple photos: taken at Nachiyar Koil, supplied by the channel. Other photos via Wikimedia Commons "
                          "(cropped, resized, slow zoom); non-temple images are labelled on screen."]
                         + [f"{r['author']} -- {r['license']} -- {r['page']}" for r in credits(cues)],
        "thumbnail": {"image": IMG + "nk_nk4.jpg", "text": "4 பேர்… 64 பேர்?!", "kicker": "நாச்சியார் கோயில் கல் கருடன்",
                      "bias_x": 0.5, "bias_y": 0.3},
        "cues": cues,
    }
    with open(f"briefs/{SLUG}.json", "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=2)
    print(f"briefs/{SLUG}.json: {len(cues)} cues, {sum(len(c['text'].split()) for c in cues)} words")


if __name__ == "__main__":
    write()
