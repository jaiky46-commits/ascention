"""Unsolved Universe "What Would an Alien Even Be?" PART 1 -- full HyperFrames build (adapted from cosmic3_build.py; Ep.1-3 tools untouched).

    python tools/alien1_build.py plan              # shot table, image-use check (45 unique, none twice), rotation check
    python tools/alien1_build.py html [seg ...]    # write HyperFrames projects (one per chapter) into <P>/part1/build/<seg>
    python tools/alien1_build.py lint [seg ...]
    python tools/alien1_build.py critic [seg ...]  # snapshot the MIDDLE frame of every shot -> build/critic/<seg>.jpg (no render)
    python tools/alien1_build.py render [seg ...]  # render chapters one at a time, --workers 1, resumable (FORCE=1 to redo);
                                                   # a failed/killed render waits for free memory and retries (never alongside other jobs)
    python tools/alien1_build.py sheet [seg ...]   # 16-frame contact sheet per rendered chapter -> build/chk/<seg>_even.jpg
    python tools/alien1_build.py sfx               # synthesised light music bed + soft chapter whooshes -> build/bed.wav
    python tools/alien1_build.py final             # concat + narration + ducked bed -> <P>/part1/alien_part1.mp4
    python tools/alien1_build.py srt | credits
Timing: shots pin to a word ("from"), callouts / chips / scene hits ("at") resolve from words.json, so each lands on its word.
"""
import glob, json, math, os, random, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cosmic_kinds import TEAL, CYAN, AMBER, RED, TXT, DIM, FONT, tw, st  # noqa
from cosmic2_kinds import particles, txt, glowdiv, J, GOLD, VIOLET, PINK
from cosmic3_kinds import kin, hud
from alien1_kinds import KINDS_A, LV, MARS, tag, kinw

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = "D:/Claude Project/Unsolved Universe/what-is-an-alien"
PART = f"{P}/part1"; AUD = f"{PART}/audio"
B = f"{PART}/build"; ASSETS = f"{B}/assets"; OUT = f"{B}/out"
HF_ENGINE = "D:/Claude Project/HyperFrames Test/chola-test"
NODE = (glob.glob(os.path.expanduser("~/tools/node-v*-win-x64/node.exe")) or ["node"])[0]
FFDIR = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
FFMPEG = f"{FFDIR}/ffmpeg.exe"
CLI = f"{HF_ENGINE}/node_modules/hyperframes/bin/hyperframes.mjs"
FPS = 30
beats = json.load(open(f"{AUD}/beats.json")); S = list(beats["S"]); S[0] = 0.0; DUR = beats["dur"]
TAILHOLD = 4.0                   # end card holds a little after the narration (music fades out)
END = DUR + TAILHOLD
WORDS = json.load(open(f"{AUD}/words.json", encoding="utf-8"))
NLINES = len(S)
META = json.load(open(f"{ASSETS}/meta.json", encoding="utf-8")) if os.path.exists(f"{ASSETS}/meta.json") else {}


def line_t(k): return S[k] if k < NLINES else END


def _norm(w): return re.sub(r"[^a-z0-9\-']", "", w.lower())


def wt(line, word):
    """Absolute start of `word` in narration line `line`. Prefix match; 'word#2' = 2nd occurrence; 'word!' = exact token."""
    n = 1
    if "#" in word: word, n = word.split("#"); n = int(n)
    exact = word.endswith("!"); word = word.rstrip("!")
    key = _norm(word); k = 0
    for w in WORDS:
        if w["line"] != line: continue
        toks = [_norm(x) for x in w["text"].split()]
        hit = (key in toks) if exact else (any(t.startswith(key) for t in toks) or _norm(w["text"].replace(" ", "")).startswith(key))
        if hit:
            k += 1
            if k == n: return w["offset_s"]
    raise KeyError(f"word '{word}'#{n} not in line {line}")


# ------------------------------------------------------------------ shot plan
# ("f", "NN", {t: treatment}) Flow art   ("r", "NN", {rt: move}) real photo on black   ("s", "NN|MM", {}) two photos split-screen
# ("x", kind, {}) code scene.  from = pin start to a word; co = callouts [(text, x, y, word|fraction, colour[, size])];
# at = words for scene hits; chip = (LEVEL, text, word) claim label (top-right); ill = Flow art shown as an illustration;
# hudc = chapter kicker typed in top-left; ov = overlay (kind, word); tr = incoming transition
CH = {"c2": "CHAPTER 1 · THE CANALS OF MARS", "c3": "CHAPTER 2 · THE MIRROR CRACKS", "c4": "CHAPTER 3 · THE SUN GOD", "c5": "CHAPTER 4 · WHAT WAS ACTUALLY FOUND"}
PL = {
 0: [("r", "01", {"rt": "push", "focus": (.55, .22, 1.22), "chip": ("MEASURED", "ENCELADUS: AN OCEAN UNDER ICE", "ice")}),
     ("f", "01", {"t": "dolly", "from": "Something", "tr": "blur", "ill": True, "chip": ("SPECULATION", "AN IMAGINED CREATURE", "Something"),
                  "co": [("WOULD WE EVEN KNOW IT WAS ALIVE?", 960, 760, "Would", TEAL, 50)]}),
     ("x", "titleq", {"from": "This", "at": ["Unsolved", "two", "what", "would#2", "an!", "alien", "even#2", "be!"], "tr": "iris"})],
 1: [("f", "02", {"t": "tilt", "tr": "wipe", "ill": True, "co": [("TWO EYES", 420, 170, "Two", GOLD, 54), ("TWO ARMS", 1500, 170, "two#2", GOLD, 54),
                                                                  ("A FACE WE CAN READ", 960, 760, "face", "#fff", 50)]}),
     ("x", "mirror", {"from": "That", "at": ["not", "mirror", "mirror#2"], "tr": "zoom"}),
     ("x", "rewind", {"from": "telescope", "at": ["Italy", "eighteen"], "tr": "blur"})],
 # ---- CH1 the canals of Mars
 2: [("f", "03", {"t": "glow", "tr": "whip", "hudc": CH["c2"], "co": [("GIOVANNI SCHIAPARELLI · ASTRONOMER", 960, 760, "Giovanni", GOLD, 46)]}),
     ("r", "02", {"from": "marked", "rt": "push", "focus": (.32, .42, 1.3), "tr": "zoom", "chip": ("PROVEN", "HIS MAPS: A REAL RECORD", "marked"),
                  "co": [("CANALI", 960, 600, "canali", GOLD, 70), ("= “CHANNELS”", 960, 720, "channels", "#fff", 54)]}),
     ("r", "03", {"from": "But", "rt": "drift", "tr": "wipe", "co": [("IN ENGLISH: “CANALS”", 960, 720, "canals", AMBER, 62)]}),
     ("x", "channelcanal", {"from": "because", "at": ["channel!", "nature", "canal!", "builds"], "tr": "push"})],
 3: [("f", "04", {"t": "dolly", "tr": "iris", "co": [("PERCIVAL LOWELL", 960, 110, "Percival", GOLD, 60), ("THE 1890s", 960, 760, "1890s", "#fff", 52)]}),
     ("s", "05|06", {"from": "built", "tr": "wipe", "co": [("FLAGSTAFF, ARIZONA", 960, 760, "Flagstaff", AMBER, 54)]}),
     ("r", "04", {"from": "irrigation", "rt": "tilt", "tr": "zoom", "chip": ("SPECULATION", "CANALS DUG BY MARTIANS", "irrigation"),
                  "co": [("BUILT BY INTELLIGENT MARTIANS?", 960, 150, "intelligent", AMBER, 50), ("WATER FROM THE POLES → DYING CITIES", 960, 760, "poles", CYAN, 44)]}),
     ("x", "books", {"from": "He#2", "at": ["eighteen", "nineteen", "nineteen#2", "generation", "imagination"], "tr": "push",
                     "chip": ("SPECULATION", "LOWELL'S CANAL THEORY", "subject")}),
     ("r", "08", {"from": "Many", "rt": "push", "focus": (.5, .48, 1.35), "tr": "blur", "chip": ("SPECULATION", "LINES OTHERS COULD NOT SEE", "lines#2"),
                  "co": [("MANY ASTRONOMERS COULD NOT SEE THEM", 960, 760, "see", TEAL, 46)]})],
 4: [("f", "05", {"t": "reveal", "mode": "wipe", "tr": "zoom", "ill": True, "chip": ("SPECULATION", "LOWELL'S IMAGINED MARTIANS", "Lowell"),
                  "co": [("ENGINEERS", 480, 130, "Engineers", GOLD, 56), ("PUBLIC WORKS", 1440, 130, "Public", GOLD, 56),
                         ("A CIVILISATION FIGHTING A DROUGHT", 960, 680, "drought", "#fff", 46), ("…LIKE THE AGE HE LIVED IN", 960, 770, "age", AMBER, 46)]}),
     ("r", "07", {"from": "His", "rt": "pan", "tr": "whip", "chip": ("SPECULATION", "LOWELL'S CANAL CHART", "His"),
                  "co": [("AN INDUSTRIAL-AGE SOCIETY", 960, 760, "industrial-age", AMBER, 54)]})],
 # ---- CH2 the mirror cracks
 5: [("r", "10", {"rt": "push", "focus": (.5, .86, 1.45), "tr": "iris", "chip": ("MEASURED", "POLAR CAPS + SEASONAL PATCHES", "polar"),
                  "co": [("LOWELL WAS PERSUASIVE", 960, 140, "persuasive", AMBER, 50)]}),
     ("x", "biasdemo", {"from": "If", "hudc": CH["c3"], "at": ["believed", "observation", "proof", "trap", "blurry", "confirmation"], "tr": "wipe",
                        "chip": ("MEASURED", "A BIAS SHOWN IN EXPERIMENTS", "trap")}),
     ("r", "09", {"from": "Scientists", "rt": "dive", "tr": "zoom", "co": [("CONFIRMATION BIAS", 960, 660, "confirmation#2", AMBER, 66), ("BUILT INTO ALL OF US", 960, 770, "built", "#fff", 46)]})],
 6: [("r", "13", {"rt": "rise", "tr": "whip", "co": [("14 JULY 1965", 960, 120, "fourteenth", GOLD, 66)]}),
     ("f", "06", {"t": "cut", "from": "NASA's", "tr": "zoom", "ill": True, "ov": ("tiles21", "twenty-one"), "co": [("MARINER 4 FLIES PAST MARS", 1300, 110, "Mariner", CYAN, 50)]}),
     ("r", "11", {"from": "They", "rt": "push", "focus": (.36, .42, 1.3), "tr": "iris", "chip": ("PROVEN", "MARINER 4 PHOTOGRAPHED CRATERS", "craters"),
                  "co": [("CRATERS", 960, 130, "craters", GOLD, 62), ("A THIN ATMOSPHERE", 960, 680, "thin", "#fff", 46), ("NO CANALS", 960, 770, "canals", RED, 62)]}),
     ("r", "12", {"from": "NASA#2", "rt": "drift", "tr": "blur", "ov": ("crack", "cracked"), "co": [("THE END OF THE LOST-CIVILISATION IDEA", 960, 120, "ended", AMBER, 46)]})],
 7: [("x", "rule", {"at": ["era", "alien", "life", "civilisation"], "tr": "push"}),
     ("f", "07", {"t": "stones", "from": "So", "at": ["Proven", "Measured", "Proposed", "speculation"], "tr": "iris"}),
     ("x", "verdict2", {"from": "Lowell's", "at": ["speculation#2", "proven#2"], "tr": "wipe"})],
 # ---- CH3 the sun god
 8: [("r", "15", {"rt": "drift", "tr": "whip", "co": [("THE OLDEST ALIEN IDEA?", 960, 130, "oldest", GOLD, 58)]}),
     ("r", "14", {"from": "It", "rt": "push", "focus": (.6, .36, 1.3), "tr": "blur", "co": [("MAYBE NOT AN ALIEN AT ALL", 960, 760, "alien#2", AMBER, 52)]}),
     ("f", "08", {"t": "flare", "from": "To", "tr": "zoom", "hudc": CH["c4"], "co": [("EGYPT", 560, 140, "Egypt", GOLD, 66), ("RA", 1360, 140, "Ra", GOLD, 84)]})],
 9: [("r", "16", {"rt": "drift", "tr": "iris", "chip": ("PROVEN", "A DOCUMENTED BELIEF", "Ra"), "co": [("RA: THE SUN GOD", 960, 760, "sun", GOLD, 58)]}),
     ("f", "09", {"t": "daynight", "from": "By", "at": ["day", "night", "serpent", "Apophis", "rise"], "tr": "wipe", "ill": True}),
     ("r", "18", {"from": "Pharaohs", "rt": "tilt", "tr": "zoom", "co": [("“SON OF RA”: A TITLE OF THE PHARAOHS", 960, 130, "Sons", GOLD, 44), ("FIFTH DYNASTY · c. 2490–2350 BCE", 960, 770, "Fifth", "#fff", 44)]}),
     ("r", "17", {"from": "His#2", "rt": "rise", "tr": "blur", "co": [("IUNU", 480, 330, "Iunu", GOLD, 70), ("= HELIOPOLIS", 1450, 330, "Heliopolis", GOLD, 64), ("“THE CITY OF THE SUN”", 960, 770, "city#2", "#fff", 50)]})],
 10: [("x", "belief1968", {"at": ["documented", "sixty-eight", "Swiss", "Chariots", "reading"], "tr": "push"}),
      ("x", "visitors", {"from": "Gods#2", "at": ["Gods#2", "sky-vehicles", "argued", "visitors"], "tr": "iris", "chip": ("PROPOSED", "NO EVIDENCE FOR IT", "argued")}),
      ("f", "10", {"t": "glow", "from": "Television", "tr": "zoom", "ill": True, "chip": ("PROPOSED", "NO EVIDENCE", "Television"),
                   "co": [("TO MILLIONS OF VIEWERS", 960, 120, "millions", GOLD, 54), ("PSEUDOARCHAEOLOGY", 960, 760, "pseudoarchaeology", RED, 62)]})],
 11: [("r", "19", {"rt": "vpan", "tr": "whip", "co": [("THE SPACE AGE", 1500, 140, "era", CYAN, 56), ("ROCKETS…", 420, 640, "rockets", AMBER, 52), ("…SEEN IN OLD STORIES", 1500, 740, "stories", AMBER, 50)]}),
      ("f", "11", {"t": "shimmer", "from": "It", "tr": "blur", "co": [("ANCIENT WORLD → A SUN GOD", 960, 110, "ancient", GOLD, 50), ("SPACE AGE → AN ASTRONAUT", 960, 770, "space", CYAN, 50)]}),
      ("x", "notevidence", {"from": "But", "at": ["mirror#2", "not", "evidence", "say"], "tr": "zoom"})],
 # ---- CH4 what was actually found
 12: [("x", "testq", {"at": ["test", "extraordinary", "count"], "tr": "iris", "hudc": CH["c5"]}),
      ("x", "checklist", {"from": "piece", "at": ["metal", "written", "laboratory"], "tr": "push"}),
      ("r", "20", {"from": "Keep", "rt": "drift", "tr": "wipe", "co": [("NOW: WHAT WAS ACTUALLY FOUND?", 960, 760, "actually", GOLD, 54)]})],
 13: [("x", "wadimap", {"at": ["thirteen", "found", "Wadi", "Red"], "tr": "zoom", "chip": ("PROVEN", "PAPYRI FOUND IN 2013", "found")}),
      ("r", "21", {"from": "They", "rt": "pan", "tr": "iris", "co": [("THE OLDEST INSCRIBED PAPYRI KNOWN", 960, 680, "oldest", GOLD, 46), ("THE LOGBOOK OF AN INSPECTOR, MERER", 960, 770, "logbook", "#fff", 44)]}),
      ("f", "12", {"t": "cut", "from": "whose", "tr": "whip", "ill": True, "chip": ("PROVEN", "FROM MERER'S LOGBOOK", "crew"),
                   "co": [("A CREW OF ABOUT 40 MEN", 960, 110, "forty", GOLD, 56), ("LIMESTONE FOR THE GREAT PYRAMID", 960, 770, "limestone", "#fff", 46)]}),
      ("x", "akhet", {"from": "As", "at": ["logs", "pyramid#2", "Akhet-Khufu", "horizon"], "tr": "blur", "chip": ("PROVEN", "AS REPORTED FROM THE LOGBOOK", "mention")})],
 14: [("f", "13", {"t": "particles", "mode": "up", "tr": "zoom", "ill": True, "chip": ("PROVEN", "EXCAVATED AT GIZA", "found"),
                   "co": [("HOUSES", 420, 120, "houses", GOLD, 52), ("BAKERIES", 960, 120, "bakeries", GOLD, 52), ("WORKSHOPS", 1500, 120, "workshops", GOLD, 52),
                          ("BREAD AND BEER FOR THE AFTERLIFE", 960, 680, "bread", "#fff", 44), ("NOT SLAVES: PAID LABOURERS", 960, 770, "paid", TEAL, 50)]}),
      ("x", "steps", {"from": "And#3", "at": ["step", "mastaba", "Djoser's", "Sneferu", "Khufu's", "generations"], "imgs": ["22", "23", "24"], "tr": "push",
                      "chip": ("PROVEN", "THE PYRAMIDS DEVELOPED STEP BY STEP", "step")})],
 15: [("r", "26", {"rt": "push", "focus": (.45, .42, 1.2), "tr": "whip", "chip": ("PROPOSED", "THE VISITOR IDEA: NO EVIDENCE", "visitor"),
                   "co": [("REJECTED BY MAINSTREAM EGYPTOLOGY", 960, 130, "rejects", RED, 48), ("NO PHYSICAL EVIDENCE FOUND", 960, 770, "physical", "#fff", 48)]}),
      ("r", "25", {"from": "And#2", "rt": "rise", "tr": "zoom", "co": [("ASTONISHING ON THEIR OWN", 960, 130, "astonishing", GOLD, 58)]}),
      ("x", "checklist", {"from": "non-terrestrial", "mode": "verdict", "at": ["non-terrestrial", "documented", "Nothing"], "tr": "iris"}),
      ("f", "14", {"t": "flare", "from": "Scholars", "tr": "blur", "ill": True, "co": [("CREDIT THE PEOPLE WHO BUILT THEM", 960, 760, "people", GOLD, 52)]})],
 # ---- your turn + the bridge to Part 2
 16: [("f", "15", {"t": "glow", "tr": "wipe", "ill": True, "co": [("ONE WAS REALLY A CANAL", 500, 130, "canal", MARS, 50), ("ONE WAS REALLY A GOD", 1420, 130, "god", GOLD, 50)]}),
      ("x", "commentq", {"from": "Which", "at": ["Which", "said", "person", "comments"], "tr": "zoom"})],
 17: [("r", "29", {"rt": "drift", "tr": "iris", "co": [("SO FAR: IMAGINED ALIENS", 960, 760, "imagined", VIOLET, 54)]}),
      ("r", "28", {"from": "What", "rt": "rise", "tr": "blur", "co": [("WHAT DOES SCIENCE SEARCH FOR TODAY?", 960, 760, "science", TEAL, 50)]}),
      ("r", "27", {"from": "That", "rt": "pan", "tr": "wipe", "co": [("PART 2", 960, 110, "Part", GOLD, 72), ("WHAT WE CAN MEASURE", 420, 770, "measure", "#fff", 40),
                                                                   ("HOW FAR CHEMISTRY STRETCHES", 960, 660, "chemistry", "#fff", 40), ("WOULD WE RECOGNISE LIFE?", 1500, 770, "recognise", "#fff", 40)]}),
      ("f", "16", {"t": "endcard", "from": "The!#2", "tr": "zoom"})],
}
SEGMENTS = [("c1_hook", 0, 1), ("c2_canals", 2, 4), ("c3_mirror", 5, 7), ("c4_sungod", 8, 11), ("c5_record", 12, 15), ("c6_next", 16, 17)]
LEAD = 0.15


def build_shots():
    shots = []
    for a, lst in PL.items():
        t0, t1 = line_t(a), line_t(a + 1)
        pins = [(wt(a, spec[2]["from"]) - LEAD) if spec[2].get("from") else None for spec in lst]
        pins[0] = t0
        starts = list(pins); k = 0
        while k < len(starts):
            if starts[k] is None:
                j = k
                while j < len(starts) and starts[j] is None: j += 1
                lo = starts[k - 1]; hi = starts[j] if j < len(starts) else t1; n = j - k + 1
                for q in range(k, j): starts[q] = lo + (hi - lo) * (q - k + 1) / n
                k = j
            k += 1
        for q, spec in enumerate(lst):
            s0 = starts[q]; s1 = starts[q + 1] if q + 1 < len(lst) else t1
            assert s1 > s0 + 0.8, f"line {a} shot {spec[1]} too short ({s1 - s0:.2f}s)"
            shots.append(dict(kind=spec[0], name=spec[1], params=dict(spec[2]), t0=s0, t1=s1, line=a))
    shots.sort(key=lambda s: s["t0"])
    for i, s in enumerate(shots): s["i"] = i
    return shots


def local_at(s):
    at = s["params"].get("at")
    return None if not at else [round(wt(s["line"], w) - s["t0"], 3) for w in at]


def seg_range(nm): return [(a, b) for n, a, b in SEGMENTS if n == nm][0]


def seg_times(nm):
    a, b = seg_range(nm)
    return round(line_t(a) * FPS) / FPS, round(line_t(b + 1) * FPS) / FPS


def images_of(s):
    if s["kind"] == "f": return ["f_" + s["name"]]
    if s["kind"] == "r": return ["r_" + s["name"]]
    if s["kind"] == "s": return ["r_" + x for x in s["name"].split("|")]
    if s["kind"] == "x" and s["params"].get("imgs"): return ["r_" + x for x in s["params"]["imgs"]]
    return []


# ------------------------------------------------------------------ html
CSS = f"""
html,body{{margin:0;background:#000}} #root{{position:relative;width:1920px;height:1080px;overflow:hidden;background:radial-gradient(ellipse at 50% 45%,#0d2136 0%,#081726 58%,#020509 100%);font-family:{FONT}}}
.abs{{position:absolute;left:0;top:0}} .shot{{position:absolute;left:0;top:0;width:1920px;height:1080px;display:none;overflow:hidden}} .full{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.lbl{{position:absolute;font-family:{FONT};text-shadow:0 4px 24px rgba(0,0,0,.85);letter-spacing:.5px}} .num{{position:absolute;font-family:{FONT};font-weight:900;text-shadow:0 6px 30px rgba(0,0,0,.8)}}
.glow{{position:absolute;border-radius:50%}} .dot{{position:absolute;border-radius:50%}} .ring{{position:absolute;border-radius:50%;border:6px solid;opacity:0}} .sp{{position:absolute;border-radius:50%}}
.flash{{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(circle at 50% 50%,#fff,rgba(255,255,255,.35) 55%,rgba(255,255,255,.1) 100%);opacity:0;pointer-events:none}}
.orb{{position:absolute;transform-origin:50% 50%}}
.stamp{{position:absolute;font-family:{FONT};font-size:110px;font-weight:900;border:12px solid;padding:0 30px;letter-spacing:6px;white-space:nowrap;background:rgba(0,0,0,.35)}}
.cap{{position:absolute;left:160px;width:1600px;top:912px;text-align:center;font-size:46px;font-weight:600;color:#fff;font-family:{FONT};text-shadow:0 3px 14px #000,0 0 28px #000,0 0 6px #000;opacity:0;line-height:1.22}}
#vig{{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 58%,rgba(0,0,0,.5) 100%);pointer-events:none}}
#capband{{position:absolute;left:0;top:870px;width:1920px;height:210px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.5));pointer-events:none}}
.sweep{{position:absolute;left:-600px;top:-200px;width:420px;height:1500px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.14),rgba(255,255,255,0));transform:rotate(18deg);mix-blend-mode:screen}}
.pill{{position:absolute;padding:10px 26px;border-radius:40px;background:rgba(4,10,18,.78);border:2px solid;font-family:{FONT};font-weight:800;font-size:38px;white-space:nowrap;opacity:0;letter-spacing:1px;box-shadow:0 10px 30px rgba(0,0,0,.6)}}
.chip{{position:absolute;right:44px;top:36px;display:flex;align-items:center;gap:14px;padding:10px 22px 10px 16px;border-radius:14px;background:rgba(4,10,18,.82);border:3px solid;font-family:{FONT};white-space:nowrap;opacity:0;box-shadow:0 10px 30px rgba(0,0,0,.6)}}
.chip b{{font-size:30px;font-weight:900;letter-spacing:3px}} .chip span{{font-size:24px;font-weight:700;color:#e8f4ff;letter-spacing:1px}} .chip i{{display:inline-block;width:16px;height:16px;border-radius:50%}}
.capblk{{position:absolute;left:36px;top:30px;max-width:900px;padding:8px 16px;border-radius:10px;background:rgba(0,0,0,.6);opacity:0}}
.capblk div{{font-family:{FONT};line-height:1.25}}
.illus{{position:absolute;left:40px;top:828px;padding:4px 12px;border-radius:6px;background:rgba(0,0,0,.5);font-family:{FONT};font-size:19px;font-weight:700;letter-spacing:3px;color:#9fb3c8;opacity:0}}
.rimg{{position:absolute;display:block}}
"""


def star_svg(n, seed, w=2400, h=1300, rmax=2.4, op=(.25, .9)):
    r = random.Random(seed)
    return f'<svg width="{w}" height="{h}">' + "".join(
        f'<circle cx="{r.randint(0, w)}" cy="{r.randint(0, h)}" r="{r.choice([.8, 1, 1, 1.4, 2, rmax])}" fill="{r.choice(["#cfe6ff", "#cfe6ff", "#fff1d6", "#b9d4ff"])}" opacity="{r.uniform(*op):.2f}"/>' for _ in range(n)) + "</svg>"


def when_local(s, when, d):
    t = (wt(s["line"], when) - s["t0"]) if isinstance(when, str) else d * when
    return max(0.12, min(t, d - 0.4))


def callouts(s, sid, d):
    html, js = "", []
    for k, c in enumerate(s["params"].get("co") or []):
        text, x, y, when, col = c[:5]
        size = c[5] if len(c) > 5 else 38
        y = min(y, 860 - size - 24)
        w_est = len(text) * size * 0.62 + 60
        left = min(max(x - w_est / 2, 30), 1890 - w_est)
        t = when_local(s, when, d)
        html += f'<div class="pill" id="{sid}_co{k}" style="left:{left:.0f}px;top:{y}px;font-size:{size}px;color:{col};border-color:{col}">{text}</div>'
        js += [st(f"#{sid}_co{k}", "opacity:0,scaleX:.2,scaleY:.6,y:16", 0), tw(f"#{sid}_co{k}", "opacity:1,scaleX:1,scaleY:1,y:0", t, 0.35, "back.out(2.2)"),
               tw(f"#{sid}_co{k}", "y:-12", t + 0.35, max(0.5, d - t), "sine.inOut")]
    return html, J(*js)


def chip(s, sid, d):
    c = s["params"].get("chip")
    if not c: return "", ""
    lvl, text, when = c; col = LV[lvl]
    t = when_local(s, when, d) if when else 0.3
    html = f'<div class="chip" id="{sid}_chip" style="border-color:{col}"><i style="background:{col};box-shadow:0 0 12px {col}"></i><b style="color:{col}">{lvl}</b><span>{text}</span></div>'
    return html, J(st(f"#{sid}_chip", "opacity:0,x:80", 0), tw(f"#{sid}_chip", "opacity:1,x:0", t, .45, "power3.out"))


def extras(s, sid, d):
    """chip + callouts + chapter kicker + illustration tag, common to all shots."""
    p = s["params"]; html, js = "", []
    for f in (chip, callouts):
        h, j = f(s, sid, d); html += h; js.append(j)
    if p.get("hudc"):
        h, j = hud(f"{sid}_hc", p["hudc"], .35, GOLD); html += h; js.append(j)
        js.append(tw(f"#{sid}_hc", "opacity:0", min(d - .5, 5.5), .6))
    if p.get("ill"):
        html += f'<div class="illus" id="{sid}_il">ILLUSTRATION</div>'
        js += [tw(f"#{sid}_il", "opacity:1", .5, .6)]
    return html, J(*js)


def flow_bg(sid, k, d, i):
    bg = META[f"f_{k}"]["bg"]
    lite = ",".join(str(min(255, int(v * 1.9 + 8))) for v in bg); dark = ",".join(str(int(v * .45)) for v in bg)
    r = random.Random(i)
    neb = r.choice(["120,90,255", "40,170,255", "255,90,160", "60,220,190"])
    html = (f'<div class="full" style="background:radial-gradient(ellipse at 50% 45%,rgb({lite}) 0%,rgb({",".join(map(str, bg))}) 55%,rgb({dark}) 100%)"></div>'
            f'<div class="glow" id="{sid}_nb" style="left:{r.randint(100, 900)}px;top:{r.randint(0, 400)}px;width:1100px;height:800px;background:radial-gradient(ellipse,rgba({neb},.14),rgba({neb},0) 65%)"></div>'
            f'<div class="abs" id="{sid}_s1" style="left:-240px;top:-110px">{star_svg(200, i * 7 + 1)}</div><div class="abs" id="{sid}_s2" style="left:-240px;top:-110px">{star_svg(50, i * 7 + 2, rmax=3.2)}</div>')
    js = [tw(f"#{sid}_s1", "x:-90", 0, d + .5, "none"), tw(f"#{sid}_s2", "x:-230,y:-30", 0, d + .5, "none"),
          tw(f"#{sid}_nb", f"x:{r.randint(-200, 200)},y:{r.randint(-80, 80)},scale:1.25", 0, d + .5, "sine.inOut")]
    return html, J(*js)


STONES = [(448, 600), (792, 600), (1132, 600), (1460, 600)]


def flow_shot(s, sid, d):
    k = s["name"]; p = s["params"]; t = p.get("t", "cut"); m = META[f"f_{k}"]; cx, cy = m["c"]; i = s["i"]
    img, cut = f"assets/f_{k}.jpg", f"assets/f_{k}_cut.webp"
    html, js = "", []
    gr, gg, gb = m["glow"]
    full = f'<img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px">'
    if t in ("cut", "spin", "glow"):
        h, j = flow_bg(sid, k, d, i); html += h; js.append(j)
        if t in ("glow", "spin"):
            html += f'<div class="glow" id="{sid}_gl" style="left:{cx - 520}px;top:{cy - 520}px;width:1040px;height:1040px;background:radial-gradient(circle,rgba({gr},{gg},{gb},.5),rgba({gr},{gg},{gb},0) 62%);mix-blend-mode:screen"></div>'
            js += [st(f"#{sid}_gl", "opacity:.4,scale:.75", 0)]
            n = max(1, int(d / 1.8))
            for q in range(n):
                js += [tw(f"#{sid}_gl", f"opacity:{.9 if q % 2 == 0 else .45},scale:{1.1 if q % 2 == 0 else .85}", q * d / n, d / n, "sine.inOut")]
        html += f'<div class="full" id="{sid}_sub" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="{cut}" style="left:0;top:0;width:1920px;height:1080px"></div>'
        if t == "cut":
            js += [st(f"#{sid}_sub", "scale:1,y:10,rotation:-1", 0), tw(f"#{sid}_sub", "scale:1.09,rotation:1.2", 0, d + .5, "sine.inOut"),
                   tw(f"#{sid}_sub", "y:-16", 0, d / 2, "sine.inOut"), tw(f"#{sid}_sub", "y:8", d / 2, d / 2 + .5, "sine.inOut")]
            hp, jp = particles(sid + "m", 36, "drift", cx, cy, 0, d, (f"rgb({gr},{gg},{gb})", "#ffffff"), 40, 700, (3, 7), seed=i)
            html += hp; js.append(jp)
        elif t == "spin":
            ang = p.get("ang", 20)
            js += [st(f"#{sid}_sub", "scale:.96,rotation:0", 0), tw(f"#{sid}_sub", f"scale:1.08,rotation:{ang}", 0, d + .5, "sine.inOut")]
        else:
            n = max(1, int(d / 1.8))
            js.append(st(f"#{sid}_sub", "scale:1", 0))
            for q in range(n):
                js.append(tw(f"#{sid}_sub", f"scale:{1.06 if q % 2 == 0 else 1.02},y:{-8 if q % 2 == 0 else 0}", q * d / n, d / n, "sine.inOut"))
    elif t == "particles":
        html += f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px">{full}</div>'
        js += [st(f"#{sid}_im", "scale:1.02", 0), tw(f"#{sid}_im", "scale:1.13", 0, d + .5, "sine.inOut")]
        mode = p.get("mode", "out"); px, py = p.get("pc", (cx, cy))
        nn = {"out": 90, "in": 120, "spiral": 140, "up": 70}[mode]
        hp, jp = particles(sid, nn, mode, px, py, 0.1, d, (f"rgb({gr},{gg},{gb})", "#ffffff", AMBER), 40 if mode != "up" else 70, 620 if mode != "up" else 520, (4, 10), seed=i)
        html += hp; js.append(jp)
    elif t == "reveal":
        mode = p.get("mode", "strips")
        clip0 = f"circle(0% at {cx / 19.2:.1f}% {cy / 10.8:.1f}%)" if mode == "iris" else "inset(0% 50% 0% 50%)"
        clip1 = f"circle(80% at {cx / 19.2:.1f}% {cy / 10.8:.1f}%)" if mode == "iris" else "inset(0% 0% 0% 0%)"
        hb_, jb_ = flow_bg(sid, k, d, i); html += hb_; js.append(jb_)
        html += f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px">{full}</div>'
        js += [f'tl.fromTo("#{sid}_im",{{clipPath:"{clip0}"}},{{clipPath:"{clip1}",duration:{min(1.8, d * .3):.2f},ease:"power2.inOut",immediateRender:true}},T(0.05));',
               st(f"#{sid}_im", "scale:1.0", 0), tw(f"#{sid}_im", "scale:1.1", 0, d + .5, "sine.inOut")]
        if mode == "wipe":   # opens from the centre line outward = the mirror motif
            for side, x1 in (("a", -960), ("b", 960)):
                html += f'<div id="{sid}_ln{side}" style="position:absolute;left:956px;top:0;width:8px;height:1080px;background:#fff;box-shadow:0 0 40px 10px {GOLD}"></div>'
                js += [st(f"#{sid}_ln{side}", "x:0,opacity:1", 0), tw(f"#{sid}_ln{side}", f"x:{x1}", 0.05, min(1.8, d * .3), "power2.inOut"), st(f"#{sid}_ln{side}", "opacity:0", min(1.8, d * .3) + .1)]
    elif t == "tilt":
        html += '<div class="full" style="background:radial-gradient(ellipse at 50% 50%,#0e2238,#03070d 75%)"></div>'
        h, j = flow_bg(sid + "x", k, d, i); html += f'<div class="full" style="opacity:.35">{h}</div>'; js.append(j)
        html += (f'<div class="full" style="perspective:1500px"><div id="{sid}_cd" style="position:absolute;left:182px;top:70px;width:1556px;height:875px;border-radius:26px;overflow:hidden;'
                 f'box-shadow:0 50px 120px rgba(0,0,0,.8),0 0 0 3px rgba(255,255,255,.12),0 0 80px rgba({gr},{gg},{gb},.35)"><img class="rimg" src="{img}" style="left:0;top:0;width:1556px;height:875px"></div></div>')
        sgn = 1 if i % 2 else -1
        js += [st(f"#{sid}_cd", f"rotationY:{-14 * sgn},rotationX:6,scale:.92", 0), tw(f"#{sid}_cd", f"rotationY:{10 * sgn},rotationX:-3,scale:1.0", 0, d + .5, "sine.inOut")]
        html += f'<div class="sweep" id="{sid}_sw"></div>'
        js += [st(f"#{sid}_sw", "x:0", 0), tw(f"#{sid}_sw", "x:2800", d * .3, d * .5, "power1.inOut")]
    elif t == "shimmer":
        fid = f"{sid}_flt"
        html += (f'<svg width="0" height="0" style="position:absolute"><filter id="{fid}" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence id="{sid}_tb" type="fractalNoise" baseFrequency="0.004 0.03" numOctaves="2" seed="{i}"/>'
                 f'<feDisplacementMap id="{sid}_dm" in="SourceGraphic" scale="0" xChannelSelector="R" yChannelSelector="G"/></filter></svg>'
                 f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px">{full}</div>'
                 f'<div class="full" id="{sid}_wt" style="filter:url(#{fid});clip-path:inset(54% 0 0 0);transform-origin:{cx}px {cy}px">{full}</div>')
        js += [st(f"#{sid}_im", "scale:1.03", 0), tw(f"#{sid}_im", "scale:1.12", 0, d + .5, "sine.inOut"), st(f"#{sid}_wt", "scale:1.03", 0), tw(f"#{sid}_wt", "scale:1.12", 0, d + .5, "sine.inOut"),
               tw(f"#{sid}_dm", "attr:{scale:22}", 0.2, d * .4, "sine.inOut"), tw(f"#{sid}_dm", "attr:{scale:9}", d * .4 + .2, d * .6, "sine.inOut"),
               tw(f"#{sid}_tb", "attr:{baseFrequency:'0.006 0.05'}", 0, d + .5, "none")]
    elif t == "dolly":
        fx, fy = p.get("focus", (cx, cy))
        html += (f'<div class="full" id="{sid}_bgl" style="transform-origin:{fx}px {fy}px;filter:blur(9px) brightness(.75)">{full}</div>'
                 f'<div class="full" id="{sid}_sub" style="transform-origin:{fx}px {fy}px"><img class="rimg" src="{cut}" style="left:0;top:0;width:1920px;height:1080px"></div>')
        js += [st(f"#{sid}_bgl", "scale:1.05", 0), tw(f"#{sid}_bgl", "scale:1.14", 0, d + .5, "power1.inOut"),
               st(f"#{sid}_sub", "scale:1", 0), tw(f"#{sid}_sub", "scale:1.24", 0, d + .5, "power1.inOut")]
        hp, jp = particles(sid + "m", 40, "drift", fx, fy, 0, d, (f"rgb({gr},{gg},{gb})", "#ffffff"), 40, 760, (3, 7), seed=i)
        html += hp; js.append(jp)
    elif t == "flare":
        html += f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px">{full}</div>'
        js += [st(f"#{sid}_im", "scale:1.1,x:30", 0), tw(f"#{sid}_im", "scale:1.02,x:-30", 0, d + .5, "sine.inOut")]
        html += (f'<div id="{sid}_gr" style="position:absolute;left:{cx - 900}px;top:{cy - 900}px;width:1800px;height:1800px;border-radius:50%;mix-blend-mode:screen;opacity:0;'
                 f'background:repeating-conic-gradient(from 0deg,rgba({gr},{gg},{gb},.16) 0deg 4deg,rgba(0,0,0,0) 4deg 13deg);-webkit-mask-image:radial-gradient(circle,#000 8%,rgba(0,0,0,0) 62%)"></div>')
        js += [st(f"#{sid}_gr", "opacity:0", 0), tw(f"#{sid}_gr", "opacity:.8", 0.2, 1.0), tw(f"#{sid}_gr", "rotation:24", 0, d + .5, "none")]
    elif t == "stones":
        html += f'<div class="full" id="{sid}_im" style="transform-origin:960px 600px">{full}</div>'
        js += [st(f"#{sid}_im", "scale:1.0", 0), tw(f"#{sid}_im", "scale:1.07,y:-20", 0, d + .5, "sine.inOut")]
        at = local_at(s); lv = ["PROVEN", "MEASURED", "PROPOSED", "SPECULATION"]
        for q, ((x, y), L) in enumerate(zip(STONES, lv)):
            col = LV[L]; tq = at[q]
            html += glowdiv(f"{sid}_g{q}", x, y, 190, ",".join(str(int(col[j:j + 2], 16)) for j in (1, 3, 5)), .55, "mix-blend-mode:screen;opacity:0")
            js += [st(f"#{sid}_g{q}", "opacity:0,scale:.5", 0), tw(f"#{sid}_g{q}", "opacity:1,scale:1.15", tq - .1, .5, "power2.out"), tw(f"#{sid}_g{q}", "opacity:.55,scale:1", tq + .5, 1.0, "sine.inOut")]
            w_est = len(L) * 34 * .78 + 80
            ht, jt = tag(f"{sid}_t{q}", L, int(x - w_est / 2), 700, tq, 34)
            html += ht; js.append(jt)
        hk, jk = kin(f"{sid}_k", "EVERY CLAIM WEARS A LABEL", 960, 110, 70, "#fff", .15, w=1700)
        html += hk; js.append(jk)
    elif t == "daynight":
        at = local_at(s); t_day, t_night, t_serp, t_apo, t_rise = at
        html += f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px">{full}</div>'
        js += [st(f"#{sid}_im", "scale:1.02", 0), tw(f"#{sid}_im", "scale:1.1", 0, d + .5, "sine.inOut")]
        html += (f'<div class="full" id="{sid}_nt" style="background:linear-gradient(rgba(3,6,28,.82),rgba(6,10,40,.6));opacity:0"></div>'
                 f'<div class="abs" id="{sid}_st" style="left:-200px;top:-80px;opacity:0">{star_svg(160, 77)}</div>')
        js += [st(f"#{sid}_nt", "opacity:0", 0), tw(f"#{sid}_nt", "opacity:1", t_night - .2, 1.0, "sine.inOut"), tw(f"#{sid}_nt", "opacity:0", t_rise - .2, 1.2, "sine.inOut"),
               st(f"#{sid}_st", "opacity:0", 0), tw(f"#{sid}_st", "opacity:.9", t_night, 1.0), tw(f"#{sid}_st", "opacity:0", t_rise - .2, 1.0), tw(f"#{sid}_st", "x:-80", 0, d + .5, "none")]
        html += glowdiv(f"{sid}_sv", 960, 760, 420, "255,60,90", .45, "mix-blend-mode:screen;opacity:0")
        js += [st(f"#{sid}_sv", "opacity:0", 0), tw(f"#{sid}_sv", "opacity:1", t_serp - .1, .6), tw(f"#{sid}_sv", "opacity:0", t_rise, .8)]
        html += glowdiv(f"{sid}_sn", 950, 400, 520, "255,210,90", .55, "mix-blend-mode:screen;opacity:0")
        js += [st(f"#{sid}_sn", "opacity:.0,scale:.7", 0), tw(f"#{sid}_sn", "opacity:1,scale:1.2", t_rise - .1, 1.2, "power2.out")]
        for nm, text, col, t_in, t_out, y in (("d", "BY DAY: SAILING THE SUN ACROSS THE SKY", GOLD, t_day, t_night - .2, 110), ("n", "BY NIGHT: THROUGH THE UNDERWORLD", "#9fb3ff", t_night, t_rise - .3, 110),
                                              ("a", "THE SERPENT APOPHIS ATTACKS", "#ff7a8a", t_apo - .3, t_rise - .3, 770), ("r", "RA WINS · THE SUN RISES", GOLD, t_rise, d + 1, 110)):
            w_est = len(text) * 48 * .62 + 60
            html += f'<div class="pill" id="{sid}_x{nm}" style="left:{960 - w_est / 2:.0f}px;top:{y}px;font-size:48px;color:{col};border-color:{col}">{text}</div>'
            js += [st(f"#{sid}_x{nm}", "opacity:0,y:16", 0), tw(f"#{sid}_x{nm}", "opacity:1,y:0", t_in, .4, "back.out(2)")]
            if t_out < d: js.append(tw(f"#{sid}_x{nm}", "opacity:0,y:-16", t_out, .3))
    elif t == "endcard":
        html += f'<div class="full" id="{sid}_im" style="transform-origin:1200px 700px">{full}</div>'
        js += [st(f"#{sid}_im", "scale:1.0", 0), tw(f"#{sid}_im", "scale:1.12,x:-40", 0, d + .5, "sine.inOut")]
        hp, jp = particles(sid + "m", 40, "drift", 1300, 500, 0, d, ("#ffd9a8", "#ffffff"), 40, 800, (3, 6), seed=i)
        html += hp; js.append(jp)
        html += txt(f"{sid}_n", "NEXT", 960, 120, 40, GOLD, 900, 800, extra="letter-spacing:14px")
        hk, jk = kin(f"{sid}_k", "PART 2: THE ALIENS SCIENCE SEARCHES FOR", 960, 180, 70, "#fff", .5, w=1800)
        html += hk; js.append(jk)
        html += txt(f"{sid}_l", "THE LINK IS IN THE DESCRIPTION", 960, 300, 38, TEAL, 800, 1200, extra="letter-spacing:4px")
        html += txt(f"{sid}_b", "UNSOLVED UNIVERSE", 960, 700, 56, GOLD, 900, 1400, extra=f"letter-spacing:12px;text-shadow:0 0 40px {GOLD}")
        html += txt(f"{sid}_b2", "what we don't know yet", 960, 776, 32, TXT, 600, 1400, extra="letter-spacing:4px")
        js += [st(f"#{sid}_n", "opacity:0,y:20", 0), tw(f"#{sid}_n", "opacity:1,y:0", .2, .5), st(f"#{sid}_l", "opacity:0,y:20", 0), tw(f"#{sid}_l", "opacity:1,y:0", .9, .6),
               st(f"#{sid}_b", "opacity:0,scaleX:1.5", 0), tw(f"#{sid}_b", "opacity:1,scaleX:1", 2.2, 1.0, "power3.out"), st(f"#{sid}_b2", "opacity:0,y:20", 0), tw(f"#{sid}_b2", "opacity:1,y:0", 3.2, .8)]
    h, j = overlay(s, sid, d); html += h; js.append(j)
    h, j = extras(s, sid, d); html += h; js.append(j)
    return html, J(*js)


def overlay(s, sid, d):
    ov = s["params"].get("ov")
    if not ov: return "", ""
    kind, word = ov; tw_ = when_local(s, word, d)
    html, js = "", []
    if kind == "tiles21":
        x0, y0, sz, gap = 110, 560, 66, 10
        t0 = 0.35; span = max(1.0, tw_ - t0)
        for q in range(21):
            x, y = x0 + (q % 7) * (sz + gap), y0 + (q // 7) * (sz + gap)
            shade = 90 + (q * 37) % 80
            html += (f'<div id="{sid}_tl{q}" style="position:absolute;left:{x}px;top:{y}px;width:{sz}px;height:{sz}px;border-radius:6px;opacity:0;'
                     f'background:radial-gradient(circle at {30 + q * 13 % 50}% {30 + q * 7 % 50}%,rgb({shade},{shade},{shade}),rgb({shade - 50},{shade - 50},{shade - 50}));border:2px solid #cfe6ff"></div>')
            tq = t0 + span * q / 20
            js += [st(f"#{sid}_tl{q}", "opacity:0,scale:.3", 0), tw(f"#{sid}_tl{q}", "opacity:1,scale:1", tq, .2, "back.out(2)")]
            html += f'<div class="num" id="{sid}_n{q}" style="left:{x0}px;top:{y0 - 130}px;width:600px;font-size:96px;color:{CYAN};opacity:0">{q + 1}</div>'
            js.append(st(f"#{sid}_n{q}", "opacity:1", tq))
            if q < 20: js.append(st(f"#{sid}_n{q}", "opacity:0", t0 + span * (q + 1) / 20))
        html += f'<div class="lbl" id="{sid}_nl" style="left:{x0 + 150}px;top:{y0 - 100}px;font-size:40px;font-weight:900;color:#fff;opacity:0;white-space:nowrap">PICTURES SENT BACK</div>'
        js += [tw(f"#{sid}_nl", "opacity:1", t0, .4), tw(f"#{sid}_n20", "scale:1.25", tw_, .2), tw(f"#{sid}_n20", "scale:1", tw_ + .2, .4)]
    elif kind == "crack":
        cx, cy = 1180, 380
        rnd = random.Random(5); paths = ""
        for q in range(11):
            a = q / 11 * 6.283 + rnd.uniform(-.2, .2); x, y = cx, cy; pts = [f"M{x},{y}"]
            for _ in range(5):
                L = rnd.uniform(60, 170); a += rnd.uniform(-.35, .35); x += math.cos(a) * L; y += math.sin(a) * L; pts.append(f"L{x:.0f},{y:.0f}")
            paths += f'<path id="{sid}_ck{q}" d="{" ".join(pts)}" fill="none" stroke="#fff" stroke-width="{rnd.uniform(2, 4.5):.1f}" stroke-dasharray="900" stroke-dashoffset="900" opacity=".85"/>'
            js.append(tw(f"#{sid}_ck{q}", "strokeDashoffset:0", tw_ + rnd.uniform(0, .12), .45, "power2.out"))
        html += f'<svg class="abs" width="1920" height="1080" style="filter:drop-shadow(0 0 6px #9fd8ff)">{paths}</svg>'
        html += f'<div class="flash" id="{sid}_cf"></div>'
        js += [tw(f"#{sid}_cf", "opacity:.35", tw_, .06, "none"), tw(f"#{sid}_cf", "opacity:0", tw_ + .06, .5)]
        html += txt(f"{sid}_ct", "THE MIRROR HAD CRACKED", 960, 730, 60, "#fff", 900, 1400, extra=f"text-shadow:0 0 40px {CYAN}")
        js += [st(f"#{sid}_ct", "opacity:0,scale:1.4", 0), tw(f"#{sid}_ct", "opacity:1,scale:1", tw_ + .1, .5, "power3.out")]
    return html, J(*js)


def capblock(sid, caps, credits, warn=False):
    col = AMBER if warn else "#ffffff"
    return (f'<div class="capblk" id="{sid}_cb"><div style="font-size:25px;font-weight:700;color:{col}">{caps}</div>'
            f'<div style="font-size:19px;color:#9fb3c8;font-weight:500">{credits}</div></div>'), J(st(f"#{sid}_cb", "opacity:0", 0), tw(f"#{sid}_cb", "opacity:1", .4, .6))


def real_shot(s, sid, d):
    k = s["name"]; p = s["params"]; m = META[f"r_{k}"]; i = s["i"]
    w, h = m["w"], m["h"]; gr, gg, gb = m["glow"]
    rt = p.get("rt", "drift")
    bw, bh = min(w, 1760), min(h, 900)        # visible box (pan shots show part of a larger picture)
    left, top = (1920 - bw) / 2, max(20, 470 - bh / 2)
    rim = f"box-shadow:0 0 60px 4px rgba({gr},{gg},{gb},.22),0 0 0 1px rgba(255,255,255,.08)"
    html = '<div class="full" style="background:#000"></div>'
    inner = f'<img class="rimg" id="{sid}_img" src="assets/r_{k}.jpg" style="left:0;top:0;width:{w}px;height:{h}px">'
    inner += f'<div class="sweep" id="{sid}_sw" style="height:{bh + 400}px;top:-200px"></div>'
    js = [st(f"#{sid}_sw", "x:0", 0), tw(f"#{sid}_sw", f"x:{bw + 1200}", d * .25, min(2.4, d * .6), "power1.inOut")]
    persp = rt == "tilt"
    box = f'<div id="{sid}_w" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{bw}px;height:{bh}px;{rim};transform-origin:50% 50%;overflow:hidden">{inner}</div>'
    html += f'<div class="full" style="perspective:1600px">{box}</div>' if persp else box
    if rt == "pan":
        dx = w - bw; sgn = -1 if i % 2 else 1
        x0, x1 = (0, -dx) if sgn > 0 else (-dx, 0)
        dy = -(h - bh) / 2
        js += [st(f"#{sid}_img", f"x:{x0},y:{dy:.0f}", 0), tw(f"#{sid}_img", f"x:{x1}", 0, d + .5, "sine.inOut"), st(f"#{sid}_w", "scale:1", 0), tw(f"#{sid}_w", "scale:1.05", 0, d + .5, "sine.inOut")]
    elif rt == "vpan":
        dy = h - bh
        js += [st(f"#{sid}_img", f"y:{-dy}", 0), tw(f"#{sid}_img", "y:0", 0, d + .5, "sine.inOut"), st(f"#{sid}_w", "scale:1", 0), tw(f"#{sid}_w", "scale:1.04", 0, d + .5, "sine.inOut")]
    elif rt == "tilt":
        sgn = 1 if i % 2 else -1
        js += [st(f"#{sid}_w", f"rotationY:{13 * sgn},rotationX:5,scale:.9", 0), tw(f"#{sid}_w", f"rotationY:{-8 * sgn},rotationX:-3,scale:.98", 0, d + .5, "sine.inOut")]
    elif rt == "rise":
        js += [st(f"#{sid}_w", "y:200,scale:.94,filter:'blur(10px)',opacity:.3", 0), tw(f"#{sid}_w", "y:0,filter:'blur(0px)',opacity:1", 0.05, 1.1, "power3.out"),
               tw(f"#{sid}_w", "scale:1.06", 0.05, d + .5, "sine.inOut"), tw(f"#{sid}_img", "y:-14", 0, d + .5, "sine.inOut")]
    elif rt == "dive":
        js += [st(f"#{sid}_w", "scale:.84,rotation:-3", 0), tw(f"#{sid}_w", "scale:1.1,rotation:2", 0, d + .5, "power1.inOut")]
    elif rt == "push":
        fx, fy, z = p.get("focus", (.5, .5, 1.25))
        tx, ty = -(fx - .5) * w * (z - 1), -(fy - .5) * h * (z - 1)
        js += [st(f"#{sid}_img", "scale:1,x:0,y:0", 0), f'tl.set("#{sid}_img",{{transformOrigin:"{fx * 100:.0f}% {fy * 100:.0f}%"}},T(0));',
               tw(f"#{sid}_img", f"scale:{z}", 0, d + .5, "power1.inOut"), st(f"#{sid}_w", "scale:.97", 0), tw(f"#{sid}_w", "scale:1.02", 0, d + .5, "sine.inOut")]
    else:   # drift: slow push + lateral drift
        sgn = 1 if i % 2 else -1
        js += [st(f"#{sid}_img", f"scale:1.06,x:{-22 * sgn}", 0), tw(f"#{sid}_img", f"scale:1.13,x:{22 * sgn}", 0, d + .5, "sine.inOut")]
    hc, jc = capblock(sid, m["caption"], m["credit"], warn=(k == "21"))
    html += hc; js.append(jc)
    h2, j2 = overlay(s, sid, d); html += h2; js.append(j2)
    h3, j3 = extras(s, sid, d); html += h3; js.append(j3)
    return html, J(*js)


def split_shot(s, sid, d):
    """Two real photos side by side on black (split-screen), each in its own moving panel."""
    ks = s["name"].split("|"); html = '<div class="full" style="background:#000"></div>'; js = []
    PW, PH, Y = 880, 680, 120
    for q, k in enumerate(ks):
        m = META[f"r_{k}"]; sw, sh = m["w"], m["h"]
        sc = max(PW / sw, PH / sh) * 1.1; iw, ih = sw * sc, sh * sc
        x = 60 + q * (PW + 40)
        html += (f'<div id="{sid}_p{q}" style="position:absolute;left:{x}px;top:{Y}px;width:{PW}px;height:{PH}px;overflow:hidden;border-radius:16px;box-shadow:0 0 0 1px rgba(255,255,255,.1)">'
                 f'<img class="rimg" id="{sid}_i{q}" src="assets/r_{k}.jpg" style="left:{(PW - iw) / 2:.0f}px;top:{(PH - ih) / 2:.0f}px;width:{iw:.0f}px;height:{ih:.0f}px"></div>'
                 f'<div class="lbl" style="left:{x}px;top:{Y + PH + 8}px;width:{PW}px;font-size:19px;color:#9fb3c8">{m["caption"]} · {m["credit"]}</div>')
        js += [st(f"#{sid}_p{q}", f"opacity:0,x:{-120 if q == 0 else 120}", 0), tw(f"#{sid}_p{q}", "opacity:1,x:0", .1 + q * .25, .7, "power3.out"),
               st(f"#{sid}_i{q}", f"scale:1,x:{(-1) ** q * 20}", 0), tw(f"#{sid}_i{q}", f"scale:1.1,x:{(-1) ** (q + 1) * 20}", 0, d + .5, "sine.inOut")]
    h3, j3 = extras(s, sid, d); html += h3; js.append(j3)
    return html, J(*js)


def code_shot(s, sid, d):
    p = s["params"]; i = s["i"]
    kp = {k: v for k, v in p.items() if k not in ("from", "tr", "co", "chip", "hudc", "ill", "ov")}
    kp["at"] = local_at(s)
    if s["name"] == "steps":
        kp["imgs"] = [(k, META[f"r_{k}"]["caption"], META[f"r_{k}"]["credit"], META[f"r_{k}"]["sw"], META[f"r_{k}"]["sh"]) for k in p["imgs"]]
    h, j = KINDS_A[s["name"]](sid, d, **kp)
    r = random.Random(i)
    neb = r.choice(["79,195,247", "179,136,255", "255,111,174", "29,233,182", "255,183,77"])
    pre = f'<div class="glow" id="{sid}_nb" style="left:{r.randint(-200, 900)}px;top:{r.randint(-200, 400)}px;width:1300px;height:900px;background:radial-gradient(ellipse,rgba({neb},.10),rgba({neb},0) 65%)"></div>'
    vjs = [tw(f"#{sid}_nb", f"x:{r.randint(-250, 250)},y:{r.randint(-100, 100)},scale:1.2", 0, d + .5, "sine.inOut")]
    html = pre + f'<div class="full" id="{sid}_cam" style="transform-origin:50% 45%">{h}</div>'
    mv = ["scale:1.05", "scale:1.04,x:-24", "scale:1.05,y:-14", "scale:1.03,x:24"][i % 4]
    cam = [st(f"#{sid}_cam", "scale:1,x:0,y:0", 0), tw(f"#{sid}_cam", mv, 0, d + .5, "sine.inOut")]
    he, je = extras(s, sid, d)
    return html + he, J(*vjs, *cam, j, je)


def captions(t_a, t_b):
    ws = [w for w in WORDS if t_a - 0.01 <= w["offset_s"] < t_b - 0.01]
    chunks = chunk(ws)
    html, js = "", []
    for i, ch in enumerate(chunks):
        a = ch[0]["offset_s"] - t_a; last = ch[-1]
        b = min(last["offset_s"] + last["duration_s"] + 0.3 - t_a, (chunks[i + 1][0]["offset_s"] - t_a) if i + 1 < len(chunks) else 1e9, t_b - t_a)
        html += f'<div class="cap" id="cap{i}">{" ".join(w["text"] for w in ch)}</div>'
        js.append(f'tl.set("#cap{i}",{{opacity:1}},{a:.3f});tl.set("#cap{i}",{{opacity:0}},{b:.3f});')
    return html, "\n".join(js)


def chunk(ws):
    """Caption chunks: break on a new line, a pause > 0.28 s, sentence punctuation, or 7 words / ~42 characters."""
    chunks, cur = [], []
    for w in ws:
        if cur and (w["line"] != cur[-1]["line"] or w["offset_s"] - (cur[-1]["offset_s"] + cur[-1]["duration_s"]) > 0.28 or len(cur) >= 7
                    or cur[-1]["text"][-1:] in ".?!," or sum(len(x["text"]) + 1 for x in cur) + len(w["text"]) > 44):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur: chunks.append(cur)
    return chunks


def transition(kind, sid, prev, s0):
    js = []
    if kind == "whip":
        js += [f'tl.fromTo("#{sid}",{{x:1920,filter:"blur(26px)"}},{{x:0,filter:"blur(0px)",duration:.5,ease:"power3.out",immediateRender:false}},{s0:.3f});', f'tl.set("#{sid}",{{filter:"none"}},{s0 + .52:.3f});']
        if prev: js += [f'tl.to("#{prev}",{{x:-1920,filter:"blur(26px)",duration:.5,ease:"power3.out"}},{s0:.3f});']
    elif kind == "zoom":
        js += [f'tl.fromTo("#{sid}",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.6,ease:"power2.out",immediateRender:false}},{s0:.3f});']
        if prev: js += [f'tl.to("#{prev}",{{scale:2.2,opacity:0,duration:.6,ease:"power2.in"}},{s0:.3f});']
    elif kind == "iris":
        js += [f'tl.fromTo("#{sid}",{{clipPath:"circle(0% at 50% 45%)"}},{{clipPath:"circle(76% at 50% 45%)",duration:.75,ease:"power2.inOut",immediateRender:false}},{s0:.3f});',
               f'tl.set("#{sid}",{{clipPath:"none"}},{s0 + .8:.3f});']
    elif kind == "wipe":
        js += [f'tl.fromTo("#{sid}",{{clipPath:"polygon(0% 0%,0% 0%,-20% 100%,-20% 100%)"}},{{clipPath:"polygon(0% 0%,120% 0%,100% 100%,-20% 100%)",duration:.7,ease:"power2.inOut",immediateRender:false}},{s0:.3f});',
               f'tl.set("#{sid}",{{clipPath:"none"}},{s0 + .75:.3f});']
    elif kind == "push":
        js += [f'tl.fromTo("#{sid}",{{y:1080}},{{y:0,duration:.65,ease:"power3.inOut",immediateRender:false}},{s0:.3f});']
        if prev: js += [f'tl.to("#{prev}",{{y:-1080,duration:.65,ease:"power3.inOut"}},{s0:.3f});']
    elif kind == "blur":
        js += [f'tl.fromTo("#{sid}",{{opacity:0,filter:"blur(30px)",scale:1.08}},{{opacity:1,filter:"blur(0px)",scale:1,duration:.8,ease:"power2.out",immediateRender:false}},{s0:.3f});',
               f'tl.set("#{sid}",{{filter:"none"}},{s0 + .82:.3f});']
    else:
        js += [f'tl.fromTo("#{sid}",{{opacity:0}},{{opacity:1,duration:.5,ease:"none",immediateRender:false}},{s0:.3f});']
    return "\n".join(js)


def seg_shots(nm, shots):
    a, b = seg_range(nm)
    return [s for s in shots if a <= s["line"] <= b]


def write_seg(nm, shots, out_dir=None):
    t_a, t_b = seg_times(nm); d = t_b - t_a
    mine = seg_shots(nm, shots)
    html, js, used = [], [], []
    prev = None
    for n, s in enumerate(mine):
        sid = f"h{s['i']}"
        s0, s1 = max(s["t0"], t_a) - t_a, min(s["t1"], t_b) - t_a
        sd = s1 - s0
        if s["kind"] == "f": h, j = flow_shot(s, sid, sd)
        elif s["kind"] == "r": h, j = real_shot(s, sid, sd)
        elif s["kind"] == "s": h, j = split_shot(s, sid, sd)
        else: h, j = code_shot(s, sid, sd)
        used += images_of(s)
        j = re.sub(r"T\(([-\d.]+)\)", lambda m_: f"{s0 + float(m_.group(1)):.3f}", j)
        html.append(f'<div class="shot" id="{sid}">{h}</div>')
        js.append(f'tl.set("#{sid}",{{display:"block"}},{s0:.3f});tl.set("#{sid}",{{display:"none"}},{s1 + 0.85:.3f});')
        if n > 0:
            js.append(transition(s["params"].get("tr", "fade"), sid, prev, s0))
        else:   # chapter opening: soft fade up from the previous chapter's last frame tone
            js.append(f'tl.fromTo("#{sid}",{{opacity:0}},{{opacity:1,duration:.6,ease:"sine.out",immediateRender:false}},0);')
        js.append(j)
        prev = sid
    ch, cj = captions(t_a, t_b)
    far, near = star_svg(380, 1, 2600, 1300), star_svg(90, 2, 2600, 1300, 3.2)
    endfade = ""
    if nm == SEGMENTS[-1][0]:
        endfade = f'tl.to("#segfade",{{opacity:1,duration:1.6,ease:"sine.in"}},{d - 1.7:.3f});'
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{d:.4f}" data-width="1920" data-height="1080">
<div class="abs" id="far" style="left:-340px;top:-110px">{far}</div><div class="abs" id="near" style="left:-340px;top:-110px">{near}</div>
{''.join(html)}<div class="flash" id="segflash"></div><div id="vig"></div><div id="capband"></div>{ch}<div class="full" id="segfade" style="background:#000;opacity:0"></div></div>
<script src="gsap.min.js"></script><script>
const tl = gsap.timeline({{paused:true}});
tl.to("#far",{{x:-110,duration:{d:.3f},ease:"none"}},0);tl.to("#near",{{x:-260,duration:{d:.3f},ease:"none"}},0);
{chr(10).join(js)}
{cj}
{endfade}
tl.set({{}},{{}},{d:.3f});
window.__timelines=window.__timelines||{{}};window.__timelines["root"]=tl;
</script></body></html>"""
    pdir = out_dir or f"{B}/{nm}"
    if os.path.exists(f"{pdir}/assets"): shutil.rmtree(f"{pdir}/assets")
    os.makedirs(f"{pdir}/assets", exist_ok=True)
    open(f"{pdir}/index.html", "w", encoding="utf-8").write(doc)
    for u in set(re.findall(r'assets/([\w\-\.]+)', doc)):
        shutil.copy(f"{ASSETS}/{u}", f"{pdir}/assets/{u}")
    shutil.copy(f"{HF_ENGINE}/node_modules/gsap/dist/gsap.min.js", f"{pdir}/gsap.min.js")
    return d, used


def hf_env():
    return dict(os.environ, PATH=os.path.dirname(NODE) + os.pathsep + FFDIR + os.pathsep + os.environ["PATH"])


def lint_seg(nm):
    r = subprocess.run([NODE, CLI, "lint"], cwd=f"{B}/{nm}", env=hf_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout or "") + (r.stderr or "")


def critic(nm, shots, extra_at=None):
    """Snapshot the MIDDLE frame of every shot (plus any extra local times) -> one labelled contact sheet."""
    from PIL import Image, ImageDraw, ImageFont
    t_a, t_b = seg_times(nm)
    mine = seg_shots(nm, shots)
    ts = [round(min(max((s["t0"] + s["t1"]) / 2 + (0.0 if s["t1"] - s["t0"] < 6 else (s["t1"] - s["t0"]) * .18), s["t0"] + .9), s["t1"] - .3) - t_a, 2) for s in mine]
    labels = [f"#{s['i']} L{s['line']} {s['kind']}:{s['name']} {s['params'].get('t', s['params'].get('rt', ''))} {s['t1'] - s['t0']:.1f}s" for s in mine]
    for t in extra_at or []:
        ts.append(t); labels.append(f"t={t}")
    sdir = f"{B}/critic/{nm}"
    if os.path.exists(sdir): shutil.rmtree(sdir)
    os.makedirs(sdir, exist_ok=True)
    r = subprocess.run([NODE, CLI, "snapshot", "--at", ",".join(f"{t:.2f}" for t in ts), "--no-end", "-o", sdir, "--describe", "false", "--timeout", "30000"],
                       cwd=f"{B}/{nm}", env=hf_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    pngs = sorted(glob.glob(f"{sdir}/*.png"))
    if len(pngs) != len(ts):
        print(r.stdout[-1500:], r.stderr[-1500:])
    cols = 3; tw_, th_ = 640, 360
    rows = (len(pngs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw_, rows * (th_ + 26)), (20, 20, 20))
    dr = ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype("arial.ttf", 18)
    except Exception: font = None
    for q, pth in enumerate(pngs):
        im = Image.open(pth).convert("RGB").resize((tw_, th_))
        x, y = (q % cols) * tw_, (q // cols) * (th_ + 26)
        sheet.paste(im, (x, y + 26))
        if q < len(labels): dr.text((x + 4, y + 3), labels[q], fill=(255, 230, 0), font=font)
    out = f"{B}/critic/{nm}.jpg"; sheet.save(out, quality=86)
    print("critic sheet ->", out, len(pngs), "of", len(ts))


def free_mb():
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory"], capture_output=True, text=True)
        return int(r.stdout.strip()) // 1024
    except Exception:
        return 99999


def render_seg(nm, tries=4):
    pdir = f"{B}/{nm}"; os.makedirs(OUT, exist_ok=True); out = f"{OUT}/{nm}.mp4"
    lt = lint_seg(nm)
    print(nm, "lint:", lt.strip().splitlines()[-1] if lt.strip() else "-", flush=True)
    for attempt in range(1, tries + 1):
        t = time.time()
        r = subprocess.run([NODE, CLI, "render", "--output", out, "--fps", str(FPS), "--quality", "standard", "--workers", os.environ.get("HF_WORKERS", "1")],
                           cwd=pdir, env=hf_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0 and os.path.exists(out):
            el = time.time() - t
            with open(f"{B}/render_times.txt", "a") as f: f.write(f"{nm}\t{el:.0f}s\t{time.strftime('%H:%M')}\n")
            print(nm, "rendered in %.1f min" % (el / 60), time.strftime("%H:%M"), flush=True)
            return
        print(r.stdout[-1500:], r.stderr[-1500:], flush=True)
        if os.path.exists(out): os.remove(out)
        # likely reaped for memory: wait for memory to come back, then retry (never start alongside another heavy job)
        print(f"{nm}: render failed (attempt {attempt}, code {r.returncode}); waiting for free memory...", flush=True)
        for _ in range(30):
            time.sleep(60)
            if free_mb() > 4500: break
    raise SystemExit(f"render failed: {nm}")


def sheet(nm, n=16):
    src = f"{OUT}/{nm}.mp4"; t_a, t_b = seg_times(nm); d = t_b - t_a
    os.makedirs(f"{B}/chk", exist_ok=True)
    frames = [int((k + .5) * d / n * FPS) for k in range(n)]
    sel = "+".join(rf"eq(n\,{f})" for f in frames)
    out = f"{B}/chk/{nm}_even.jpg"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-vf", f"select='{sel}',scale=480:270,tile=4x4", "-frames:v", "1", "-fps_mode", "passthrough", out], check=True)
    print("sheet ->", out)


# ------------------------------------------------------------------ main
def cmd_plan():
    shots = build_shots()
    from collections import Counter
    print("shots:", len(shots), dict(Counter(s["kind"] for s in shots)), "avg %.1fs" % (END / len(shots)))
    seen = []
    for s in shots:
        for k in images_of(s):
            assert k not in seen, f"IMAGE USED TWICE: {k}"
            assert k in META, f"asset not prepared: {k}"
            seen.append(k)
        if s["kind"] == "x": assert s["name"] in KINDS_A, s["name"]
        local_at(s)
        for c in s["params"].get("co") or []:
            if isinstance(c[3], str): wt(s["line"], c[3])
        if s["params"].get("chip") and s["params"]["chip"][2]: wt(s["line"], s["params"]["chip"][2])
        if s["params"].get("ov"): wt(s["line"], s["params"]["ov"][1])
    have = {k for k in META if k[:2] in ("f_", "r_")}
    print("images used:", len(seen), "of", len(have), "| unused:", sorted(have - set(seen)))
    if len(seen) < len(have): print("!! SHORT OF UNIQUE PICTURES: not every prepared image is placed")
    tr = lambda s: s["params"].get("t") if s["kind"] == "f" else ("real-" + s["params"].get("rt", "drift")) if s["kind"] == "r" else ("split" if s["kind"] == "s" else "code")
    print("treatments:", dict(Counter(tr(s) for s in shots)))
    print("transitions:", dict(Counter(s["params"].get("tr", "-") for s in shots)))
    for a, b in zip(shots, shots[1:]):
        if tr(a) == tr(b) and tr(a) != "code": print("WARN neighbouring same treatment", a["i"], b["i"], tr(a))
        if a["params"].get("tr") == b["params"].get("tr"): print("WARN neighbouring same transition", a["i"], b["i"], b["params"].get("tr"))
        if a["kind"] == b["kind"] == "x" and a["name"] == b["name"]: print("WARN same code kind back to back", a["name"])
    for nm, a, b in SEGMENTS:
        t_a, t_b = seg_times(nm); print(f"  {nm:12s} lines {a}-{b}  {t_b - t_a:6.1f}s  shots {sum(1 for s in shots if a <= s['line'] <= b)}")
    for s in shots:
        print(f"   #{s['i']:2d} L{s['line']:2d} {s['t0']:7.2f}-{s['t1']:7.2f} ({s['t1'] - s['t0']:4.1f}s) {s['kind']}:{s['name']:12s} {tr(s):14s} tr={s['params'].get('tr', '-')}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"; names = sys.argv[2:]
    sel = names or [n for n, a, b in SEGMENTS]
    if cmd == "plan": cmd_plan(); return
    if cmd == "html":
        shots = build_shots()
        for nm in sel:
            d, u = write_seg(nm, shots); print(nm, "%.1fs" % d, len(u), "images ->", f"{B}/{nm}/index.html")
    elif cmd == "lint":
        for nm in sel: print(nm, lint_seg(nm)[-3000:])
    elif cmd == "critic":
        shots = build_shots()
        extra = [float(x) for x in os.environ.get("AT", "").split(",") if x]
        for nm in sel:
            write_seg(nm, shots); critic(nm, shots, extra)
    elif cmd == "render":
        shots = build_shots()
        for nm in sel:
            if os.path.exists(f"{OUT}/{nm}.mp4") and not os.environ.get("FORCE"): print(nm, "exists, skip"); continue
            write_seg(nm, shots); render_seg(nm); sheet(nm)
    elif cmd == "sheet":
        for nm in sel: sheet(nm)
    elif cmd == "sfx":
        import alien1_fx; alien1_fx.synth(f"{B}/bed.wav", END, [line_t(a) for nm, a, b in SEGMENTS][1:])
    elif cmd == "final": cmd_final()
    elif cmd == "credits": write_credits()
    elif cmd == "srt": write_srt()


def cmd_final():
    env = dict(os.environ, PATH=FFDIR + os.pathsep + os.environ["PATH"])
    parts = [f"{OUT}/{nm}.mp4" for nm, a, b in SEGMENTS]
    for p_ in parts: assert os.path.exists(p_), p_
    lst = f"{B}/concat.txt"; open(lst, "w").write("".join(f"file '{p_}'\n" for p_ in parts))
    vf = "eq=contrast=1.04:saturation=1.06:gamma=0.99,vignette=angle=PI/6"
    final = f"{PART}/alien_part1.mp4"
    filt = (f"[1:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,apad=whole_dur={END:.3f},asplit=2[nar][key];"
            "[2:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo[bed0];"
            "[bed0][key]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[bedd];"
            "[nar][bedd]amix=inputs=2:weights='1 0.55':normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[a]")
    t = time.time()
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{AUD}/narration.mp3", "-i", f"{B}/bed.wav", "-filter_complex", filt,
                    "-vf", vf, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4",
                    "-c:a", "aac", "-b:a", "256k", "-t", f"{END:.3f}", "-movflags", "+faststart", final], check=True, env=env)
    print("FINAL ->", final, "%.1f min" % ((time.time() - t) / 60))


def write_srt():
    chunks = chunk(WORDS)
    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s_, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s_:02d},{ms:03d}"
    out = []
    for i, ch in enumerate(chunks):
        a = ch[0]["offset_s"]; last = ch[-1]
        b = min(last["offset_s"] + last["duration_s"] + 0.3, chunks[i + 1][0]["offset_s"] if i + 1 < len(chunks) else DUR)
        out.append(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{' '.join(w['text'] for w in ch)}\n")
    open(f"{PART}/alien_part1.en.srt", "w", encoding="utf-8").write("\n".join(out))
    print("srt ->", f"{PART}/alien_part1.en.srt", len(out), "cues")


def write_credits():
    """CREDITS_FOR_DESCRIPTION.txt: every real photo actually used, in order, with creator + licence + source link."""
    src = open(f"{PART}/real_images/CREDITS.txt", encoding="utf-8").read()
    info = {}
    for m in re.finditer(r"^(\d\d)_cue\S+\.jpg\n\s+Title: (.*)\n\s+Creator/credit: (.*)\n\s+Licence: (.*)\n\s+Source: (.*)$", src, re.M):
        info[m.group(1)] = dict(title=m.group(2).strip(), creator=m.group(3).strip(), lic=m.group(4).strip(), url=m.group(5).strip())
    shots = build_shots(); order = []
    for s in shots:
        for k in images_of(s):
            if k.startswith("r_") and k[2:] not in order: order.append(k[2:])
    by, pd = [], []
    for nn in order:
        i = info[nn]; m = META[f"r_{nn}"]
        lic = i["lic"].split(" http")[0].strip() or "Public domain"
        lic_url = (i["lic"].split(" ", 2)[-1] if "http" in i["lic"] else "")
        line = f"• {m['caption']}: {m['credit'].split(' · ')[0]}, {lic}" + (f" ({lic_url})" if "CC BY" in lic else "") + f", via Wikimedia Commons: {i['url']}"
        (by if "CC BY" in lic else pd).append(line)
    txt_ = ["IMAGE CREDITS", "",
            "Photographs used under Creative Commons licences (attribution required):"] + by + ["",
            "Public-domain / CC0 images (credit given as a courtesy):"] + pd + ["",
            "Notes: the papyrus shown is an Old Kingdom papyrus from Gebelein (Museo Egizio, CC0), not the Merer papyri; the dig-site photo is a",
            "generic excavation in England (Worcestershire Archaeology), not Giza or Wadi al-Jarf. CC BY-SA images were cropped/animated; the",
            "share-alike licence applies to those images.", "",
            "Illustrations: generated with Google Flow (channel artwork). Animations and maps: made by the channel.",
            "Narration: AI voice. Music and sound: synthesised in code by the channel."]
    open(f"{PART}/CREDITS_FOR_DESCRIPTION.txt", "w", encoding="utf-8").write("\n".join(txt_) + "\n")
    print("credits ->", f"{PART}/CREDITS_FOR_DESCRIPTION.txt", len(by), "CC BY/BY-SA +", len(pd), "PD/CC0")


if __name__ == "__main__":
    main()
