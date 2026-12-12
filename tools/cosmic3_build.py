"""Unsolved Universe Ep.3 "The Planet Still Inside You" -- full HyperFrames build (copied from cosmic2_build.py and adapted).

    python tools/cosmic3_build.py plan              # shot table summary, image-use check, treatment rotation check
    python tools/cosmic3_build.py html [seg ...]    # write HyperFrames projects (one per chapter)
    python tools/cosmic3_build.py lint [seg ...]
    python tools/cosmic3_build.py critic [seg ...]  # snapshot the MIDDLE frame of every shot -> build/critic/<seg>.jpg (before rendering)
    python tools/cosmic3_build.py render [seg ...]  # render chapters one at a time (resumable; FORCE=1 to redo)
    python tools/cosmic3_build.py sheet [seg ...]   # 16-frame contact sheet per rendered chapter
    python tools/cosmic3_build.py sfx               # synthesised sound design -> build/sfx.wav
    python tools/cosmic3_build.py final             # concat + mix + light grade -> ep03_planet.mp4
    python tools/cosmic3_build.py srt | credits
Shot timing: lines from beats.json; shots can be pinned to a word ("from": "word") and callouts / scene hits ("at") are resolved
from words.json, so every hit lands on its word (to the frame).
"""
import glob, json, math, os, random, re, shutil, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from cosmic_kinds import TEAL, CYAN, AMBER, RED, TXT, DIM, FONT, tw, st, stars_burst  # noqa
from cosmic2_kinds import particles, txt, glowdiv, dotdiv, J, GOLD, VIOLET, PINK
from cosmic3_kinds import KINDS3, kin, hud

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep03-the-planet-inside-you"
B = f"{EP}/build"; ASSETS = f"{B}/assets"; OUT = f"{B}/out"
HF_ENGINE = "D:/Claude Project/HyperFrames Test/chola-test"
NODE = (glob.glob(os.path.expanduser("~/tools/node-v*-win-x64/node.exe")) or ["node"])[0]
FFDIR = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
FFMPEG = f"{FFDIR}/ffmpeg.exe"
CLI = f"{HF_ENGINE}/node_modules/hyperframes/bin/hyperframes.mjs"
FPS = 30
beats = json.load(open(f"{EP}/beats.json")); S = list(beats["S"]); S[0] = 0.0; DUR = beats["dur"]
WORDS = json.load(open(f"{EP}/words.json"))
NLINES = len(S)
META = json.load(open(f"{ASSETS}/meta.json")) if os.path.exists(f"{ASSETS}/meta.json") else {}
ALL_KINDS = dict(KINDS3)


def line_t(k): return S[k] if k < NLINES else DUR


def _norm(w): return re.sub(r"[^a-z0-9\-']", "", w.lower())


def wt(line, word):
    """Absolute start time of `word` (prefix match, case-insensitive) in narration line `line`; 'word#2' = 2nd occurrence."""
    n = 1
    if "#" in word: word, n = word.split("#"); n = int(n)
    key = _norm(word); k = 0
    for w in WORDS:
        if w["line"] != line: continue
        toks = [_norm(x) for x in w["text"].split()]
        if any(t.startswith(key) for t in toks) or _norm(w["text"].replace(" ", "")).startswith(key):
            k += 1
            if k == n: return w["offset_s"]
    raise KeyError(f"word '{word}'#{n} not in line {line}")


# ------------------------------------------------------------------ shot plan
# ("f", "NN", {t: treatment})  ("r", real_id, {})  ("x", kind, {})
# from = pin the shot start to a word; co = callouts [(text, x, y, word-or-fraction, colour[, size])]; at = word list for scene hits
# tr = incoming transition: fade/whip/zoom/iris/wipe/flash/push/blur
P = {
 0: [("x", "opendate", {"at": ["August", "Twelve"], "tr": "fade"}),
     ("f", "02", {"t": "spin", "ang": 28, "from": "Two", "tr": "flash", "co": [("HANFORD · USA", 360, 170, "Two", CYAN), ("LIVINGSTON · USA", 360, 250, "America", CYAN), ("VIRGO · ITALY", 1560, 210, "Italy", VIOLET)]}),
     ("x", "stretch", {"from": "feel", "at": ["stretch", "squeeze", "less"], "tr": "zoom"})],
 1: [("x", "chirp", {"mode": "open", "at": ["rises", "chirp", "hundred", "stops"], "tr": "wipe"})],
 2: [("x", "later17", {"at": ["One", "later"], "tr": "blur"}),
     ("f", "05", {"t": "flare", "from": "flash", "tr": "flash", "co": [("A FLASH OF GAMMA RAYS", 960, 90, "gamma", VIOLET, 46), ("SAME SPOT IN THE SKY", 960, 770, "same", GOLD)]})],
 3: [("r", "x_earth_limb", {"tr": "iris", "co": [("WITHIN HOURS…", 960, 90, "hours", AMBER, 50)]}),
     ("x", "swing", {"from": "turns", "tr": "push"}),
     ("x", "sixty", {"from": "answers", "at": ["sixty"], "tr": "wipe"})],
 4: [("x", "threethings", {"at": ["Where", "gold#2", "iron", "ground"], "tr": "zoom"})],
 5: [("x", "qcard", {"kicker": "THE QUESTION FOR THIS WHOLE VIDEO", "text": "Where did the stuff you are made of come from?", "tr": "iris"}),
     ("r", "blue_marble", {"from": "and", "rt": "dive", "tr": "zoom", "co": [("…AND A DEAD PLANET", 1500, 260, "dead", VIOLET, 46), ("BURIED UNDERNEATH YOU?", 1500, 340, "buried", VIOLET, 46)]})],
 6: [("r", "x_veil", {"tr": "whip", "co": [("THE ANSWER: AT THE END", 960, 90, "end", TEAL, 46)]}),
     ("x", "caseclosed", {"from": "But", "a": "A SIMPLE ANSWER?", "b": "THE GOLD STORY IS NOT FINISHED", "at": ["But", "twist#2"], "tr": "flash"})],
 # ---- CH1 star stuff
 7: [("r", "iss_earth", {"tr": "zoom", "rt": "tilt", "co": [("THE SIMPLEST FACT ABOUT YOU", 960, 90, "simplest", TEAL, 46)]}),
     ("x", "notmadehere", {"from": "Almost", "at": ["Almost", "made"], "tr": "iris"})],
 8: [("f", "11", {"t": "spin", "ang": 0, "orbit": True, "tr": "whip", "co": [("HYDROGEN", 560, 120, "hydrogen", CYAN, 60), ("+ HELIUM", 1400, 120, "helium", PINK, 60)]}),
     ("r", "hubble_deep", {"from": "That", "tr": "zoom", "co": [("THE OLDEST GALAXIES: THE SAME TWO GASES", 960, 60, "oldest", AMBER, 42)]})],
 9: [("x", "bodyatoms", {"at": ["carbon", "oxygen", "calcium", "built"], "tr": "wipe"}),
     ("r", "x_carina", {"from": "And", "rt": "rise", "tr": "flash", "co": [("THE ONLY FACTORIES BIG ENOUGH: STARS", 960, 70, "stars", GOLD, 46)]})],
 10: [("r", "sun_sdo", {"tr": "zoom", "co": [("A STAR IS A FURNACE", 960, 80, "furnace", AMBER, 56)]}),
      ("f", "07", {"t": "reveal", "mode": "iris", "from": "In", "tr": "blur", "co": [("ITS CORE", 1500, 160, "core", GOLD, 52)]}),
      ("x", "fusionchain", {"from": "Hydrogen", "at": ["Hydrogen", "helium", "helium#2", "carbon"], "tr": "push"}),
      ("f", "08", {"t": "glow", "from": "And#3", "tr": "iris", "co": [("…AND ON, UP THE TABLE", 960, 90, "up", GOLD, 52)]})],
 11: [("r", "x_eta_carinae", {"tr": "whip", "co": [("A HARD STOP", 960, 80, "hard", RED, 60)]}),
      ("x", "ironwall", {"from": "At", "at": ["iron", "stops", "Making", "energy"], "tr": "flash"}),
      ("f", "09", {"t": "shimmer", "from": "star", "tr": "zoom", "co": [("A STAR CANNOT MAKE GOLD THIS WAY", 960, 80, "gold", GOLD, 50)]})],
 12: [("x", "endline", {"tr": "push"}),
      ("r", "crab_nebula", {"from": "Which", "tr": "iris", "co": [("THE IRON IN YOUR BLOOD: MADE IN A STAR", 960, 70, "made", RED, 42)]}),
      ("f", "10", {"t": "particles", "mode": "out", "from": "flung", "tr": "flash", "co": [("…FLUNG INTO SPACE", 960, 90, "space", AMBER, 56)]})],
 13: [("x", "heavier", {"at": ["gold", "Platinum", "Uranium"], "tr": "wipe"}),
      ("f", "12", {"t": "reveal", "mode": "strips", "n": 6, "from": "So", "tr": "zoom", "co": [("SO WHO MADE THEM?", 960, 90, "where", GOLD, 64)]})],
 # ---- CH2 the sixty-year mystery
 14: [("x", "paper1957", {"at": ["recipe", "squeeze", "flood"], "tr": "iris"}),
      ("x", "rprocess", {"from": "flood", "at": ["flood", "dozens"], "tr": "zoom"})],
 15: [("f", "13", {"t": "particles", "mode": "in", "tr": "whip", "co": [("THE r-PROCESS", 960, 90, "r-process", GOLD, 64)]}),
      ("x", "rapid", {"from": "stands", "at": ["rapid", "recipe", "kitchen"], "tr": "push"})],
 16: [("x", "neutronneed", {"at": ["unthinkable", "neutrons"], "tr": "blur"}),
      ("r", "supernova_art", {"from": "For", "tr": "flash", "co": [("FOR DECADES: EXPLODING STARS?", 960, 80, "exploding", AMBER, 50)]}),
      ("r", "cas_a", {"from": "simulations", "tr": "wipe", "co": [("THE SIMULATIONS NEVER QUITE WORKED", 960, 860 - 80, "never", RED, 46)]})],
 17: [("x", "collisionidea", {"at": ["1970s", "collision", "Not"], "tr": "iris"}),
      ("f", "14", {"t": "tilt", "from": "Of", "tr": "zoom", "co": [("THE DEAD HEARTS OF STARS", 960, 60, "dead", CYAN, 52)]})],
 18: [("r", "neutron_star_art", {"tr": "whip", "rt": "tilt", "co": [("A NEUTRON STAR", 960, 70, "neutron", CYAN, 56)]}),
      ("x", "nsscale", {"from": "An", "at": ["city", "heavier"], "tr": "push"}),
      ("f", "15", {"t": "dolly", "from": "teaspoon", "tr": "zoom", "co": [("ONE TEASPOON: BILLIONS OF TONS", 960, 90, "billions", GOLD, 56)]})],
 19: [("f", "16", {"t": "spin", "ang": 70, "tr": "iris", "co": [("TWO OF THEM, ORBITING", 960, 90, "orbiting", CYAN, 54)]}),
      ("x", "inspiral", {"from": "spiralling", "at": ["millions", "last", "colliding"], "tr": "blur"}),
      ("r", "gw_merger_sim", {"from": "colliding", "tr": "flash", "co": [("A SIGNIFICANT FRACTION OF LIGHT SPEED", 960, 70, "fraction", GOLD, 46)]})],
 20: [("x", "unproven", {"at": ["beautiful", "violent", "unproven", "forty"], "tr": "wipe"})],
 # ---- CH3 August 2017
 21: [("f", "03", {"t": "shimmer", "tr": "flash", "co": [("AUGUST 2017", 960, 90, "August", GOLD, 70)]}),
      ("f", "04", {"t": "reveal", "mode": "wipe", "from": "The#2", "tr": "push", "co": [("THE SHAPE OF THE WAVE", 960, 90, "shape", GOLD, 56)]}),
      ("x", "chirp", {"mode": "decode", "from": "exactly", "at": ["collided", "Two", "hundred"], "tr": "zoom"})],
 22: [("x", "twosignals", {"at": ["gamma-ray", "less", "first", "Gravity", "light"], "tr": "iris"})],
 23: [("f", "06", {"t": "tilt", "tr": "whip", "co": [("11 HOURS LATER · CHILE", 960, 70, "eleven", AMBER, 54)]}),
      ("f", "19", {"t": "dolly", "focus": (1550, 430), "from": "found", "tr": "zoom", "co": [("A NEW POINT OF LIGHT", 960, 90, "point", CYAN, 56)]}),
      ("r", "ngc4993", {"from": "that", "tr": "wipe", "co": [("NOT THERE THE NIGHT BEFORE", 960, 140, "night", GOLD, 48)]})],
 24: [("x", "kilocolor", {"at": ["blue", "red", "predicted"], "tr": "iris"}),
      ("f", "18", {"t": "reveal", "mode": "strips", "n": 3, "from": "They", "tr": "push", "co": [("A KILONOVA", 960, 80, "kilonova", PINK, 72)]})],
 25: [("x", "fingerprints", {"at": ["spectrum", "fingerprints", "heavy"], "tr": "blur"})],
 26: [("x", "earths13k", {"at": ["four", "thirteen"], "tr": "zoom"}),
      ("f", "20", {"t": "glow", "from": "Gold", "tr": "flash", "co": [("GOLD · PLATINUM · AND MORE", 960, 80, "Gold", GOLD, 60)]})],
 27: [("f", "17", {"t": "particles", "mode": "out", "tr": "zoom", "co": [("WE WATCHED A PLACE WHERE GOLD IS MADE", 960, 80, "watched", GOLD, 56)]})],
 # ---- CH4 is that the whole story?
 28: [("x", "caseclosed", {"a": "CASE CLOSED?", "b": "NOT QUITE.", "c": "THE HONEST PART BEGINS", "at": ["case", "Not", "honest"], "tr": "flash"})],
 29: [("x", "slowclock", {"at": ["rare", "born", "die", "spiral"], "tr": "wipe"}),
      ("r", "sn1987a", {"from": "which", "tr": "iris", "co": [("HUNDREDS OF MILLIONS OF YEARS… OR LONGER", 960, 70, "hundreds", AMBER, 44)]})],
 30: [("f", "21", {"t": "cut", "tr": "zoom", "co": [("SOME OF THE OLDEST STARS", 960, 80, "oldest", AMBER, 56)]}),
      ("r", "ancient_stars", {"from": "born", "rt": "tilt", "tr": "blur", "co": [("BORN WHEN THE UNIVERSE WAS YOUNG", 960, 70, "young", TXT, 44)]}),
      ("x", "oldstars", {"from": "already", "at": ["already", "heavy", "Collisions"], "tr": "push"})],
 31: [("r", "x_kepler_snr", {"tr": "iris", "co": [("OTHER FACTORIES?", 960, 70, "factories", GOLD, 56), ("A RARE, EXTREME EXPLODING STAR", 960, 790, "rare", AMBER, 44)]}),
      ("x", "datestamp", {"from": "Another", "text": "APRIL 2025", "sub": "ANOTHER IDEA ARRIVES", "at": ["April"], "tr": "flash"})],
 32: [("f", "22", {"t": "spin", "ang": 25, "tr": "zoom", "co": [("2004", 360, 120, "2004", AMBER, 80), ("A MAGNETAR", 1500, 120, "magnetar", VIOLET, 60)]}),
      ("x", "magfield", {"from": "magnetic", "at": ["thousand", "giant"], "tr": "wipe"}),
      ("r", "magnetar_art", {"from": "Nobody", "tr": "iris", "co": [("PART OF ITS AFTERGLOW: UNEXPLAINED", 960, 70, "afterglow", CYAN, 46)]})],
 33: [("f", "23", {"t": "flare", "tr": "flash", "co": [("20 YEARS LATER…", 960, 90, "Twenty", GOLD, 60)]}),
      ("x", "flaredecay", {"from": "radioactive", "at": ["decay", "single", "third"], "tr": "push"})],
 34: [("x", "goldpie", {"at": ["magnetar", "ten", "collisions"], "tr": "iris"}),
      ("r", "andromeda", {"from": "with", "tr": "zoom", "co": [("COLLISIONS: MOST OF THE REST", 960, 70, "collisions", GOLD, 50)]})],
 35: [("x", "caution", {"at": ["new", "one", "checking", "means"], "tr": "wipe"}),
      ("x", "onlyway", {"from": "We", "at": ["once", "only"], "tr": "blur"})],
 # ---- CH5 the arrival on Earth
 36: [("x", "atomdrift", {"at": ["collision", "flare", "explosion"], "tr": "zoom"}),
      ("r", "x_carina_mtn", {"from": "They", "rt": "rise", "tr": "wipe", "co": [("THEY MIXED INTO CLOUDS OF GAS", 960, 70, "clouds", CYAN, 50)]}),
      ("f", "24", {"t": "particles", "mode": "in", "from": "one", "tr": "iris", "co": [("…ONE CLOUD COLLAPSED", 960, 90, "collapsed", GOLD, 56)]})],
 37: [("r", "protoplanetary_disk", {"tr": "zoom", "co": [("OUR SUN + A DISC OF LEFTOVERS", 960, 70, "disc", GOLD, 50)]}),
      ("r", "x_dust_disk", {"from": "Out", "rt": "tilt", "tr": "blur", "co": [("≈ 4.5 BILLION YEARS AGO", 960, 70, "four", AMBER, 56), ("OUR PLANET FORMED", 960, 790, "planet", TEAL, 50)]})],
 38: [("f", "25", {"t": "shimmer", "tr": "iris", "co": [("A TURN THAT HAS NOTHING TO DO WITH STARS", 960, 80, "turn", AMBER, 46)]}),
      ("f", "26", {"t": "dolly", "focus": (1250, 530), "from": "Because", "tr": "whip", "co": [("NOT ALONE FOR LONG", 960, 90, "alone", RED, 60)]})],
 39: [("x", "theiaimpact", {"at": ["Mars", "slammed"], "tr": "push"}),
      ("r", "theia_impact", {"from": "Scientists", "tr": "zoom", "co": [("THE IMPACTOR'S NAME: THEIA", 960, 70, "Theia", AMBER, 56)]})],
 40: [("f", "27", {"t": "particles", "mode": "out", "tr": "flash", "co": [("BOTH WORLDS MELTED", 960, 90, "melted", RED, 62)]}),
      ("x", "moonform", {"from": "ring", "at": ["ring", "cooled", "Moon"], "tr": "iris"}),
      ("f", "28", {"t": "spin", "ang": 35, "from": "gathered", "tr": "blur", "co": [("THE MOON", 960, 90, "Moon", "#e8e8e8", 72)]})],
 41: [("r", "x_moon_farside", {"tr": "zoom", "rt": "dive", "co": [("THE GIANT IMPACT HYPOTHESIS", 960, 70, "giant", AMBER, 52)]}),
      ("x", "whymoon", {"from": "It", "at": ["Moon", "spins"], "tr": "wipe"})],
 42: [("r", "earthrise", {"tr": "iris", "co": [("A PROBLEM THAT IS STILL UNSOLVED", 960, 80, "unsolved", RED, 50)]}),
      ("x", "chemmatch", {"from": "Computer", "at": ["Theia", "Yet", "identical"], "tr": "push"}),
      ("r", "x_apollo17_boulder", {"from": "identical", "rt": "rise", "tr": "fade", "co": [("MOON ROCK ≈ EARTH ROCK", 960, 70, "identical", TEAL, 50)]})],
 43: [("r", "moon_rock", {"tr": "whip", "co": [("ALMOST IDENTICAL", 960, 70, "Almost", TEAL, 56), ("…AND THAT IS STRANGE", 960, 790, "strange", AMBER, 50)]}),
      ("f", "29", {"t": "tilt", "from": "Two", "tr": "zoom", "co": [("DIFFERENT BIRTHPLACES SHOULD NOT MATCH SO WELL", 960, 50, "match", AMBER, 40)]}),
      ("x", "ideas", {"from": "Scientists", "at": ["beside", "mixing", "None"], "tr": "iris"})],
 44: [("r", "x_earth_moon_dscovr", {"tr": "blur", "co": [("WHAT HAPPENED TO THE REST OF THEIA?", 960, 70, "rest", GOLD, 50)]}),
      ("x", "wheretheia", {"from": "If", "at": ["Mars-sized", "fraction", "remaining"], "tr": "wipe"})],
 # ---- CH6 the planet inside you
 45: [("x", "datestamp", {"text": "2023", "sub": "A STARTLING SUGGESTION", "col": VIOLET, "at": ["2023"], "tr": "flash"}),
      ("f", "30", {"t": "reveal", "mode": "iris", "from": "It", "tr": "zoom", "co": [("IT BEGINS WITH EARTHQUAKES", 960, 80, "earthquakes", AMBER, 56)]})],
 46: [("r", "mantle_plume", {"tr": "push", "co": [("WAVES RING THROUGH THE WHOLE PLANET", 960, 50, "waves", AMBER, 44)]}),
      ("x", "seismic", {"from": "And", "at": ["deep", "boundary", "slow", "two"], "tr": "iris"})],
 47: [("r", "africa_earth", {"tr": "zoom", "rt": "dive", "co": [("ONE UNDER AFRICA", 960, 70, "Africa", "#9be27a", 56)]}),
      ("r", "pacific_earth", {"from": "One#2", "tr": "whip", "co": [("ONE UNDER THE PACIFIC", 960, 70, "Pacific", "#7ac8ff", 56)]}),
      ("x", "llvpmap", {"from": "Each", "at": ["blob", "thousands", "core", "large"], "tr": "iris"}),
      ("f", "31", {"t": "glow", "from": "Geologists", "tr": "blur", "co": [("LARGE LOW-VELOCITY PROVINCES", 960, 80, "large", RED, 54)]})],
 48: [("x", "twoideas", {"at": ["Nobody", "piles", "older"], "tr": "wipe"})],
 49: [("f", "32", {"t": "cut", "tr": "zoom", "co": [("THE BURIED REMAINS OF THEIA?", 960, 80, "remains", VIOLET, 60), ("A 2023 PROPOSAL", 960, 790, "study", AMBER, 44)]}),
      ("x", "sinkblobs", {"from": "Simulations", "at": ["dense", "sunk", "two", "survived"], "tr": "iris"})],
 50: [("x", "denser", {"at": ["two", "percent", "settle"], "tr": "push"})],
 51: [("r", "x_sahara", {"tr": "zoom", "co": [("A PIECE OF ANOTHER WORLD, BENEATH AFRICA…", 960, 70, "Africa", "#9be27a", 46)]}),
      ("r", "x_hawaii", {"from": "and", "rt": "tilt", "tr": "whip", "co": [("…AND THE PACIFIC — IF IT IS TRUE", 960, 70, "Pacific", "#7ac8ff", 46)]})],
 52: [("x", "proposal", {"at": ["proposal", "proof", "Other", "test", "seismic", "lunar"], "tr": "iris"}),
      ("r", "x_allende", {"from": "meteorite", "tr": "fade", "co": [("A METEORITE (ALLENDE)", 960, 70, "chemistry", AMBER, 44)]})],
 # ---- CH7 the gold twist
 53: [("x", "goldtwist", {"tr": "flash"})],
 54: [("x", "coresink", {"at": ["iron", "core", "gold", "Most"], "tr": "zoom"}),
      ("f", "33", {"t": "particles", "mode": "fall", "pc": (960, 380), "from": "Most", "tr": "iris", "co": [("MOST OF EARTH'S GOLD WENT DOWN", 960, 80, "gold", GOLD, 54)]})],
 55: [("x", "goldlayer", {"at": ["coat", "several", "Unreachable", "three"], "tr": "push"})],
 56: [("x", "veneer", {"at": ["surface", "later"], "tr": "wipe"}),
      ("f", "34", {"t": "tilt", "from": "After", "tr": "zoom", "co": [("ASTEROIDS AND COMETS KEPT RAINING DOWN", 960, 60, "raining", AMBER, 46)]}),
      ("r", "x_early_earth", {"from": "each", "tr": "blur", "co": [("EACH: A PINCH OF GOLD, PLATINUM…", 960, 110, "pinch", GOLD, 48)]})],
 57: [("x", "lateveneer", {"at": ["late"], "tr": "flash"}),
      ("r", "asteroid_bennu", {"from": "supported", "tr": "iris", "co": [("SUPPORTED BY CHEMISTRY · STILL DEBATED", 960, 70, "supported", TEAL, 44)]}),
      ("r", "comet_67p", {"from": "But", "rt": "tilt", "tr": "zoom", "co": [("…IT SUGGESTS SOMETHING REMARKABLE", 960, 70, "remarkable", GOLD, 46)]})],
 58: [("x", "ringjourney", {"at": ["collision", "flung", "folded", "delivered", "lifted"], "tr": "iris"})],
 # ---- CH8 the answer
 59: [("x", "qcard", {"kicker": "BACK TO OUR QUESTION", "text": "Where did the stuff you are made of come from?", "tr": "zoom"})],
 60: [("x", "origins", {"at": ["Big"], "tr": "push"}),
      ("r", "x_solar_flare", {"from": "Your#2", "tr": "iris", "co": [("CARBON · OXYGEN: BUILT IN STARS", 960, 70, "carbon", AMBER, 50)]}),
      ("r", "x_tycho", {"from": "Your#3", "tr": "whip", "co": [("IRON: THROWN OUT BY EXPLODING STARS", 960, 70, "exploded", RED, 48)]}),
      ("x", "goldsources", {"from": "And#2", "at": ["gold", "collisions", "possibly"], "tr": "flash"})],
 61: [("x", "blobcallback", {"at": ["ground", "Moon"], "tr": "iris"})],
 62: [("x", "unknowns", {"at": ["gold", "Moon", "Theia"], "tr": "wipe"})],
 63: [("r", "earth_night", {"tr": "blur", "rt": "tilt", "co": [("THE UNIVERSE IS NOT FINISHED TELLING US WHO WE ARE", 960, 70, "finished", TEAL, 40)]}),
      ("r", "x_earth_limb_moon", {"from": "universe", "tr": "zoom", "w": 1}),
      ("x", "betterq", {"from": "Every", "at": ["answer", "better"], "tr": "iris"})],
 64: [("x", "zoomchain", {"at": ["galaxies", "atoms", "ground", "case"], "tr": "zoom"})],
 65: [("f", "35", {"t": "spin", "ang": 10, "end": True, "tr": "iris"})],
}
SEGMENTS = [("c00_open", 0, 6), ("c01_stars", 7, 13), ("c02_mystery", 14, 20), ("c03_aug2017", 21, 27), ("c04_whole", 28, 35),
            ("c05_arrival", 36, 44), ("c06_inside", 45, 52), ("c07_gold", 53, 58), ("c08_answer", 59, 65)]
NOSPACE = set()
LEAD = 0.15   # a word-pinned cut lands this much before the word


def build_shots():
    shots = []
    for a, lst in P.items():
        t0, t1 = line_t(a), line_t(a + 1)
        pins = []
        for spec in lst:
            fr = spec[2].get("from")
            pins.append(wt(a, fr) - LEAD if fr else None)
        pins[0] = t0
        # unpinned shots between pins split the gap evenly
        starts = list(pins)
        k = 0
        while k < len(starts):
            if starts[k] is None:
                j = k
                while j < len(starts) and starts[j] is None: j += 1
                lo = starts[k - 1]; hi = starts[j] if j < len(starts) else t1
                n = j - k + 1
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
    """Resolve 'at' words of a code shot to local seconds from the shot start."""
    at = s["params"].get("at")
    if not at: return None
    return [round(wt(s["line"], w) - s["t0"], 3) for w in at]


def seg_range(nm): return [(a, b) for n, a, b in SEGMENTS if n == nm][0]


def seg_times(nm):
    a, b = seg_range(nm)
    return round(line_t(a) * FPS) / FPS, round(line_t(b + 1) * FPS) / FPS


def envelope(fps=15):
    p = f"{B}/env.json"
    if os.path.exists(p): return json.load(open(p))
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", f"{EP}/narration.mp3", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // fps; n = len(x) // hop
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1))
    rms = np.clip(rms / (np.percentile(rms, 97) + 1e-9), 0, 1.2)
    env = [round(float(v), 3) for v in rms]
    os.makedirs(B, exist_ok=True); json.dump(env, open(p, "w"))
    return env


# ------------------------------------------------------------------ html
CSS = f"""
html,body{{margin:0;background:#000}} #root{{position:relative;width:1920px;height:1080px;overflow:hidden;background:radial-gradient(ellipse at 50% 45%,#0d2136 0%,#071322 58%,#020509 100%);font-family:{FONT}}}
.abs{{position:absolute;left:0;top:0}} .shot{{position:absolute;left:0;top:0;width:1920px;height:1080px;display:none;overflow:hidden}} .full{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.streak{{position:absolute;height:3px;background:linear-gradient(90deg,rgba(255,255,255,0),#fff);transform-origin:0 50%}}
.lbl{{position:absolute;font-family:{FONT};text-shadow:0 4px 24px rgba(0,0,0,.85);letter-spacing:.5px}} .num{{position:absolute;font-family:{FONT};font-weight:900;text-shadow:0 6px 30px rgba(0,0,0,.8)}}
.glow{{position:absolute;border-radius:50%}} .dot{{position:absolute;border-radius:50%}} .ring{{position:absolute;border-radius:50%;border:6px solid;opacity:0}} .sp{{position:absolute;border-radius:50%}}
.flash{{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(circle at 50% 50%,#fff,rgba(255,255,255,.35) 55%,rgba(255,255,255,.1) 100%);opacity:0;pointer-events:none}}
.orb{{position:absolute;transform-origin:50% 50%}}
.bar{{position:absolute;background:#10263a;border-radius:44px;overflow:hidden;border:3px solid #24425e}} .fill{{position:absolute;left:0;top:0;height:100%;border-radius:44px}}
.stamp{{position:absolute;font-family:{FONT};font-size:110px;font-weight:900;border:12px solid;padding:0 30px;letter-spacing:6px;white-space:nowrap;background:rgba(0,0,0,.35)}}
.cap{{position:absolute;left:160px;width:1600px;top:905px;text-align:center;font-size:44px;font-weight:600;color:#fff;font-family:{FONT};text-shadow:0 3px 14px #000,0 0 28px #000,0 0 6px #000;opacity:0;line-height:1.25}}
#vig{{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 58%,rgba(0,0,0,.5) 100%);pointer-events:none}}
#capband{{position:absolute;left:0;top:880px;width:1920px;height:200px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.35));pointer-events:none}}
.sweep{{position:absolute;left:-600px;top:-200px;width:420px;height:1500px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.16),rgba(255,255,255,0));transform:rotate(18deg);mix-blend-mode:screen}}
.pill{{position:absolute;padding:10px 26px;border-radius:40px;background:rgba(4,10,18,.72);border:2px solid;font-family:{FONT};font-weight:800;font-size:38px;white-space:nowrap;opacity:0;letter-spacing:1px;box-shadow:0 10px 30px rgba(0,0,0,.6)}}
.tw4{{position:absolute;width:0;height:0}} .tw4 i{{position:absolute;left:-1px;top:-30px;width:2px;height:60px;background:linear-gradient(rgba(255,255,255,0),#fff,rgba(255,255,255,0))}} .tw4 b{{position:absolute;left:-30px;top:-1px;width:60px;height:2px;background:linear-gradient(90deg,rgba(255,255,255,0),#fff,rgba(255,255,255,0))}}
.tw4 u{{position:absolute;left:-6px;top:-6px;width:12px;height:12px;border-radius:50%;background:radial-gradient(circle,#fff,rgba(255,255,255,0) 70%)}}
.rimg{{position:absolute;display:block}}
"""


def star_svg(n, seed, w=2400, h=1300, rmax=2.4, op=(.25, .9)):
    r = random.Random(seed)
    return f'<svg width="{w}" height="{h}">' + "".join(
        f'<circle cx="{r.randint(0, w)}" cy="{r.randint(0, h)}" r="{r.choice([.8, 1, 1, 1.4, 2, rmax])}" fill="{r.choice(["#cfe6ff", "#cfe6ff", "#fff1d6", "#b9d4ff"])}" opacity="{r.uniform(*op):.2f}"/>' for _ in range(n)) + "</svg>"


def callouts(s, sid, d):
    """Pills synced to words: (text, x, y, word|fraction, colour[, size]). Pills pop with a sweep-in, then drift."""
    html, js = "", []
    for k, c in enumerate(s["params"].get("co") or []):
        text, x, y, when, col = c[:5]
        size = c[5] if len(c) > 5 else 38
        y = min(y, 860 - size - 20)
        w_est = len(text) * size * 0.62 + 60
        left = min(max(x - w_est / 2, 30), 1890 - w_est)
        t = (wt(s["line"], when) - s["t0"]) if isinstance(when, str) else d * when
        t = max(0.15, min(t, d - 0.4))
        html += f'<div class="pill" id="{sid}_co{k}" style="left:{left:.0f}px;top:{y}px;font-size:{size}px;color:{col};border-color:{col}">{text}</div>'
        js += [st(f"#{sid}_co{k}", "opacity:0,scaleX:.2,scaleY:.6,y:16", 0), tw(f"#{sid}_co{k}", "opacity:1,scaleX:1,scaleY:1,y:0", t, 0.35, "back.out(2.2)"),
               tw(f"#{sid}_co{k}", "y:-12", t + 0.35, max(0.5, d - t), "sine.inOut")]
    return html, J(*js)


def flow_bg(sid, k, d, i):
    bg = META[f"f_{k}"]["bg"]
    lite = ",".join(str(min(255, int(v * 1.9 + 8))) for v in bg); dark = ",".join(str(int(v * .45)) for v in bg)
    r = random.Random(i)
    neb = r.choice(["120,90,255", "40,170,255", "255,90,160", "60,220,190"])
    html = (f'<div class="full" style="background:radial-gradient(ellipse at 50% 45%,rgb({lite}) 0%,rgb({",".join(map(str, bg))}) 55%,rgb({dark}) 100%)"></div>'
            f'<div class="glow" id="{sid}_nb" style="left:{r.randint(100, 900)}px;top:{r.randint(0, 400)}px;width:1100px;height:800px;background:radial-gradient(ellipse,rgba({neb},.16),rgba({neb},0) 65%)"></div>'
            f'<div class="abs" id="{sid}_s1" style="left:-240px;top:-110px">{star_svg(220, i * 7 + 1)}</div><div class="abs" id="{sid}_s2" style="left:-240px;top:-110px">{star_svg(60, i * 7 + 2, rmax=3.2)}</div>')
    js = [tw(f"#{sid}_s1", "x:-90", 0, d + .5, "none"), tw(f"#{sid}_s2", "x:-230,y:-30", 0, d + .5, "none"),
          tw(f"#{sid}_nb", f"x:{r.randint(-200, 200)},y:{r.randint(-80, 80)},scale:1.25", 0, d + .5, "sine.inOut")]
    return html, J(*js)


def falling(sid, cx, cy, d, n=70, seed=3):
    rnd = random.Random(seed); html, js = [], []
    for q in range(n):
        s = rnd.uniform(4, 9); dl = rnd.uniform(0, d * .85); dur = rnd.uniform(.9, 1.5)
        x0 = cx + rnd.uniform(-420, 420)
        html.append(f'<div class="sp" id="{sid}_fa{q}" style="left:{x0 - s / 2:.0f}px;top:{cy - 300}px;width:{s:.0f}px;height:{s:.0f}px;background:#ffd98a;box-shadow:0 0 12px #ffc04a;opacity:0"></div>')
        js += [st(f"#{sid}_fa{q}", "x:0,y:0,opacity:0", 0), tw(f"#{sid}_fa{q}", "opacity:1", dl, .1, "none"),
               tw(f"#{sid}_fa{q}", f"x:{(cx - x0) * .6:.0f},y:{rnd.uniform(380, 520):.0f}", dl, dur, "power2.in"), tw(f"#{sid}_fa{q}", "opacity:0", dl + dur * .85, .15, "none")]
    return "".join(html), J(*js)


def flow_shot(s, sid, d):
    k = s["name"]; p = s["params"]; t = p.get("t", "cut"); m = META[f"f_{k}"]; cx, cy = m["c"]; i = s["i"]
    img, cut = f"assets/f_{k}.jpg", f"assets/f_{k}_cut.webp"
    html, js = "", []
    gr, gg, gb = m["glow"]
    if t in ("cut", "spin", "glow"):
        h, j = flow_bg(sid, k, d, i); html += h; js.append(j)
        if t in ("glow", "spin"):
            html += f'<div class="glow" id="{sid}_gl" style="left:{cx - 520}px;top:{cy - 520}px;width:1040px;height:1040px;background:radial-gradient(circle,rgba({gr},{gg},{gb},.55),rgba({gr},{gg},{gb},0) 62%);mix-blend-mode:screen"></div>'
            js += [st(f"#{sid}_gl", "opacity:.4,scale:.75", 0)]
            n = max(1, int(d / 1.6))
            for q in range(n):
                js += [tw(f"#{sid}_gl", f"opacity:{.95 if q % 2 == 0 else .45},scale:{1.12 if q % 2 == 0 else .85}", q * d / n, d / n, "sine.inOut")]
        html += f'<div class="full" id="{sid}_sub" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="{cut}" style="left:0;top:0;width:1920px;height:1080px"></div>'
        if t == "cut":
            js += [st(f"#{sid}_sub", "scale:1,y:10,rotation:-1", 0), tw(f"#{sid}_sub", "scale:1.1,rotation:1.5", 0, d + .5, "sine.inOut"),
                   tw(f"#{sid}_sub", "y:-18", 0, d / 2, "sine.inOut"), tw(f"#{sid}_sub", "y:8", d / 2, d / 2 + .5, "sine.inOut")]
            hp, jp = particles(sid + "m", 40, "drift", cx, cy, 0, d, (f"rgb({gr},{gg},{gb})", "#ffffff"), 40, 700, (3, 7), seed=i)
            html += hp; js.append(jp)
        elif t == "spin":
            ang = p.get("ang", 30)
            js += [st(f"#{sid}_sub", "scale:.96,rotation:0", 0), tw(f"#{sid}_sub", f"scale:1.08,rotation:{ang}", 0, d + .5, "none" if ang > 20 else "sine.inOut")]
            if not ang:
                js += [tw(f"#{sid}_sub", "y:-14", 0, d / 2, "sine.inOut"), tw(f"#{sid}_sub", "y:6", d / 2, d / 2 + .5, "sine.inOut")]
            if p.get("orbit"):
                for q in range(3):
                    rx, ry, rot = 330, 120, [-25, 35, 90][q]
                    html += (f'<div class="orb" style="left:{cx - rx}px;top:{cy - rx}px;width:{2 * rx}px;height:{2 * rx}px;transform:rotate({rot}deg) scaleY({ry / rx:.2f})">'
                             f'<div class="orb" id="{sid}_oi{q}" style="left:0;top:0;width:{2 * rx}px;height:{2 * rx}px"><div class="dot" style="left:{rx - 14}px;top:-14px;width:28px;height:28px;background:radial-gradient(circle,#fff,{CYAN} 70%);box-shadow:0 0 24px {CYAN}"></div></div></div>')
                    js.append(tw(f"#{sid}_oi{q}", f"rotation:{(1 if q % 2 else -1) * 360 * max(1, round(d / 2.5))}", 0, d + .5, "none"))
        else:
            n = max(1, int(d / 1.6))
            js.append(st(f"#{sid}_sub", "scale:1", 0))
            for q in range(n):
                js.append(tw(f"#{sid}_sub", f"scale:{1.05 if q % 2 == 0 else 1.01},y:{-8 if q % 2 == 0 else 0}", q * d / n, d / n, "sine.inOut"))
        if p.get("end"):
            hk, jk = kin(f"{sid}_e2", "THE CASE IS STILL OPEN", 960, 110, 76, "#fff", .4, w=1700)
            html += hk + txt(f"{sid}_e1", "UNSOLVED UNIVERSE", 960, 760, 60, GOLD, 900, 1400, extra=f"letter-spacing:12px;text-shadow:0 0 40px {GOLD}")
            html += txt(f"{sid}_e3", "what we don't know yet", 960, 836, 34, TXT, 600, 1400, extra="letter-spacing:4px")
            js += [jk, st(f"#{sid}_e1", "opacity:0,scaleX:1.5", 0), tw(f"#{sid}_e1", "opacity:1,scaleX:1", 1.2, 1.0, "power3.out"),
                   st(f"#{sid}_e3", "opacity:0,y:20", 0), tw(f"#{sid}_e3", "opacity:1,y:0", 2.8, .8)]
    elif t == "particles":
        html += f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px"></div>'
        js += [st(f"#{sid}_im", "scale:1.02", 0), tw(f"#{sid}_im", "scale:1.13", 0, d + .5, "sine.inOut")]
        mode = p.get("mode", "out"); px, py = p.get("pc", (cx, cy))
        col = (f"rgb({gr},{gg},{gb})", "#ffffff", AMBER)
        if mode == "fall":
            hp, jp = falling(sid, px, py, d)
        else:
            nn = {"out": 90, "in": 120, "spiral": 140, "up": 60}[mode]
            hp, jp = particles(sid, nn, mode, px, py, 0.1, d, col, 40 if mode != "up" else 60, 620 if mode != "up" else 420, (4, 11), seed=i)
        html += hp; js.append(jp)
    elif t == "reveal":
        mode = p.get("mode", "strips")
        if mode == "strips":
            n = p.get("n", 6); bands = [(1920 * q / n, 1920 * (q + 1) / n) for q in range(n)]
            html += f'<div class="full" id="{sid}_im">'
            for q, (a, b) in enumerate(bands):
                html += f'<div class="full" id="{sid}_b{q}" style="clip-path:inset(0 {1920 - b:.0f}px 0 {a:.0f}px)"><img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px"></div>'
                tt = 0.15 + q * min(0.35, d * 0.5 / len(bands))
                js += [st(f"#{sid}_b{q}", f"opacity:0,y:{140 if q % 2 else -140}", 0), tw(f"#{sid}_b{q}", "opacity:1,y:0", tt, 0.7, "power3.out")]
            html += '</div>'
            js += [st(f"#{sid}_im", "scale:1", 0), tw(f"#{sid}_im", "scale:1.08", 0, d + .5, "sine.inOut")]
            hb_, jb_ = flow_bg(sid, k, d, i); html = hb_ + html; js.append(jb_)
        else:
            clip0 = f"circle(0% at {cx / 19.2:.1f}% {cy / 10.8:.1f}%)" if mode == "iris" else "inset(0% 100% 0% 0%)"
            clip1 = f"circle(80% at {cx / 19.2:.1f}% {cy / 10.8:.1f}%)" if mode == "iris" else "inset(0% 0% 0% 0%)"
            html += f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px"></div>'
            js += [f'tl.fromTo("#{sid}_im",{{clipPath:"{clip0}"}},{{clipPath:"{clip1}",duration:{min(1.6, d * .4):.2f},ease:"power2.inOut",immediateRender:true}},T(0.05));',
                   st(f"#{sid}_im", "scale:1.0", 0), tw(f"#{sid}_im", "scale:1.1", 0, d + .5, "sine.inOut")]
            hb_, jb_ = flow_bg(sid, k, d, i); html = hb_ + html; js.append(jb_)
            if mode == "wipe":
                html += f'<div id="{sid}_ln" style="position:absolute;left:0;top:0;width:8px;height:1080px;background:#fff;box-shadow:0 0 40px 10px {GOLD}"></div>'
                js += [st(f"#{sid}_ln", "x:0,opacity:1", 0), tw(f"#{sid}_ln", "x:1920", 0.05, min(1.6, d * .4), "power2.inOut"), st(f"#{sid}_ln", "opacity:0", min(1.6, d * .4) + .1)]
    elif t == "tilt":
        html += '<div class="full" style="background:radial-gradient(ellipse at 50% 50%,#0e2238,#03070d 75%)"></div>'
        h, j = flow_bg(sid + "x", k, d, i); html += f'<div class="full" style="opacity:.35">{h}</div>'; js.append(j)
        html += (f'<div class="full" style="perspective:1500px"><div id="{sid}_cd" style="position:absolute;left:182px;top:90px;width:1556px;height:875px;border-radius:26px;overflow:hidden;'
                 f'box-shadow:0 50px 120px rgba(0,0,0,.8),0 0 0 3px rgba(255,255,255,.12),0 0 80px rgba({gr},{gg},{gb},.35)"><img class="rimg" src="{img}" style="left:0;top:0;width:1556px;height:875px"></div></div>')
        sgn = 1 if i % 2 else -1
        js += [st(f"#{sid}_cd", f"rotationY:{-16 * sgn},rotationX:7,scale:.92", 0), tw(f"#{sid}_cd", f"rotationY:{12 * sgn},rotationX:-4,scale:1.02", 0, d + .5, "sine.inOut")]
        html += f'<div class="sweep" id="{sid}_sw"></div>'
        js += [st(f"#{sid}_sw", "x:0", 0), tw(f"#{sid}_sw", "x:2800", d * .3, d * .5, "power1.inOut")]
    elif t == "shimmer":
        fid = f"{sid}_flt"
        html += (f'<svg width="0" height="0" style="position:absolute"><filter id="{fid}" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence id="{sid}_tb" type="fractalNoise" baseFrequency="0.006 0.018" numOctaves="2" seed="{i}"/>'
                 f'<feDisplacementMap id="{sid}_dm" in="SourceGraphic" scale="0" xChannelSelector="R" yChannelSelector="G"/></filter></svg>'
                 f'<div class="full" id="{sid}_im" style="filter:url(#{fid});transform-origin:{cx}px {cy}px"><img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px"></div>')
        js += [st(f"#{sid}_im", "scale:1.03", 0), tw(f"#{sid}_im", "scale:1.12", 0, d + .5, "sine.inOut"),
               tw(f"#{sid}_dm", "attr:{scale:26}", 0.2, d * .4, "sine.inOut"), tw(f"#{sid}_dm", "attr:{scale:8}", d * .4 + .2, d * .6, "sine.inOut"),
               tw(f"#{sid}_tb", "attr:{baseFrequency:'0.009 0.03'}", 0, d + .5, "none")]
    elif t == "dolly":
        fx, fy = p.get("focus", (cx, cy))
        html += (f'<div class="full" id="{sid}_bgl" style="transform-origin:{fx}px {fy}px;filter:blur(9px) brightness(.75)"><img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px"></div>'
                 f'<div class="full" id="{sid}_sub" style="transform-origin:{fx}px {fy}px"><img class="rimg" src="{cut}" style="left:0;top:0;width:1920px;height:1080px"></div>')
        js += [st(f"#{sid}_bgl", "scale:1.05", 0), tw(f"#{sid}_bgl", "scale:1.16", 0, d + .5, "power1.inOut"),
               st(f"#{sid}_sub", "scale:1", 0), tw(f"#{sid}_sub", "scale:1.3", 0, d + .5, "power1.inOut")]
        html += glowdiv(f"{sid}_fg", fx, fy, 160, f"{gr},{gg},{gb}", .5, "mix-blend-mode:screen")
        js += [st(f"#{sid}_fg", "opacity:0,scale:.5", 0), tw(f"#{sid}_fg", "opacity:1,scale:1.4", d * .4, d * .6, "sine.inOut")]
    elif t == "flare":
        html += f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px"></div>'
        js += [st(f"#{sid}_im", "scale:1.1,x:30", 0), tw(f"#{sid}_im", "scale:1.02,x:-30", 0, d + .5, "sine.inOut")]
        html += (f'<div id="{sid}_gr" style="position:absolute;left:{cx - 900}px;top:{cy - 900}px;width:1800px;height:1800px;border-radius:50%;mix-blend-mode:screen;opacity:.0;'
                 f'background:repeating-conic-gradient(from 0deg,rgba({gr},{gg},{gb},.20) 0deg 4deg,rgba(0,0,0,0) 4deg 13deg);-webkit-mask-image:radial-gradient(circle,#000 8%,rgba(0,0,0,0) 62%)"></div>')
        js += [st(f"#{sid}_gr", "opacity:0", 0), tw(f"#{sid}_gr", "opacity:.9", 0.2, 1.0), tw(f"#{sid}_gr", "rotation:28", 0, d + .5, "none")]
        fx0, fx1 = 300, 1650
        html += (f'<div id="{sid}_fl" class="abs" style="width:1920px;height:1080px;mix-blend-mode:screen">'
                 f'<div class="glow" style="left:-160px;top:-160px;width:320px;height:320px;background:radial-gradient(circle,rgba(255,255,255,.9),rgba(255,220,160,.35) 25%,rgba(255,200,120,0) 62%)"></div>'
                 f'<div style="position:absolute;left:-700px;top:-3px;width:1400px;height:6px;background:linear-gradient(90deg,rgba(120,200,255,0),rgba(160,220,255,.7),rgba(120,200,255,0))"></div></div>')
        js += [st(f"#{sid}_fl", f"x:{fx0},y:180", 0), tw(f"#{sid}_fl", f"x:{fx1},y:260", 0, d + .5, "sine.inOut")]
    h, j = callouts(s, sid, d); html += h; js.append(j)
    return html, J(*js)


def real_shot(s, sid, d):
    k = s["name"]; p = s["params"]; m = META[f"r_{k}"]; i = s["i"]
    w, h = m["w"], m["h"]; gr, gg, gb = m["glow"]
    space = m.get("hi", False)
    left, top = (1920 - w) / 2, 540 - h / 2
    rim = f"box-shadow:0 0 70px 6px rgba({gr},{gg},{gb},.30),0 0 0 1px rgba(255,255,255,.10)"
    html = '<div class="full" style="background:#000"></div>'
    inner = f'<img class="rimg" src="assets/r_{k}.jpg" style="left:0;top:0;width:{w}px;height:{h}px">'
    if space:
        inner += f'<img class="rimg" id="{sid}_hi" src="assets/r_{k}_hi.webp" style="left:0;top:0;width:{w}px;height:{h}px;mix-blend-mode:screen;opacity:.55;transform-origin:50% 50%">'
    tws = []
    if space and m.get("tw"):
        rnd = random.Random(i)
        for q, (x, y, b) in enumerate(m["tw"][:10]):
            sc = 0.6 + 1.4 * (b - 200) / 55
            inner += f'<div class="tw4" id="{sid}_t{q}" style="left:{x}px;top:{y}px;opacity:0"><i></i><b></b><u></u></div>'
            t0 = rnd.uniform(0, d * .5)
            tws += [st(f"#{sid}_t{q}", f"opacity:0,scale:{sc * .4:.2f},rotation:{rnd.randint(0, 40)}", 0), tw(f"#{sid}_t{q}", f"opacity:.9,scale:{sc:.2f}", t0, .6, "sine.out"),
                    tw(f"#{sid}_t{q}", f"opacity:.25,scale:{sc * .6:.2f}", t0 + .6, .8, "sine.inOut"), tw(f"#{sid}_t{q}", f"opacity:.8,scale:{sc * .9:.2f}", t0 + 1.4, .7, "sine.inOut")]
    inner += f'<div class="sweep" id="{sid}_sw" style="height:{h + 400}px;top:-200px"></div>'
    tws += [st(f"#{sid}_sw", "x:0", 0), tw(f"#{sid}_sw", f"x:{w + 1200}", d * .25, min(2.2, d * .6), "power1.inOut")]
    rt = p.get("rt")
    if rt == "tilt":
        html += f'<div class="full" style="perspective:1600px"><div id="{sid}_w" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{w}px;height:{h}px;{rim};transform-origin:50% 50%;overflow:hidden">{inner}</div></div>'
    else:
        html += f'<div id="{sid}_w" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{w}px;height:{h}px;{rim};transform-origin:50% 50%;overflow:hidden">{inner}</div>'
    js = []
    if rt == "tilt":
        sgn = 1 if i % 2 else -1
        js += [st(f"#{sid}_w", f"rotationY:{14 * sgn},rotationX:5,scale:.9", 0), tw(f"#{sid}_w", f"rotationY:{-8 * sgn},rotationX:-3,scale:.98", 0, d + .5, "sine.inOut")]
    elif rt == "rise":
        js += [st(f"#{sid}_w", "y:220,scale:.94,filter:'blur(10px)',opacity:.3", 0), tw(f"#{sid}_w", "y:0,filter:'blur(0px)',opacity:1", 0.05, 1.1, "power3.out"), tw(f"#{sid}_w", "scale:1.06", 0.05, d + .5, "sine.inOut")]
    elif rt == "dive":
        js += [st(f"#{sid}_w", "scale:.82,rotation:-4", 0), tw(f"#{sid}_w", "scale:1.14,rotation:3", 0, d + .5, "power1.inOut")]
    elif m.get("focus"):
        fx, fy, z = m["focus"]
        tx, ty = -(fx - .5) * w * z, -(fy - .5) * h * z
        js += [st(f"#{sid}_w", "scale:.97,x:0,y:0", 0), tw(f"#{sid}_w", f"scale:{z},x:{tx:.0f},y:{ty:.0f}", d * .2, d * .6, "power2.inOut")]
    else:
        mv = i % 4
        a0, a1, x0, x1, y0, y1 = [(1.0, 1.1, 0, 0, 0, -10), (1.1, 1.0, 0, 0, 0, 0), (1.05, 1.08, 50, -50, 0, 0), (1.04, 1.1, -40, 40, 15, -15)][mv]
        js += [st(f"#{sid}_w", f"scale:{a0},x:{x0},y:{y0}", 0), tw(f"#{sid}_w", f"scale:{a1},x:{x1},y:{y1}", 0, d + .5, "sine.inOut")]
    if space:
        js += [st(f"#{sid}_hi", "scale:1", 0), tw(f"#{sid}_hi", "scale:1.02", 0, d + .5, "sine.inOut")]
    js += tws
    html += f'<div class="lbl" id="{sid}_cr" style="left:44px;top:24px;font-size:22px;color:#9fb3c8;font-weight:500;opacity:0;letter-spacing:.5px">{m["credit"]}</div>'
    js += [st(f"#{sid}_cr", "opacity:0", 0), tw(f"#{sid}_cr", "opacity:.85", 0.4, 0.6)]
    h2, j2 = callouts(s, sid, d); html += h2; js.append(j2)
    return html, J(*js)


def code_shot(s, sid, d):
    p = s["params"]; i = s["i"]
    kp = {k: v for k, v in p.items() if k not in ("from", "tr", "co", "w")}
    kp["at"] = local_at(s)
    h, j = ALL_KINDS[s["name"]](sid, d, **kp)
    r = random.Random(i)
    neb = r.choice(["79,195,247", "179,136,255", "255,111,174", "29,233,182", "255,183,77"])
    pre = f'<div class="glow" id="{sid}_nb" style="left:{r.randint(-200, 900)}px;top:{r.randint(-200, 400)}px;width:1300px;height:900px;background:radial-gradient(ellipse,rgba({neb},.10),rgba({neb},0) 65%)"></div>'
    vjs = [tw(f"#{sid}_nb", f"x:{r.randint(-250, 250)},y:{r.randint(-100, 100)},scale:1.2", 0, d + .5, "sine.inOut")]
    html = pre + f'<div class="full" id="{sid}_cam" style="transform-origin:50% 45%">{h}</div>'
    # every code scene moves as a whole too: alternate slow push / slow drift
    mv = ["scale:1.05", "scale:1.04,x:-24", "scale:1.05,y:-14", "scale:1.03,x:24"][i % 4]
    cam = [st(f"#{sid}_cam", "scale:1,x:0,y:0", 0), tw(f"#{sid}_cam", mv, 0, d + .5, "sine.inOut")]
    hc, jc = callouts(s, sid, d)
    return html + hc, J(*vjs, *cam, j, jc)


# ------------------------------------------------------------------ special: the cold open
def opendate(s, sid, d, env=None):
    """Black start; the L-shaped detector at dusk (Flow #01) fades up through a laser sweep; the date slams in on 'August 17th, 2017',
    the time types in on 'Twelve forty-one'. Detector hum ticks with the voice."""
    at = local_at(s)
    t_date, t_time = at[0], at[1]
    m = META["f_01"]; cx, cy = m["c"]
    html = '<div class="full" style="background:#000"></div>'
    html += (f'<div class="full" id="{sid}_bgl" style="transform-origin:{cx}px {cy}px;filter:blur(6px) brightness(.6)"><img class="rimg" src="assets/f_01.jpg" style="left:0;top:0;width:1920px;height:1080px"></div>'
             f'<div class="full" id="{sid}_sub" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="assets/f_01_cut.webp" style="left:0;top:0;width:1920px;height:1080px"></div>')
    js = [st(f"#{sid}_bgl", "opacity:0,scale:1.25", 0), tw(f"#{sid}_bgl", "opacity:1,scale:1.05", 0.2, 3.0, "power2.out"), tw(f"#{sid}_bgl", "scale:1.0", 3.2, d - 3.0, "sine.inOut"),
          st(f"#{sid}_sub", "opacity:0,scale:1.35", 0), tw(f"#{sid}_sub", "opacity:1,scale:1.12", 0.4, 3.0, "power2.out"), tw(f"#{sid}_sub", "scale:1.0", 3.4, d - 3.2, "sine.inOut")]
    # laser scan line across the frame
    html += f'<div id="{sid}_las" style="position:absolute;left:0;top:0;width:1920px;height:4px;background:linear-gradient(90deg,rgba(255,60,60,0),#ff4040,rgba(255,60,60,0));box-shadow:0 0 24px 6px rgba(255,60,60,.7)"></div>'
    js += [st(f"#{sid}_las", "y:-10,opacity:1", 0), tw(f"#{sid}_las", "y:1090", 0.1, 1.6, "power1.inOut"), st(f"#{sid}_las", "opacity:0", 1.75)]
    html += '<div class="full" style="background:radial-gradient(ellipse at 50% 40%,rgba(0,0,0,0) 30%,rgba(0,0,0,.65) 100%)"></div>'
    # date slam
    html += txt(f"{sid}_date", "AUGUST 17, 2017", 960, 300, 140, "#fff", 900, 1800, extra=f"letter-spacing:10px;text-shadow:0 0 50px {VIOLET},0 8px 30px #000")
    html += f'<div class="flash" id="{sid}_fl"></div>'
    js += [st(f"#{sid}_date", "opacity:0,scale:2.6,filter:'blur(18px)'", 0), tw(f"#{sid}_date", "opacity:1,scale:1,filter:'blur(0px)'", t_date - .05, .3, "power4.in"),
           tw(f"#{sid}_date", "scale:1.04", t_date + .3, d - t_date, "sine.inOut"), tw(f"#{sid}_date", "y:-150,scale:.62", t_time - .3, .5, "power3.inOut"),
           st(f"#{sid}_fl", "opacity:0", 0), tw(f"#{sid}_fl", "opacity:.55", t_date + .22, .05, "none"), tw(f"#{sid}_fl", "opacity:0", t_date + .27, .6)]
    time_txt = "12:41 UTC"
    html += f'<div class="lbl" id="{sid}_tm" style="left:0;top:420px;width:1920px;text-align:center;font-size:110px;font-weight:900;color:{GOLD};text-shadow:0 0 40px {GOLD};letter-spacing:12px;font-family:Consolas,monospace">'
    html += "".join(f'<span id="{sid}_c{q}" style="opacity:0">{ch}</span>' for q, ch in enumerate(time_txt)) + "</div>"
    for q in range(len(time_txt)):
        js.append(st(f"#{sid}_c{q}", "opacity:1", t_time + q * .07))
    hh, jh = hud(f"{sid}_h", "GRAVITATIONAL-WAVE DETECTOR · ILLUSTRATION", t_date + 1.0, CYAN)
    html += hh; js.append(jh)
    hb, jb = stars_burst(sid + "b", 40, t_date, 1.2, 960, 380, 1000, seed=3)
    return html + hb, J(*js, jb)


SPECIAL = {"opendate": opendate}


def captions(t_a, t_b):
    ws = [w for w in WORDS if t_a - 0.01 <= w["offset_s"] < t_b - 0.01]
    chunks, cur = [], []
    for w in ws:
        if cur and (w["line"] != cur[-1]["line"] or w["offset_s"] - (cur[-1]["offset_s"] + cur[-1]["duration_s"]) > 0.28 or len(cur) >= 7 or cur[-1]["text"][-1:] in ".?!,"):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur: chunks.append(cur)
    html, js = "", []
    for i, ch in enumerate(chunks):
        a = ch[0]["offset_s"] - t_a; last = ch[-1]
        b = min(last["offset_s"] + last["duration_s"] + 0.3 - t_a, (chunks[i + 1][0]["offset_s"] - t_a) if i + 1 < len(chunks) else 1e9, t_b - t_a)
        html += f'<div class="cap" id="cap{i}">{" ".join(w["text"] for w in ch)}</div>'
        js.append(f'tl.set("#cap{i}",{{opacity:1}},{a:.3f});tl.set("#cap{i}",{{opacity:0}},{b:.3f});')
    return html, "\n".join(js)


def transition(kind, sid, prev, s0):
    js = []
    if kind == "whip":
        js += [f'tl.fromTo("#{sid}",{{x:1920,filter:"blur(26px)"}},{{x:0,filter:"blur(0px)",duration:.42,ease:"power3.out",immediateRender:false}},{s0:.3f});', f'tl.set("#{sid}",{{filter:"none"}},{s0 + .45:.3f});']
        if prev: js += [f'tl.to("#{prev}",{{x:-1920,filter:"blur(26px)",duration:.42,ease:"power3.out"}},{s0:.3f});']
    elif kind == "zoom":
        js += [f'tl.fromTo("#{sid}",{{opacity:0,scale:.55}},{{opacity:1,scale:1,duration:.55,ease:"power2.out",immediateRender:false}},{s0:.3f});']
        if prev: js += [f'tl.to("#{prev}",{{scale:2.4,opacity:0,duration:.55,ease:"power2.in"}},{s0:.3f});']
    elif kind == "iris":
        js += [f'tl.fromTo("#{sid}",{{clipPath:"circle(0% at 50% 48%)"}},{{clipPath:"circle(76% at 50% 48%)",duration:.65,ease:"power2.inOut",immediateRender:false}},{s0:.3f});',
               f'tl.set("#{sid}",{{clipPath:"none"}},{s0 + .7:.3f});']
    elif kind == "wipe":
        js += [f'tl.fromTo("#{sid}",{{clipPath:"polygon(0% 0%,0% 0%,-20% 100%,-20% 100%)"}},{{clipPath:"polygon(0% 0%,120% 0%,100% 100%,-20% 100%)",duration:.6,ease:"power2.inOut",immediateRender:false}},{s0:.3f});',
               f'tl.set("#{sid}",{{clipPath:"none"}},{s0 + .65:.3f});']
    elif kind == "flash":
        js += [f'tl.to("#segflash",{{opacity:.95,duration:.07,ease:"none"}},{max(0, s0 - .07):.3f});', f'tl.to("#segflash",{{opacity:0,duration:.6,ease:"power2.out"}},{s0:.3f});']
    elif kind == "push":
        js += [f'tl.fromTo("#{sid}",{{y:1080}},{{y:0,duration:.55,ease:"power3.inOut",immediateRender:false}},{s0:.3f});']
        if prev: js += [f'tl.to("#{prev}",{{y:-1080,duration:.55,ease:"power3.inOut"}},{s0:.3f});']
    elif kind == "blur":
        js += [f'tl.fromTo("#{sid}",{{opacity:0,filter:"blur(30px)",scale:1.08}},{{opacity:1,filter:"blur(0px)",scale:1,duration:.7,ease:"power2.out",immediateRender:false}},{s0:.3f});',
               f'tl.set("#{sid}",{{filter:"none"}},{s0 + .72:.3f});']
    else:
        js += [f'tl.fromTo("#{sid}",{{opacity:0}},{{opacity:1,duration:.45,ease:"none",immediateRender:false}},{s0:.3f});']
    return "\n".join(js)


def seg_shots(nm, shots):
    a, b = seg_range(nm)
    return [s for s in shots if a <= s["line"] <= b]


def write_seg(nm, shots, env, out_dir=None):
    t_a, t_b = seg_times(nm); d = t_b - t_a
    mine = seg_shots(nm, shots)
    html, js, used = [], [], []
    prev = None
    for n, s in enumerate(mine):
        sid = f"h{s['i']}"
        s0, s1 = max(s["t0"], t_a) - t_a, min(s["t1"], t_b) - t_a
        sd = s1 - s0
        if s["kind"] == "f": h, j = flow_shot(s, sid, sd); used.append("f_" + s["name"])
        elif s["kind"] == "r": h, j = real_shot(s, sid, sd); used.append("r_" + s["name"])
        elif s["name"] in SPECIAL: h, j = SPECIAL[s["name"]](s, sid, sd, env=env); used.append("f_01")
        else: h, j = code_shot(s, sid, sd)
        j = re.sub(r"T\(([-\d.]+)\)", lambda m_: f"{s0 + float(m_.group(1)):.3f}", j)
        html.append(f'<div class="shot" id="{sid}">{h}</div>')
        js.append(f'tl.set("#{sid}",{{display:"block"}},{s0:.3f});tl.set("#{sid}",{{display:"none"}},{s1 + 0.7:.3f});')
        if n > 0:
            js.append(transition(s["params"].get("tr", "fade"), sid, prev, s0))
        js.append(j)
        prev = sid
    ch, cj = captions(t_a, t_b)
    far, near = star_svg(380, 1, 2600, 1300), star_svg(90, 2, 2600, 1300, 3.2)
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{d:.4f}" data-width="1920" data-height="1080">
<div class="abs" id="far" style="left:-340px;top:-110px">{far}</div><div class="abs" id="near" style="left:-340px;top:-110px">{near}</div>
{''.join(html)}<div class="flash" id="segflash"></div><div id="vig"></div><div id="capband"></div>{ch}</div>
<script src="gsap.min.js"></script><script>
const tl = gsap.timeline({{paused:true}});
tl.to("#far",{{x:-110,duration:{d:.3f},ease:"none"}},0);tl.to("#near",{{x:-260,duration:{d:.3f},ease:"none"}},0);
{chr(10).join(js)}
{cj}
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


def critic(nm, shots):
    """Snapshot the MIDDLE frame of every shot in the chapter (no full render) -> one labelled contact sheet."""
    from PIL import Image, ImageDraw, ImageFont
    t_a, t_b = seg_times(nm)
    mine = seg_shots(nm, shots)
    ts = [round((s["t0"] + s["t1"]) / 2 - t_a, 2) for s in mine]
    sdir = f"{B}/critic/{nm}"
    if os.path.exists(sdir): shutil.rmtree(sdir)
    os.makedirs(sdir, exist_ok=True)
    r = subprocess.run([NODE, CLI, "snapshot", "--at", ",".join(f"{t:.2f}" for t in ts), "--no-end", "-o", sdir, "--describe", "false", "--timeout", "20000"],
                       cwd=f"{B}/{nm}", env=hf_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    pngs = sorted(glob.glob(f"{sdir}/*.png"), key=os.path.getmtime)
    if len(pngs) != len(ts):
        print(r.stdout[-1500:], r.stderr[-1500:])
    pngs = sorted(glob.glob(f"{sdir}/*.png"))
    cols = 4; tw_, th_ = 480, 270
    rows = (len(pngs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw_, rows * (th_ + 26)), (20, 20, 20))
    dr = ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype("arial.ttf", 18)
    except Exception: font = None
    for q, pth in enumerate(pngs):
        im = Image.open(pth).convert("RGB").resize((tw_, th_))
        x, y = (q % cols) * tw_, (q // cols) * (th_ + 26)
        sheet.paste(im, (x, y + 26))
        if q < len(mine):
            s = mine[q]
            dr.text((x + 4, y + 3), f"#{s['i']} L{s['line']} {s['kind']}:{s['name']} {s['params'].get('t', s['params'].get('rt', ''))} {s['t1'] - s['t0']:.1f}s", fill=(255, 230, 0), font=font)
    out = f"{B}/critic/{nm}.jpg"; sheet.save(out, quality=85)
    print("critic sheet ->", out, len(pngs), "of", len(ts))


def render_seg(nm):
    pdir = f"{B}/{nm}"; os.makedirs(OUT, exist_ok=True); out = f"{OUT}/{nm}.mp4"
    lt = lint_seg(nm)
    print(nm, "lint:", lt.strip().splitlines()[-1] if lt.strip() else "-", flush=True)
    t = time.time()
    r = subprocess.run([NODE, CLI, "render", "--output", out, "--fps", str(FPS), "--quality", "standard", "--workers", os.environ.get("HF_WORKERS", "2")], cwd=pdir, env=hf_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.exists(out):
        print(r.stdout[-2500:], r.stderr[-2500:]); raise SystemExit(f"render failed: {nm} (code {r.returncode})")
    el = time.time() - t
    with open(f"{B}/render_times.txt", "a") as f: f.write(f"{nm}\t{el:.0f}s\n")
    print(nm, "rendered in %.1f min" % (el / 60), flush=True)


def sheet(nm, n=16):
    src = f"{OUT}/{nm}.mp4"; t_a, t_b = seg_times(nm); d = t_b - t_a
    os.makedirs(f"{B}/chk", exist_ok=True)
    frames = [int((k + .5) * d / n * FPS) for k in range(n)]
    sel = "+".join(rf"eq(n\,{f})" for f in frames)
    out = f"{B}/chk/{nm}_even.jpg"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-vf", f"select='{sel}',scale=384:216,tile=4x4", "-frames:v", "1", "-fps_mode", "passthrough", out], check=True)
    print("sheet ->", out)


# ------------------------------------------------------------------ main
def cmd_plan():
    shots = build_shots()
    from collections import Counter
    print("shots:", len(shots), dict(Counter(s["kind"] for s in shots)), "avg %.1fs" % (DUR / len(shots)))
    seen = set()
    for s in shots:
        if s["kind"] in ("f", "r"):
            k = f'{s["kind"]}_{s["name"]}'
            assert k not in seen, f"IMAGE USED TWICE: {k}"; seen.add(k)
            if k not in META: print("  (asset not prepared yet)", k)
        elif s["name"] in SPECIAL:
            assert "f_01" not in seen; seen.add("f_01")
        elif s["name"] not in ALL_KINDS:
            raise SystemExit(f"unknown kind {s['name']}")
        if s["kind"] == "x" and s["name"] not in SPECIAL: local_at(s)
        for c in s["params"].get("co") or []:
            if isinstance(c[3], str): wt(s["line"], c[3])
    have = {k for k in META if k[:2] in ("f_", "r_")}
    print("unused assets:", sorted(have - seen))
    print("flow ids used:", len([k for k in seen if k.startswith("f_")]), "real:", len([k for k in seen if k.startswith("r_")]))
    tr = lambda s: s["params"].get("t") if s["kind"] == "f" else ("real-" + s["params"].get("rt", "push")) if s["kind"] == "r" else "code"
    print("treatments:", dict(Counter(tr(s) for s in shots)))
    print("transitions:", dict(Counter(s["params"].get("tr", "-") for s in shots)))
    for a, b in zip(shots, shots[1:]):
        if a["kind"] == b["kind"] == "f" and a["params"].get("t") == b["params"].get("t"): print("WARN neighbouring same flow treatment", a["name"], b["name"])
        if a["params"].get("tr") == b["params"].get("tr"): print("WARN neighbouring same transition", a["i"], b["i"], b["params"].get("tr"))
        if a["kind"] == b["kind"] == "x" and a["name"] == b["name"]: print("WARN same code kind back to back", a["name"])
    for nm, a, b in SEGMENTS:
        t_a, t_b = seg_times(nm); print(f"  {nm:14s} lines {a}-{b}  {t_b - t_a:6.1f}s  shots {sum(1 for s in shots if a <= s['line'] <= b)}")
    print("shots > 9s:", [(round(s["t1"] - s["t0"], 1), s["name"], s["line"]) for s in shots if s["t1"] - s["t0"] > 9])


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"; names = sys.argv[2:]
    sel = names or [n for n, a, b in SEGMENTS]
    if cmd == "plan": cmd_plan(); return
    if cmd == "html":
        shots, env = build_shots(), envelope()
        for nm in sel:
            d, u = write_seg(nm, shots, env); print(nm, "%.1fs" % d, len(u), "images ->", f"{B}/{nm}/index.html")
    elif cmd == "lint":
        for nm in sel: print(nm, lint_seg(nm)[-3000:])
    elif cmd == "critic":
        shots, env = build_shots(), envelope()
        for nm in sel:
            write_seg(nm, shots, env); critic(nm, shots)
    elif cmd == "render":
        shots, env = build_shots(), envelope()
        for nm in sel:
            if os.path.exists(f"{OUT}/{nm}.mp4") and not os.environ.get("FORCE"): print(nm, "exists, skip"); continue
            write_seg(nm, shots, env); render_seg(nm); sheet(nm)
    elif cmd == "sheet":
        for nm in sel: sheet(nm)
    elif cmd == "sfx":
        import cosmic3_fx; cosmic3_fx.synth(build_shots(), f"{B}/sfx.wav", DUR, words=WORDS, wt=wt, segments=[(nm, line_t(a)) for nm, a, b in SEGMENTS])
    elif cmd == "final": cmd_final()
    elif cmd == "credits": write_credits()
    elif cmd == "srt": write_srt()


def cmd_final():
    """Mirror of Ep.2's final assembly (no channel intro/outro: Ep.2's published final is narration-length, 855.7 s)."""
    env = dict(os.environ, PATH=FFDIR + os.pathsep + os.environ["PATH"])
    parts = [f"{OUT}/{nm}.mp4" for nm, a, b in SEGMENTS]
    for p_ in parts: assert os.path.exists(p_), p_
    lst = f"{B}/concat.txt"; open(lst, "w").write("".join(f"file '{p_}'\n" for p_ in parts))
    vf = "eq=contrast=1.05:saturation=1.08:gamma=0.99,vignette=angle=PI/5.5"
    final = f"{EP}/ep03_planet.mp4"
    filt = ("[2:a]aformat=sample_fmts=fltp:channel_layouts=stereo[sfx0];[1:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=2[nar][key];"
            "[sfx0][key]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[sfxd];[nar][sfxd]amix=inputs=2:weights='1 0.6':normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[a]")
    t = time.time()
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{EP}/narration.mp3", "-i", f"{B}/sfx.wav", "-filter_complex", filt,
                    "-vf", vf, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", final], check=True, env=env)
    print("FINAL ->", final, "%.1f min" % ((time.time() - t) / 60))


def write_srt():
    """English captions timed from words.json (same chunking as the burned-in captions)."""
    chunks, cur = [], []
    for w in WORDS:
        if cur and (w["line"] != cur[-1]["line"] or w["offset_s"] - (cur[-1]["offset_s"] + cur[-1]["duration_s"]) > 0.28 or len(cur) >= 7 or cur[-1]["text"][-1:] in ".?!,"):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur: chunks.append(cur)
    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s_, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s_:02d},{ms:03d}"
    out = []
    for i, ch in enumerate(chunks):
        a = ch[0]["offset_s"]; last = ch[-1]
        b = min(last["offset_s"] + last["duration_s"] + 0.3, chunks[i + 1][0]["offset_s"] if i + 1 < len(chunks) else DUR)
        out.append(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{' '.join(w['text'] for w in ch)}\n")
    open(f"{EP}/ep03_planet.en.srt", "w", encoding="utf-8").write("\n".join(out))
    print("srt ->", f"{EP}/ep03_planet.en.srt", len(out), "cues")


def write_credits():
    import cosmic3_assets as A3
    shots = build_shots(); used = []
    idx = json.load(open(f"{EP}/real_images/real_index.json", encoding="utf-8"))
    for s in shots:
        if s["kind"] == "r": used.append(("r_" + s["name"], s["line"]))
    lines = ["Unsolved Universe - Ep.3 \"The Planet Still Inside You\" - image credits", "",
             "NASA images: public domain (NASA media usage guidelines); credit given as a courtesy. Source: images.nasa.gov.",
             "ESA/Hubble images: CC BY 4.0 - credit as shown. ESA/Rosetta NAVCAM image: CC BY-SA IGO 3.0 - credit as shown.", ""]
    for k, ln in used:
        m = META[k]; nm = k[2:]
        info = idx.get(nm, {})
        lines.append(f"[{nm}]  line {ln:2d}  {m['credit']}  (NASA id {info.get('id', '?')}: {info.get('title', '?').strip()})")
    lines += ["", "Cartoon illustrations (35): generated with Google Flow (channel's own artwork). Code-built animations: channel's own.",
              "Sound effects: synthesised in code. Narration: channel's AI voice.", "", "Downloaded but NOT used (and why):"] + [f"  {f}: {why}" for f, why in A3.SKIPPED.items()]
    open(f"{EP}/CREDITS.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("credits ->", f"{EP}/CREDITS.txt", len(used), "entries")


if __name__ == "__main__":
    main()
