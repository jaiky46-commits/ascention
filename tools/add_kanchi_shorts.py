"""One-off: appends the two Kanchi Shorts (riddle + umbrella) to tools/w1_shorts.py. Safe to re-run (skips if already added)."""
import os

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "w1_shorts.py")
t = open(p, encoding="utf-8").read()
marker = "def fit_scale(text, scale, label, cfg, tmp):"
if "kanchi-riddle-short" in t:
    raise SystemExit("already added")
assert marker in t
block = '''K = "output/perumal-02/flow/"   # Kanchi Varadaraja photos (Wikimedia Commons, free licences; see photo_credits_full.txt)
CTA_KA = "முழு வீடியோவை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிறோம். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள்."
CTA_KA_EN = "The full video is linked below this one. Tap that link and watch it now."
KA_TAGS_BASE = ["tamil temple", "temples", "ascension the sacred journey", "ascension tamil", "Kanchipuram Varadaraja Perumal",
                "Varadharaja Perumal temple", "Kanchipuram temples", "Kanchi temple", "108 divya desam", "Divya Desam",
                "lord vishnu temple tamil", "tamilnadu temples", "famous temples in tamilnadu", "temple documentary tamil",
                "kovil varalaru", "tamil spiritual", "Perumal temple", "காஞ்சிபுரம் வரதராஜ பெருமாள்", "திவ்ய தேசம்"]
SHORTS.update({
    "kanchi-riddle-short": {
        # 2026-10-16: Short 1 of 2 for the Kanchi long video (output/perumal-02). Poses the riddle only; never names Athi Varadar,
        # the tank or how the original Lord is hidden (the long video's answer).
        "voice": ("ta-IN-PallaviNeural", "-6%", "+0Hz"),
        "music_bed": True,
        "title": "நீங்கள் வணங்கும் பெருமாள் அசல் இல்லையா?! 😱 காஞ்சி வரதராஜர் ரகசியம் | Kanchipuram #Shorts",
        "thumb": (K + "k_pillar15.jpg", "அசல் பெருமாள் எங்கே?!", "காஞ்சி வரதராஜர்"),
        "desc": ("காஞ்சிபுரம் வரதராஜப் பெருமாள் கோயிலில் நீங்கள் தினமும் வணங்கும் பெருமாள்… முதலில் வணங்கப்பட்ட பெருமாள் அல்ல! அப்படியானால், அசல் பெருமாள் எங்கே? "
                 "இந்தக் கோயிலின் மிகப்பெரிய ரகசியத்தின் விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\nThe Perumal you worship every day at the Kanchipuram "
                 "Varadaraja temple is not the Perumal who was worshipped first. Where is the original? The answer is in the linked full video (tap the link above the title)."),
        "pin": "அசல் பெருமாள் எங்கே இருக்கிறார் என்று நினைக்கிறீர்கள்? 🤔 உங்கள் யூகத்தைச் சொல்லுங்கள் 👇",
        "hashtags": "#Shorts #காஞ்சிபுரம் #Kanchipuram #வரதராஜப்பெருமாள் #VaradarajaPerumal #DivyaDesam #Perumal #TempleSecrets #TamilTemples",
        "tags": KA_TAGS_BASE + ["Athi Varadar", "kanchipuram temple secret", "temple mystery tamil", "Shorts"],
        "related": "the Kanchi Varadaraja long video (perumal-02; paste its link after upload)",
        "source": "Kanchipuram Varadaraja Perumal temple (Divya Desam): 100-pillar hall, stone chain, lizards as commonly documented. The answer to the riddle is deliberately not told.",
        "cues": [
            ("நீங்கள் தினமும் வணங்கும் பெருமாள்… முதலில் வணங்கப்பட்ட பெருமாள் அல்ல?!", "The Perumal you worship every day… is not the Perumal who was worshipped first?!", card("அசல் பெருமாள் எங்கே?!", K + "k_ext0.jpg", 1.6)),
            ("காஞ்சிபுரம், வரதராஜப் பெருமாள் கோயில்.", "Kanchipuram, the Varadaraja Perumal temple.", bg(K + "k_ext1.jpg")),
            ("இங்கே ஒரு சங்கிலி தொங்குகிறது… ஒரே கல்லில், இணைப்பே இல்லாமல் செதுக்கியது!", "A chain hangs here… carved from a single stone, with no joint!", bg(K + "k_chain0.jpg")),
            ("கூரையில், ஒரு தங்கப் பல்லி… ஒரு வெள்ளிப் பல்லி!", "On the ceiling, a golden lizard… and a silver lizard!", bg(K + "k_lizard0.jpg", TRAD)),
            ("நூறு தூண்கள். ஒவ்வொன்றிலும் ஒரு கதை.", "A hundred pillars. A story on every one.", bg(K + "k_pillar15.jpg")),
            ("ஆனால், இவை எதுவும் இந்தக் கோயிலின் மிகப்பெரிய ரகசியம் இல்லை.", "But none of these is this temple's biggest secret.", card("இதுவல்ல ரகசியம்!", K + "k_hall3.jpg", 1.6)),
            ("அசல் பெருமாள் எங்கே? அவர் ஏன் நாற்பது ஆண்டுகள் மறைந்திருக்கிறார்?", "Where is the original Perumal? Why does he stay hidden for forty years?", card("நாற்பது ஆண்டுகள் மறைவு?!", K + "k_ext5.jpg", 1.4)),
            ("நீங்கள் என்ன நினைக்கிறீர்கள்? கமெண்ட்டில் சொல்லுங்கள்!", "What do you think? Tell us in the comments!", card("உங்கள் யூகம்?", K + "k_sanct0.jpg", 1.8)),
            (CTA_KA, CTA_KA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", K + "k_ext2.jpg", 1.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, K + "k_ext0.jpg", 0.9, "SUBSCRIBE")),
        ],
    },
    "kanchi-umbrella-short": {
        # 2026-10-16: Short 2 of 2. A different angle (the Garuda Sevai umbrellas). Tells the setup and the old man's distance, never what
        # happened at the gate (the long video's wonder 5).
        "voice": ("ta-IN-PallaviNeural", "-6%", "+0Hz"),
        "music_bed": True,
        "title": "பெருமாள் ஏன் குடைகளுக்குப் பின் மறைகிறார்?! 😱 காஞ்சி கருட சேவை | Kanchipuram #Shorts",
        "thumb": (K + "k_fest0.jpg", "குடைக்குப் பின் ஏன்?!", "காஞ்சி கருட சேவை"),
        "desc": ("வைகாசி மாதம், காஞ்சிபுரம் கருட சேவை. ஊர்வலத்தில் வரும் பெருமாள், மேற்கு வாசலில் சிறிது நேரம் குடைகளுக்குப் பின்னால் மறைக்கப்படுகிறார். ஏன்? "
                 "அதன் பின்னால் இருக்கும் கதையின் விடை, இணைக்கப்பட்டுள்ள முழு வீடியோவில்.\nIn Kanchipuram's Vaikasi Garuda Sevai, the Lord is hidden behind umbrellas "
                 "at the western gate for a while. Why? The story is in the linked full video (tap the link above the title)."),
        "pin": "இந்தக் குடைகளுக்குப் பின்னால் என்ன நடந்திருக்கும் என்று நினைக்கிறீர்கள்? 🤔 உங்கள் யூகத்தைச் சொல்லுங்கள் 👇",
        "hashtags": "#Shorts #காஞ்சிபுரம் #Kanchipuram #கருடசேவை #GarudaSevai #வரதராஜப்பெருமாள் #VaradarajaPerumal #Perumal #TempleSecrets #TamilTemples",
        "tags": KA_TAGS_BASE + ["garuda sevai", "kanchipuram garuda sevai", "vaikasi brahmotsavam", "temple festival tamil", "Shorts"],
        "related": "the Kanchi Varadaraja long video (perumal-02; paste its link after upload)",
        "source": "Kanchipuram Varadaraja Perumal temple: Vaikasi Brahmotsavam Garuda Sevai and the Doddacharyar umbrella tradition, narrated as temple tradition. What happened at the gate is deliberately not told.",
        "cues": [
            ("வைகாசி மாதம், காஞ்சிபுரம். பெருமாள் ஊர்வலமாக வருகிறார்… ஆனால், குடைகளுக்குப் பின்னால் மறைக்கப்படுகிறார்?!", "Vaikasi month, Kanchipuram. The Lord comes in procession… but is hidden behind umbrellas?!", card("குடைக்குப் பின் ஏன்?!", K + "k_fest0.jpg", 1.6)),
            ("இது கருட சேவை, காஞ்சியின் மிகப்பெரிய விழா.", "This is the Garuda Sevai, Kanchi's greatest festival.", bg(K + "k_fest1.jpg")),
            ("பக்தர்கள் கூடியிருக்கிறார்கள். எல்லோரும் தரிசனத்துக்காகக் காத்திருக்கிறார்கள்.", "Devotees have gathered. Everyone is waiting for darshan.", bg(K + "k_fest2.jpg")),
            ("ஆனால், மேற்கு வாசலில், சிறிது நேரம் பெருமாள் குடைகளுக்குப் பின்னால்…", "But at the western gate, for a little while the Lord is behind umbrellas…", bg(K + "k_fest3.jpg", TRAD)),
            ("அந்த நேரம், ஒருவருக்காக ஒதுக்கப்பட்டது!", "That moment is reserved for one person!", card("ஒருவருக்காக!", K + "k_fest4.jpg", 2.0)),
            ("அவர் வசித்தது, ஐம்பது அறுபது கிலோமீட்டர் தொலைவில்.", "He lived fifty or sixty kilometres away.", bg(K + "k_town0.jpg")),
            ("அவருடைய கண்ணீருக்கும், இந்தக் குடைகளுக்கும் என்ன தொடர்பு?", "What do his tears have to do with these umbrellas?", card("கண்ணீரும் குடையும்?", K + "k_fest5.jpg", 1.7)),
            ("உங்களுக்கு என்ன தோன்றுகிறது? கமெண்ட்டில் சொல்லுங்கள்!", "What comes to your mind? Tell us in the comments!", card("உங்கள் யூகம்?", K + "k_fest6.jpg", 1.8)),
            (CTA_KA, CTA_KA_EN, card("முழு வீடியோ… கீழே லிங்கில்!", K + "k_ext3.jpg", 1.5)),
            (OUTRO, OUTRO_EN, card(OUTRO_CARD, K + "k_fest0.jpg", 0.9, "SUBSCRIBE")),
        ],
    },
})


'''
t = t.replace(marker, block + marker, 1)
open(p, "w", encoding="utf-8").write(t)
print("added kanchi-riddle-short and kanchi-umbrella-short")
