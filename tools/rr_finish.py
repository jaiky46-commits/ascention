# -*- coding: utf-8 -*-
r"""Rajaraja temples-death video: finishing steps after the voice is done (2026-11-10).
    .venv\Scripts\python tools\rr_finish.py en      write <slug>.en.srt from the voice ledger + rr_en_lines.json
    .venv\Scripts\python tools\rr_finish.py thumb   1280x720 thumbnail via tools/tk_cover.py
    .venv\Scripts\python tools\rr_finish.py pack    UPLOAD_PACK.txt (titles, description with real chapter timestamps, tags, pinned comment)
    .venv\Scripts\python tools\rr_finish.py all
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.stdout.reconfigure(encoding="utf-8")
SLUG = "rajaraja-temples-death"
P = rf"D:\Claude Project\Ascension\{SLUG}"
step = sys.argv[1] if len(sys.argv) > 1 else "all"


def ledger():
    sys.argv = ["rajaraja_render.py", SLUG, "--plan"]
    import rajaraja_render as R   # module-level code only reads argv and makes folders; main() is guarded
    cues, audio, total = R.build_ledger()
    return cues, total


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def do_en():
    cues, total = ledger()
    en = json.load(open(os.path.join(P, "rr_en_lines.json"), encoding="utf8"))
    assert len(en) == len(cues), (len(en), len(cues))
    with open(os.path.join(P, SLUG + ".en.srt"), "w", encoding="utf8") as f:
        for i, (c, e) in enumerate(zip(cues, en), 1):
            f.write(f"{i}\n{srt_time(c['start_s'])} --> {srt_time(c['end_s'] + 0.05)}\n{e}\n\n")
    print("en.srt written:", len(en), "cues,", round(total, 1), "s")


def do_thumb():
    from tk_cover import make_cover
    base = sorted(glob.glob(os.path.join(P, "Flow", "06_*.jpg")))[0]      # the empty carved throne
    out = os.path.join(P, "thumbnail_1280x720.jpg")
    make_cover(base, (1280, 720), "எப்படி இறந்தான்?!", "தஞ்சை · ராஜராஜன்", out, bias_x=0.55, bias_y=0.5, hook_lines=["எப்படி", "இறந்தான்?!"], fs_scale=0.95)
    print("thumbnail ->", out)


CHAP_TITLES = {
    "HOOK": "சுவரில் ஒரு பெயர் | The name on the wall",
    "THE EMPEROR": "கோப்பு 1: அவன் யார்? | Who was he?",
    "RAJARAJESWARAM": "கோப்பு 2: பெரிய கோயில் | The Big Temple",
    "THE CITY": "கோப்பு 3: சுவரில் எழுதிய நகரம் | A city on a wall",
    "TIRUMALAVADI": "கோப்பு 4: திருமழபாடி | Tirumazhapadi",
    "LANKA AND NAGAPATTINAM": "கோப்பு 5: கடல் கடந்த பெயர் | Lanka and Nagapattinam",
    "CHIDAMBARAM": "திருமுறை மீட்பு (மரபு) | The Tevaram story (tradition)",
    "HOW MANY": "எத்தனை கோயில்கள்? | The count",
    "1012 TO 1014": "கோப்பு 6: கடைசி ஆண்டுகள் | The last years",
    "THE SILENCE": "கோப்பு 7: மௌனம் - உடையாளூர் | The silence - Udayalur",
    "PAZHAYARAI": "கோப்பு 8: இன்னொரு கல்லறை | Another grave",
    "THE ANSWER": "தீர்ப்பு | The verdict",
}


def mmss(t):
    t = int(t); return f"{t // 60}:{t % 60:02d}"


def do_pack():
    cues, total = ledger()
    first = {}
    for c in cues:
        first.setdefault(c["chapter"], c["start_s"])
    chapters = []
    for k, t in first.items():
        chapters.append((0.0 if not chapters else t, CHAP_TITLES[k]))
    chap_txt = "\n".join(f"{mmss(t)} {name}" for t, name in chapters)
    titles = [
        "ராஜராஜ சோழன் எப்படி இறந்தார்? ஆவணமே இல்லை... சமாதி எங்கே?! | Rajaraja Chola",
        "ராஜராஜன் எத்தனை கோயில்கள் கட்டினான்? ஒன்று மட்டுமே உறுதி! | Rajaraja Chola Temples",
        "தஞ்சை கோயில் சுவரில் துணி துவைத்தவர் பெயர்... அரசன் மறைவு எங்கே? | Big Temple Mystery",
    ]
    desc = f"""தஞ்சை பெரிய கோயிலின் சுவரில், அந்தக் கோயிலுக்குத் துணி துவைத்தவரின் பெயர் கல்லில் இருக்கிறது. ஆனால் அந்தக் கோயிலைக் கட்டிய ராஜராஜ சோழன் எப்படி இறந்தான் என்பது எங்கும் எழுதப்படவில்லை. 🔥
How did Rajaraja Chola die, where was he buried, and how many temples did he really build? A source-by-source investigation that separates inscriptions from tradition.

இந்த வீடியோவில்:
{chap_txt}

இந்த வீடியோ எதைச் சொல்கிறது? ராஜராஜன் மறைவுக்கான காரணம் எந்தக் கல்வெட்டிலும் பதிவாகவில்லை. அதனால் எந்தக் காரணத்தையும் நாங்கள் சொல்லவில்லை. கல்வெட்டுச் சான்று, மரபுக் கதை, நிரூபிக்கப்படாத கூற்று என்று, ஒவ்வொன்றையும் பிரித்துக் காட்டியிருக்கிறோம்.

முக்கிய தகவல்கள்:
• தஞ்சை பெரிய கோயில்: ஆயிரத்து மூன்று வாக்கில் தொடக்கம், ஆயிரத்துப் பத்தில் குடமுழுக்கு.
• ஆயிரத்துப் பதினொன்றாம் ஆண்டுக் கல்வெட்டு: அறுநூறுக்கும் மேற்பட்ட கோயில் பணியாளர்களின் பெயர், வேலை, ஊதியம்.
• திருமழபாடி: கருவறையை இடிப்பதற்கு முன் கல்வெட்டுகளைப் படியெடுக்கச் சொன்ன உத்தரவு.
• உடையாளூர்: ராஜராஜன் பள்ளிப்படை என்ற கூற்றும், இரண்டாயிரத்துப் பத்தொன்பது ஆய்வும்.

மூலங்கள் / Sources: Wikipedia - Rajaraja I, Brihadisvara Temple, Rajendra I, Nambiyandar Nambi, Panchavan Madeviyar Pallippadai Temple; The South First (Udayalur feature); Deccan Chronicle and DT Next (2019 Udayalur survey reports); Sahapedia (Brihadisvara notes). Full claim table in the video notes.

உங்கள் கருத்து: உடையாளூர் ராஜராஜன் பள்ளிப்படை என்று நம்புகிறீர்களா? கமெண்டில் சொல்லுங்கள்!

👉 Subscribe செய்யுங்கள் | Like | Comment | Share. இப்படிப்பட்ட கோயில் வரலாறுகளை, ஆதாரத்தோடு அறிய, எங்கள் சேனலை Subscribe செய்யுங்கள். ஒவ்வொரு கோயிலும் ஒரு கதை.

Keywords: Rajaraja Chola death, Rajaraja Chola samadhi, Udayalur Rajaraja Chola, Thanjavur Big Temple history, Brihadisvara temple mystery, how many temples Rajaraja built, Chola history in Tamil, Rajendra Chola, Tirumurai Kanda Cholan, Panchavan Madevi pallippadai

#RajarajaChola #ThanjavurBigTemple #சோழர்கள் #ராஜராஜசோழன் #தஞ்சைபெரியகோயில் #TamilHistory #CholaDynasty #TempleMystery #AscensionTheSacredJourney

குறிப்பு: படங்கள் AI மூலம் உருவாக்கப்பட்ட கலைஞரின் கற்பனை (ஓவியம் – கலைஞரின் கற்பனை); அவை ஆவணப் படங்கள் அல்ல. குரல் AI. மரபுக் கதைகள் "மரபு" என்றே குறிக்கப்பட்டுள்ளன."""
    tags = ["rajaraja chola", "rajaraja chola death", "rajaraja chola samadhi", "rajaraja cholan history", "udayalur", "udayalur rajaraja chola", "thanjavur big temple",
            "brihadeeswarar temple", "brihadisvara temple history", "thanjavur periya kovil", "chola history in tamil", "chola dynasty", "rajendra chola", "tirumurai kanda cholan",
            "panchavan madevi pallippadai", "pallippadai", "how did rajaraja chola die", "how many temples rajaraja built", "tamil history", "tamil temple history",
            "temple mystery tamil", "ascension the sacred journey", "ascension tamil", "tamil documentary", "ராஜராஜ சோழன்", "தஞ்சை பெரிய கோயில்", "சோழர் வரலாறு"]
    tg = ", ".join(tags)
    pinned = ("ராஜராஜன் எத்தனை கோயில்கள் கட்டினான் என்று உங்கள் கணக்கு என்ன? ஒன்றா, இரண்டா, அதற்கு மேலா? ஆதாரத்தோடு கமெண்டில் சொல்லுங்கள்! 👇\n"
              "உடையாளூர் அவன் பள்ளிப்படை என்று நம்புகிறீர்களா? ஆம் / இல்லை / தெரியாது.")
    out = f"""# UPLOAD PACK - Rajaraja Chola: how many temples, how did he die (long video, ~{total/60:.0f} min)

FILES: {SLUG}.mp4 | {SLUG}.ta.srt | {SLUG}.en.srt | thumbnail_1280x720.jpg

TITLES (<= 100 chars; pick one)
""" + "\n".join(f"  {i}. {t}   [{len(t)} chars]" for i, t in enumerate(titles, 1)) + f"""

DESCRIPTION ({len(desc)} chars)
----------------------------------------
{desc}

----------------------------------------

TAGS ({len(tags)} tags, {len(tg)} chars)
{tg}

PINNED COMMENT (post, then Pin)
{pinned}

STUDIO CHECKLIST: Altered/synthetic content = YES (AI voice + AI images). Language Tamil. Upload the .ta.srt and .en.srt. Chapters are in the description (first at 0:00).
HONESTY: the video states no cause of death because none is recorded. Before upload, if possible, verify (a) the written findings of the 2019 Udayalur survey (Madras High Court order / The Hindu, Apr-May 2019), (b) the year of the Kandalur Salai battle. Claim table: SOURCES.md.
SHORTS (next): 2 Shorts from this long video, e.g. "washerman's name vs the emperor's death" and "the temple that fed 600 workers"; link this video in each.
"""
    open(os.path.join(P, "UPLOAD_PACK.txt"), "w", encoding="utf8").write(out)
    print("pack written: desc", len(desc), "chars,", len(tags), "tags, chapters", len(chapters), "| titles", [len(t) for t in titles])
    assert 2400 <= len(desc) <= 3000, len(desc)
    assert 25 <= len(tags) <= 27


if __name__ == "__main__":
    if step in ("en", "all"): do_en()
    if step in ("thumb", "all"): do_thumb()
    if step in ("pack", "all"): do_pack()
