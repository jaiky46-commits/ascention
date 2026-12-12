# -*- coding: utf-8 -*-
r"""Ramayana-south (2 parts) inserts: HyperFrames route maps, tradition-vs-record cards, stat cards, timelines + a Blender map test frame.
Anchored to the voice ledger when it exists (tools/ascension_render.build_ledger), otherwise to an ESTIMATE (0.40 s/word) read from NARRATION.md.

    .venv\Scripts\python tools\ramayana_inserts.py ramayana-south-part1 plan            # where every insert lands
    .venv\Scripts\python tools\ramayana_inserts.py ramayana-south-part1 relief          # relief map backgrounds (AWS terrain tiles) -> <project>\inserts\relief_*.jpg
    .venv\Scripts\python tools\ramayana_inserts.py ramayana-south-part1 hf [ids...]     # render -> <project>\inserts\<id>.mp4 (+ s_<id>.jpg still)
    .venv\Scripts\python tools\ramayana_inserts.py ramayana-south-part1 write           # write inserts\plan.json for ascension_render
    .venv\Scripts\python tools\ramayana_inserts.py ramayana-south-part1 blender         # ONE low-res Blender test frame -> <project>\maps\B_test.png

Never run next to a voice job or a long render (memory)."""
import json, math, os, re, shutil, subprocess, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
A = r"D:\Claude Project\Ascension"
SLUG = sys.argv[1]
PROJ = os.path.join(A, SLUG)
OUT = os.path.join(PROJ, "inserts")
import hf_inserts as HF
import map3d as M3

# --------------------------------------------------------------------------- places (approximate, to be re-checked at build)
PL = {
    "bhadra": ("பத்ராசலம்", 17.668, 80.893), "lepakshi": ("லேபாட்சி", 13.804, 77.608), "vaith": ("வைத்தீஸ்வரன் கோயில்", 11.193, 79.700),
    "hampi": ("ஹம்பி", 15.335, 76.462), "tpulla": ("திருப்புல்லாணி", 9.270, 78.940),
    "devi": ("தேவிபட்டினம்", 9.480, 78.995), "dhanu": ("தனுஷ்கோடி", 9.176, 79.420), "rames": ("ராமேஸ்வரம்", 9.288, 79.317),
    "vedar": ("வேதாரண்யம்", 10.372, 79.850), "kumba": ("கும்பகோணம்", 10.960, 79.375),
}
BOX_WIDE = (8.7, 18.0, 72.0, 85.4)       # lat0, lat1, lon0, lon1  -> 1100 x 780 panel
BOX_SOUTH = (8.6, 11.4, 77.46, 81.44)
PW, PH = 1100, 780


# --------------------------------------------------------------------------- timing markers
class Tm:
    """A moment on the voice clock: start of a cue (prefix, nth match, exact = whole line) or of its `word`-th word."""
    def __init__(self, prefix, word=None, nth=0, exact=False, off=0.1):
        self.prefix, self.word, self.nth, self.exact, self.off = prefix, word, nth, exact, off


def estimated_ledger():
    lines, chap = [], None
    for ln in open(os.path.join(PROJ, "NARRATION.md"), encoding="utf8").read().splitlines():
        if ln.startswith("## "):
            chap = ln[3:].strip(); continue
        if chap is None or not ln.strip():
            continue
        lines.append((chap, ln.strip()))
    cues, t, prev = [], 0.5, None
    for chap, text in lines:
        t += 0.25 if prev == chap else 0.75
        ws = text.split()
        dur = 0.40 * len(ws) + 0.25
        wt = np.array([len(w) + (4 if re.search(r"[.?!,:]$", w) else 0) for w in ws], float)
        edges = t + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * dur
        cues.append({"chapter": chap, "text": text, "start_s": t, "end_s": t + dur,
                     "words": [{"text": w, "t0": float(edges[i]), "t1": float(edges[i + 1])} for i, w in enumerate(ws)]})
        t += dur; prev = chap
    return cues, t + 1.5


def get_ledger():
    try:
        import ramayana_render as R          # female-voice ledger (manifests_female / omni_cache_female)
        cues, _, total = R.build_ledger()
        return cues, total, "voice ledger"
    except BaseException as ex:                 # voice not rendered yet (SystemExit STOP) or any ledger problem -> estimate
        print('ledger fallback:', repr(ex)[:200])
        cues, total = estimated_ledger()
        return cues, total, "ESTIMATE 0.40 s/word (voice not generated yet)"


def find(cues, prefix, nth=0, exact=False):
    hits = [c for c in cues if (c["text"] == prefix if exact else c["text"].startswith(prefix))]
    assert len(hits) > nth, ("no cue", prefix, nth)
    return hits[nth]


def at(cues, m, t0):
    c = find(cues, m.prefix, m.nth, m.exact)
    base = c["words"][m.word]["t0"] if m.word is not None else c["start_s"]
    return round(max(0.1, base - t0 + m.off), 2)


def walk(o, cues, t0):
    if isinstance(o, Tm):
        return at(cues, o, t0)
    if isinstance(o, dict):
        return {k: walk(v, cues, t0) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [walk(v, cues, t0) for v in o]
    return o


def pin(key, t, side="r", hot=False, nolabel=False, label=None):
    n, la, lo = PL[key]
    return dict(label=label or n, lat=la, lon=lo, at=t, side=side, hot=hot, nolabel=nolabel)


def prelit(key, side="r", nolabel=False):
    return pin(key, None, side, nolabel=nolabel)


NOTE = "கதை வரிசை · வரலாற்றுப் பாதை அல்ல"
TAG_MAP = "தோராய வரைபடம்"
TRAD, REC = "#ffb347", "#5fd3c4"


def S(prefix, nth=0, exact=False):
    return dict(prefix=prefix, nth=nth, exact=exact)


# id, a (start cue), off, to (last cue to cover) or dur, tpl, params.   Tm(...) are turned into seconds on the clip clock.
PLANS = {
    "ramayana-south-part1": [
        dict(id="H1", a=S("இரண்டையும் கலக்காமல் நடப்போம்"), dur=9.5, tpl="route", relief="wide",
             p=dict(title="வடக்கிலிருந்து தெற்கு", tag=TAG_MAP, note=NOTE, box=BOX_WIDE, pins=[
                 pin("bhadra", 1.2, "l"), pin("lepakshi", 2.6, "l"), pin("vaith", 4.0, "r"), pin("hampi", 5.4, "l"), pin("tpulla", 6.8, "r", hot=True)])),
        dict(id="H2", a=S("பதிவு என்ன சொல்கிறது? இங்கேதான்"), to=S("இப்போது ஒன்று கவனியுங்கள்"), tpl="cards",
             p=dict(title="பத்ராசலம்", k=1, n=5, tag="மரபு × பதிவு",
                    left=dict(head="மரபு", col=TRAD, lines=[("பத்திரன் தவம் – பெயருக்கு மூலம்", 0.9), ("பொக்கல தம்மக்கா – சிறு மண்டபம்", 1.5),
                                                          ("கோபண்ணா சிறை – 12 அல்லது 14 ஆண்டுகள்", 2.1, "unv")]),
                    right=dict(head="பதிவு", col=REC, lines=[("கஞ்சர்ல கோபண்ணா · 17ஆம் நூற்றாண்டு", Tm("இன்றைய பெரிய கோயிலுடன்")),
                                                           ("கோல்கொண்டா அரசின் வருவாய் அதிகாரி", Tm("அவர் ஒரு அரசு அதிகாரி")),
                                                           ("கட்டினாரா? பழுது பார்த்தாரா?", Tm("இப்போது ஒன்று கவனியுங்கள்"), "unv")]))),
        dict(id="H3", a=S("இப்போது பதிவு.", 0), to=S("கட்டியவர்கள் விருபண்ணாவும்"), tpl="cards",
             p=dict(title="லேபாட்சி", k=2, n=5, tag="மரபு × பதிவு",
                    left=dict(head="மரபு", col=TRAD, lines=[("ஜடாயு விழுந்தார் – 'லே பக்ஷி'", 0.9), ("இரண்டு பெயர்க்கதைகள் – ஆய்வாளர் உறுதி செய்யவில்லை", 1.6, "unv")]),
                    right=dict(head="பதிவு", col=REC, lines=[("வீரபத்திரர் கோயில் – விஜயநகர காலம்", Tm("இங்குள்ள வீரபத்திரர்")),
                                                           ("ஆண்டு: பெரும்பாலும் 1530கள் – கருத்து வேறுபடும்", Tm("இங்குள்ள வீரபத்திரர்", off=3.2), "unv"),
                                                           ("கட்டியவர்கள்: விருபண்ணா, வீரண்ணா", Tm("கட்டியவர்கள் விருபண்ணாவும்"))]))),
        dict(id="H4", a=S("இப்போது பதிவு.", 1), to=S("ஆனால் அந்தப் பாடல்களில்"), tpl="cards",
             p=dict(title="வைத்தீஸ்வரன் கோயில்", k=3, n=5, tag="மரபு × பதிவு",
                    left=dict(head="மரபு", col=TRAD, lines=[("ராமனும் இலக்குவனும் ஜடாயுவுக்கு இறுதிக் கடன்", 0.9), ("ஜடாயு குண்டம் – தீர்த்தம்", 1.6),
                                                          ("புள்ளிருக்குவேளூர் – ஒரு விளக்கம்", 2.2, "unv")]),
                    right=dict(head="பதிவு", col=REC, lines=[("தேவாரப் பாடல் பெற்ற தலம்", Tm("இந்தக் கோயில் தேவாரப்")),
                                                           ("7ஆம் நூற்றாண்டு · சம்பந்தர், நாவுக்கரசர்", Tm("இந்தக் கோயில் தேவாரப்", off=2.4)),
                                                           ("பாடல்களில் ஜடாயு கதை? – உறுதி செய்ய முடியவில்லை", Tm("ஆனால் அந்தப் பாடல்களில்"), "unv")]))),
        dict(id="H5", a=S("நேர்மையான பதில் இது."), to=S("இரண்டும் உண்மையாக இருக்க முடியாது"), tpl="cards",
             p=dict(title="பறவை எங்கே விழுந்தது?", tag="மரபு × பதிவு", foot=("இரண்டும் உண்மையாக இருக்க முடியாது", Tm("இரண்டும் உண்மையாக இருக்க முடியாது")),
                    left=dict(head="லேபாட்சி · ஆந்திரா", col=TRAD, lines=[("மரபு: உண்டு", Tm("இரண்டு இடத்திலும் மரபு")), ("அக்காலத்து நேரடிப் பதிவு: இல்லை", Tm("இரண்டு இடத்திலும் மரபு", off=1.9), "bad")]),
                    right=dict(head="வைத்தீஸ்வரன் · தமிழ்நாடு", col=TRAD, lines=[("மரபு: உண்டு", Tm("இரண்டு இடத்திலும் மரபு", off=0.7)),
                                                                                    ("அக்காலத்து நேரடிப் பதிவு: இல்லை", Tm("இரண்டு இடத்திலும் மரபு", off=2.6), "bad")]))),
        dict(id="H6", a=S("ஹம்பி, விஜயநகரப் பேரரசின் தலைநகரம்"), to=S("இங்குள்ள ஹசார ராமர்"), tpl="timeline",
             p=dict(title="ஹம்பி · விஜயநகரப் பேரரசு", tag="வரலாற்றுப் பதிவு", line_y=470, foot_top=770,
                    nodes=[("14ஆம் நூற்றாண்டு", "தலைநகரம் தொடக்கம்", Tm("ஹம்பி, விஜயநகரப் பேரரசின் தலைநகரம்", word=4)),
                           ("16ஆம் நூற்றாண்டு", "உச்சம்", Tm("ஹம்பி, விஜயநகரப் பேரரசின் தலைநகரம்", word=7))],
                    foot=("ஹசார ராமர் கோயில் – சுவரில் ராமாயணச் செதுக்கல்", Tm("இங்குள்ள ஹசார ராமர்")))),
        dict(id="H7", a=S("ஒரு தெளிவான உண்மையையும் சொல்கிறேன்"), to=S("அது நம்பிக்கை. ஆனால் அந்த நம்பிக்கை"), tpl="cards",
             p=dict(title="ஹம்பி = கிஷ்கிந்தையா?", k=4, n=5, tag="மரபு × பதிவு",
                    left=dict(head="மரபு", col=TRAD, lines=[("பம்பா ஆறு · மாதங்க மலை · அஞ்சனாத்ரி", 0.9), ("மாலியவந்த மலையில் மழைக்காலம்", 1.5)]),
                    right=dict(head="பதிவு", col=REC, lines=[("வால்மீகியின் கிஷ்கிந்தை இதுவே என்பதற்குக் கல்வெட்டுச் சான்று: இல்லை", Tm("வால்மீகி எழுதிய கிஷ்கிந்தை"), "bad")]),
                    foot=("அது நம்பிக்கை", Tm("அது நம்பிக்கை. ஆனால் அந்த நம்பிக்கை")))),
        dict(id="H8", a=S("பதிவு என்ன சொல்கிறது?", 1, True), to=S("இந்தக் கோயிலின் சரியான கட்டுமான"), tpl="cards",
             p=dict(title="திருப்புல்லாணி", k=5, n=5, tag="மரபு × பதிவு",
                    left=dict(head="மரபு", col=TRAD, lines=[("தர்ப்பைப் புல்லில் படுத்து, கடலிடம் வேண்டுதல்", 0.9), ("மூன்று நாள் / ஏழு நாள் – நூல்கள் வேறுபடும்", 1.6, "unv")]),
                    right=dict(head="பதிவு", col=REC, lines=[("108 திவ்ய தேசங்களில் ஒன்று · திருமங்கை ஆழ்வார் பாடல்", Tm("இது நூற்றெட்டு திவ்ய")),
                                                           ("8–14ஆம் நூற்றாண்டு கல்வெட்டுகள்? – ஆதாரங்கள் முரண்படும்", Tm("கோயிலில் எட்டாம் நூற்றாண்டு"), "unv"),
                                                           ("கட்டுமான ஆண்டு – உறுதி செய்ய முடியவில்லை", Tm("இந்தக் கோயிலின் சரியான கட்டுமான"), "unv")]))),
        dict(id="H9", a=S("ஒரு ஆற்றங்கரை. ஒரு பறவை."), dur=9.0, tpl="route", relief="wide",
             p=dict(title="ஐந்து கோயில்கள்", tag=TAG_MAP, note=NOTE, box=BOX_WIDE, pins=[
                 pin("bhadra", Tm("ஒரு ஆற்றங்கரை. ஒரு பறவை.", word=1, off=0.0), "l"), pin("lepakshi", Tm("ஒரு ஆற்றங்கரை. ஒரு பறவை.", word=3, off=0.0), "l"),
                 pin("vaith", Tm("ஒரு ஆற்றங்கரை. ஒரு பறவை.", word=3, off=1.5), "r"), pin("hampi", Tm("ஒரு ஆற்றங்கரை. ஒரு பறவை.", word=5, off=0.0), "l"),
                 pin("tpulla", Tm("ஒரு ஆற்றங்கரை. ஒரு பறவை.", word=7, off=0.0), "r", hot=True)])),
        dict(id="H10", a=S("கீழே உங்கள் நினைவைச் சொல்லுங்கள்"), to=S("இரண்டாம் பாகத்தில் சந்திப்போம்"), tpl="ask",
             p=dict(icon="comment", size=60, lines=[("இந்த ஐந்தில் எந்தக் கோயிலுக்குப் போயிருக்கிறீர்கள்?", Tm("கீழே உங்கள் நினைவைச் சொல்லுங்கள்", word=4)),
                                                    ("அங்கே என்ன பார்த்தீர்கள்?", Tm("கீழே உங்கள் நினைவைச் சொல்லுங்கள்", word=10))],
                    cta=("கமெண்டில் சொல்லுங்கள்", Tm("இரண்டாம் பாகத்தில் சந்திப்போம்", off=-0.2)))),
    ],
    "ramayana-south-part2": [
        dict(id="H1", a=S("இது தொடரின் இரண்டாம் பாகம்."), dur=10.0, tpl="route", relief="south",
             p=dict(title="மீதி ஐந்து கோயில்கள்", tag=TAG_MAP, note=NOTE, box=BOX_SOUTH, pins=[
                 pin("devi", 1.3, "t"), pin("dhanu", 2.8, "r"), pin("rames", 4.2, "l"), pin("vedar", 5.6, "r"), pin("kumba", 7.0, "r", hot=True)])),
        dict(id="H2", a=S("இங்கே ஒரு தெளிவான உண்மையையும்"), to=S("அது நம்பிக்கை."), tpl="cards",
             p=dict(title="நவபாஷாணம் · தேவிபட்டினம்", k=1, n=5, tag="மரபு × பதிவு",
                    left=dict(head="மரபு", col=TRAD, lines=[("ராமனே களிமண்ணால் ஒன்பது கிரகங்கள்", 0.9), ("முன்பு உப்பூரில் விநாயகர் வழிபாடு", 1.5)]),
                    right=dict(head="பதிவு · குறிப்புகள்", col=REC, lines=[("சதுர அமைப்பு · நடுவில் சூரியன்", 1.0),
                                                                        ("ராமன் வைத்தான் என்பதற்கு வரலாற்று, தொல்லியல் சான்று: இல்லை", Tm("அந்தக் கற்களை ராமன்"), "bad")]),
                    foot=("அது நம்பிக்கை", Tm("அது நம்பிக்கை.", off=0.0)))),
        dict(id="H3", a=S("ஆயிரத்து தொள்ளாயிரத்து அறுபத்து நான்கு"), to=S("தனுஷ்கோடி ஊர் கடலுக்குள்"), tpl="bignum",
             p=dict(title="தனுஷ்கோடி · டிசம்பர்", n=1964, plain=True, label="ஆண்டு", tag="பதிவு", at_s=0.7, span=2.0,
                    sub="காற்று மணிக்கு 280 கிமீ வரை – ஒரு குறிப்பு", sub_s=Tm("ஒரு குறிப்பு சொல்கிறது"),
                    sub2="1,800க்கு மேல் உயிரிழப்பு – எண்ணிக்கை வேறுபடலாம்", sub2_s=Tm("இறந்தவர்கள் ஆயிரத்து எண்ணூறுக்கும்"))),
        dict(id="H4", a=S("அந்த ஊரில் இந்தக் கோயில் மட்டும்"), to=S("ஏன் அது தப்பியது"), tpl="cards",
             p=dict(title="கோயில் மட்டும் எஞ்சியதா?", tag="மரபு × பதிவு",
                    left=dict(head="பல தளங்கள் சொல்கின்றன", col=TRAD, lines=[("தனுஷ்கோடியில் இந்தக் கோயில் மட்டும் நின்றது", 0.9)]),
                    right=dict(head="உறுதிப்பாடு", col=REC, lines=[("உறுதி செய்யும் தனிப்பட்ட அரசுப் பதிவு – கிடைக்கவில்லை", Tm("இந்த வரியை நான் கவனமாகச்"), "bad"),
                                                                 ("தப்பிய காரணம் (அமைப்பு?) – ஆதாரம் இல்லை", Tm("ஏன் அது தப்பியது"), "unv")]))),
        dict(id="H5", a=S("ராமநாதபுரம் சேதுபதிகள் இதை"), to=S("அந்தப் பிரகாரத்துக்குச் சொக்கட்டான்"), tpl="timeline",
             p=dict(title="ராமநாதபுரம் சேதுபதிகள்", tag="வரலாற்றுப் பதிவு", line_y=480, foot_top=790,
                    nodes=[("17ஆம் நூற்றாண்டு", "தளவாய் சேதுபதி – கிழக்குக் கோபுரத்தின் ஒரு பகுதி", Tm("பதினேழாம் நூற்றாண்டில், தளவாய்")),
                           ("18ஆம் நூற்றாண்டு பிற்பகுதி", "முத்துராமலிங்க சேதுபதி – மூன்றாம் பிரகாரம்", Tm("பதினெட்டாம் நூற்றாண்டின் பிற்பகுதியில்"))],
                    foot=("சொக்கட்டான் மண்டபம் · ஆண்டுகள் குறிப்புகளில் வேறுபடும்", Tm("அந்தப் பிரகாரத்துக்குச் சொக்கட்டான்")))),
        dict(id="H6", a=S("இந்தப் பிரகாரங்களின் மொத்த நீளம்"), to=S("ஏறத்தாழ ஆயிரத்து இருநூறு தூண்கள்"), tpl="bignum",
             p=dict(title="ராமேஸ்வரம் · பிரகாரங்கள்", n=3800, label="அடி – மொத்த நீளம்", tag="ஏறத்தாழ · குறிப்புகள்", at_s=0.6, span=2.0,
                    sub="ஏறத்தாழ 1,200 தூண்கள்", sub_s=Tm("ஏறத்தாழ ஆயிரத்து இருநூறு தூண்கள்"))),
        dict(id="H7", a=S("பதிவு என்ன சொல்கிறது?", 2, True), to=S("நூறுக்கும் குறைவான தொண்டர்கள்"), tpl="cards",
             p=dict(title="வேதாரண்யம்", k=4, n=5, tag="மரபு × பதிவு",
                    left=dict(head="மரபு", col=TRAD, lines=[("வேதங்கள் வழிபட்டு கதவு மூடியது", 0.8), ("அப்பர் பாட, கதவு திறந்தது", 1.3), ("ராமர் பாதம் – நம்பிக்கை", 1.8, "unv")]),
                    right=dict(head="பதிவு", col=REC, lines=[("திருமறைக்காடு – தேவாரம், 7ஆம் நூற்றாண்டு", 1.0),
                                                           ("ஏப்ரல் 1930 · ராஜாஜி உப்புச் சட்ட மீறல்", Tm("ஆயிரத்து தொள்ளாயிரத்து முப்பது, ஏப்ரல்")),
                                                           ("~150 மைல் · 15 நாட்கள்", Tm("ஏறத்தாழ நூற்றைம்பது மைல்")),
                                                           ("தொண்டர்கள் 100க்கும் குறைவு – எண்ணிக்கை வேறுபடும்", Tm("நூறுக்கும் குறைவான தொண்டர்கள்"), "unv")]))),
        dict(id="H8", a=S("இந்தக் கோயிலைக் கட்டியவர் கோவிந்த தீட்சிதர்"), to=S("இந்த மன்னர்களின் ஆண்டுகளில்"), tpl="timeline",
             p=dict(title="கும்பகோணம் ராமசுவாமி கோயில் · தஞ்சை நாயக்கர்", tag="வரலாற்றுப் பதிவு", line_y=480, foot_top=790,
                    nodes=[("கோவிந்த தீட்சிதர்", "தஞ்சை நாயக்கர் அமைச்சர்", Tm("இந்தக் கோயிலைக் கட்டியவர் கோவிந்த தீட்சிதர்")),
                           ("16ஆம் நூற்றாண்டு – தொடக்கம்", "அச்சுதப்ப நாயக்கர் காலம்", Tm("காலம், பதினாறாம் நூற்றாண்டு", word=3)),
                           ("முடிவு", "ரகுநாத நாயக்கர் காலம்", Tm("காலம், பதினாறாம் நூற்றாண்டு", word=7))],
                    foot=("ஆண்டுகள் பொருந்தவில்லை · நூற்றாண்டு மட்டுமே", Tm("இந்த மன்னர்களின் ஆண்டுகளில்")))),
        dict(id="H9", a=S("குடிசை. பறவை. மலை. படுக்கை."), dur=11.5, tpl="route", relief="wide",
             p=dict(title="பத்து கோயில்கள்", tag=TAG_MAP, note="கதை வரிசை · வரலாற்றுப் பாதை அல்ல", box=BOX_WIDE, pins=[
                 pin("bhadra", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=0, off=0.0), "l"),
                 pin("lepakshi", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=1, off=0.0), "l"),
                 pin("vaith", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=1, off=0.9), "r"),
                 pin("hampi", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=2, off=0.0), "l"),
                 pin("tpulla", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=3, off=0.0), "l"),
                 pin("devi", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=5, off=0.0), nolabel=True),
                 pin("dhanu", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=6, off=0.0), nolabel=True),
                 pin("rames", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=8, off=0.0), nolabel=True),
                 pin("vedar", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=9, off=0.0), "r"),
                 pin("kumba", Tm("குடிசை. பறவை. மலை. படுக்கை.", word=10, off=0.0), "r", hot=True)])),
        dict(id="H10", a=S("நீங்கள் எந்தக் கோயிலுக்குப் போயிருக்கிறீர்கள்?"), to=S("இந்தத் தொடரை நீங்கள் ரசித்திருந்தால்"), tpl="ask",
             p=dict(icon="comment", size=60, lines=[("நீங்கள் எந்தக் கோயிலுக்குப் போயிருக்கிறீர்கள்?", Tm("நீங்கள் எந்தக் கோயிலுக்குப் போயிருக்கிறீர்கள்?", off=0.0)),
                                                    ("அங்கே உங்கள் நினைவு என்ன?", Tm("நீங்கள் எந்தக் கோயிலுக்குப் போயிருக்கிறீர்கள்?", word=4))],
                    cta=("கீழே சொல்லுங்கள்", Tm("நீங்கள் எந்தக் கோயிலுக்குப் போயிருக்கிறீர்கள்?", word=8)))),
    ],
}


def resolve(cues):
    out = []
    for e in PLANS[SLUG]:
        a = e["a"]
        c = find(cues, a["prefix"], a["nth"], a["exact"])
        t0 = max(0.0, c["start_s"] + e.get("off", 0.0))
        if "to" in e:
            z = e["to"]
            t1 = find(cues, z["prefix"], z["nth"], z["exact"])["end_s"] + 0.8
        else:
            t1 = t0 + e["dur"]
        dur = round(t1 - t0, 2)
        out.append(dict(id=e["id"], t0=round(t0, 2), t1=round(t1, 2), dur=dur, tpl=e["tpl"], relief=e.get("relief"), p=walk(e["p"], cues, t0)))
    out.sort(key=lambda i: i["t0"])
    for a, b in zip(out, out[1:]):
        if a["t1"] > b["t0"] - 0.05:
            assert a["t1"] - b["t0"] < 1.5, ("insert windows overlap", a["id"], b["id"], a["t1"], b["t0"])
            a["t1"] = round(b["t0"] - 0.05, 2); a["dur"] = round(a["t1"] - a["t0"], 2)
    return out


# --------------------------------------------------------------------------- relief backgrounds
def relief(box, z, exag, out_jpg, gamma=0.6):
    lat0, lat1, lon0, lon1 = box
    lats = np.linspace(lat1, lat0, PH); lons = np.linspace(lon0, lon1, PW)
    n = 2 ** z
    tx = (lons + 180) / 360 * n
    ty = (1 - np.log(np.tan(np.radians(lats)) + 1 / np.cos(np.radians(lats))) / math.pi) / 2 * n
    x0, x1, y0, y1 = int(tx.min()), int(tx.max()), int(ty.min()), int(ty.max())
    big = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            big[(yy - y0) * 256:(yy - y0 + 1) * 256, (xx - x0) * 256:(xx - x0 + 1) * 256] = M3.get_tile(z, xx, yy)
    MX, MY = np.meshgrid(((tx - x0) * 256).astype(np.float32), ((ty - y0) * 256).astype(np.float32))
    Hh = cv2.remap(big, MX, MY, cv2.INTER_CUBIC)
    land = Hh > 1
    hmax = max(60.0, float(np.percentile(Hh[land], 99.5)))
    rgb = M3.palette((np.clip(Hh, 0, None) / hmax) ** gamma)
    d = np.clip(-Hh / 150.0, 0, 1)[:, :, None]
    sea = np.array([0.10, 0.40, 0.44]) * (1 - d) + np.array([0.035, 0.15, 0.20]) * d
    rgb = np.where(land[:, :, None], rgb, sea)
    kx = (lon1 - lon0) * 111.32 * math.cos(math.radians((lat0 + lat1) / 2)) * 1000 / PW
    ky = (lat1 - lat0) * 110.57 * 1000 / PH
    g = cv2.GaussianBlur(np.where(land, Hh, 0) * exag, (0, 0), 1.2)
    gy, gx = np.gradient(g, ky, kx)                 # rows run north->south, so d/d(south) = gy
    nx, ny, nz = -gx, gy, np.ones_like(gx)          # ny: +north
    L = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    az, alt = math.radians(315), math.radians(35)
    sh = np.clip((nx * math.sin(az) * math.cos(alt) + ny * math.cos(az) * math.cos(alt) + nz * math.sin(alt)) / L, 0, 1)
    mult = 0.55 + 0.75 * np.clip((sh - 0.45) / 0.55, -0.4, 1.0)
    rgb = np.where(land[:, :, None], rgb * mult[:, :, None], rgb)
    # coast glow so the shape reads at a glance
    edge = cv2.Canny((land * 255).astype(np.uint8), 50, 150)
    edge = cv2.GaussianBlur(edge.astype(np.float32) / 255, (0, 0), 1.6)[:, :, None]
    rgb = np.clip(rgb + edge * np.array([0.35, 0.30, 0.18]), 0, 1)
    cv2.imwrite(out_jpg, (rgb[:, :, ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("relief", out_jpg, f"z{z} h {Hh.min():.0f}..{Hh.max():.0f}", flush=True)


def make_relief():
    os.makedirs(OUT, exist_ok=True)
    relief(BOX_WIDE, 7, 9.0, os.path.join(OUT, "relief_wide.jpg"))
    relief(BOX_SOUTH, 9, 30.0, os.path.join(OUT, "relief_south.jpg"), gamma=0.5)


# --------------------------------------------------------------------------- Blender test frame (illustrative)
def blender_test():
    """One 960x540 test frame, using the existing map3d pipeline. Part 1: the five-temple route over the real terrain (pins, story-order ribbon).
    Part 2: Palk Strait at Devipattinam with the nine stones as an ILLUSTRATIVE 3x3 pin grid (not to scale)."""
    out = os.path.join(PROJ, "maps"); work = os.path.join(out, "_B"); shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    GOLD, FIRE, IVORY = M3.GOLD, M3.FIRE, M3.IVORY
    if SLUG.endswith("part1"):
        lat0, lon0, half, ex = 13.4, 78.7, 640, 7.0
        H = M3.height_grid(lat0, lon0, half, 360)
        P = {k: M3.loc(PL[k][1], PL[k][2], lat0, lon0) for k in ("bhadra", "lepakshi", "vaith", "hampi", "tpulla")}
        order = ["bhadra", "lepakshi", "vaith", "hampi", "tpulla"]
        pins, labels = [], []
        for i, k in enumerate(order):
            hot = k == "tpulla"
            pins.append(dict(x=P[k][0], y=P[k][1], h=42, r=3.6, color=FIRE if hot else GOLD, t=0.1, ball="#ffe9a0"))
            labels.append(dict(text=PL[k][0], x=P[k][0], y=P[k][1], up=60, t=0.1, style="hot" if hot else "pin"))
        pts = []
        for a, b in zip(order, order[1:]):
            for u in np.linspace(0, 1, 16, endpoint=False):
                pts.append((P[a][0] + (P[b][0] - P[a][0]) * u, P[a][1] + (P[b][1] - P[a][1]) * u))
        pts.append(P[order[-1]])
        sp = dict(secs=1.0, exag=ex, half_km=half, w=960, h=540, lens=30,
                  cam=[dict(t=0, pos=[0, -700, 560], look=[10, 10, 0]), dict(t=1, pos=[0, -700, 560], look=[10, 10, 0])],
                  pins=pins, strips=[dict(pts=pts, w=3.4, color=GOLD, t0=0.0, t1=0.1, lift=2.0)], labels=labels)
    else:
        lat0, lon0, half, ex = 9.55, 79.15, 60, 5.0
        H = M3.height_grid(lat0, lon0, half, 360)
        D = M3.loc(PL["devi"][1], PL["devi"][2], lat0, lon0)
        R = M3.loc(PL["rames"][1], PL["rames"][2], lat0, lon0)
        # nine stones: illustrative 3 x 3 grid in the sea off Devipattinam (centre = sun), enlarged for visibility
        pins = []
        for i in range(3):
            for j in range(3):
                c = (i == 1 and j == 1)
                pins.append(dict(x=D[0] + 3.2 + (i - 1) * 1.1, y=D[1] - 2.0 + (j - 1) * 1.1, h=0.9, r=0.16, color=FIRE if c else GOLD, t=0.1, ball="#ffe9a0"))
        sp = dict(secs=1.0, exag=ex, half_km=half, w=960, h=540, lens=30,
                  cam=[dict(t=0, pos=[D[0] - 6, D[1] - 28, 20], look=[D[0] + 6, D[1] + 4, 0]), dict(t=1, pos=[D[0] - 6, D[1] - 28, 20], look=[D[0] + 6, D[1] + 4, 0])],
                  pins=pins, strips=[],
                  labels=[dict(text="நவபாஷாணம் – வரைபடம் தோராயம், அளவுக்கு இல்லை", x=D[0] + 3.2, y=D[1] - 2.0, up=2.6, t=0.1, style="pin"),
                          dict(text="பாக் ஜலசந்தி", x=D[0] + 14, y=D[1] - 8, up=0.0, t=0.1, style="region"),
                          dict(text="தேவிபட்டினம்", x=D[0], y=D[1], up=1.8, t=0.1, style="hot"),
                          dict(text="ராமேஸ்வரம்", x=R[0], y=R[1], up=1.8, t=0.1, style="pin")])
    rgb = M3.colours(H, half, sp["exag"])
    np.savez(os.path.join(work, "terrain.npz"), h=H, rgb=rgb)
    json.dump(sp, open(os.path.join(work, "spec.json"), "w", encoding="utf8"), ensure_ascii=False)
    r = subprocess.run([M3.BLENDER, "-b", "--factory-startup", "-P", os.path.join(HERE, "map3d_blender.py"), "--",
                        os.path.join(work, "terrain.npz"), os.path.join(work, "spec.json"), os.path.join(work, "frames")], capture_output=True, text=True)
    if "MAP3D_DONE" not in r.stdout:
        print(r.stdout[-2500:], r.stderr[-1500:]); raise SystemExit("blender failed")
    labels = json.load(open(os.path.join(work, "frames", "labels.json"), encoding="utf8"))
    for lb in labels:
        lb["t"] = 0.0
    os.makedirs(os.path.join(work, "fonts"), exist_ok=True)
    shutil.copy(M3.FONT, os.path.join(work, "fonts", "NotoSansTamil-Bold.ttf"))
    # labels at 960x540: scale the ASS canvas (1920x1080 script) by 2
    for lb in labels:
        lb["px"] *= 2; lb["py"] *= 2
    M3.ass_labels(labels, 1.0, os.path.join(work, "lab.ass"))
    png = sorted(os.listdir(os.path.join(work, "frames")))[0]
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join("frames", "f_0030.png"), "-vf", "scale=1920:1080,ass=lab.ass:fontsdir=fonts", "-frames:v", "1",
                        os.path.join(out, "B_test.png")], cwd=work, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    print("BLENDER TEST", os.path.join(out, "B_test.png"))


def main():
    cmd = sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    if cmd == "relief":
        make_relief(); return
    if cmd == "blender":
        os.makedirs(os.path.join(PROJ, "maps"), exist_ok=True); blender_test(); return
    cues, total, src = get_ledger()
    items = resolve(cues)
    if cmd == "plan":
        print("timing source:", src)
        for i in items:
            print(f"{i['id']:4s} {i['t0'] // 60:.0f}:{i['t0'] % 60:05.2f} - {i['t1']:6.1f}s  ({i['dur']:5.1f}s)  {i['tpl']}")
        print(f"{sum(i['dur'] for i in items):.0f} s of {total:.0f} s are inserts ({100 * sum(i['dur'] for i in items) / total:.0f}%)")
    elif cmd == "hf":
        only = set(sys.argv[3:])
        for i in items:
            if only and i["id"] not in only:
                continue
            p = i["p"]
            if i["relief"]:
                p["photo"] = os.path.join(OUT, f"relief_{i['relief']}.jpg")
            out = os.path.join(OUT, i["id"] + ".mp4")
            pdir = HF.stage(os.path.join(OUT, "_src", i["id"]), i["tpl"], p, i["dur"], [0.0, i["dur"] / 2])
            ok, txt = HF.lint_dir(pdir)
            if not ok:
                print(txt[-1200:]); raise SystemExit("lint failed " + i["id"])
            HF.render_dir(pdir, out, 1)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0.5, i['dur'] - 1.2):.2f}", "-i", out, "-frames:v", "1", "-q:v", "3", os.path.join(OUT, f"s_{i['id']}.jpg")],
                           env=HF._env())
            print("rendered", out, f"{i['dur']:.1f}s", flush=True)
    elif cmd == "write":
        plan = []
        for i in items:
            f = os.path.join(OUT, i["id"] + ".mp4")
            assert os.path.exists(f), ("missing", f)
            plan.append(dict(id=i["id"], kind="hf", t0=i["t0"], t1=i["t1"], file=f))
        json.dump(plan, open(os.path.join(OUT, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote", os.path.join(OUT, "plan.json"), len(plan))


if __name__ == "__main__":
    main()
