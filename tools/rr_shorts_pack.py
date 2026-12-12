# -*- coding: utf-8 -*-
r"""UPLOAD_PACK.txt for Rajaraja Shorts 31 and 32 (2026-11-10).  .venv\Scripts\python tools\rr_shorts_pack.py [31 32]"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.stdout.reconfigure(encoding="utf-8")
from a10_data import NEW  # noqa: E402

PROJ = r"D:\Claude Project\Ascension\new-shorts-2026-11-06"
LINK = "[LONG VIDEO LINK]"
BASE_TAGS = ["ascension the sacred journey", "ascension tamil", "tamil temple story", "kovil varalaru", "tamil spiritual", "temple mystery tamil",
             "tamil shorts", "famous temples in tamilnadu", "hindu temple history", "temple secrets", "tamil history", "temple legend tamil", "tamil temple history"]
FACT = ("தஞ்சை பெரிய கோயில் (ராஜராஜேச்சரம்), முதலாம் ராஜராஜ சோழனால் கட்டப்பட்டது. ஆயிரத்துப் பத்தாம் ஆண்டு குடமுழுக்கு நடந்ததாகக் கருதப்படுகிறது. "
        "இதன் சுவர்களில் ராஜராஜனின் அறுபத்து நான்கு கல்வெட்டுகளும், அவன் மகன் ராஜேந்திரனின் இருபத்தொன்பது கல்வெட்டுகளும் உள்ளன. "
        "ராஜராஜன் மறைவுக்கான காரணம் எந்தக் கல்வெட்டிலும் பதிவாகவில்லை. அதனால் இந்த வீடியோவில் உறுதியானவை, மரபுக் கதைகள், தெரியாதவை என்று பிரித்துச் சொல்லியிருக்கிறோம்.")
NOTE = ("குறிப்பு: இந்த Short ஒரு முன்னோட்டம். படங்கள் AI மூலம் உருவாக்கப்பட்ட கலைஞரின் கற்பனை (ஓவியம் – கலைஞரின் கற்பனை); அவை ஆவணப் படங்கள் அல்ல. குரல் AI. "
        "மரபுக் கதைகள் \"மரபு\" என்றே குறிக்கப்பட்டுள்ளன. முழு ஆதாரங்கள், நீண்ட வீடியோவின் விவரத்தில் உள்ளன.")

META = {
    31: dict(en="Rajaraja Chola's death is recorded in no inscription, yet the washerman who served his temple has his name carved in stone. What do we really know, and what is only a story?",
             titles=["ராஜராஜ சோழன் எப்படி இறந்தார்? துணி துவைத்தவர் பெயர் கல்லில்... | Rajaraja Chola Death",
                     "தஞ்சை கோயில் சுவரில் பெயர் இருக்கு, அரசன் மரணம் எங்கே?! | Big Temple Mystery",
                     "ராஜராஜன் சமாதி எங்கே? உடையாளூர் உண்மையா?! | Rajaraja Chola Samadhi"],
             bullets=["தஞ்சை பெரிய கோயில் சுவரில் பணியாளர்களின் பெயர்கள்", "ராஜராஜன் இறுதி ஆண்டுகள் பற்றிய கல்வெட்டுச் சான்று", "மௌனத்தைச் சுற்றி வளர்ந்த கதைகள்: சித்தரின் சாபம், உடையாளூர்",
                      "இரண்டாயிரத்துப் பத்தொன்பதில் நடந்த உடையாளூர் ஆய்வு", "மனைவிக்கு ஒரு பள்ளிப்படைக் கோயில், ராஜராஜனுக்கு?"],
             kw="Rajaraja Chola death, Rajaraja Chola samadhi, Udayalur, Thanjavur Big Temple, Brihadisvara, Panchavan Madevi pallippadai, Chola history Tamil",
             tags=["rajaraja chola", "rajaraja chola death", "how did rajaraja chola die", "rajaraja chola samadhi", "udayalur", "udayalur rajaraja chola", "thanjavur big temple",
                   "brihadeeswarar temple", "chola history in tamil", "rajendra chola", "pallippadai", "ராஜராஜ சோழன்", "தஞ்சை பெரிய கோயில்"],
             hashtags="#Shorts #RajarajaChola #ThanjavurBigTemple #ராஜராஜசோழன் #சோழர்கள் #TempleMystery #TamilHistory #AscensionTheSacredJourney",
             pinned="உடையாளூர் ராஜராஜன் பள்ளிப்படை என்று நம்புகிறீர்களா? ஆம் / இல்லை / தெரியாது. கமெண்டில் சொல்லுங்கள்! 👇"),
    32: dict(en="On the Thanjavur Big Temple wall, an inscription lists more than six hundred people with their names, jobs and wages. A city written in stone, and one question it cannot answer.",
             titles=["தஞ்சை கோயில் சுவரில் அறுநூறு பெயர்கள்?! யார் இவர்கள்? | Big Temple Inscription",
                     "ஆயிரம் ஆண்டுக் கல்வெட்டு: கோயிலில் துணி துவைத்தவர் முதல் நடனப் பெண் வரை | Thanjavur",
                     "ராஜராஜன் எத்தனை கோயில்கள் கட்டினான்? கணக்கு இல்லை?! | Rajaraja Chola Temples"],
             bullets=["ஆயிரத்துப் பதினொன்றாம் ஆண்டுக் கல்வெட்டுப் பட்டியல்", "பூசாரிகள் முதல் கணக்கர்கள் வரை, பெயர், வேலை, ஊதியம்", "நிலமாக வழங்கப்பட்ட ஊதியம்",
                      "ஜார்ஜ் மிச்செல் கருத்து: ஒரு பெரிய அறக்கொடை நிறுவனம்", "ராஜராஜன், ராஜேந்திரன் கல்வெட்டுகளின் எண்ணிக்கை", "எத்தனை கோயில்கள் என்ற கேள்வி"],
             kw="Thanjavur Big Temple inscription, Brihadisvara temple workers, Rajaraja Chola temples, Chola temple administration, George Michell, Tamil inscriptions",
             tags=["thanjavur big temple", "brihadeeswarar temple", "thanjavur inscription", "rajaraja chola", "how many temples rajaraja built", "chola temple workers",
                   "chola inscriptions", "chola history in tamil", "periya kovil", "ராஜராஜ சோழன்", "தஞ்சை பெரிய கோயில்", "கல்வெட்டு"],
             hashtags="#Shorts #ThanjavurBigTemple #RajarajaChola #கல்வெட்டு #தஞ்சைபெரியகோயில் #CholaHistory #TamilHistory #AscensionTheSacredJourney",
             pinned="ராஜராஜன் எத்தனை கோயில்கள் கட்டினான் என்று உங்கள் கணக்கு என்ன? கமெண்டில் சொல்லுங்கள்! 👇"),
}


def build(n):
    N, M = NEW[n], META[n]
    L = [t for t, _, _ in N["lines"][:-2]]
    k = len(L)
    p1, p2, p3 = " ".join(L[:4]), " ".join(L[4:9]), " ".join(L[-8:])
    link = "▶️ முழு வீடியோ (இந்த Short-க்குக் கீழே இணைக்கப்பட்டுள்ளது): " + LINK
    parts = [f"{N['cover']} 🔥 {L[0]}", f"Rajaraja Chola teaser: {M['en']} Full investigation: watch the full video linked below.", "",
             p1, "", p2, "", p3, "", FACT, "", "இந்த Short-இல் வருவது:"] + ["• " + b for b in M["bullets"]] + \
            ["", link, "", "👉 Subscribe செய்யுங்கள் | Like | Comment | Share", "",
             "இப்படிப்பட்ட கோயில் வரலாறுகளையும், கல்வெட்டுச் சான்றுகளையும் தெரிந்துகொள்ள, எங்கள் சேனலை Subscribe செய்யுங்கள். ஒவ்வொரு கோயிலும் ஒரு கதை.", "",
             "Keywords: " + M["kw"], "", M["hashtags"], "", NOTE]
    desc = "\n".join(parts)
    tags = (M["tags"] + BASE_TAGS)[:27]
    tl = "\n".join(f"  {i + 1}. {t}   [{len(t)} chars]" for i, t in enumerate(M["titles"]))
    assert all(len(t) <= 100 for t in M["titles"]), [len(t) for t in M["titles"]]
    out = f"""# UPLOAD PACK - Rajaraja Chola Short: {N['cover']}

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

STUDIO CHECKLIST: set the Rajaraja long video ({LINK}) as Related video. Altered/synthetic content = YES (AI voice + AI images). Language Tamil. Upload the .ta.srt and .en.srt. Replace [LONG VIDEO LINK] in the description and pinned comment once the long video URL exists.
"""
    os.makedirs(os.path.join(PROJ, f"short-{n}"), exist_ok=True)
    p = os.path.join(PROJ, f"short-{n}", "UPLOAD_PACK.txt")
    open(p, "w", encoding="utf-8").write(out)
    return len(desc), len(tags), p


if __name__ == "__main__":
    ids = [int(a) for a in sys.argv[1:]] or sorted(META)
    for n in ids:
        d, t, p = build(n)
        print(f"Short {n}: description {d} chars, {t} tags -> {p}" + ("" if 2400 <= d <= 3000 else "   <-- LENGTH OUT OF 2400-3000"))
