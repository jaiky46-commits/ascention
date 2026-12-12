"""Cosmic History / Unsolved Universe Ep.2 "The Impossible Galaxies" -- full HyperFrames build.

    python tools/cosmic2_build.py plan              # shot table summary, image-use check
    python tools/cosmic2_build.py html [seg ...]    # write HyperFrames projects
    python tools/cosmic2_build.py render [seg ...]  # render chapters one at a time (resumable; FORCE=1 to redo)
    python tools/cosmic2_build.py sheet [seg ...]   # 16-frame contact sheet per rendered chapter
    python tools/cosmic2_build.py sfx               # sound design v2 -> build/sfx.wav
    python tools/cosmic2_build.py final             # concat + mix + grade -> ep02_galaxies.mp4
Assets come from tools/cosmic2_assets.py. Every image is used once (asserted). Timing = beats.json / words.json.
"""
import glob, json, math, os, random, re, shutil, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from cosmic_kinds import KINDS as KINDS1, label, TEAL, CYAN, AMBER, RED, TXT, DIM, FONT, tw, st, stars_burst  # noqa
from cosmic2_kinds import KINDS2, particles, env_bars, clipping, txt, glowdiv, dotdiv, J, GOLD, VIOLET, PINK

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep02-the-impossible-galaxies"
B = f"{EP}/build"; ASSETS = f"{B}/assets"; OUT = f"{B}/out"
HF_ENGINE = "D:/Claude Project/HyperFrames Test/chola-test"
NODE = (glob.glob(os.path.expanduser("~/tools/node-v*-win-x64/node.exe")) or ["node"])[0]
FFDIR = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
FFMPEG = f"{FFDIR}/ffmpeg.exe"
FPS = 30
beats = json.load(open(f"{EP}/beats.json")); S = list(beats["S"]); S[0] = 0.0; DUR = beats["dur"]
WORDS = json.load(open(f"{EP}/words.json"))
NLINES = len(S)
META = json.load(open(f"{ASSETS}/meta.json")) if os.path.exists(f"{ASSETS}/meta.json") else {}
ALL_KINDS = dict(KINDS1); ALL_KINDS.update(KINDS2)


def line_t(k): return S[k] if k < NLINES else DUR


# ------------------------------------------------------------------ shot plan
# ("f", flow_id, {t: treatment, ...})  ("r", real_id, {...})  ("x", kind, {...})
# common params: w = duration weight inside the line, tr = incoming transition (fade/whip/zoom/iris/wipe/flash),
#                co = kinetic callouts [(text, x, y, at_fraction, colour)], vid = NASA video layer under a code scene
P = {
 0: [("x", "open8", {"w": 8.0}), ("f", "astro", {"t": "dolly", "w": 8.4, "tr": "zoom", "focus": (1215, 430)})],
 1: [("x", "bigword", {"text": "SHOULD NOT EXIST", "tr": "flash"})],
 2: [("r", "gnz11", {"tr": "whip", "co": [("GN-z11: an early galaxy", 1500, 120, .45, AMBER)]}), ("x", "tooearly", {"tr": "zoom", "w": 1.1})],
 3: [("x", "radio3", {"tr": "iris"})],
 4: [("r", "macs0416", {"tr": "fade", "co": [("“BROKEN!”", 230, 300, .25, RED), ("“NOTHING NEW.”", 1700, 300, .5, CYAN), ("same pictures", 960, 60, .7, GOLD)]})],
 5: [("f", "hourglass", {"t": "particles", "mode": "fall", "w": 1, "tr": "wipe"}), ("x", "qcard", {"w": 1.3, "tr": "iris"})],
 6: [("x", "crossout", {"tr": "whip"})],
 7: [("r", "m87", {"tr": "zoom", "co": [("BLACK HOLES", 960, 80, .35, AMBER)]})],
 8: [("f", "brasstel", {"t": "glow", "tr": "flash", "co": [("EVERY TELESCOPE IS A TIME MACHINE", 960, 90, .45, GOLD)]})],
 9: [("f", "sunbeam", {"t": "flare", "beam": (430, 540, 1700, 540), "tr": "whip"}), ("x", "lightruler", {"w": 1.3, "tr": "wipe"})],
 10: [("r", "andromeda", {"tr": "iris", "co": [("ANDROMEDA · 2.5 MILLION LIGHT YEARS", 960, 80, .3, VIOLET)]}), ("f", "andtel", {"t": "tilt", "tr": "zoom"}), ("x", "androline", {"w": 1.25, "tr": "wipe"})],
 11: [("r", "udf", {"tr": "fade"}), ("x", "counter13", {"vid": "zoomout", "vidhold": 4.5, "vidshift": True, "tr": "zoom"})],
 12: [("x", "agebar", {"mode": "age", "w": 1.3, "tr": "wipe"}), ("r", "plancksat", {"tr": "whip", "co": [("PLANCK SPACECRAFT", 960, 70, .3, CYAN)]}), ("r", "planckcmb", {"tr": "zoom", "co": [("THE LEFTOVER GLOW, ACROSS THE WHOLE SKY", 960, 40, .3, AMBER)]})],
 13: [("f", "fogframe", {"t": "tilt", "tr": "iris", "co": [("A BABY PHOTO OF THE UNIVERSE", 960, 70, .3, GOLD)]}), ("x", "agebar", {"mode": "cmb", "tr": "whip"})],
 14: [("x", "cmbfog", {"tr": "fade"})],
 15: [("x", "clump", {"w": 1.3, "tr": "zoom"}), ("f", "starform", {"t": "particles", "mode": "in", "tr": "iris"}), ("r", "ngc346", {"tr": "fade", "w": .8})],
 16: [("x", "recipe", {"vid": "m101drift", "vidhold": 3.0, "w": 6.0, "at": [3.5, 5.7, 8.1, 11.0], "tr": "wipe"}), ("r", "arp142", {"tr": "whip", "co": [("GALAXIES CRASHING TOGETHER", 960, 70, .3, PINK)]}), ("r", "arp107", {"tr": "fade"})],
 17: [("f", "bread", {"t": "shimmer", "tr": "iris", "co": [("THE DOUGH STILL NEEDS TIME", 960, 70, .5, GOLD)]})],
 18: [("f", "milkyway", {"t": "spin", "ang": 40, "co": [("YOU ARE HERE", 1420, 330, .35, TEAL)]}), ("r", "gaia", {"tr": "whip", "co": [("OUR MILKY WAY · BILLIONS OF YEARS TO GROW", 960, 50, .3, CYAN)]}), ("x", "smalldim", {"tr": "wipe"})],
 19: [("f", "hubble", {"t": "cut", "tr": "zoom", "co": [("HUBBLE", 960, 110, .3, CYAN)]}), ("r", "hdf95", {"tr": "iris", "co": [("1995", 300, 120, .3, GOLD)]}), ("r", "xdf", {"tr": "fade", "co": [("≈ 400 MILLION YEARS AFTER THE START", 960, 40, .3, AMBER), ("small · faint", 1640, 500, .55, DIM)]})],
 20: [("x", "nobody", {"tr": "flash"})],
 21: [("r", "launch", {"tr": "whip", "co": [("CHRISTMAS DAY, 2021", 1620, 140, .3, GOLD)]}), ("f", "jwst", {"t": "cut", "tr": "zoom", "co": [("6.5 m GOLD MIRROR", 960, 120, .35, GOLD)]}), ("r", "mirror", {"tr": "iris", "co": [("18 GOLD-COATED SEGMENTS", 960, 40, .3, GOLD)]})],
 22: [("x", "redshift", {"w": 1.7, "tr": "wipe"}), ("x", "spectrum", {"mode": "ir", "tr": "whip", "w": 1.1}), ("r", "mirrorlab", {"tr": "fade", "co": [("BUILT TO SEE INFRARED", 960, 40, .3, RED)]}), ("r", "webbart", {"tr": "zoom", "w": .9})],
 23: [("f", "hand", {"t": "dolly", "focus": (1280, 470), "tr": "iris"}), ("x", "sand", {"tr": "zoom"}), ("r", "macs1423", {"tr": "fade", "co": [("THOUSANDS OF GALAXIES", 960, 40, .3, GOLD)]})],
 24: [("r", "ndg9422", {"tr": "whip", "co": [("TOO BRIGHT TO BE THAT YOUNG?", 960, 40, .55, AMBER)]}), ("x", "candidates", {"tr": "wipe"})],
 25: [("x", "spectrum", {"mode": "measure", "w": 1.2, "tr": "iris"}), ("r", "egsy8p7", {"tr": "zoom", "co": [("DISTANCE MEASURED", 600, 140, .6, TEAL)]})],
 26: [("r", "jadesz13", {"tr": "iris", "co": [("THE DISTANCES HELD UP", 960, 40, .3, TEAL)]}), ("x", "agebar", {"mode": "webb", "tr": "whip"}), ("x", "pctgrid", {"tr": "zoom"})],
 27: [("r", "ngc602", {"tr": "fade", "co": [("ALREADY LARGE ✓", 380, 200, .15, GOLD), ("ALREADY BRIGHT ✓", 1540, 200, .4, GOLD), ("FULL OF NEWBORN STARS ✓", 960, 770, .65, PINK)]})],
 28: [("f", "dishes", {"t": "reveal", "mode": "strips", "n": 7, "tr": "wipe", "co": [("CHILEAN DESERT", 960, 120, .3, GOLD)]}), ("f", "oxygen", {"t": "spin", "ang": 0, "orbit": True, "tr": "zoom", "co": [("OXYGEN!", 960, 110, .25, RED)]})],
 29: [("x", "atomforge", {"w": 1.15, "tr": "iris"}), ("r", "redquasar", {"tr": "zoom", "co": [("OXYGEN, SEEN BY WEBB", 240, 800, .55, RED)]}), ("r", "southring", {"tr": "fade", "co": [("DYING STARS SCATTER THEIR ELEMENTS", 960, 40, .3, CYAN)]}), ("r", "sn1987a", {"tr": "whip", "co": [("…AND EXPLODE", 960, 820, .3, AMBER)]})],
 30: [("f", "crib", {"t": "glow", "tr": "iris", "co": [("AN ADULT IN THE MATERNITY WARD", 960, 90, .35, GOLD)]})],
 31: [("x", "countbars", {"w": 1.35, "tr": "wipe"}), ("r", "sptcl", {"tr": "whip"}), ("r", "pandoradist", {"tr": "zoom", "co": [("MORE BRIGHT EARLY GALAXIES THAN PREDICTED", 960, 40, .4, AMBER)]})],
 32: [("x", "headline_wrong", {"tr": "flash"})],
 33: [("f", "pillars4", {"t": "reveal", "mode": "pillars", "tr": "iris"}), ("x", "pillars", {"upto": 2, "w": 1.2, "tr": "zoom"}), ("x", "pillars", {"upto": 4, "verdict": True, "w": 1.5, "tr": "fade"})],
 34: [("x", "assembly", {"w": 1.25, "tr": "wipe"}), ("r", "cartwheel", {"tr": "zoom", "co": [("HOW GALAXIES GET BUILT", 960, 40, .35, GOLD)]})],
 35: [("x", "gauge", {"w": 1.3, "tr": "iris"}), ("r", "tarantula", {"tr": "whip", "co": [("≈ HALF THE GAS → STARS", 960, 40, .3, AMBER)]})],
 36: [("f", "clocks", {"t": "particles", "mode": "up", "pc": (960, 560), "tr": "iris", "co": [("RECIPE: 1 DAY", 1400, 180, .35, CYAN), ("REALITY: 1 HOUR", 520, 180, .55, RED)]})],
 37: [("f", "suspects", {"t": "flare", "tr": "zoom"}), ("x", "suspects_title", {"tr": "flash"})],
 38: [("x", "suspect", {"n": 1, "tr": "whip"}), ("r", "lensing", {"tr": "zoom", "co": [("BRIGHTNESS CAN MISLEAD", 960, 40, .3, CYAN)]})],
 39: [("f", "balance", {"t": "tilt", "tr": "iris"}), ("x", "weigh", {"w": 1.7, "tr": "fade"})],
 40: [("x", "suspect", {"n": 2, "tr": "whip"}), ("r", "wr124", {"tr": "fade", "co": [("A GIANT STAR: WR 124", 960, 40, .3, GOLD)]}), ("f", "bluestars", {"t": "cut", "tr": "zoom", "co": [("A CROWD OF GIANTS", 960, 70, .35, CYAN)]}), ("x", "massbars", {"w": 1.25, "tr": "wipe"})],
 41: [("x", "verdict", {"n": 2, "tr": "iris"}), ("r", "globular", {"tr": "zoom"})],
 42: [("x", "suspect", {"n": 3, "tr": "whip"}), ("r", "orion", {"tr": "fade", "co": [("A STAR NURSERY", 960, 40, .3, PINK)]}), ("x", "starburst", {"w": 1.6, "tr": "zoom"})],
 43: [("f", "supernova", {"t": "particles", "mode": "out", "tr": "flash"}), ("r", "snr", {"tr": "zoom", "co": [("EXPLOSIONS SHOVE THE GAS AWAY", 960, 40, .3, AMBER)]}), ("x", "feedback", {"w": 1.5, "tr": "wipe"}), ("r", "sgrb2", {"tr": "fade", "co": [("DENSE EARLY CLOUDS · A 2023 THEORY", 960, 40, .3, PINK)]})],
 44: [("x", "verdict", {"n": 3, "stamps": [("FITS THE DATA", TEAL), ("STILL A THEORY", AMBER)], "tr": "iris"}), ("r", "pillars", {"tr": "zoom"})],
 45: [("x", "suspect", {"n": 4, "tr": "whip"}), ("f", "webq", {"t": "shimmer", "tr": "iris"}), ("r", "darkmatter", {"tr": "zoom", "co": [("A MAP OF DARK MATTER", 960, 40, .3, CYAN)]}), ("x", "verdict", {"n": 4, "stamps": [("PAPERS: YES", AMBER), ("EVIDENCE: NO", RED)], "tr": "fade"})],
 46: [("x", "lineup", {"w": 1.5, "tr": "wipe"}), ("r", "serpens", {"tr": "fade"})],
 47: [("x", "conference", {"tr": "iris"})],
 48: [("x", "qmark", {"w": .8, "tr": "zoom"}), ("f", "debate", {"t": "reveal", "mode": "iris", "tr": "whip"}), ("x", "pile", {"w": 1.3, "tr": "fade"})],
 49: [("r", "stephan", {"tr": "fade", "co": [("A MODEL BREAKING IS THE GOAL", 960, 40, .3, TEAL)]}), ("x", "recipefail", {"tr": "wipe"}), ("r", "abell1689", {"tr": "zoom"})],
 50: [("x", "twist", {"tr": "flash"})],
 51: [("f", "reddots", {"t": "glow", "tr": "zoom"}), ("r", "lrd", {"tr": "iris", "co": [("A REAL “LITTLE RED DOT”", 960, 40, .55, RED)]}), ("x", "reddots_many", {"tr": "fade"})],
 52: [("r", "sombrero", {"tr": "whip", "co": [("PACKED WITH ANCIENT STARS?", 960, 40, .3, AMBER)]}), ("x", "impossible2", {"tr": "zoom"})],
 53: [("x", "signature", {"tr": "wipe"}), ("f", "cocoon", {"t": "particles", "mode": "spiral", "tr": "zoom"}), ("x", "cocoon", {"tr": "iris"})],
 54: [("f", "feeding", {"t": "flare", "tr": "whip"}), ("r", "chandra", {"tr": "fade", "co": [("A FEEDING BLACK HOLE OUTSHINES ITS GALAXY", 960, 40, .3, AMBER)]})],
 55: [("x", "tension", {"tr": "wipe"})],
 56: [("f", "twoscopes", {"t": "cut", "tr": "iris", "co": [("WEBB + CHANDRA", 960, 80, .3, CYAN)]}), ("x", "uhz1", {"w": 1.3, "tr": "zoom"}), ("r", "pandora", {"tr": "fade", "co": [("UHZ1 HIDES BEHIND THIS CLUSTER", 960, 40, .3, CYAN)]})],
 57: [("f", "threebh", {"t": "reveal", "mode": "wipe", "tr": "whip"}), ("x", "growth", {"w": 2.0, "tr": "fade"})],
 58: [("f", "collapsebh", {"t": "particles", "mode": "in", "pc": (1450, 530), "tr": "zoom"}), ("x", "seeds", {"w": 1.6, "tr": "whip"})],
 59: [("x", "nested", {"tr": "iris"}), ("r", "spiderweb", {"tr": "zoom"})],
 60: [("x", "dontknow", {"tr": "flash"})],
 61: [("x", "qcard", {"kicker": "BACK TO THE QUESTION", "w": 1.5, "tr": "zoom"}), ("r", "sombmiri", {"tr": "fade"})],
 62: [("x", "answer", {"k": "A", "w": 1.1, "tr": "wipe"}), ("r", "m82", {"tr": "zoom", "co": [("A GALAXY BURSTING WITH NEW STARS", 960, 40, .55, PINK)]}), ("x", "answer", {"k": "B", "w": 1.1, "tr": "whip"})],
 63: [("x", "answer", {"k": "C", "tr": "iris"})],
 64: [("x", "finecheck", {"tr": "wipe"})],
 65: [("r", "cliffs", {"tr": "fade"}), ("x", "wrongwhere", {"tr": "zoom"})],
 66: [("r", "whirlpool", {"tr": "iris"}), ("x", "elements", {"mode": "cook", "w": 1.3, "tr": "wipe"})],
 67: [("x", "lungs", {"w": 1.3, "tr": "iris"}), ("r", "issnight", {"tr": "fade"})],
 68: [("f", "goldrow", {"t": "reveal", "mode": "strips", "n": 3, "tr": "zoom"}), ("x", "elements", {"mode": "you", "tr": "whip"})],
 69: [("f", "neutron", {"t": "particles", "mode": "out", "tr": "flash", "co": [("2017: CAUGHT FOR THE FIRST TIME", 960, 110, .5, GOLD)]}), ("r", "kilonova", {"tr": "zoom", "co": [("A LATER KILONOVA, SEEN BY WEBB", 960, 40, .3, AMBER)]})],
 70: [("f", "earthcrack", {"t": "dolly", "focus": (960, 540), "tr": "flash"})],
 71: [("f", "qgalaxy", {"t": "spin", "ang": 12, "end": True, "tr": "iris"})],
}
SEGMENTS = [("c00_open", 0, 7), ("c01_time", 8, 15), ("c02_recipe", 16, 20), ("c03_webb", 21, 31), ("c04_bigbang", 32, 37),
            ("c05_suspects", 38, 46), ("c06_debate", 47, 49), ("c07_twist", 50, 60), ("c08_answer", 61, 65), ("c09_close", 66, 71)]
NOSPACE = {"launch", "mirror", "mirrorlab", "issnight", "plancksat", "webbart", "chandra", "planckcmb", "gaia", "darkmatter"}  # no twinkle / bright-layer parallax


def build_shots():
    shots = []
    for a, lst in P.items():
        t0, t1 = line_t(a), line_t(a + 1)
        ws = [spec[2].get("w", 1.0) if len(spec) > 2 else 1.0 for spec in lst]
        tot = sum(ws); acc = 0.0
        for spec, w in zip(lst, ws):
            s0 = t0 + (t1 - t0) * acc / tot; acc += w; s1 = t0 + (t1 - t0) * acc / tot
            shots.append(dict(kind=spec[0], name=spec[1], params=dict(spec[2]) if len(spec) > 2 else {}, t0=s0, t1=s1, line=a))
    shots.sort(key=lambda s: s["t0"])
    for i, s in enumerate(shots): s["i"] = i
    return shots


def seg_range(nm): return [(a, b) for n, a, b in SEGMENTS if n == nm][0]


def seg_times(nm):
    a, b = seg_range(nm)
    return round(line_t(a) * FPS) / FPS, round(line_t(b + 1) * FPS) / FPS


# ------------------------------------------------------------------ narration envelope (for voice-synced waveform bars)
def envelope(fps=15):
    p = f"{B}/env.json"
    if os.path.exists(p): return json.load(open(p))
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", f"{EP}/narration.mp3", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // fps
    n = len(x) // hop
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
.paperwrap{{position:absolute;left:960px;top:520px;width:0;height:0}}
.paper{{position:absolute;left:-380px;top:-400px;width:760px;height:800px;background:#efe6d2;border-radius:6px;box-shadow:0 40px 100px rgba(0,0,0,.7);font-family:Georgia,serif;color:#222}}
.mast{{font-size:50px;font-weight:900;text-align:center;margin-top:22px}} .rule{{height:4px;background:#333;margin:10px 40px}}
.stamp{{position:absolute;font-family:{FONT};font-size:110px;font-weight:900;border:12px solid;padding:0 30px;transform:rotate(-9deg);letter-spacing:6px;white-space:nowrap;background:rgba(0,0,0,.25)}}
.cap{{position:absolute;left:160px;width:1600px;top:905px;text-align:center;font-size:44px;font-weight:600;color:#fff;font-family:{FONT};text-shadow:0 3px 14px #000,0 0 28px #000,0 0 6px #000;opacity:0;line-height:1.25}}
#vig{{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 58%,rgba(0,0,0,.5) 100%);pointer-events:none}}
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


def callouts(sid, co, d):
    html, js = "", []
    for k, c in enumerate(co or []):
        text, x, y, frac, col = c[:5]
        size = c[5] if len(c) > 5 else 38
        w_est = len(text) * size * 0.62 + 60
        left = min(max(x - w_est / 2, 30), 1890 - w_est)
        html += f'<div class="pill" id="{sid}_co{k}" style="left:{left:.0f}px;top:{y}px;font-size:{size}px;color:{col};border-color:{col}">{text}</div>'
        t = max(0.2, d * frac)
        js += [st(f"#{sid}_co{k}", "opacity:0,scale:.5,y:20", 0), tw(f"#{sid}_co{k}", "opacity:1,scale:1,y:0", t, 0.5, "back.out(2)"),
               tw(f"#{sid}_co{k}", "y:-14", t + 0.5, max(0.5, d - t), "sine.inOut")]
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


def flow_shot(s, sid, d):
    k = s["name"]; p = s["params"]; t = p.get("t", "cut"); m = META[f"f_{k}"]; cx, cy = m["c"]; i = s["i"]
    img, cut = f"assets/f_{k}.jpg", f"assets/f_{k}_cut.webp"
    html, js = "", []
    gr, gg, gb = m["glow"]
    if t in ("cut", "spin", "glow"):
        h, j = flow_bg(sid, k, d, i); html += h; js.append(j)
        if t == "glow" or t == "spin":
            html += f'<div class="glow" id="{sid}_gl" style="left:{cx - 520}px;top:{cy - 520}px;width:1040px;height:1040px;background:radial-gradient(circle,rgba({gr},{gg},{gb},.55),rgba({gr},{gg},{gb},0) 62%);mix-blend-mode:screen"></div>'
            js += [st(f"#{sid}_gl", "opacity:.4,scale:.75", 0)]
            n = max(1, int(d / 1.6))
            for q in range(n):
                js += [tw(f"#{sid}_gl", f"opacity:{.95 if q % 2 == 0 else .45},scale:{1.12 if q % 2 == 0 else .85}", q * d / n, d / n, "sine.inOut")]
        html += f'<div class="full" id="{sid}_sub" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="{cut}" style="left:0;top:0;width:1920px;height:1080px"></div>'
        if t == "cut":
            js += [st(f"#{sid}_sub", "scale:1,y:10,rotation:-1", 0), tw(f"#{sid}_sub", "scale:1.08,rotation:1", 0, d + .5, "sine.inOut"),
                   tw(f"#{sid}_sub", "y:-16", 0, d / 2, "sine.inOut"), tw(f"#{sid}_sub", "y:8", d / 2, d / 2 + .5, "sine.inOut")]
        elif t == "spin":
            ang = p.get("ang", 30)
            js += [st(f"#{sid}_sub", "scale:.96,rotation:0", 0), tw(f"#{sid}_sub", f"scale:1.08,rotation:{ang}", 0, d + .5, "none" if ang > 20 else "sine.inOut")]
            if not ang:  # bob instead
                js += [tw(f"#{sid}_sub", "y:-14", 0, d / 2, "sine.inOut"), tw(f"#{sid}_sub", "y:6", d / 2, d / 2 + .5, "sine.inOut")]
            if p.get("orbit"):
                for q in range(3):
                    rx, ry, rot = 330, 120, [-25, 35, 90][q]
                    html += (f'<div class="orb" id="{sid}_or{q}" style="left:{cx - rx}px;top:{cy - rx}px;width:{2 * rx}px;height:{2 * rx}px;transform:rotate({rot}deg) scaleY({ry / rx:.2f})">'
                             f'<div class="orb" id="{sid}_oi{q}" style="left:0;top:0;width:{2 * rx}px;height:{2 * rx}px"><div class="dot" style="left:{rx - 14}px;top:-14px;width:28px;height:28px;background:radial-gradient(circle,#fff,{CYAN} 70%);box-shadow:0 0 24px {CYAN}"></div></div></div>')
                    js.append(tw(f"#{sid}_oi{q}", f"rotation:{(1 if q % 2 else -1) * 360 * max(1, round(d / 2.5))}", 0, d + .5, "none"))
        else:  # glow: subject breathes
            n = max(1, int(d / 1.6))
            js.append(st(f"#{sid}_sub", "scale:1", 0))
            for q in range(n):
                js.append(tw(f"#{sid}_sub", f"scale:{1.05 if q % 2 == 0 else 1.01},y:{-8 if q % 2 == 0 else 0}", q * d / n, d / n, "sine.inOut"))
        if p.get("end"):
            html += txt(f"{sid}_e1", "NEXT TIME", 960, 70, 44, AMBER, 800, 1000, extra="letter-spacing:12px")
            html += txt(f"{sid}_e2", "THE PLANET STILL INSIDE YOU", 960, 140, 74, "#fff", 900, 1700, extra=f"text-shadow:0 0 40px {TEAL}")
            html += txt(f"{sid}_e3", "UNSOLVED UNIVERSE · what we don't know yet", 960, 800, 34, DIM, 700, 1400, extra="letter-spacing:4px")
            js += [st(f"#{sid}_e1", "opacity:0,y:20", 0), tw(f"#{sid}_e1", "opacity:1,y:0", 0.5, 0.6), st(f"#{sid}_e2", "opacity:0,scale:1.4", 0), tw(f"#{sid}_e2", "opacity:1,scale:1", 1.0, 0.8, "expo.out"),
                   st(f"#{sid}_e3", "opacity:0", 0), tw(f"#{sid}_e3", "opacity:1", 2.0, 1.0)]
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
        if mode in ("strips", "pillars"):
            if mode == "pillars":
                bands = [(540 + q * 217, 540 + (q + 1) * 217) for q in range(4)]; bands = [(0, bands[0][0])] + bands + [(bands[-1][1], 1920)]
            else:
                n = p.get("n", 6); bands = [(1920 * q / n, 1920 * (q + 1) / n) for q in range(n)]
            html += f'<div class="full" id="{sid}_im">'
            for q, (a, b) in enumerate(bands):
                html += f'<div class="full" id="{sid}_b{q}" style="clip-path:inset(0 {1920 - b:.0f}px 0 {a:.0f}px)"><img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px"></div>'
                tt = 0.15 + q * min(0.35, d * 0.5 / len(bands))
                js += [st(f"#{sid}_b{q}", "opacity:0,y:140", 0), tw(f"#{sid}_b{q}", "opacity:1,y:0", tt, 0.7, "power3.out")]
            html += '</div>'
            js += [st(f"#{sid}_im", "scale:1", 0), tw(f"#{sid}_im", "scale:1.08", 0, d + .5, "sine.inOut")]
        else:
            clip0 = f"circle(0% at {cx / 19.2:.1f}% {cy / 10.8:.1f}%)" if mode == "iris" else "inset(0% 100% 0% 0%)"
            clip1 = f"circle(80% at {cx / 19.2:.1f}% {cy / 10.8:.1f}%)" if mode == "iris" else "inset(0% 0% 0% 0%)"
            html += f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px"></div>'
            js += [f'tl.fromTo("#{sid}_im",{{clipPath:"{clip0}"}},{{clipPath:"{clip1}",duration:{min(1.6, d * .4):.2f},ease:"power2.inOut",immediateRender:true}},T(0.05));',
                   st(f"#{sid}_im", "scale:1.0", 0), tw(f"#{sid}_im", "scale:1.1", 0, d + .5, "sine.inOut")]
            hb_, jb_ = flow_bg(sid, k, d, i); html = hb_ + html; js.append(jb_)
    elif t == "tilt":
        html += '<div class="full" style="background:radial-gradient(ellipse at 50% 50%,#0e2238,#03070d 75%)"></div>'
        h, j = flow_bg(sid + "x", k, d, i); html += f'<div class="full" style="opacity:.35">{h}</div>'; js.append(j)
        html += (f'<div class="full" style="perspective:1500px"><div id="{sid}_cd" style="position:absolute;left:182px;top:110px;width:1556px;height:875px;border-radius:26px;overflow:hidden;'
                 f'box-shadow:0 50px 120px rgba(0,0,0,.8),0 0 0 3px rgba(255,255,255,.12),0 0 80px rgba({gr},{gg},{gb},.35)"><img class="rimg" src="{img}" style="left:0;top:0;width:1556px;height:875px"></div></div>')
        js += [st(f"#{sid}_cd", "rotationY:-16,rotationX:7,scale:.92", 0), tw(f"#{sid}_cd", "rotationY:12,rotationX:-4,scale:1.02", 0, d + .5, "sine.inOut")]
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
               st(f"#{sid}_sub", "scale:1", 0), tw(f"#{sid}_sub", "scale:1.32", 0, d + .5, "power1.inOut")]
        html += glowdiv(f"{sid}_fg", fx, fy, 160, f"{gr},{gg},{gb}", .5, "mix-blend-mode:screen")
        js += [st(f"#{sid}_fg", "opacity:0,scale:.5", 0), tw(f"#{sid}_fg", "opacity:1,scale:1.4", d * .4, d * .6, "sine.inOut")]
    elif t == "flare":
        html += f'<div class="full" id="{sid}_im" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="{img}" style="left:0;top:0;width:1920px;height:1080px"></div>'
        js += [st(f"#{sid}_im", "scale:1.1,x:30", 0), tw(f"#{sid}_im", "scale:1.02,x:-30", 0, d + .5, "sine.inOut")]
        # god rays from the subject + moving lens flare
        html += (f'<div id="{sid}_gr" style="position:absolute;left:{cx - 900}px;top:{cy - 900}px;width:1800px;height:1800px;border-radius:50%;mix-blend-mode:screen;opacity:.0;'
                 f'background:repeating-conic-gradient(from 0deg,rgba({gr},{gg},{gb},.20) 0deg 4deg,rgba(0,0,0,0) 4deg 13deg);-webkit-mask-image:radial-gradient(circle,#000 8%,rgba(0,0,0,0) 62%)"></div>')
        js += [st(f"#{sid}_gr", "opacity:0", 0), tw(f"#{sid}_gr", "opacity:.9", 0.2, 1.0), tw(f"#{sid}_gr", "rotation:28", 0, d + .5, "none")]
        fx0, fx1 = 300, 1650
        html += (f'<div id="{sid}_fl" class="abs" style="width:1920px;height:1080px;mix-blend-mode:screen">'
                 f'<div class="glow" style="left:-160px;top:-160px;width:320px;height:320px;background:radial-gradient(circle,rgba(255,255,255,.9),rgba(255,220,160,.35) 25%,rgba(255,200,120,0) 62%)"></div>'
                 f'<div style="position:absolute;left:-700px;top:-3px;width:1400px;height:6px;background:linear-gradient(90deg,rgba(120,200,255,0),rgba(160,220,255,.7),rgba(120,200,255,0))"></div></div>'
                 f'<div class="ring" id="{sid}_gh1" style="width:140px;height:140px;border:3px solid rgba(160,220,255,.35);opacity:.8"></div><div class="glow" id="{sid}_gh2" style="width:90px;height:90px;background:radial-gradient(circle,rgba(255,180,120,.35),rgba(255,180,120,0) 70%)"></div>')
        js += [st(f"#{sid}_fl", f"x:{fx0},y:180", 0), tw(f"#{sid}_fl", f"x:{fx1},y:260", 0, d + .5, "sine.inOut"),
               st(f"#{sid}_gh1", f"x:{1920 - fx0 - 70},y:{1080 - 180 - 70}", 0), tw(f"#{sid}_gh1", f"x:{1920 - fx1 - 70},y:{1080 - 260 - 70}", 0, d + .5, "sine.inOut"),
               st(f"#{sid}_gh2", f"x:{(1920 - fx0) * .7:.0f},y:{(1080 - 180) * .75:.0f}", 0), tw(f"#{sid}_gh2", f"x:{(1920 - fx1) * .7 + 300:.0f},y:{(1080 - 260) * .75:.0f}", 0, d + .5, "sine.inOut")]
        if p.get("beam"):
            x0, y0, x1, y1 = p["beam"]
            html += dotdiv(f"{sid}_ph", x0, y0, 12, "#fff", f"box-shadow:0 0 30px 12px {GOLD}") + f'<div id="{sid}_tr" style="position:absolute;left:{x0}px;top:{y0 - 3}px;width:{x1 - x0}px;height:6px;background:linear-gradient(90deg,rgba(255,209,102,0),{GOLD});transform-origin:0 50%;box-shadow:0 0 18px {GOLD}"></div>'
            js += [st(f"#{sid}_tr", "scaleX:0", 0), tw(f"#{sid}_tr", "scaleX:1", 0.4, d * .7, "none"), tw(f"#{sid}_ph", f"x:{x1 - x0}", 0.4, d * .7, "none")]
    h, j = callouts(sid, p.get("co"), d); html += h; js.append(j)
    return html, J(*js)


def falling(sid, cx, cy, d, n=70, seed=3):
    rnd = random.Random(seed); html, js = [], []
    for q in range(n):
        s = rnd.uniform(3, 7); dl = rnd.uniform(0, d * .85); dur = rnd.uniform(.7, 1.2)
        html.append(f'<div class="sp" id="{sid}_fa{q}" style="left:{cx - s / 2:.0f}px;top:{cy - 10}px;width:{s:.0f}px;height:{s:.0f}px;background:#ffd98a;box-shadow:0 0 10px #ffc04a;opacity:0"></div>')
        js += [st(f"#{sid}_fa{q}", f"x:{rnd.uniform(-6, 6):.0f},y:0,opacity:0", 0), tw(f"#{sid}_fa{q}", "opacity:1", dl, .1, "none"),
               tw(f"#{sid}_fa{q}", f"x:{rnd.uniform(-40, 40):.0f},y:{rnd.uniform(170, 250):.0f}", dl, dur, "power2.in"), tw(f"#{sid}_fa{q}", "opacity:0", dl + dur * .85, .15, "none")]
    return "".join(html), J(*js)


def real_shot(s, sid, d):
    k = s["name"]; p = s["params"]; m = META[f"r_{k}"]; i = s["i"]
    w, h = m["w"], m["h"]; gr, gg, gb = m["glow"]
    space = k not in NOSPACE
    pan = m.get("pan")
    cy0 = 540 if h < 1000 else 540
    left, top = (1920 - w) / 2, cy0 - h / 2
    rim = f"box-shadow:0 0 70px 6px rgba({gr},{gg},{gb},.30),0 0 0 1px rgba(255,255,255,.10)"
    html = '<div class="full" style="background:#000"></div>'
    inner = f'<img class="rimg" src="assets/r_{k}.jpg" style="left:0;top:0;width:{w}px;height:{h}px">'
    if m.get("hi") and space:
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
    html += f'<div id="{sid}_w" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{w}px;height:{h}px;{rim};transform-origin:50% 50%">{inner}</div>'
    js = []
    if pan:
        js += [st(f"#{sid}_w", f"x:{(w - 1920) / 2 + 40:.0f},scale:1.0", 0), tw(f"#{sid}_w", f"x:{-(w - 1920) / 2 - 40:.0f},scale:1.05", 0, d + .5, "sine.inOut")]
    elif m.get("focus"):
        fx, fy, z = m["focus"]
        tx, ty = -(fx - .5) * w * z, -(fy - .5) * h * z
        js += [st(f"#{sid}_w", "scale:.97,x:0,y:0", 0), tw(f"#{sid}_w", "scale:1.02", 0, d * .22, "sine.out"),
               tw(f"#{sid}_w", f"scale:{z},x:{tx:.0f},y:{ty:.0f}", d * .22, d * .6, "power2.inOut"), tw(f"#{sid}_w", f"scale:{z * 1.04:.3f}", d * .82, d * .18 + .5, "none")]
    else:
        mv = i % 4
        a0, a1, x0, x1, y0, y1 = [(1.0, 1.09, 0, 0, 0, -10), (1.1, 1.0, 0, 0, 0, 0), (1.05, 1.08, 40, -40, 0, 0), (1.04, 1.1, -30, 30, 15, -15)][mv]
        js += [st(f"#{sid}_w", f"scale:{a0},x:{x0},y:{y0}", 0), tw(f"#{sid}_w", f"scale:{a1},x:{x1},y:{y1}", 0, d + .5, "sine.inOut")]
    if m.get("hi") and space:
        js += [st(f"#{sid}_hi", "scale:1", 0), tw(f"#{sid}_hi", "scale:1.018", 0, d + .5, "sine.inOut")]
    js += tws
    credit = m["credit"]
    html += f'<div class="lbl" id="{sid}_cr" style="left:44px;top:30px;font-size:22px;color:#9fb3c8;font-weight:500;opacity:0;letter-spacing:.5px">{credit}</div>'
    js += [st(f"#{sid}_cr", "opacity:0", 0), tw(f"#{sid}_cr", "opacity:.85", 0.5, 0.6)]
    h2, j2 = callouts(sid, p.get("co"), d); html += h2; js.append(j2)
    return html, J(*js)


def code_shot(s, sid, d, t_abs0):
    p = s["params"]; i = s["i"]
    hold = p.get("vidhold", 0.0) if p.get("vid") else 0.0   # seconds of clean, full-brightness NASA footage before the graphics
    shift = hold if p.get("vidshift") else 0.0                # also delay the scene's own animation by the hold
    kp = {k: v for k, v in p.items() if k not in ("vidhold", "vidshift")}
    h, j = ALL_KINDS[s["name"]](sid, d - shift, **kp)
    if shift:
        j = re.sub(r"T\(([-\d.]+)\)", lambda m_: f"T({float(m_.group(1)) + shift:.3f})", j)
    pre, vjs = "", []
    if p.get("vid"):
        v = p["vid"]
        pre = (f'<video id="{sid}_v" class="full" src="assets/v_{v}.mp4" muted playsinline data-start="{t_abs0:.3f}" data-duration="{min(d + .5, META[f"v_{v}"]["len"]):.3f}" '
               f'data-track-index="{1 + i % 3}" style="object-fit:cover"></video>'
               f'<div class="full" id="{sid}_vv" style="background:radial-gradient(ellipse at 50% 50%,rgba(3,8,16,0) 60%,rgba(3,8,16,.35) 100%)"></div>'
               f'<div class="full" id="{sid}_vd" style="background:radial-gradient(ellipse at 50% 50%,rgba(3,8,16,.35),rgba(3,8,16,.8) 85%)"></div>'
               f'<div class="lbl" style="left:44px;top:30px;font-size:22px;color:#c8d6e4;font-weight:500;opacity:.9">{META[f"v_{v}"]["credit"]}</div>')
        vjs = [st(f"#{sid}_v", "opacity:1", 0), st(f"#{sid}_vd", "opacity:0", 0), tw(f"#{sid}_vd", "opacity:1", hold, 0.8, "power1.inOut"),
               tw(f"#{sid}_v", "opacity:.75", hold, 0.8, "power1.inOut")] if hold else [st(f"#{sid}_vd", "opacity:1", 0), st(f"#{sid}_v", "opacity:.8", 0)]
    r = random.Random(i)
    neb = r.choice(["79,195,247", "179,136,255", "255,111,174", "29,233,182", "255,183,77"])
    if not p.get("vid"):
        pre += f'<div class="glow" id="{sid}_nb" style="left:{r.randint(-200, 900)}px;top:{r.randint(-200, 400)}px;width:1300px;height:900px;background:radial-gradient(ellipse,rgba({neb},.10),rgba({neb},0) 65%)"></div>'
        vjs.append(tw(f"#{sid}_nb", f"x:{r.randint(-250, 250)},y:{r.randint(-100, 100)},scale:1.2", 0, d + .5, "sine.inOut"))
    html = pre + f'<div class="full" id="{sid}_cam" style="transform-origin:50% 45%">{h}</div>'
    cam = [st(f"#{sid}_cam", "scale:1", 0), tw(f"#{sid}_cam", "scale:1.04", 0, d + .5, "sine.inOut")]
    if hold:
        cam += [st(f"#{sid}_cam", "opacity:0", 0), tw(f"#{sid}_cam", "opacity:1", hold, 0.6, "power1.out")]
    return html, J(*vjs, *cam, j)


# ------------------------------------------------------------------ special scenes
def static_tiles():
    for q in range(4):
        p = f"{ASSETS}/n_static{q}.png"
        if os.path.exists(p): continue
        from PIL import Image
        rng = np.random.default_rng(q + 1)
        a = (rng.random((270, 480)) ** 1.6 * 255).astype(np.uint8)
        Image.fromarray(a, "L").save(p)


def static_layer(sid, t0, t1, op=.35, fps=15):
    html = "".join(f'<img class="rimg" id="{sid}_n{q}" src="assets/n_static{q}.png" style="left:0;top:0;width:1920px;height:1080px;image-rendering:pixelated;opacity:0;mix-blend-mode:screen">' for q in range(4))
    js = []
    k = 0; t = t0
    while t < t1:
        q = k % 4
        js += [st(f"#{sid}_n{q}", f"opacity:{op}", t), st(f"#{sid}_n{q}", "opacity:0", t + 1 / fps)]
        t += 1 / fps; k += 1
    return html, J(*js)


def open8(sid, d, env=None, **p):
    m = META["r_deepfield"]; w, h = m["w"], m["h"]; fx, fy, z = m["focus"]
    html, js = "", []
    hs, js_ = static_layer(sid, 0.0, 3.05, .42); html += f'<div class="full" id="{sid}_stc">{hs}</div>'; js.append(js_)
    js += [tw(f"#{sid}_stc", "opacity:.35", 1.0, 1.8, "none")]
    # radio dial: snaps on, needle sweeps, voice waveform
    html += (f'<div id="{sid}_dial" class="full" style="opacity:0">'
             f'{glowdiv(sid + "_dg", 960, 420, 380, "255,170,60", .35)}'
             f'<svg class="abs" width="1920" height="1080"><path d="M640,470 A330,330 0 0 1 1280,470" fill="none" stroke="#ffb74d" stroke-width="6" opacity=".9"/>'
             + "".join(f'<line x1="{960 + 330 * math.cos(math.pi * (1 - q / 20)):.0f}" y1="{470 - 330 * math.sin(math.pi * (1 - q / 20)):.0f}" x2="{960 + (300 if q % 5 else 285) * math.cos(math.pi * (1 - q / 20)):.0f}" y2="{470 - (300 if q % 5 else 285) * math.sin(math.pi * (1 - q / 20)):.0f}" stroke="#ffcf8a" stroke-width="4"/>' for q in range(21))
             + f'<g id="{sid}_nd" style="transform-origin:960px 470px"><line x1="960" y1="470" x2="960" y2="170" stroke="{RED}" stroke-width="6" stroke-linecap="round"/></g><circle cx="960" cy="470" r="16" fill="#ffcf8a"/></svg></div>')
    js += [st(f"#{sid}_dial", "opacity:0", 0), st(f"#{sid}_dial", "opacity:.6", 0.32), st(f"#{sid}_dial", "opacity:.1", 0.38), st(f"#{sid}_dial", "opacity:1", 0.45),
           st(f"#{sid}_nd", "rotation:-70", 0), tw(f"#{sid}_nd", "rotation:12", 0.45, 1.0, "elastic.out(1,.4)"), tw(f"#{sid}_nd", "rotation:6", 1.5, 1.5, "sine.inOut"),
           tw(f"#{sid}_dial", "opacity:0", 2.95, 0.15, "none")]
    hb, jb = env_bars(sid + "wv", env, 0.0, 3.0, 560, 640, 800, 150, 40, AMBER); html += f'<div id="{sid}_wvw" class="full">{hb}</div>'; js.append(jb.replace("ABS(", "ABSO("))
    js += [tw(f"#{sid}_wvw", "opacity:0", 2.95, .15, "none")]
    html += txt(f"{sid}_date", "JULY 2022", 960, 720, 120, "#fff", 900, 1400, extra="letter-spacing:18px;text-shadow:0 0 40px rgba(255,183,77,.9)")
    js += [st(f"#{sid}_date", "opacity:0,scale:2.2", 0), tw(f"#{sid}_date", "opacity:1,scale:1", 1.2, 0.22, "power4.in"), tw(f"#{sid}_date", "opacity:0,y:-40", 2.9, 0.3)]
    # deep field bloom + dive
    left, top = (1920 - w) / 2, 540 - h / 2
    tx, ty = -(fx - .5) * w * z, -(fy - .5) * h * z
    spikes = ""
    for q, (x, y, b) in enumerate(m.get("tw", [])[:8]):
        spikes += (f'<div id="{sid}_sk{q}" style="position:absolute;left:{x}px;top:{y}px;width:0;height:0;opacity:0"><div style="position:absolute;left:-2px;top:-160px;width:4px;height:320px;background:linear-gradient(rgba(255,255,255,0),#fff,rgba(255,255,255,0))"></div>'
                   f'<div style="position:absolute;left:-160px;top:-2px;width:320px;height:4px;background:linear-gradient(90deg,rgba(255,255,255,0),#fff,rgba(255,255,255,0));transform:rotate(60deg)"></div><div style="position:absolute;left:-160px;top:-2px;width:320px;height:4px;background:linear-gradient(90deg,rgba(255,255,255,0),#fff,rgba(255,255,255,0));transform:rotate(-60deg)"></div></div>')
        js += [st(f"#{sid}_sk{q}", "opacity:0,scale:.1", 0), tw(f"#{sid}_sk{q}", "opacity:.85,scale:.6", 3.1 + q * .06, .5, "expo.out"), tw(f"#{sid}_sk{q}", "opacity:.3,scale:.35", 3.6 + q * .06, 1.2)]
    html += (f'<div id="{sid}_df" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{w}px;height:{h}px;transform-origin:50% 50%;box-shadow:0 0 90px 10px rgba(172,157,150,.25);opacity:0">'
             f'<img class="rimg" src="assets/r_deepfield.jpg" style="left:0;top:0;width:{w}px;height:{h}px">{spikes}'
             f'<div class="ring" id="{sid}_rg" style="left:{fx * w - 40:.0f}px;top:{fy * h - 40:.0f}px;width:80px;height:80px;border-width:3px;border-color:#ff6a4a"></div></div>')
    js += [st(f"#{sid}_df", "opacity:0,scale:.7,filter:'brightness(3)'", 0), tw(f"#{sid}_df", "opacity:1,scale:1,filter:'brightness(1)'", 3.0, 0.9, "expo.out"),
           tw(f"#{sid}_df", f"scale:{z},x:{tx:.0f},y:{ty:.0f}", 3.9, d - 4.1, "power2.in"),
           st(f"#{sid}_rg", "opacity:0,scale:2", 0), tw(f"#{sid}_rg", "opacity:1,scale:.5", d - 1.6, .6, "power2.out"), tw(f"#{sid}_rg", "scale:.8", d - 1.0, 1.0, "sine.inOut")]
    html += f'<div class="flash" id="{sid}_fl"></div>'
    js += [st(f"#{sid}_fl", "opacity:0", 0), tw(f"#{sid}_fl", "opacity:1", 2.95, .08, "none"), tw(f"#{sid}_fl", "opacity:0", 3.05, .9, "power2.out")]
    hs2, js2 = stars_burst(sid + "b", 60, 4.6, d - 4.6, seed=12); html += hs2; js.append(js2)
    html += f'<div class="lbl" id="{sid}_cr" style="left:44px;top:30px;font-size:22px;color:#9fb3c8;opacity:0">{m["credit"]} · Webb\'s First Deep Field</div>'
    js += [st(f"#{sid}_cr", "opacity:0", 0), tw(f"#{sid}_cr", "opacity:.85", 3.6, .5)]
    return '<div class="full" style="background:#000"></div>' + html, J(*js)


def radio3(sid, d, env=None, t_abs0=0.0, **p):
    m = META["f_radio"]; cx, cy = m["c"]
    html, js = "", []
    html += f'<div class="full" style="background:radial-gradient(ellipse at 50% 50%,#1a2440,#05070f 75%)"></div>'
    # clippings behind the radio (our own headline text)
    clips = [("BIG BANG<br>BROKEN?", "telescope finds 'impossible' galaxies", 380, 300, -9, 3.4), ("GALAXIES THAT<br>SHOULD NOT EXIST", "astronomers stunned by Webb images", 1540, 300, 7, 7.1),
             ("HAS THE BIG BANG<br>BEEN BROKEN?", "scientists divided", 960, 190, -3, 11.5)]
    for q, (hd, sb, x, y, rot, t) in enumerate(clips):
        html += clipping(f"{sid}_c{q}", hd, sb, x, y, 640, rot, ["#efe6d2", "#f3ead8", "#e9dfc8"][q])
        js += [st(f"#{sid}_c{q}", f"opacity:0,scale:.15,rotation:{rot - 540}", 0), tw(f"#{sid}_c{q}", f"opacity:1,scale:1,rotation:{rot}", t, 0.9, "power3.out"),
               tw(f"#{sid}_c{q}", f"y:{-30 - q * 10},scale:1.04", t + 0.9, max(0.5, d - t - 0.9), "sine.inOut")]
    html += f'<div class="flash" id="{sid}_cf" style="background:rgba(255,240,210,.5)"></div>'
    for q, (_, _, _, _, _, t) in enumerate(clips):
        js += [tw(f"#{sid}_cf", "opacity:.7", t + 0.75, .06, "none"), tw(f"#{sid}_cf", "opacity:0", t + 0.81, .5)]
    js.insert(0, st(f"#{sid}_cf", "opacity:0", 0))
    # the radio fills the screen
    html += glowdiv(f"{sid}_rg", cx, cy, 620, "255,170,70", .45, "mix-blend-mode:screen")
    html += f'<div class="full" id="{sid}_r" style="transform-origin:{cx}px {cy}px"><img class="rimg" src="assets/f_radio_cut.webp" style="left:0;top:0;width:1920px;height:1080px"></div>'
    ann = 3.3  # announcer starts (abs 37.9 - 34.5)
    js += [st(f"#{sid}_r", "scale:1.25,y:40,filter:'brightness(.55)'", 0), tw(f"#{sid}_r", "scale:1.42,filter:'brightness(1.08)'", ann - 0.4, 0.5, "back.out(2)"),
           tw(f"#{sid}_r", "scale:1.5", ann + 0.1, d - ann - 1.0, "sine.inOut"), tw(f"#{sid}_r", "filter:'brightness(.5)',scale:1.36", d - 0.9, 0.8, "power2.inOut"),
           st(f"#{sid}_rg", "opacity:0,scale:.6", 0), tw(f"#{sid}_rg", "opacity:1,scale:1", ann - 0.4, 0.5), tw(f"#{sid}_rg", "opacity:.2", d - 0.9, .8)]
    # speaker shake with the voice
    rnd = random.Random(3)
    for q in range(int((d - ann - 1) / 0.12)):
        t = ann + q * 0.12
        a = env[int((t_abs0 + t) * 15)] if env else .5
        js.append(tw(f"#{sid}_r", f"x:{rnd.uniform(-1, 1) * 6 * a:.1f},rotation:{rnd.uniform(-1, 1) * .5 * a:.2f}", t, .12, "none"))
    # dial lights
    for q, (dx, dy, c) in enumerate([(-95, 20, "255,190,80"), (130, -10, "120,220,255"), (-150, -95, "255,120,90")]):
        html += glowdiv(f"{sid}_dl{q}", cx + dx, cy + dy, 70, c, .95, "mix-blend-mode:screen")
        js.append(st(f"#{sid}_dl{q}", "opacity:0", 0))
        for z in range(int((d - ann) / 0.5)):
            js.append(st(f"#{sid}_dl{q}", f"opacity:{rnd.choice([.3, .7, 1, .5])}", ann + z * .5 + q * .13))
        js.append(tw(f"#{sid}_dl{q}", "opacity:0", d - .9, .6))
    hb, jb = env_bars(sid + "wv", env, t_abs0 + 0.0, t_abs0 + d, 460, 800, 1000, 110, 44, AMBER)
    html += f'<div id="{sid}_wvw" class="full">{hb}</div>'; js.append(jb.replace("ABS(", f"ABSR("))
    js += [st(f"#{sid}_wvw", "opacity:.35", 0), tw(f"#{sid}_wvw", "opacity:1", ann - .3, .3), tw(f"#{sid}_wvw", "opacity:.2", d - .9, .6)]
    hs, jst = static_layer(sid, ann, d - 1.0, .16); html += f'<div class="full" style="mix-blend-mode:screen">{hs}</div>'; js.append(jst)
    html += txt(f"{sid}_bn", "● BREAKING NEWS", 960, 60, 46, RED, 900, 1000, extra="letter-spacing:8px")
    js += [st(f"#{sid}_bn", "opacity:0", 0), st(f"#{sid}_bn", "opacity:1", ann)] + [st(f"#{sid}_bn", f"opacity:{.35 if z % 2 else 1}", ann + z * .5) for z in range(int((d - ann - 1) / .5))] + [tw(f"#{sid}_bn", "opacity:0", d - .9, .4)]
    return html, J(*js)


SPECIAL = {"open8": open8, "radio3": radio3}


def captions(t_a, t_b):
    ws = [w for w in WORDS if t_a - 0.01 <= w["offset_s"] < t_b - 0.01]
    chunks, cur = [], []
    for w in ws:
        if cur and (w["line"] != cur[-1]["line"] or w["offset_s"] - (cur[-1]["offset_s"] + cur[-1]["duration_s"]) > 0.28 or len(cur) >= 7 or cur[-1]["text"][-1:] in ".?!"):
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


TRANS = ("fade", "whip", "zoom", "iris", "wipe", "flash")


def transition(kind, sid, prev, s0):
    """Incoming transition for shot `sid` at time s0 (prev = previous shot id or None)."""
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
    else:  # fade
        js += [f'tl.fromTo("#{sid}",{{opacity:0}},{{opacity:1,duration:.45,ease:"none",immediateRender:false}},{s0:.3f});']
    return "\n".join(js)


def write_seg(nm, shots, env):
    t_a, t_b = seg_times(nm); d = t_b - t_a
    a, b = seg_range(nm)
    mine = [s for s in shots if a <= s["line"] <= b]
    html, js, used = [], [], []
    prev = None
    for n, s in enumerate(mine):
        sid = f"h{s['i']}"
        s0, s1 = max(s["t0"], t_a) - t_a, min(s["t1"], t_b) - t_a
        sd = s1 - s0
        if s["kind"] == "f": h, j = flow_shot(s, sid, sd); used.append("f_" + s["name"])
        elif s["kind"] == "r": h, j = real_shot(s, sid, sd); used.append("r_" + s["name"])
        elif s["name"] in SPECIAL: h, j = SPECIAL[s["name"]](sid, sd, env=env, t_abs0=s["t0"], **s["params"])
        else: h, j = code_shot(s, sid, sd, s0)
        j = re.sub(r"T\(([-\d.]+)\)", lambda m_: f"{s0 + float(m_.group(1)):.3f}", j)
        j = re.sub(r"ABSO\(([-\d.]+)\)", lambda m_: f"{s0 + float(m_.group(1)):.3f}", j)          # env bars, open: t is local already (abs==local, starts at 0)
        j = re.sub(r"ABSR\(([-\d.]+)\)", lambda m_: f"{float(m_.group(1)) - t_a:.3f}", j)          # env bars in absolute time
        j = re.sub(r"ABS\(([-\d.]+)\)", lambda m_: f"{float(m_.group(1)) - t_a:.3f}", j)
        html.append(f'<div class="shot" id="{sid}">{h}</div>')
        js.append(f'tl.set("#{sid}",{{display:"block"}},{s0:.3f});tl.set("#{sid}",{{display:"none"}},{s1 + 0.6:.3f});')
        if n > 0:
            js.append(transition(s["params"].get("tr", TRANS[s["i"] % 5]), sid, prev, s0))
        js.append(j)
        prev = sid
    ch, cj = captions(t_a, t_b)
    far, near = star_svg(380, 1, 2600, 1300), star_svg(90, 2, 2600, 1300, 3.2)
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{d:.4f}" data-width="1920" data-height="1080">
<div class="abs" id="far" style="left:-340px;top:-110px">{far}</div><div class="abs" id="near" style="left:-340px;top:-110px">{near}</div>
{''.join(html)}<div class="flash" id="segflash"></div><div id="vig"></div>{ch}</div>
<script src="gsap.min.js"></script><script>
const tl = gsap.timeline({{paused:true}});
tl.to("#far",{{x:-110,duration:{d:.3f},ease:"none"}},0);tl.to("#near",{{x:-260,duration:{d:.3f},ease:"none"}},0);
{chr(10).join(js)}
{cj}
tl.set({{}},{{}},{d:.3f});
window.__timelines=window.__timelines||{{}};window.__timelines["root"]=tl;
</script></body></html>"""
    pdir = f"{B}/{nm}"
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
    cli = f"{HF_ENGINE}/node_modules/hyperframes/bin/hyperframes.mjs"
    r = subprocess.run([NODE, cli, "lint"], cwd=f"{B}/{nm}", env=hf_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout or "") + (r.stderr or "")


def render_seg(nm):
    pdir = f"{B}/{nm}"; os.makedirs(OUT, exist_ok=True); out = f"{OUT}/{nm}.mp4"
    cli = f"{HF_ENGINE}/node_modules/hyperframes/bin/hyperframes.mjs"
    lt = lint_seg(nm)
    print(nm, "lint:", lt.strip().splitlines()[-1] if lt.strip() else "-", flush=True)
    t = time.time()
    r = subprocess.run([NODE, cli, "render", "--output", out, "--fps", str(FPS), "--quality", "standard", "--workers", os.environ.get("HF_WORKERS", "1")], cwd=pdir, env=hf_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.exists(out):
        print(r.stdout[-2500:], r.stderr[-2500:]); raise SystemExit(f"render failed: {nm} (code {r.returncode})")
    el = time.time() - t
    with open(f"{B}/render_times.txt", "a") as f: f.write(f"{nm}\t{el:.0f}s\n")
    print(nm, "rendered in %.1f min" % (el / 60), flush=True)


def sheet(nm, n=16):
    """Contact sheets: 16 evenly spaced frames + one frame at 60% of every shot (labelled order)."""
    src = f"{OUT}/{nm}.mp4"; t_a, t_b = seg_times(nm); d = t_b - t_a
    os.makedirs(f"{B}/chk", exist_ok=True)
    a, b = seg_range(nm)
    mids = [round((s["t0"] + (s["t1"] - s["t0"]) * .6 - t_a) * FPS) for s in build_shots() if a <= s["line"] <= b]
    for tag, frames, cols in (("even", [int((k + .5) * d / n * FPS) for k in range(n)], 4), ("shots", mids, 5)):
        rows = (len(frames) + cols - 1) // cols
        sel = "+".join(rf"eq(n\,{f})" for f in frames)
        out = f"{B}/chk/{nm}_{tag}.jpg"
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-vf", f"select='{sel}',scale=384:216,tile={cols}x{rows}", "-frames:v", "1", "-fps_mode", "passthrough", out], check=True)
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
            assert k in META, f"missing asset {k}"
        elif s["name"] not in ALL_KINDS and s["name"] not in SPECIAL:
            raise SystemExit(f"unknown kind {s['name']}")
    have = {k for k in META if k[:2] in ("f_", "r_")}
    print("unused assets:", sorted(have - seen))
    print("treatments:", dict(Counter(s["params"].get("t", "cut") for s in shots if s["kind"] == "f")))
    print("transitions:", dict(Counter(s["params"].get("tr", "-") for s in shots)))
    fl = [s for s in shots if s["kind"] == "f"]
    for a, b in zip(fl, fl[1:]):
        if b["i"] == a["i"] + 1 and a["params"].get("t") == b["params"].get("t"): print("WARN neighbouring same treatment", a["name"], b["name"])
    for nm, a, b in SEGMENTS:
        t_a, t_b = seg_times(nm); print(f"  {nm:14s} lines {a}-{b}  {t_b - t_a:6.1f}s  shots {sum(1 for s in shots if a <= s['line'] <= b)}")
    print("shots > 9s:", [(round(s["t1"] - s["t0"], 1), s["name"], s["line"]) for s in shots if s["t1"] - s["t0"] > 9])


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"; names = sys.argv[2:]
    sel = names or [n for n, a, b in SEGMENTS]
    if cmd == "plan": cmd_plan(); return
    static_tiles()
    if cmd == "html":
        shots, env = build_shots(), envelope()
        for nm in sel:
            d, u = write_seg(nm, shots, env); print(nm, "%.1fs" % d, len(u), "images ->", f"{B}/{nm}/index.html")
    elif cmd == "lint":
        for nm in sel: print(nm, lint_seg(nm)[-3000:])
    elif cmd == "render":
        shots, env = build_shots(), envelope()
        for nm in sel:
            if os.path.exists(f"{OUT}/{nm}.mp4") and not os.environ.get("FORCE"): print(nm, "exists, skip"); continue
            write_seg(nm, shots, env); render_seg(nm); sheet(nm)
    elif cmd == "sheet":
        for nm in sel: sheet(nm)
    elif cmd == "sfx":
        import cosmic2_fx; cosmic2_fx.synth(build_shots(), f"{B}/sfx.wav", DUR, env=envelope())
    elif cmd == "final": cmd_final()
    elif cmd == "credits": write_credits()


def cmd_final():
    env = dict(os.environ, PATH=FFDIR + os.pathsep + os.environ["PATH"])
    parts = [f"{OUT}/{nm}.mp4" for nm, a, b in SEGMENTS]
    for p_ in parts: assert os.path.exists(p_), p_
    lst = f"{B}/concat.txt"; open(lst, "w").write("".join(f"file '{p_}'\n" for p_ in parts))
    vf = "eq=contrast=1.05:saturation=1.08:gamma=0.99,vignette=angle=PI/5.5,noise=alls=3:allf=t"
    final = f"{EP}/{os.environ.get('FINAL_NAME', 'ep02_galaxies.mp4')}"  # FINAL_NAME=... writes a separate edition
    assert not (os.path.exists(final) and os.environ.get("FINAL_NAME") and not os.environ.get("FINAL_OVERWRITE")), f"{final} exists"
    filt = ("[2:a]aformat=sample_fmts=fltp:channel_layouts=stereo[sfx0];[1:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=2[nar][key];"
            "[sfx0][key]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[sfxd];[nar][sfxd]amix=inputs=2:weights='1 0.6':normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[a]")
    t = time.time()
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{EP}/narration.mp3", "-i", f"{B}/sfx.wav", "-filter_complex", filt,
                    "-vf", vf, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", final], check=True, env=env)
    print("FINAL ->", final, "%.1f min" % ((time.time() - t) / 60))



def write_credits():
    """CREDITS.txt: every real photo / footage used, with its credit line and source file."""
    shots = build_shots(); used = []
    for s in shots:
        if s["kind"] == "r": used.append(("r_" + s["name"], s["line"]))
        if s["name"] == "open8": used.append(("r_deepfield", 0))
        if s["params"].get("vid"): used.append(("v_" + s["params"]["vid"], s["line"]))
    lines = ["Unsolved Universe - Ep.2 \"The Impossible Galaxies\" - image and footage credits", "",
             "ESA/Webb images: ESA/Webb, NASA, ESA, CSA, STScI - licensed CC BY 4.0 (esawebb.org).",
             "NASA images and footage: public domain (NASA media usage guidelines); credit given as a courtesy.",
             "ESA Planck / Gaia images: (c) ESA, reusable with the credit shown (check ESA's terms before monetised use).", ""]
    for k, ln in used:
        m = META[k]
        lines.append(f"[{k[2:]}]  line {ln:2d}  {m['credit']}  (file: {m['src']})")
    lines += ["", "Cartoon illustrations: generated with Google Flow (channel's own artwork).",
              "Not used (and why):"] + [f"  {f}: {why}" for f, why in __import__("cosmic2_assets").SKIPPED.items()] + \
             ["  nasa_video/cepheus.mp4 (Spitzer 'Stars of Cepheus'): burned-in labels on almost every frame"]
    open(f"{EP}/CREDITS.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("credits ->", f"{EP}/CREDITS.txt", len(used), "entries")


if __name__ == "__main__":
    main()
