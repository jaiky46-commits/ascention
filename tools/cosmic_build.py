"""Cosmic History Ep.1 "The Trial of K2-18b" -- full HyperFrames build.

    python tools/cosmic_build.py plan              # print shot table + unused images
    python tools/cosmic_build.py html [seg ...]    # write HyperFrames projects
    python tools/cosmic_build.py render [seg ...]  # render segments (resumable)
    python tools/cosmic_build.py sfx               # synthesise sound design
    python tools/cosmic_build.py final             # concat + mix + grade -> ep01_trial.mp4
Every image is used exactly once (asserted). Narration timing comes from beats.json/words.json.
"""
import glob, json, math, os, random, re, shutil, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from cosmic_kinds import KINDS, label, TEAL, CYAN, AMBER, RED, TXT, DIM, FONT, tw, st, stars_burst  # noqa

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep01-the-997-problem"
B = f"{EP}/build"; ASSETS = f"{B}/assets"; OUT = f"{B}/out"
HF_ENGINE = "D:/Claude Project/HyperFrames Test/chola-test"
NODE = (glob.glob(os.path.expanduser("~/tools/node-v*-win-x64/node.exe")) or ["node"])[0]
FFDIR = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
FFMPEG = f"{FFDIR}/ffmpeg.exe"
FPS = 30
beats = json.load(open(f"{EP}/beats.json")); S = list(beats["S"]); S[0] = 0.0; DUR = beats["dur"]
WORDS = json.load(open(f"{EP}/words.json"))
NLINES = len(S)


def line_t(k): return S[k] if k < NLINES else DUR


# ------------------------------------------------------------------ shot plan: line (or "a-b") -> shots
# f=Flow art, n=NASA photo, x=code-built scene (kind, params)
P = {
 0: [("x", "open8")], 1: [("x", "counter99")], 2: [("n", "cliffs")], 3: [("f", "celebrate")], 4: [("n", "pale")], 5: [("f", "magnifier")],
 6: [("x", "news", {"head": "ALIEN LIFE<br>ON VENUS?", "sub": "PHOSPHINE FOUND IN CLOUDS"})],
 7: [("x", "titlecard", {"text": "THE TWIST", "sub": "stay with me to the end", "color": AMBER})],
 8: [("f", "judge")], 9: [("f", "tele_a"), ("n", "xdf")], 10: [("x", "glare")], 11: [("x", "lighthouse")], 12: [("f", "transit")], 13: [("f", "blink")],
 14: [("x", "transit")], 15: [("x", "dipgraph")], 16: [("x", "dipgraph", {"repeats": 5})], 17: [("x", "align3")],
 18: [("n", "keplersc"), ("x", "rocket")], 19: [("x", "planetfield"), ("n", "kep1649")], 20: [("f", "kwheel"), ("x", "wheels")], 21: [("f", "k218b")],
 "22-23": [("f", "reddwarf"), ("n", "redsun")], 24: [("x", "orbit_fast")], "25-26": [("clip", "planets")],
 27: [("f", "cutaway"), ("f", "alien")], 28: [("f", "seven"), ("n", "trappistf")], 29: [("n", "trappist"), ("x", "target")], 30: [("x", "triple")],
 31: [("n", "venusreal")], 32: [("f", "venus"), ("f", "venuscloud")], 33: [("f", "press")], 34: [("f", "papers"), ("x", "fade_signal")], 35: [("f", "stamp")],
 36: [("x", "bigtext", {"text": "5σ", "color": AMBER, "sub": "the standard science demands"})],
 37: [("f", "shepherd")], 38: [("f", "wolf"), ("f", "run")], 39: [("f", "ignore"), ("x", "trust")], 40: [("f", "mountain"), ("x", "bell")],
 41: [("x", "bigtext", {"text": "NOT PROOF", "color": AMBER, "sub": "less than 5σ is only interesting", "size": 250})],
 42: [("x", "titlecard", {"text": "THE EVIDENCE", "sub": "K2-18b, 2023–2025", "color": CYAN})],
 43: [("f", "tele_b"), ("f", "prism")], 44: [("x", "instruments"), ("n", "smacs")], 45: [("f", "molecule")], 46: [("f", "plankton"), ("f", "flask")],
 47: [("f", "wisp"), ("f", "wave")], 48: [("x", "ladder")], 49: [("f", "dice"), ("f", "bell")],
 50: [("x", "bigtext", {"text": "99.7%", "color": TEAL, "sub": "a very good number", "size": 340})],
 51: [("x", "gauge")], 52: [("f", "witness")], 53: [("f", "skeptic"), ("x", "bars")], 54: [("x", "binning")],
 55: [("x", "docquote")], 56: [("f", "astronomer")], 57: [("x", "stampbig")],
 58: [("x", "radar")], 59: [("x", "archive")], 60: [("n", "pillars"), ("x", "reveal")], 61: [("n", "rosetta"), ("f", "comet")],
 62: [("n", "c67jets"), ("n", "sun"), ("f", "probe")], 63: [("f", "cometsun")], 64: [("n", "c67surf")], 65: [("x", "equation"), ("x", "scales", {"left": "5σ", "right": "PROOF OF LIFE"})],
 66: [("x", "bigtext", {"text": "NO.", "color": RED, "sub": "not yet — no proof of life outside Earth", "size": 480})],
 67: [("x", "bigtext", {"text": "NOT NOTHING", "color": TEAL, "sub": "", "size": 200})],
 68: [("f", "question")], 69: [("x", "checklist")],
 70: [("f", "tree")], 71: [("x", "atoms")], 72: [("f", "gold"), ("x", "collide")], 73: [("f", "earth"), ("f", "seedling")], 74: [("x", "scale_tg")],
 75: [("n", "bluemarble")], 76: [("x", "transit")], 77: [("x", "twodots")], 78: [("f", "rocket")], 79: [("f", "galaxy"), ("n", "milkyart")], 80: [("f", "ring")],
}
SEGMENTS = [  # name, first line, last line (inclusive)
 ("s00_open", 0, 7), ("s01_transit", 8, 21), ("s02_suspectA", 22, 24), ("s03_clip", 25, 26), ("s04_suspectB", 27, 30), ("s05_venus", 31, 36),
 ("s06_wolf", 37, 41), ("s07_evidence", 42, 51), ("s08_cross", 52, 57), ("s09_twist", 58, 65), ("s10_verdict", 66, 69), ("s11_close", 70, 80)]
MOTIONS = ["push", "pull", "panl", "panr", "pushup", "pulldown"]


def key_lines(key):
    if isinstance(key, str): a, b = key.split("-"); return int(a), int(b)
    return key, key


def build_shots():
    """-> list of dict(kind, name, params, t0, t1, seg)"""
    shots = []
    for key, lst in P.items():
        a, b = key_lines(key)
        t0, t1 = line_t(a), line_t(b + 1)
        n = len(lst)
        for i, spec in enumerate(lst):
            s0, s1 = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
            shots.append(dict(kind=spec[0], name=spec[1], params=(spec[2] if len(spec) > 2 else {}), t0=s0, t1=s1, line=a))
    shots.sort(key=lambda s: s["t0"])
    for i, s in enumerate(shots): s["i"] = i
    return shots


def seg_of(line):
    for nm, a, b in SEGMENTS:
        if a <= line <= b: return nm
    raise KeyError(line)


# ------------------------------------------------------------------ html
CSS = f"""
html,body{{margin:0;background:#000}} #root{{position:relative;width:1920px;height:1080px;overflow:hidden;background:radial-gradient(ellipse at 50% 50%,#0b1d30 0%,#071322 58%,#02060c 100%);font-family:{FONT}}}
.abs{{position:absolute;left:0;top:0}} .shot{{position:absolute;left:0;top:0;width:1920px;height:1080px;visibility:hidden}}
.streak{{position:absolute;height:3px;background:linear-gradient(90deg,rgba(255,255,255,0),#fff);transform-origin:0 50%}}
.lbl{{position:absolute;font-family:{FONT};text-shadow:0 4px 24px rgba(0,0,0,.85);letter-spacing:.5px}} .num{{position:absolute;font-family:{FONT};font-weight:900;text-shadow:0 6px 30px rgba(0,0,0,.8)}}
.glow{{position:absolute;border-radius:50%}} .dot{{position:absolute;border-radius:50%}} .ring{{position:absolute;border-radius:50%;border:6px solid;opacity:0}}
.flash{{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(circle at 50% 50%,#fff,rgba(255,255,255,.25) 50%,rgba(255,255,255,0) 78%);opacity:0}}
.orb{{position:absolute;transform-origin:50% 50%}}
.bar{{position:absolute;background:#10263a;border-radius:44px;overflow:hidden;border:3px solid #24425e}} .fill{{position:absolute;left:0;top:0;height:100%;border-radius:44px}}
.tick{{position:absolute;width:6px;border-radius:3px}}
.wheel{{position:absolute;width:200px;height:200px;border-radius:50%;border:12px solid #4fc3f7;background:rgba(79,195,247,.12)}}
.spoke{{position:absolute;left:94px;top:10px;width:12px;height:180px;background:#4fc3f7;border-radius:6px}} .s2{{transform:rotate(90deg)}}
.card{{position:absolute;background:linear-gradient(160deg,#12304b,#0b1d30);border:3px solid #2b5a80;border-radius:26px;padding:34px;box-sizing:border-box;text-align:center}}
.ct{{font-size:60px;font-weight:900;margin-top:50px}} .cs{{font-size:34px;color:{DIM};margin-top:24px}} .chk{{font-size:90px;color:{TEAL};margin-top:30px}}
.paperwrap{{position:absolute;left:960px;top:520px;width:0;height:0}}
.paper{{position:absolute;left:-380px;top:-400px;width:760px;height:800px;background:#efe6d2;border-radius:6px;box-shadow:0 40px 100px rgba(0,0,0,.7);font-family:Georgia,serif;color:#222}}
.mast{{font-size:50px;font-weight:900;text-align:center;margin-top:22px}} .rule{{height:4px;background:#333;margin:10px 40px}}
.head{{font-size:92px;font-weight:900;text-align:center;line-height:1;margin:18px 20px}} .pic{{position:absolute;left:50px;top:390px;width:300px;height:210px;background:#cfc7b3}}
.pdot{{position:absolute;left:100px;top:40px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#7be8d6,#168a9b)}}
.sub{{position:absolute;left:380px;top:400px;width:330px;font-size:34px;font-weight:700}} .gbar{{position:absolute;height:14px;background:#b9b09a;border-radius:7px}}
.para{{position:absolute;left:60px;top:150px;width:980px;font-size:44px;line-height:1.5}} .hl{{background:linear-gradient(#ffe066,#ffe066) no-repeat left/0% 100%}}
.stamp{{position:absolute;right:50px;bottom:60px;font-family:{FONT};font-size:110px;font-weight:900;border:12px solid;padding:0 30px;transform:rotate(-9deg);letter-spacing:6px}}
.iw{{position:absolute;left:0;top:0;width:1920px;height:1080px;mix-blend-mode:lighten}} .iw img{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.cap{{position:absolute;left:160px;width:1600px;top:900px;text-align:center;font-size:44px;font-weight:600;color:#fff;font-family:{FONT};text-shadow:0 3px 14px #000,0 0 28px #000;opacity:0;line-height:1.25}}
#vig{{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%);pointer-events:none}}
.sp{{position:absolute;border-radius:50%}} .sweep{{position:absolute;left:-600px;top:-200px;width:420px;height:1500px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.16),rgba(255,255,255,0));transform:rotate(18deg);mix-blend-mode:screen}}
.nbg{{position:absolute;left:0;top:0;width:1920px;height:1080px}} .nfg{{position:absolute;border-radius:22px;box-shadow:0 30px 90px rgba(0,0,0,.75),0 0 0 3px rgba(255,255,255,.08)}}
"""


def star_layer(n, seed, w=2600, h=1300, rmax=2.6):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.randint(0, w)}" cy="{r.randint(0, h)}" r="{r.choice([.8, 1, 1, 1.4, 2, rmax])}" fill="{r.choice(["#cfe6ff", "#cfe6ff", "#fff1d6", "#b9d4ff"])}" opacity="{r.uniform(.25, .9):.2f}"/>' for _ in range(n))


def img_shot(s, sid, d, used):
    """Flow art / NASA photo with camera move + fx. Returns (html, js)."""
    i = s["i"]; mv = MOTIONS[(i * 5 + 1) % 6]; r = random.Random(i * 31 + 7)
    sc0, sc1, x0, x1, y0, y1 = {"push": (1.04, 1.26, 0, -30, 0, -10), "pull": (1.30, 1.06, 20, 0, 0, 0), "panl": (1.18, 1.18, 70, -70, 0, 0),
                                "panr": (1.18, 1.18, -70, 70, 0, 0), "pushup": (1.04, 1.24, 0, 0, 30, -40), "pulldown": (1.26, 1.06, 0, 0, -40, 20)}[mv]
    rot = r.choice([-1.4, -.8, .8, 1.4])
    html, js = "", []
    if s["kind"] == "f":
        used.add("f_" + s["name"])
        html = f'<div class="iw" id="{sid}_w"><img src="assets/f_{s["name"]}.jpg"></div>'
        wrap = f"#{sid}_w"
        js.append(st(wrap, f"opacity:{1 if s.get('nofade_in') else 0},scale:{sc0},x:{x0},y:{y0},rotation:{-rot}", 0))
        if not s.get("nofade_in"): js.append(tw(wrap, "opacity:1", 0, 0.45, "power1.out"))
        js.append(tw(wrap, f"scale:{sc1},x:{x1},y:{y1},rotation:{rot}", 0, d + 0.5, "sine.inOut"))
        if d > 3:  # floating bob on top of the camera move
            js.append(tw(f"#{sid}_fl", "y:-14", 0.2, d / 2, "sine.inOut")) if False else None
    else:
        used.add("n_" + s["name"])
        w, h = json.load(open(f"{ASSETS}/n_{s['name']}.json"))
        blend = "mix-blend-mode:screen;" if s["name"] in ("bluemarble", "milkyart", "venusreal", "xdf", "neptune", "smacs", "pale") else ""
        html = (f'<img class="nbg" id="{sid}_bg" src="assets/n_{s["name"]}_bg.jpg">'
                f'<div class="orb" id="{sid}_w" style="left:0;top:0;width:1920px;height:1080px;{blend}"><img class="nfg" src="assets/n_{s["name"]}.jpg" style="left:{(1920 - w) // 2}px;top:{(1000 - h) // 2 + 20}px;width:{w}px;height:{h}px"></div>')
        wrap = f"#{sid}_w"
        js.append(st(wrap, f"opacity:{1 if s.get('nofade_in') else 0},scale:{sc0 * .88},x:{x0 * .5},y:{y0 * .5}", 0))
        if not s.get("nofade_in"): js.append(tw(wrap, "opacity:1", 0, 0.5, "power1.out"))
        js.append(tw(wrap, f"scale:{1 + (sc1 - 1) * .35 if sc1 > sc0 else 1.0},x:{x1 * .5},y:{y1 * .5}", 0, d + 0.5, "sine.inOut"))
        js.append(st(f"#{sid}_bg", "scale:1.12,opacity:0", 0)); js.append(tw(f"#{sid}_bg", "opacity:1,scale:1.0", 0, d + 0.5, "sine.inOut"))
        credit = {"cliffs": "NASA · ESA · CSA · STScI", "pale": "NASA/JPL · Voyager 1, 6 billion km away", "venusreal": "NASA/JPL · Mariner 10", "rosetta": "ESA/Rosetta",
                  "c67jets": "ESA/Rosetta", "c67surf": "ESA/Rosetta", "xdf": "NASA · ESA · Hubble", "smacs": "NASA · ESA · CSA · STScI", "trappist": "NASA/JPL-Caltech",
                  "trappistf": "NASA/JPL-Caltech", "kep1649": "NASA/Ames", "redsun": "NASA/JPL-Caltech", "keplersc": "NASA/Ames", "bluemarble": "NASA · Suomi NPP",
                  "sun": "NASA · Solar Dynamics Observatory", "pillars": "NASA · ESA · Hubble", "milkyart": "NASA/JPL-Caltech", "neptune": "NASA/JPL · Voyager 2"}.get(s["name"], "NASA")
        html += f'<div class="lbl" id="{sid}_cr" style="left:60px;top:40px;font-size:26px;color:{DIM};font-weight:500;opacity:0">{credit}</div>'
        js.append(st(f"#{sid}_cr", "opacity:0", 0)); js.append(tw(f"#{sid}_cr", "opacity:.9", 0.6, 0.6))
    # ~80% of shots get an extra 'hyper' fx layer
    fx = ["sparks", "sweep", "pulse", "sparks", "none"][i % 5]
    if fx == "sparks":
        for k in range(22):
            x, y = r.randint(80, 1840), r.randint(300, 1000)
            col = r.choice([TEAL, CYAN, AMBER, "#ffffff"])
            html += f'<div class="sp" id="{sid}_sp{k}" style="left:{x}px;top:{y}px;width:{r.randint(3, 8)}px;height:{r.randint(3, 8)}px;background:{col};box-shadow:0 0 12px {col};opacity:0"></div>'
            js.append(st(f"#{sid}_sp{k}", "opacity:0", 0))
            js.append(tw(f"#{sid}_sp{k}", "opacity:.9", r.uniform(0, d * .6), 0.5, "sine.inOut"))
            js.append(tw(f"#{sid}_sp{k}", f"y:{-r.randint(160, 420)},x:{r.randint(-60, 60)}", 0, d + 0.5, "none"))
    elif fx == "sweep":
        html += f'<div class="sweep" id="{sid}_sw"></div>'
        js.append(st(f"#{sid}_sw", "x:0", 0)); js.append(tw(f"#{sid}_sw", "x:2700", d * .25, d * .55, "power1.inOut"))
    elif fx == "pulse":
        html += f'<div class="glow" id="{sid}_pu" style="left:460px;top:140px;width:1000px;height:800px;background:radial-gradient(ellipse,rgba(79,195,247,.20),rgba(79,195,247,0) 66%);mix-blend-mode:screen"></div>'
        js.append(st(f"#{sid}_pu", "opacity:.2,scale:.8", 0)); js.append(tw(f"#{sid}_pu", "opacity:1,scale:1.15", 0, d / 2, "sine.inOut")); js.append(tw(f"#{sid}_pu", "opacity:.3,scale:.9", d / 2, d / 2 + .5, "sine.inOut"))
    return html, "\n".join(x for x in js if x)


def open8(sid, d, **p):
    html = f"""<div id="{sid}_cam" class="abs" style="width:1920px;height:1080px">
<div class="iw" id="{sid}_bb" style="mix-blend-mode:normal;-webkit-mask-image:radial-gradient(circle at 50% 50%,#000 38%,rgba(0,0,0,0) 72%)"><img src="assets/f_bigbang.jpg"></div>
<div class="ring" id="{sid}_r0" style="left:660px;top:240px;width:600px;height:600px;border-color:#fff"></div><div class="ring" id="{sid}_r1" style="left:660px;top:240px;width:600px;height:600px;border-color:{AMBER}"></div>
<div class="ring" id="{sid}_r2" style="left:660px;top:240px;width:600px;height:600px;border-color:{TEAL}"></div></div>
<div class="flash" id="{sid}_f"></div>"""
    h, j = stars_burst(sid + "x", 90, 3.6, 2.6, seed=21)
    html += h
    # the dive: red dwarf + K2-18b orbiting, drawn natively (no image reuse)
    html += f"""<div id="{sid}_sc" class="abs" style="width:1920px;height:1080px;opacity:0">
<div class="glow" style="left:560px;top:140px;width:800px;height:800px;background:radial-gradient(circle,rgba(255,120,70,.35),rgba(255,120,70,0) 64%)"></div>
<div class="dot" style="left:800px;top:380px;width:320px;height:320px;background:radial-gradient(circle at 40% 38%,#ffd0a0,#ff7a45 70%,#c8421d);box-shadow:0 0 100px rgba(255,120,70,.6)"></div>
<div class="orb" id="{sid}_o" style="left:410px;top:-10px;width:1100px;height:1100px"><div class="dot" style="left:-20px;top:520px;width:70px;height:70px;background:radial-gradient(circle at 35% 30%,#7be8d6,#168a9b);box-shadow:0 0 30px {TEAL}"></div></div></div>"""
    h2, j2 = label(f"{sid}_d", "APRIL 2025", 960, 430, 130, "#fff", 1.5, 800)
    h3, j3 = label(f"{sid}_k", "K2-18b", 960, 790, 60, TEAL, 6.6, 700)
    html += h2 + h3
    js = [st(f"#{sid}_bb", "opacity:0,scale:.15", 0), tw(f"#{sid}_bb", "opacity:1", 0.55, 0.05, "none"), tw(f"#{sid}_bb", "scale:1.4", 0.55, 3.5, "expo.out"), tw(f"#{sid}_bb", "opacity:0", 3.5, 1.1, "power1.in"),
          st(f"#{sid}_f", "opacity:0", 0), tw(f"#{sid}_f", "opacity:.95", 0.52, 0.06, "none"), tw(f"#{sid}_f", "opacity:0", 0.6, 1.0, "power2.out"),
          tw(f"#{sid}_d", "opacity:0", 3.5, 0.5, "none"), tw(f"#{sid}_cam", "x:-14,y:9", 0.6, 0.06, "none"), tw(f"#{sid}_cam", "x:12,y:-8", 0.66, 0.06, "none"),
          tw(f"#{sid}_cam", "x:-8,y:5", 0.72, 0.06, "none"), tw(f"#{sid}_cam", "x:0,y:0", 0.78, 0.2, "none"),
          tw(f"#{sid}_sc", "opacity:1", 5.7, 0.8, "power2.out"), st(f"#{sid}_sc", "scale:.3", 5.6), tw(f"#{sid}_sc", "scale:1", 5.7, 1.4, "power3.out"),
          tw(f"#{sid}_o", "rotation:300", 5.7, d - 5.7, "none")]
    for i in range(3):
        js += [st(f"#{sid}_r{i}", "scale:.2,opacity:.9", 0.55 + i * .25), tw(f"#{sid}_r{i}", "scale:4.2,opacity:0", 0.55 + i * .25, 2.2, "power2.out")]
    return html, "\n".join(js) + "\n" + j + "\n" + j2 + "\n" + j3


ALL_KINDS = dict(KINDS); ALL_KINDS["open8"] = open8


def captions(t_a, t_b):
    """chunks of <=8 words broken on punctuation, shown from first-word offset until next chunk."""
    ws = [w for w in WORDS if t_a - 0.01 <= w["offset_s"] < t_b - 0.01]
    chunks, cur = [], []
    for w in ws:
        if cur and (w["line"] != cur[-1]["line"] or w["offset_s"] - (cur[-1]["offset_s"] + cur[-1]["duration_s"]) > 0.28 or len(cur) >= 7):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur: chunks.append(cur)
    html, js = "", []
    for i, ch in enumerate(chunks):
        a = ch[0]["offset_s"] - t_a
        last = ch[-1]
        b = min(last["offset_s"] + last["duration_s"] + 0.25 - t_a, (chunks[i + 1][0]["offset_s"] - t_a) if i + 1 < len(chunks) else 1e9)
        txt = " ".join(w["text"] for w in ch)
        html += f'<div class="cap" id="cap{i}">{txt}</div>'
        js.append(f'tl.set("#cap{i}",{{opacity:1}},{a:.3f});tl.set("#cap{i}",{{opacity:0}},{b:.3f});')
    return html, "\n".join(js)


def seg_range(nm):
    a, b = next((a, b) for n, a, b in SEGMENTS if n == nm)[0:2] if False else [(a, b) for n, a, b in SEGMENTS if n == nm][0]
    return a, b


def seg_times(nm):
    a, b = seg_range(nm)
    f0, f1 = round(line_t(a) * FPS), round(line_t(b + 1) * FPS)
    return f0 / FPS, f1 / FPS


def write_seg(nm, shots):
    t_a, t_b = seg_times(nm); d = t_b - t_a
    a, b = seg_range(nm)
    mine = [s for s in shots if a <= s["line"] <= b]
    html, js, used = [], [], set()
    for s in mine:
        sid = f"h{s['i']}"
        s["nofade_in"] = s["t0"] <= t_a + 1e-6
        s0, s1 = max(s["t0"], t_a) - t_a, min(s["t1"], t_b) - t_a
        sd = s1 - s0
        if s["kind"] in ("f", "n"):
            h, j = img_shot(s, sid, sd, used)
        else:
            h, j = ALL_KINDS[s["name"]](sid, sd, **s["params"])
        j = re.sub(r"T\(([-\d.]+)\)", lambda m: f"{s0 + float(m.group(1)):.3f}", j)
        html.append(f'<div class="shot" id="{sid}">{h}</div>')
        first, last = s["t0"] <= t_a + 1e-6, s["t1"] >= t_b - 1e-6
        js.append(f'tl.set("#{sid}",{{visibility:"visible"}},{s0:.3f});tl.set("#{sid}",{{visibility:"hidden"}},{s1 + 0.45:.3f});')
        if s["kind"] in ("f", "n"):
            if not last: js.append(f'tl.to("#{sid}_w",{{opacity:0,duration:.35,ease:"none"}},{s1:.3f});')
            if s["kind"] == "n" and not last: js.append(f'tl.to("#{sid}_bg",{{opacity:0,duration:.35,ease:"none"}},{s1:.3f});')
        else:
            if not first: js.append(f'tl.set("#{sid}",{{opacity:0}},{s0:.3f});tl.to("#{sid}",{{opacity:1,duration:.35,ease:"none"}},{s0:.3f});')
            if not last: js.append(f'tl.to("#{sid}",{{opacity:0,duration:.35,ease:"none"}},{s1:.3f});')
        js.append(j)
        for u in re.findall(r'assets/([\w\-\.]+)', h): used.add(u)
    ch, cj = captions(t_a, t_b)
    far, near = star_layer(380, 1), star_layer(90, 2, rmax=3.2)
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{d:.4f}" data-width="1920" data-height="1080">
<svg class="abs" id="far" width="2600" height="1300" style="left:-340px;top:-110px">{far}</svg><svg class="abs" id="near" width="2600" height="1300" style="left:-340px;top:-110px">{near}</svg>
{''.join(html)}<div id="vig"></div>{ch}</div>
<script src="gsap.min.js"></script><script>
const tl = gsap.timeline({{paused:true}});
tl.to("#far",{{x:-110,duration:{d:.3f},ease:"none"}},0);tl.to("#near",{{x:-260,duration:{d:.3f},ease:"none"}},0);
{chr(10).join(js)}
{cj}
tl.set({{}},{{}},{d:.3f});
window.__timelines=window.__timelines||{{}};window.__timelines["root"]=tl;
</script></body></html>"""
    pdir = f"{B}/{nm}"; os.makedirs(f"{pdir}/assets", exist_ok=True)
    open(f"{pdir}/index.html", "w", encoding="utf-8").write(doc)
    for u in set(re.findall(r'assets/([\w\-\.]+)', doc)):
        shutil.copy(f"{ASSETS}/{u}", f"{pdir}/assets/{u}")
    shutil.copy(f"{HF_ENGINE}/node_modules/gsap/dist/gsap.min.js", f"{pdir}/gsap.min.js")
    return d, used


def render_seg(nm):
    pdir = f"{B}/{nm}"; os.makedirs(OUT, exist_ok=True); out = f"{OUT}/{nm}.mp4"
    env = dict(os.environ, PATH=os.path.dirname(NODE) + os.pathsep + FFDIR + os.pathsep + os.environ["PATH"])
    cli = f"{HF_ENGINE}/node_modules/hyperframes/bin/hyperframes.mjs"
    lint = subprocess.run([NODE, cli, "lint"], cwd=pdir, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(nm, "lint:", lint.stdout.strip().splitlines()[-1] if lint.stdout.strip() else lint.stderr[-200:], flush=True)
    r = subprocess.run([NODE, cli, "render", "--output", out, "--fps", str(FPS), "--quality", "standard", "--workers", "3"], cwd=pdir, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.exists(out):
        print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit(f"render failed: {nm}")
    print(nm, "rendered", flush=True)


# ------------------------------------------------------------------ sound design
SR = 48000


def _noise_band(n, lo, hi, rng):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)


def whoosh(length, rng, up=True):
    n = int(length * SR); k = np.linspace(0, 1, n)
    lo = _noise_band(n, 80, 500, rng); mid = _noise_band(n, 500, 2500, rng); hi = _noise_band(n, 2500, 9000, rng)
    if up: e1, e2, e3 = np.sin(np.pi * k ** 1.2) ** 2, np.sin(np.pi * np.clip(k * 1.1, 0, 1)) ** 2 * k, k ** 3
    else: e1, e2, e3 = (1 - k) ** 2, np.sin(np.pi * k) ** 2, np.sin(np.pi * k * .6) ** 2 * (1 - k)
    y = lo * e1 * .9 + mid * e2 * .8 + hi * e3 * .5
    return y / (np.abs(y).max() + 1e-9) * 0.6


def boom(rng, big=True):
    n = int((3.2 if big else 1.8) * SR); k = np.arange(n) / SR
    f = 32 + (68 if big else 40) * np.exp(-k * 6)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * (1.5 if big else 2.8))
    hit = _noise_band(n, 60, 1600, rng) * np.exp(-k * 16)
    return sub * (1.0 if big else .7) + hit * (.5 if big else .3)


def thump(rng):
    n = int(.7 * SR); k = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(70 * np.exp(-k * 14) + 40) / SR) * np.exp(-k * 9) + _noise_band(n, 200, 3000, rng) * np.exp(-k * 40) * .5


def chime(rng, base=880):
    n = int(2.6 * SR); k = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k) * np.exp(-k * r) * a for f, r, a in [(base, 1.6, 1), (base * 1.5, 2.0, .5), (base * 2, 2.6, .3), (base * 3, 3.4, .15)])
    return s * 0.12 * np.clip(k / 0.01, 0, 1)


def tick(rng):
    n = int(.08 * SR); k = np.arange(n) / SR
    return np.sin(2 * np.pi * 1800 * k) * np.exp(-k * 90) * .35


def riser(length, rng):
    n = int(length * SR); k = np.linspace(0, 1, n)
    y = _noise_band(n, 400, 7000, rng) * k ** 2.2
    tone = np.sin(2 * np.pi * np.cumsum(120 + 900 * k ** 2) / SR) * k ** 2 * .25
    return (y * .7 + tone)


EXTRA = {  # kind-name -> [(rel_seconds, effect)]
    "open8": [(-0.0, "riser0"), (0.52, "boomBIG"), (3.6, "riser2"), (5.7, "chime")],
    "counter99": [(0.3, "riser1"), (3.7, "boom"), (3.7, "chime")],
    "news": [(0.0, "whoosh"), (1.25, "thump"), (1.25, "boom")],
    "titlecard": [(0.3, "boom"), (0.5, "chime")], "bigtext": [(0.0, "boom"), (0.1, "thump")], "stampbig": [(1.1, "thump"), (1.1, "boom")],
    "collide": [(0.0, "riser3"), (3.0, "boomBIG")], "glare": [(0.5, "riser1")], "gauge": [(0.4, "tick"), (0.7, "tick"), (1.0, "tick"), (1.3, "tick"), (1.6, "tick"), (2.0, "chime")],
    "ladder": [(0.4, "riser2")], "radar": [(0.0, "ping"), (0.7, "ping"), (1.4, "ping")], "reveal": [(0.3, "chime")], "twodots": [(2.0, "chime")], "equation": [(0.3, "tick"), (1.2, "tick"), (2.1, "tick"), (3.0, "thump"), (3.9, "tick")],
    "planetfield": [(0.2, "ticks")], "scale_tg": [(3.0, "thump")], "checklist": [(0.4, "tick"), (1.7, "tick"), (3.0, "tick"), (4.3, "tick"), (5.6, "tick")],
}


def synth_sfx(path):
    shots = build_shots(); rng = np.random.default_rng(5)
    n = int((DUR + 4) * SR); L = np.zeros(n); R = np.zeros(n)

    def put(sig, t, pan=0.0, g=1.0):
        i = int(max(0, t) * SR)
        if i >= n: return
        sig = sig[: n - i]
        L[i:i + len(sig)] += sig * g * (1 - max(0, pan)); R[i:i + len(sig)] += sig * g * (1 + min(0, pan))
    # ambient pad: drifting low chord + air, swelling slowly
    t = np.arange(n) / SR
    drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(55, .5, 0), (82.4, .3, 1.2), (110, .2, 2.1), (164.8, .08, 3.3)]) * (.7 + .3 * np.sin(2 * np.pi * .05 * t))
    air = _noise_band(n, 120, 900, rng) * (.5 + .5 * np.sin(2 * np.pi * .03 * t + 1) ** 2)
    pad = (drone * .12 + air * .10) * np.clip(t / 4, 0, 1) * np.clip((DUR + 3 - t) / 4, 0, 1)
    L += pad; R += np.roll(pad, 700)
    for s in shots:
        t0 = s["t0"]; pan = rng.uniform(-.6, .6)
        if s["name"] in ("planets",): continue
        up = rng.random() < .5
        put(whoosh(rng.uniform(.5, .9), rng, up), t0 - (0.28 if up else 0.0), pan, .55 if s["kind"] in ("f", "n") else .5)
        if s["kind"] == "f" and rng.random() < .35: put(chime(rng, rng.choice([660, 740, 880])), t0 + .15, -pan, .5)
        for rel, fx in EXTRA.get(s["name"], []):
            tt = t0 + rel
            if fx == "boomBIG": put(boom(rng, True), tt, 0, 1.0)
            elif fx == "boom": put(boom(rng, False), tt, 0, .9)
            elif fx == "thump": put(thump(rng), tt, 0, .9)
            elif fx == "chime": put(chime(rng), tt, .2, .8)
            elif fx == "tick": put(tick(rng), tt, rng.uniform(-.3, .3), .8)
            elif fx == "ticks":
                for q in range(24): put(tick(rng), tt + q * .16, rng.uniform(-.5, .5), .45)
            elif fx == "ping": put(chime(rng, 1320)[: int(1.4 * SR)], tt, .3, .7)
            elif fx.startswith("riser"): put(riser({"riser0": .5, "riser1": 3.0, "riser2": 2.2, "riser3": 3.0}[fx], rng), tt, 0, .7)
    # the planets fly-through has its own designed audio (whooshes + booms) -> reuse it
    wav = f"{EP}/hf/planets_galaxy_sfx.wav"
    if os.path.exists(wav):
        with wave.open(wav) as wf:
            raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).reshape(-1, 2) / 32768.0
        t0 = line_t(25); i = int(t0 * SR); m = min(len(raw), n - i, int((line_t(27) - t0) * SR))
        L[i:i + m] += raw[:m, 0] * .9; R[i:i + m] += raw[:m, 1] * .9
    # soft room reverb tail
    for ch in (L, R):
        ir = rng.standard_normal(int(1.6 * SR)) * np.exp(-np.linspace(0, 6, int(1.6 * SR))); ir /= np.sqrt((ir ** 2).sum())
        m = len(ch) + len(ir); wet = np.fft.irfft(np.fft.rfft(ch, m) * np.fft.rfft(ir, m), m)[: len(ch)]
        wet *= np.abs(ch).max() / (np.abs(wet).max() + 1e-9); ch *= .78; ch += wet * .22
    peak = max(np.abs(L).max(), np.abs(R).max())
    st_ = (np.stack([L, R], 1) / peak * .9 * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(st_.tobytes())
    print("sfx ->", path)


# ------------------------------------------------------------------ main
def cmd_plan():
    shots = build_shots(); used = set()
    from collections import Counter
    c = Counter(s["kind"] for s in shots)
    print("shots:", len(shots), dict(c), "avg %.1fs" % (DUR / len(shots)))
    for s in shots:
        if s["kind"] in ("f", "n"):
            k = f'{s["kind"]}_{s["name"]}'
            assert k not in used, f"IMAGE USED TWICE: {k}"; used.add(k)
    have = {os.path.splitext(f)[0] for f in os.listdir(ASSETS) if f.endswith(".jpg") and not f.endswith("_bg.jpg")}
    print("unused images:", sorted(have - used)); print("missing images:", sorted(used - have))
    long = [(round(s["t1"] - s["t0"], 1), s["kind"], s["name"], s["line"]) for s in shots if s["t1"] - s["t0"] > 10.5]
    print("shots > 10.5s:", long)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"; names = sys.argv[2:]
    segs = [n for n, a, b in SEGMENTS if n != "s03_clip"]
    sel = names or segs
    if cmd == "plan": cmd_plan()
    elif cmd == "html":
        shots = build_shots()
        for nm in sel:
            d, u = write_seg(nm, shots); print(nm, "%.1fs" % d, "->", f"{B}/{nm}/index.html")
    elif cmd == "render":
        shots = build_shots()
        for nm in sel:
            if os.path.exists(f"{OUT}/{nm}.mp4") and not os.environ.get("FORCE"): print(nm, "exists, skip"); continue
            write_seg(nm, shots); render_seg(nm)
    elif cmd == "sfx": synth_sfx(f"{B}/sfx.wav")
    elif cmd == "final": cmd_final()


def cmd_final():
    env = dict(os.environ, PATH=FFDIR + os.pathsep + os.environ["PATH"])
    parts = []
    for nm, a, b in SEGMENTS:
        t_a, t_b = seg_times(nm)
        if nm == "s03_clip":
            src = f"{EP}/hf/planets_galaxy_raw.mp4"; out = f"{OUT}/{nm}.mp4"
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-t", f"{t_b - t_a:.4f}", "-r", str(FPS), "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", out], check=True)
        parts.append(f"{OUT}/{nm}.mp4")
    lst = f"{B}/concat.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    vf = ("eq=contrast=1.06:saturation=1.1:gamma=0.98,colorbalance=rs=-0.02:bs=0.04:rh=0.04:bh=-0.02,vignette=angle=PI/5,noise=alls=5:allf=t+u")
    final = f"{EP}/ep01_trial.mp4"
    filt = "[2:a]aformat=sample_fmts=fltp:channel_layouts=stereo[sfx0];[1:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=2[nar][key];[sfx0][key]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[sfxd];[nar][sfxd]amix=inputs=2:weights='1 0.55':normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[a]"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{EP}/narration.mp3", "-i", f"{B}/sfx.wav", "-filter_complex", filt,
                    "-vf", vf, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", final], check=True, env=env)
    print("FINAL ->", final)


if __name__ == "__main__":
    main()
