"""Shiva 108 -- NORMAL version (user 2026-10-10): Kumar male voice at normal pace, ~2 min narration, then
108 x Om Namah Shivaya; Shiva and lingam photos throughout. Lines reused from sm108f_script."""
import sm108f_script as F

SLUG = "shiva-108-normal"
VOICE, RATE, PITCH = "ta-LK-KumarNeural", "+0%", "+0Hz"
CHANT_TEXT = F.CHANT_TEXT
CHANT_TAKES = [("+0%", "+0Hz"), ("+5%", "-2Hz"), ("-3%", "+0Hz")]
CHANT_PERIOD = 10.5
QUARTER_GAP = 8.0
CHANT_FADE = False
TARGET_S = None
DROP = ("தற்செயலா", "இந்த ஐந்தெழுத்து, புதிதல்ல", "மாணிக்கவாசகர்", "கும்பகோணம் என்ற பெயரே", "அந்தக் குடம் போல",
        "கும்பகோணம், ஆதி", "ஒரு ஆழ்ந்த மூச்சு", "திரையில்", "அந்த அமைதி, வெளியிலிருந்து", "முப்பது நிமிட")
SCRIPT = [it for it in F.SCRIPT if not it[0].startswith(DROP)]
SCRIPT = [(t, min(p, 6.0), *rest) if t.startswith("நூற்றியெட்டு. இப்போது") else (t, p, *rest) for t, p, *rest in SCRIPT]
SECTIONS = [
    ("__START__", ["sh_nataraja.jpg", "sh_lingam_closeup.jpg"]),
    ("இருபத்தேழு நட்சத்திரங்கள்", ["sh_shiva_parvati.png", "sh_field_lingam.jpg"]),
    ("இப்போது, இன்னொரு கேள்வி", ["sh_kannappa_lingam.jpg", "sh_shiva_niche.jpg"]),
    ("நிமிர்ந்து அமருங்கள்", ["sh_lingam_closeup.jpg"]),
    ("__CHANT__", ["sh_nataraja.jpg", "sh_field_lingam.jpg", "sh_shiva_niche_b.jpg", "sh_lingam_closeup.jpg",
                   "sh_shiva_parvati.png", "sh_kannappa_lingam.jpg", "sh_shiva_niche.jpg", "sh_nataraja.jpg"]),
    ("நூற்றியெட்டு. இப்போது", ["sh_lingam_closeup.jpg", "sh_nataraja.jpg"]),
]
SHORT_CTA_TA, SHORT_CTA_EN, SHORT_CARD = F.SHORT_CTA_TA, F.SHORT_CTA_EN, F.SHORT_CARD
