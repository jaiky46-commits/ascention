"""Code-built animated scenes for Cosmic History Ep.2 "The Impossible Galaxies" (HyperFrames HTML + GSAP).
Every kind(sid, d, **p) -> (html, js). `js` uses local times T(t) that the builder rewrites to absolute seconds.
Rules (same as Ep.1): no callbacks, no infinite repeats, text 'changes' are stacked spans toggled with tl.set,
all text stays above y=860 (the caption band).
"""
import math, random
from cosmic_kinds import tw, st, seq, stars_burst, label, TEAL, CYAN, AMBER, RED, TXT, DIM, FONT  # noqa

GOLD, VIOLET, PINK, BLUE, IR = "#ffd166", "#b388ff", "#ff6fae", "#4f8bff", "#8b1e2e"


def J(*parts):
    return "\n".join(p for p in parts if p)


def cat(*parts):
    return "".join(p[0] for p in parts), J(*[p[1] for p in parts])


def pop(sel, t, d=0.55, s0=0.4, ease="back.out(1.7)", extra=""):
    return st(sel, f"opacity:0,scale:{s0}{extra}", 0) + tw(sel, "opacity:1,scale:1", t, d, ease)


def rise(sel, t, dy=50, d=0.6):
    return st(sel, f"opacity:0,y:{dy}", 0) + tw(sel, "opacity:1,y:0", t, d, "power3.out")


def glowdiv(sid, x, y, r, rgb, a=0.35, extra=""):
    return f'<div class="glow" id="{sid}" style="left:{x - r}px;top:{y - r}px;width:{2 * r}px;height:{2 * r}px;background:radial-gradient(circle,rgba({rgb},{a}),rgba({rgb},0) 66%);{extra}"></div>'


def dotdiv(sid, x, y, r, bg, extra=""):
    return f'<div class="dot" id="{sid}" style="left:{x - r:.0f}px;top:{y - r:.0f}px;width:{2 * r:.0f}px;height:{2 * r:.0f}px;background:{bg};{extra}"></div>'


def txt(sid, text, x, y, size, color=TXT, weight=800, w=1400, align="center", extra=""):
    left = x - w / 2 if align == "center" else x
    return f'<div class="lbl" id="{sid}" style="left:{left:.0f}px;top:{y}px;width:{w}px;text-align:{align};font-size:{size}px;color:{color};font-weight:{weight};opacity:0;{extra}">{text}</div>'


def particles(sid, n, mode, cx, cy, t0, d, cols=(CYAN, "#ffffff", AMBER), r0=60, r1=520, size=(3, 9), seed=1, spread=6.283, a0=0.0):
    """mode: in (ring -> centre), out (centre -> ring), up (rising sparks), drift (floating motes), spiral (in, inside a rotating holder)."""
    rnd = random.Random(seed)
    html, js = [], []
    holder = f"{sid}_ph"
    for i in range(n):
        a = a0 + rnd.uniform(0, spread); c = rnd.choice(cols); s = rnd.uniform(*size)
        dl = rnd.uniform(0, d * 0.55)
        dur = rnd.uniform(d * 0.35, d * 0.6)
        if mode in ("in", "spiral"):
            R = rnd.uniform(r1 * 0.55, r1); x0, y0 = math.cos(a) * R, math.sin(a) * R; x1, y1 = math.cos(a) * r0 * rnd.random(), math.sin(a) * r0 * rnd.random()
            ease = "power2.in"
        elif mode == "out":
            R = rnd.uniform(r1 * 0.5, r1); x0, y0 = math.cos(a) * r0 * rnd.random(), math.sin(a) * r0 * rnd.random(); x1, y1 = math.cos(a) * R, math.sin(a) * R
            ease = "power3.out"; dl = rnd.uniform(0, d * 0.25)
        elif mode == "up":
            x0, y0 = rnd.uniform(-r1, r1), rnd.uniform(0, r0); x1, y1 = x0 + rnd.uniform(-60, 60), y0 - rnd.uniform(200, 520)
            ease = "sine.out"
        else:  # drift
            x0, y0 = rnd.uniform(-r1, r1), rnd.uniform(-r1 * 0.55, r1 * 0.55); x1, y1 = x0 + rnd.uniform(-90, 90), y0 + rnd.uniform(-70, 70)
            ease = "sine.inOut"; dl = 0; dur = d
        html.append(f'<div class="sp" id="{sid}_p{i}" style="left:{cx - s / 2:.0f}px;top:{cy - s / 2:.0f}px;width:{s:.0f}px;height:{s:.0f}px;background:{c};box-shadow:0 0 {s * 2:.0f}px {c};opacity:0"></div>')
        js.append(st(f"#{sid}_p{i}", f"x:{x0:.0f},y:{y0:.0f},opacity:0", 0))
        js.append(tw(f"#{sid}_p{i}", f"opacity:{rnd.uniform(.6, 1):.2f}", t0 + dl, 0.25, "none"))
        js.append(tw(f"#{sid}_p{i}", f"x:{x1:.0f},y:{y1:.0f}", t0 + dl, dur, ease))
        if mode != "drift":
            js.append(tw(f"#{sid}_p{i}", "opacity:0", t0 + dl + dur * 0.8, dur * 0.25, "none"))
    inner = "".join(html)
    if mode == "spiral":
        inner = f'<div class="abs" id="{holder}" style="width:1920px;height:1080px;transform-origin:{cx}px {cy}px">{inner}</div>'
        js.append(tw(f"#{holder}", "rotation:220", t0, d, "power1.in"))
    return inner, J(*js)


def box(sid, x, y, w, h, border=CYAN, bg="rgba(10,24,40,.85)", r=26, extra="", inner=""):
    return f'<div id="{sid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:4px solid {border};border-radius:{r}px;background:{bg};box-sizing:border-box;opacity:0;{extra}">{inner}</div>'


def env_bars(sid, env, t0, t1, x, y, w, h, n=48, col=AMBER, fps=15):
    """Waveform bars driven by the real narration envelope (env = list of RMS per 1/fps s, absolute timeline)."""
    html, js = [], []
    bw = w / n
    for i in range(n):
        html.append(f'<div id="{sid}_b{i}" style="position:absolute;left:{x + i * bw + bw * .18:.0f}px;top:{y - h / 2}px;width:{bw * .64:.0f}px;height:{h}px;border-radius:6px;background:{col};box-shadow:0 0 14px {col}"></div>')
        js.append(f'tl.set("#{sid}_b{i}",{{scaleY:.05}},0);')
    shape = [0.35 + 0.65 * math.sin(math.pi * (i + .5) / n) ** 1.5 for i in range(n)]
    rnd = random.Random(7)
    k0, k1 = int(t0 * fps), int(t1 * fps)
    for k in range(k0, k1):
        a = env[k] if 0 <= k < len(env) else 0
        for i in range(0, n):
            v = max(0.04, min(1.0, a * shape[i] * rnd.uniform(.55, 1.25)))
            js.append(f'tl.to("#{sid}_b{i}",{{scaleY:{v:.2f},duration:{1 / fps:.3f},ease:"none"}},ABS({k / fps:.3f}));')
    return "".join(html), "\n".join(js)


def clipping(sid, head, sub, x, y, w=620, rot=-6, tone="#efe6d2", z=1):
    """A newspaper clipping with OUR OWN headline text (no real mastheads)."""
    cols = "".join(f'<div style="position:absolute;left:{30 + (i % 2) * (w // 2 - 10)}px;top:{250 + (i // 2) * 26}px;width:{w // 2 - 60 - (i * 23) % 70}px;height:10px;background:#b9b09a;border-radius:5px"></div>' for i in range(8))
    return (f'<div id="{sid}" style="position:absolute;left:{x - w / 2}px;top:{y - 190}px;width:{w}px;height:380px;background:{tone};border-radius:4px;'
            f'box-shadow:0 30px 80px rgba(0,0,0,.7);font-family:Georgia,serif;color:#1d1d1d;transform:rotate({rot}deg);opacity:0;'
            f'clip-path:polygon(0 2%,6% 0,14% 2%,22% 0,31% 2%,40% 0,52% 2%,61% 0,70% 2%,80% 0,90% 2%,100% 0,100% 98%,92% 100%,83% 98%,72% 100%,60% 98%,50% 100%,39% 98%,27% 100%,15% 98%,5% 100%,0 98%)">'
            f'<div style="font-size:22px;letter-spacing:6px;text-align:center;margin-top:22px;color:#6b6250">SCIENCE · LATE EDITION</div>'
            f'<div style="height:3px;background:#333;margin:10px 28px"></div>'
            f'<div style="font-size:{62 if len(head) < 22 else 50}px;font-weight:900;text-align:center;line-height:1.02;margin:12px 24px">{head}</div>'
            f'<div style="font-size:24px;font-weight:700;text-align:center;margin:4px 30px;color:#4a4436">{sub}</div>{cols}</div>')


# ======================================================================= scenes
def bigword(sid, d, text="SHOULD NOT EXIST", color=RED, sub="", size=170, glitch=True, **p):
    html = txt(f"{sid}_t", text, 960, 330 if sub else 400, size, color, 900, 1800, extra=f"text-shadow:0 0 70px {color}88;letter-spacing:2px")
    if glitch:
        html += txt(f"{sid}_g1", text, 960, 330 if sub else 400, size, CYAN, 900, 1800, extra="mix-blend-mode:screen") + txt(f"{sid}_g2", text, 960, 330 if sub else 400, size, PINK, 900, 1800, extra="mix-blend-mode:screen")
    html += f'<div class="ring" id="{sid}_r" style="left:710px;top:290px;width:500px;height:500px;border-color:{color}"></div>'
    js = [st(f"#{sid}_t", "opacity:0,scale:2.4", 0), tw(f"#{sid}_t", "opacity:1,scale:1", 0.05, 0.4, "expo.out"), tw(f"#{sid}_t", "scale:1.06", 0.5, d, "sine.inOut"),
          st(f"#{sid}_r", "scale:.5,opacity:.9", 0.35), tw(f"#{sid}_r", "scale:3.4,opacity:0", 0.35, 1.3)]
    if glitch:
        for k, (g, dx) in enumerate(((f"#{sid}_g1", -14), (f"#{sid}_g2", 14))):
            js += [st(g, "opacity:0", 0)]
            for q, t in enumerate((0.45, 0.9, 1.6, d * 0.7)):
                js += [st(g, f"opacity:.75,x:{dx * (1 if q % 2 else -1)}", t), st(g, "opacity:0,x:0", t + 0.09)]
    h2, j2 = label(f"{sid}_u", sub, 960, 620, 54, TXT, 0.9, 600) if sub else ("", "")
    return html + h2, J(*js, j2)


def tooearly(sid, d, **p):
    items = [("TOO EARLY", "a few hundred million years", CYAN), ("TOO BIG", "already huge", AMBER), ("TOO BRIGHT", "blazing with stars", RED)]
    html, js = "", []
    for i, (a, b, c) in enumerate(items):
        x = 340 + i * 620; t = 0.3 + i * (d - 1.2) / 3
        html += f'<div id="{sid}_c{i}" style="position:absolute;left:{x - 270}px;top:250px;width:540px;height:440px;opacity:0">'
        html += f'<div class="glow" style="left:70px;top:-30px;width:400px;height:400px;background:radial-gradient(circle,{c}55,{c}00 66%)"></div>'
        if i == 0:
            html += f'<svg class="abs" width="540" height="300"><circle cx="270" cy="150" r="110" fill="none" stroke="{c}" stroke-width="12"/><line id="{sid}_hand" x1="270" y1="150" x2="270" y2="62" stroke="{c}" stroke-width="12" stroke-linecap="round" style="transform-origin:270px 150px"/><circle cx="270" cy="150" r="12" fill="{c}"/></svg>'
            js.append(tw(f"#{sid}_hand", "rotation:-300", t, 1.4, "power3.out"))
        elif i == 1:
            html += f'<div class="dot" id="{sid}_big" style="left:170px;top:50px;width:200px;height:200px;background:radial-gradient(circle at 40% 38%,#fff3d0,{c} 55%,#9a4b00);box-shadow:0 0 70px {c}"></div>'
            js += [st(f"#{sid}_big", "scale:.25", 0), tw(f"#{sid}_big", "scale:1.15", t, 1.0, "back.out(2)")]
        else:
            html += f'<div class="dot" id="{sid}_sun" style="left:200px;top:80px;width:140px;height:140px;background:radial-gradient(circle,#fff,{c} 70%);box-shadow:0 0 120px 30px {c}"></div>'
            js += [st(f"#{sid}_sun", "scale:.5,opacity:.5", 0), tw(f"#{sid}_sun", "scale:1.2,opacity:1", t, 0.6, "power2.out"), tw(f"#{sid}_sun", "scale:1", t + 0.6, 0.8, "sine.inOut")]
        html += f'<div class="lbl" style="left:0;top:300px;width:540px;text-align:center;font-size:66px;font-weight:900;color:{c}">{a}</div><div class="lbl" style="left:0;top:385px;width:540px;text-align:center;font-size:32px;color:{DIM}">{b}</div></div>'
        js.append(pop(f"#{sid}_c{i}", t, 0.6, 0.6))
    return html, J(*js)


def qcard(sid, d, text="How do you build a galaxy faster than the universe seems to allow?", kicker="THE QUESTION", **p):
    words = text.split()
    html = txt(f"{sid}_k", kicker, 960, 170, 44, AMBER, 800, 1200, extra="letter-spacing:10px")
    html += f'<div class="ring" id="{sid}_r1" style="left:560px;top:140px;width:800px;height:800px;border-color:rgba(79,195,247,.35);border-width:3px;border-style:dashed;opacity:.0"></div>'
    html += f'<div class="ring" id="{sid}_r2" style="left:660px;top:240px;width:600px;height:600px;border-color:rgba(255,183,77,.35);border-width:3px;border-style:dashed;opacity:0"></div>'
    html += '<div class="lbl" style="left:210px;top:330px;width:1500px;text-align:center;font-size:84px;font-weight:800;line-height:1.18;color:#fff">'
    html += " ".join(f'<span id="{sid}_w{i}" style="display:inline-block;opacity:0">{w}</span>' for i, w in enumerate(words)) + "</div>"
    js = [rise(f"#{sid}_k", 0.1), st(f"#{sid}_r1", "opacity:1,scale:.6", 0), tw(f"#{sid}_r1", "rotation:90,scale:1.1", 0, d, "none"),
          st(f"#{sid}_r2", "opacity:1,scale:.7", 0), tw(f"#{sid}_r2", "rotation:-120,scale:1.15", 0, d, "none")]
    span = min(d * 0.6, 3.6)
    for i, w in enumerate(words):
        t = 0.35 + span * i / len(words)
        js += [st(f"#{sid}_w{i}", "opacity:0,scale:.85", 0), tw(f"#{sid}_w{i}", "opacity:1,scale:1", t, 0.3, "power2.out")]
        if w.lower().startswith(("faster", "galaxy")):
            js.append(tw(f"#{sid}_w{i}", f"color:'{AMBER}'", t + 0.4, 0.4))
    return html, J(*js)


def crossout(sid, d, a="THE BIG BANG IS WRONG", b="THE REAL ANSWER IS STRANGER", **p):
    html = txt(f"{sid}_a", a, 960, 330, 92, DIM, 900, 1700) + f'<div id="{sid}_x" style="position:absolute;left:250px;top:385px;width:1420px;height:12px;background:{RED};border-radius:6px;transform-origin:0 50%;box-shadow:0 0 20px {RED}"></div>'
    html += txt(f"{sid}_b", b, 960, 520, 100, AMBER, 900, 1800, extra=f"text-shadow:0 0 60px {AMBER}66")
    js = [rise(f"#{sid}_a", 0.2), st(f"#{sid}_x", "scaleX:0", 0), tw(f"#{sid}_x", "scaleX:1", d * 0.3, 0.45, "power3.inOut"), tw(f"#{sid}_a", "opacity:.45", d * 0.3 + 0.4, 0.4),
          pop(f"#{sid}_b", d * 0.42, 0.6, 1.6, "expo.out"), tw(f"#{sid}_b", "scale:1.05", d * 0.42 + 0.6, d, "sine.inOut")]
    return html, J(*js)


def lightruler(sid, d, **p):
    x0, x1, y = 300, 1640, 470
    ticks = "".join(f'<line x1="{x0 + (x1 - x0) * k / 10:.0f}" y1="{y + 70}" x2="{x0 + (x1 - x0) * k / 10:.0f}" y2="{y + (95 if k % 5 == 0 else 84)}" stroke="#5d7a96" stroke-width="3"/>' for k in range(11))
    nums = "".join(f'<text x="{x0 + (x1 - x0) * k / 4:.0f}" y="{y + 135}" fill="{DIM}" font-family="{FONT}" font-size="30" text-anchor="middle">{["0", "2 min", "4 min", "6 min", "8 min"][k]}</text>' for k in range(5))
    html = (f'{glowdiv(sid + "_sg", x0, y, 300, "255,190,80", .45)}{dotdiv(sid + "_sun", x0, y, 120, "radial-gradient(circle at 42% 40%,#fff6c8,#ffc23d 60%,#e07b00)", "box-shadow:0 0 120px rgba(255,190,60,.8)")}'
            f'{dotdiv(sid + "_e", x1, y, 34, "radial-gradient(circle at 35% 30%,#9fe8ff,#2a7fd0 60%,#0f3d6e)", "box-shadow:0 0 30px #4fc3f7")}'
            f'<svg class="abs" width="1920" height="1080"><line x1="{x0}" y1="{y + 70}" x2="{x1}" y2="{y + 70}" stroke="#5d7a96" stroke-width="3"/>{ticks}{nums}'
            f'<line id="{sid}_beam" x1="{x0 + 120}" y1="{y}" x2="{x1 - 34}" y2="{y}" stroke="{GOLD}" stroke-width="6" stroke-dasharray="{x1 - x0}" stroke-dashoffset="{x1 - x0}" style="filter:drop-shadow(0 0 10px {GOLD})"/></svg>'
            f'{dotdiv(sid + "_ph", x0 + 120, y, 14, "#fff", f"box-shadow:0 0 30px 10px {GOLD}")}')
    h1, j1 = seq(sid, [f"{m}:{s:02d}" for m, s in [(0, 0), (1, 2), (2, 5), (3, 7), (4, 10), (5, 12), (6, 15), (7, 17), (8, 20)]], 0.5, d * 0.62,
                 f"left:0;top:170px;width:1920px;text-align:center;font-size:150px;color:{GOLD}")
    h2, j2 = label(f"{sid}_l", "SUNLIGHT IS 8 MINUTES 20 SECONDS OLD", 960, 690, 52, TXT, d * 0.66)
    js = [tw(f"#{sid}_beam", "strokeDashoffset:0", 0.5, d * 0.62, "none"), tw(f"#{sid}_ph", f"x:{x1 - x0 - 154}", 0.5, d * 0.62, "none"),
          st(f"#{sid}_sun", "scale:1", 0), tw(f"#{sid}_sun", "scale:1.07", 0, d / 2, "sine.inOut"), tw(f"#{sid}_sun", "scale:1", d / 2, d / 2, "sine.inOut"),
          tw(f"#{sid}_e", "scale:1.4", d * 0.62 + 0.4, 0.4, "back.out(3)"), tw(f"#{sid}_e", "scale:1", d * 0.62 + 0.8, 0.5)]
    return html + h1 + h2, J(*js, j1, j2)


def androline(sid, d, **p):
    x0, x1, y = 230, 1690, 520
    html = (f'<svg class="abs" width="1920" height="1080"><line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#35506b" stroke-width="8" stroke-linecap="round"/>'
            f'<line id="{sid}_tr" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{VIOLET}" stroke-width="8" stroke-linecap="round" stroke-dasharray="{x1 - x0}" stroke-dashoffset="{x1 - x0}"/></svg>'
            f'{glowdiv(sid + "_ag", x0, y, 150, "179,136,255", .5)}{dotdiv(sid + "_a", x0, y, 40, "radial-gradient(circle,#fff,#b388ff 60%,#4a2a8a)", "box-shadow:0 0 50px #b388ff")}'
            f'{dotdiv(sid + "_ph", x0, y, 12, "#fff", "box-shadow:0 0 26px 8px #b388ff")}'
            f'{dotdiv(sid + "_e", x1, y, 30, "radial-gradient(circle at 35% 30%,#9fe8ff,#2a7fd0 60%,#0f3d6e)")}')
    html += txt(f"{sid}_l0", "ANDROMEDA", x0 + 60, 590, 40, VIOLET, 800, 500) + txt(f"{sid}_l1", "2,500,000 YEARS AGO", x0 + 200, 380, 44, TXT, 800, 560)
    html += txt(f"{sid}_l2", "TONIGHT", x1, 590, 40, CYAN, 800, 400)
    # first modern humans appear ~300,000 years ago = 88% along the line
    hx = x0 + (x1 - x0) * 0.88
    html += f'<div id="{sid}_hm" style="position:absolute;left:{hx - 22:.0f}px;top:{y - 150}px;width:44px;height:120px;opacity:0"><svg width="44" height="120"><circle cx="22" cy="16" r="14" fill="{AMBER}"/><rect x="10" y="34" width="24" height="46" rx="10" fill="{AMBER}"/><rect x="10" y="78" width="9" height="40" rx="4" fill="{AMBER}"/><rect x="25" y="78" width="9" height="40" rx="4" fill="{AMBER}"/></svg></div>'
    html += txt(f"{sid}_l3", "first humans", hx, y - 210, 34, AMBER, 700, 400)
    h4, j4 = label(f"{sid}_l4", "the light left before humans existed", 960, 700, 50, TXT, d * 0.72, 600)
    js = [rise(f"#{sid}_l0", 0.2), rise(f"#{sid}_l1", 0.4), rise(f"#{sid}_l2", 0.6), tw(f"#{sid}_tr", "strokeDashoffset:0", 0.6, d * 0.75, "none"),
          tw(f"#{sid}_ph", f"x:{x1 - x0}", 0.6, d * 0.75, "none"), pop(f"#{sid}_hm", 0.6 + d * 0.75 * 0.88), rise(f"#{sid}_l3", 0.7 + d * 0.75 * 0.88)]
    return html + h4, J(*js, j4)


def counter13(sid, d, **p):
    h, j = stars_burst(sid, 70, 0.0, d, seed=33)
    vals = ["0", "1,000,000", "50,000,000", "700,000,000", "2,000,000,000", "5,000,000,000", "9,000,000,000", "12,000,000,000", "13,000,000,000+"]
    h1, j1 = seq(sid, vals, 0.3, d * 0.55, f"left:0;top:330px;width:1920px;text-align:center;font-size:150px;color:#fff;text-shadow:0 0 50px rgba(79,195,247,.8)")
    h2, j2 = label(f"{sid}_l", "YEARS THE LIGHT HAS BEEN TRAVELLING", 960, 540, 50, CYAN, 0.6)
    panel = f'<div id="{sid}_pn" style="position:absolute;left:310px;top:290px;width:1300px;height:340px;border-radius:40px;background:radial-gradient(ellipse at 50% 50%,rgba(2,6,12,.78),rgba(2,6,12,.55) 60%,rgba(2,6,12,0) 100%)"></div>'
    return h + panel + h1 + h2, J(j, st(f"#{sid}_pn", "opacity:0", 0), tw(f"#{sid}_pn", "opacity:1", 0.0, 0.5), j1, j2)


def agebar(sid, d, mode="age", **p):
    """Timeline of the universe, Big Bang -> today. mode=age: fill to 13.8 Gyr; mode=cmb: highlight 380,000 yr; mode=webb: zoom the first 1 Gyr, cursor at 290 Myr."""
    X0, X1, Y = 180, 1740, 470
    html, js = "", []
    if mode == "webb":
        span = 1000.0  # Myr shown
        marks = [(0, "BIG BANG", "#fff", 1), (180, "first stars?", AMBER, 2), (290, "WEBB SEES THIS", RED, -1), (1000, "1 BILLION YEARS", DIM, 1)]
    else:
        span = 13800.0
        marks = [(0, "BIG BANG", "#fff", 1), (0.38, "380,000 YEARS: THE OLDEST LIGHT" if mode == "cmb" else "", CYAN, -1), (13800, "TODAY", TEAL, 1)]
    def X(m): return X0 + (X1 - X0) * (m / span) ** (1 if mode == "webb" else 1)
    grad = "linear-gradient(90deg,#fff 0%,#ffb74d 4%,#ef5350 10%,#7b3fa0 30%,#1e3a6e 70%,#0e2240 100%)"
    html += f'<div style="position:absolute;left:{X0}px;top:{Y - 22}px;width:{X1 - X0}px;height:44px;border-radius:22px;background:#0d1e30;border:3px solid #24425e"></div>'
    html += f'<div id="{sid}_f" style="position:absolute;left:{X0}px;top:{Y - 22}px;width:{X1 - X0}px;height:44px;border-radius:22px;background:{grad};transform-origin:0 50%"></div>'
    js += [st(f"#{sid}_f", "scaleX:0", 0), tw(f"#{sid}_f", "scaleX:1", 0.3, d * 0.5, "power2.inOut")]
    for i, (m, t, c, row) in enumerate(marks):
        if not t: continue
        x = X(m); up = row > 0
        lh = {1: 94, 2: 174, -1: 70}[row]
        html += f'<div id="{sid}_m{i}" style="position:absolute;left:{x - 3:.0f}px;top:{Y - 26 - lh if up else Y + 26}px;width:6px;height:{lh}px;background:{c};border-radius:3px;opacity:0"></div>'
        ty = {1: Y - 180, 2: Y - 260, -1: Y + 104}[row]
        html += f'<div class="lbl" id="{sid}_t{i}" style="left:{x:.0f}px;top:{ty}px;font-size:38px;color:{c};font-weight:800;white-space:nowrap;opacity:0">{t}</div>'
        xp = 0 if x < 400 else -100 if x > 1500 else -50
        tt = 0.3 + d * 0.5 * (m / span) + 0.2
        js += [st(f"#{sid}_m{i}", "opacity:0", 0), tw(f"#{sid}_m{i}", "opacity:1", tt, 0.3), st(f"#{sid}_t{i}", f"xPercent:{xp}", 0), rise(f"#{sid}_t{i}", tt, 30)]
    if mode == "age":
        html += txt(f"{sid}_big", "13.8 BILLION YEARS", 960, 640, 110, GOLD, 900, 1700, extra=f"text-shadow:0 0 50px {GOLD}66")
        js.append(pop(f"#{sid}_big", d * 0.55, 0.6, 1.5, "expo.out"))
    if mode == "webb":
        x = X(290)
        html += f'<div id="{sid}_cur" style="position:absolute;left:{X0 - 2}px;top:{Y - 60}px;width:4px;height:120px;background:#fff;box-shadow:0 0 18px #fff"></div>'
        html += txt(f"{sid}_big", "290 MILLION YEARS", 960, 680, 100, RED, 900, 1700, extra=f"text-shadow:0 0 50px {RED}66")
        js += [st(f"#{sid}_cur", "x:0", 0), tw(f"#{sid}_cur", f"x:{x - X0:.0f}", 0.5, d * 0.45, "power2.inOut"), pop(f"#{sid}_big", d * 0.5, 0.6, 1.5, "expo.out")]
    if mode == "cmb":
        x = X(0.38) + 30
        html += glowdiv(f"{sid}_cg", X0 + 40, Y, 160, "79,195,247", .6)
        js += [st(f"#{sid}_cg", "opacity:0,scale:.4", 0), tw(f"#{sid}_cg", "opacity:1,scale:1.3", 0.8, 1.0), tw(f"#{sid}_cg", "scale:1", 1.8, 1.2, "sine.inOut")]
    return html, J(*js)


def cmbfog(sid, d, **p):
    rnd = random.Random(14)
    html, js = "", []
    for i in range(46):
        x, y, r = rnd.randint(-100, 2000), rnd.randint(-100, 1150), rnd.randint(140, 360)
        c = rnd.choice(["255,150,70", "255,120,60", "255,190,110", "90,150,255", "255,170,90"])
        html += f'<div class="glow" id="{sid}_b{i}" style="left:{x - r}px;top:{y - r}px;width:{2 * r}px;height:{2 * r}px;background:radial-gradient(circle,rgba({c},.30),rgba({c},0) 68%)"></div>'
        js.append(tw(f"#{sid}_b{i}", f"x:{rnd.randint(-80, 80)},y:{rnd.randint(-60, 60)},scale:{rnd.uniform(.9, 1.25):.2f}", 0, d, "sine.inOut"))
    html += txt(f"{sid}_a", "NO STARS.", 960, 250, 90, "#fff", 900, 1200) + txt(f"{sid}_b", "NO GALAXIES.", 960, 360, 90, "#fff", 900, 1200)
    html += txt(f"{sid}_c", "just a smooth, hot fog", 960, 500, 54, "#ffe0c0", 600, 1200)
    html += txt(f"{sid}_d", "ripples: 1/1,000 as strong", 960, 720, 46, CYAN, 700, 1200)
    svg = "M200,820 " + " ".join(f"L{200 + i * 4},{820 + 7 * math.sin(i / 7) + 3 * math.sin(i / 2.3):.1f}" for i in range(380))
    html += f'<svg class="abs" width="1920" height="1080"><path id="{sid}_w" d="{svg}" fill="none" stroke="{CYAN}" stroke-width="4" stroke-dasharray="1600" stroke-dashoffset="1600"/></svg>'
    js += [rise(f"#{sid}_a", 0.3), rise(f"#{sid}_b", 0.9), rise(f"#{sid}_c", 1.6), rise(f"#{sid}_d", d * 0.6), tw(f"#{sid}_w", "strokeDashoffset:0", d * 0.6, d * 0.35, "none")]
    return html, J(*js)


def clump(sid, d, n=240, **p):
    rnd = random.Random(15)
    centers = [(560, 380), (1260, 330), (900, 640), (1500, 700), (380, 760)]
    html, js = "", []
    t1 = d * 0.15; t2 = d * 0.7
    for i in range(n):
        x, y = rnd.randint(80, 1840), rnd.randint(80, 1000)
        cx, cy = min(centers, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)
        k = rnd.uniform(.55, .92)
        tx, ty = (cx - x) * k + rnd.uniform(-20, 20), (cy - y) * k + rnd.uniform(-20, 20)
        col = rnd.choice(["#ffcf9a", "#ffd9b0", "#9cc6ff"])
        s = rnd.choice([4, 5, 6, 7])
        html += f'<div class="sp" id="{sid}_d{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:{col};opacity:.75"></div>'
        js.append(tw(f"#{sid}_d{i}", f"x:{tx:.0f},y:{ty:.0f}", t1 + rnd.uniform(0, .5), t2, "power2.in"))
    for j, (cx, cy) in enumerate(centers):
        html += glowdiv(f"{sid}_g{j}", cx, cy, 170, "255,214,140", .9) + dotdiv(f"{sid}_s{j}", cx, cy, 16, "#fff", "box-shadow:0 0 40px 14px #ffe2a0")
        js += [st(f"#{sid}_g{j}", "opacity:0,scale:.2", 0), tw(f"#{sid}_g{j}", "opacity:1,scale:1", t1 + t2 + j * 0.15, 0.7, "power2.out"),
               st(f"#{sid}_s{j}", "opacity:0,scale:0", 0), tw(f"#{sid}_s{j}", "opacity:1,scale:1.4", t1 + t2 + j * 0.15, 0.5, "back.out(3)")]
    h, j = label(f"{sid}_l", "GRAVITY PULLS ON THE DENSER PATCHES", 960, 110, 52, TXT, 0.3)
    h2, j2 = label(f"{sid}_m", "…and they light up", 960, 200, 50, GOLD, t1 + t2)
    return html + h + h2, J(*js, j, j2)


def recipe(sid, d, at=None, **p):
    steps = [("GRAVITY", CYAN, "g"), ("GAS FALLS IN", VIOLET, "gas"), ("FIRST STARS", GOLD, "star"), ("SMALL GALAXIES MERGE", PINK, "merge")]
    html, js = "", []
    for i, (t, c, ic) in enumerate(steps):
        x = 250 + i * 473; tt = at[i] if at else 0.3 + i * (d - 1.5) / 4
        inner = ""
        if ic == "g":
            inner = f'<svg width="300" height="200" style="position:absolute;left:30px;top:30px">' + "".join(f'<ellipse cx="150" cy="100" rx="{30 + k * 26}" ry="{12 + k * 11}" fill="none" stroke="{c}" stroke-opacity="{1 - k * .2:.1f}" stroke-width="4"/>' for k in range(5)) + f'<circle cx="150" cy="100" r="18" fill="{c}"/></svg>'
        elif ic == "gas":
            inner = "".join(dotdiv(f"{sid}_gd{k}", 180 + 120 * math.cos(k), 130 + 70 * math.sin(k), 8, c, "") for k in range(10))
            js += [tw(f"#{sid}_gd{k}", f"x:{-110 * math.cos(k):.0f},y:{-60 * math.sin(k):.0f}", tt + 0.3, 1.6, "power2.in") for k in range(10)]
        elif ic == "star":
            inner = dotdiv(f"{sid}_st", 180, 130, 46, f"radial-gradient(circle,#fff,{c} 65%)", f"box-shadow:0 0 70px 20px {c}")
            js += [st(f"#{sid}_st", "scale:0", 0), tw(f"#{sid}_st", "scale:1", tt + 0.4, 0.6, "back.out(3)")]
        else:
            inner = dotdiv(f"{sid}_m1", 110, 130, 34, f"radial-gradient(circle,#fff,{c} 70%)") + dotdiv(f"{sid}_m2", 250, 130, 30, f"radial-gradient(circle,#fff,{VIOLET} 70%)")
            js += [tw(f"#{sid}_m1", "x:60", tt + 0.4, 1.2, "power2.in"), tw(f"#{sid}_m2", "x:-70", tt + 0.4, 1.2, "power2.in"), tw(f"#{sid}_m1", "scale:1.6", tt + 1.6, 0.5, "back.out(2)")]
        html += box(f"{sid}_c{i}", x - 180, 300, 360, 400, c, inner=inner + f'<div class="lbl" style="left:0;top:270px;width:352px;text-align:center;font-size:40px;font-weight:900;color:{c}">{t}</div><div class="lbl" style="left:0;top:330px;width:352px;text-align:center;font-size:30px;color:{DIM}">step {i + 1}</div>')
        js.append(pop(f"#{sid}_c{i}", tt, 0.55, 0.7))
        if i < 3:
            html += f'<div class="lbl" id="{sid}_ar{i}" style="left:{x + 182}px;top:450px;width:110px;text-align:center;font-size:70px;color:{DIM};opacity:0">➜</div>'
            js += [st(f"#{sid}_ar{i}", "opacity:0,x:-30", 0), tw(f"#{sid}_ar{i}", "opacity:1,x:0", tt + 0.5, 0.4)]
    h, j = label(f"{sid}_l", "THE RECIPE COSMOLOGISTS TRUST", 960, 150, 56, TXT, 0.1)
    return html + h, J(*js, j)


def smalldim(sid, d, **p):
    rnd = random.Random(18)
    html, js = "", []
    for i, (t, c) in enumerate([("SMALL", CYAN), ("DIM", VIOLET), ("MESSY", PINK)]):
        x = 420 + i * 540; tt = 0.4 + i * (d - 1.6) / 3
        html += f'<div id="{sid}_c{i}" style="position:absolute;left:{x - 220}px;top:300px;width:440px;height:420px;opacity:0">'
        for k in range(9):
            r = rnd.randint(6, 16)
            html += f'<div class="dot" style="left:{180 + rnd.randint(-70, 70)}px;top:{120 + rnd.randint(-50, 50)}px;width:{r}px;height:{r}px;background:{c};opacity:{rnd.uniform(.25, .6):.2f};box-shadow:0 0 14px {c};filter:blur(1px)"></div>'
        html += f'<div class="lbl" style="left:0;top:280px;width:440px;text-align:center;font-size:72px;font-weight:900;color:{c}">{t}</div></div>'
        js += [pop(f"#{sid}_c{i}", tt, 0.5, 0.5), tw(f"#{sid}_c{i}", f"y:{-12 if i % 2 else 12}", tt, d, "sine.inOut")]
    h, j = label(f"{sid}_l", "EARLY GALAXIES SHOULD BE…", 960, 170, 60, TXT, 0.1)
    return html + h, J(*js, j)


def nobody(sid, d, **p):
    h, j = bigword(sid, d, "NOBODY WAS READY", AMBER, "", 150, True)
    hb, jb = stars_burst(sid + "b", 50, 0.0, d, seed=44)
    return hb + h, J(jb, j)


def redshift(sid, d, **p):
    """A light wave on a rubber-sheet grid: the grid stretches, the wave stretches blue -> red -> infrared (invisible)."""
    grid = ""
    for k in range(13):
        x = 120 + k * 140
        grid += f'<path d="M{x},150 Q{x + 30},540 {x},930" stroke="#2c4a6a" stroke-width="2" fill="none"/>'
    for k in range(7):
        y = 150 + k * 130
        grid += f'<path d="M80,{y} Q960,{y + 40 * math.sin(k)} 1840,{y}" stroke="#2c4a6a" stroke-width="2" fill="none"/>'
    wave = "M0,0 " + " ".join(f"L{i * 6},{math.sin(i * 6 / 1600 * 2 * math.pi * 8) * 70:.1f}" for i in range(268))
    html = (f'<svg class="abs" width="1920" height="1080"><g id="{sid}_g" style="transform-origin:960px 540px">{grid}</g>'
            f'<g transform="translate(160 520)"><g id="{sid}_wv" style="transform-origin:0 0"><path id="{sid}_p" d="{wave}" fill="none" stroke="{BLUE}" stroke-width="10" stroke-linecap="round" style="filter:drop-shadow(0 0 12px {BLUE})"/></g></g></svg>')
    vals = [("BLUE", BLUE), ("RED", RED), ("INFRARED", IR)]
    for i, (t, c) in enumerate(vals):
        html += txt(f"{sid}_t{i}", t, 960, 180, 96, c if i < 2 else "#c45a6a", 900, 1200, extra=f"text-shadow:0 0 40px {c}")
    html += txt(f"{sid}_e", "YOUR EYES: ✕ &nbsp;&nbsp; WEBB: ✓", 960, 760, 56, TXT, 800, 1400)
    a, b = d * 0.3, d * 0.62
    js = [st(f"#{sid}_g", "scaleX:.8", 0), tw(f"#{sid}_g", "scaleX:1.3", 0, d, "sine.inOut"),
          st(f"#{sid}_wv", "scaleX:.55", 0), tw(f"#{sid}_wv", "scaleX:.9", 0.3, a, "sine.inOut"), tw(f"#{sid}_wv", "scaleX:1.25", a + 0.3, b - a, "sine.inOut"),
          tw(f"#{sid}_p", f"stroke:'{RED}'", a, 0.8), tw(f"#{sid}_p", f"stroke:'{IR}',strokeDasharray:'14 20'", b, 0.8), tw(f"#{sid}_p", "opacity:.55", b, 0.8),
          rise(f"#{sid}_t0", 0.2, 30), tw(f"#{sid}_t0", "opacity:0", a, 0.3), rise(f"#{sid}_t1", a + 0.1, 30), tw(f"#{sid}_t1", "opacity:0", b, 0.3), rise(f"#{sid}_t2", b + 0.1, 30),
          rise(f"#{sid}_e", b + 0.8)]
    return html, J(*js)


def spectrum(sid, d, mode="ir", **p):
    X0, X1, Y = 200, 1720, 430
    band = "linear-gradient(90deg,#5b2bd6 0%,#2f6bff 14%,#1fc7ff 28%,#25d07a 42%,#ffe34d 56%,#ff9a2e 68%,#ff3b30 80%,#4a0d14 90%,#1a0508 100%)"
    html = f'<div style="position:absolute;left:{X0}px;top:{Y}px;width:{X1 - X0}px;height:150px;border-radius:12px;background:{band};box-shadow:0 0 60px rgba(120,160,255,.25)"></div>'
    html += f'<div style="position:absolute;left:{X0 + (X1 - X0) * .86}px;top:{Y}px;width:{(X1 - X0) * .14:.0f}px;height:150px;border-radius:0 12px 12px 0;background:repeating-linear-gradient(45deg,rgba(255,255,255,.08) 0 10px,rgba(0,0,0,0) 10px 22px)"></div>'
    html += txt(f"{sid}_vis", "WHAT EYES SEE", X0 + (X1 - X0) * .42, Y + 175, 34, DIM, 700, 600) + txt(f"{sid}_ir", "INFRARED", X0 + (X1 - X0) * .93, Y + 175, 34, "#e06070", 800, 300)
    lines = [0.24, 0.31, 0.45] if mode == "ir" else [0.2, 0.27, 0.38]
    for i, f in enumerate(lines):
        html += f'<div id="{sid}_l{i}" style="position:absolute;left:{X0 + (X1 - X0) * f - 4:.0f}px;top:{Y - 20}px;width:8px;height:190px;background:#0a0a12;box-shadow:0 0 0 2px rgba(255,255,255,.75)"></div>'
    shift = (X1 - X0) * (0.5 if mode == "ir" else 0.47)
    js = [rise(f"#{sid}_vis", 0.3), rise(f"#{sid}_ir", 0.5)]
    for i in range(3):
        js.append(tw(f"#{sid}_l{i}", f"x:{shift:.0f}", d * 0.25, d * 0.5, "power2.inOut"))
    if mode == "ir":
        h, j = label(f"{sid}_t", "STRETCHED PAST RED", 960, 200, 70, "#ff8a80", 0.2)
        h2, j2 = label(f"{sid}_u", "Webb was built to see it", 960, 720, 54, TEAL, d * 0.75)
    else:
        h, j = label(f"{sid}_t", "SPLIT THE LIGHT. MEASURE THE SHIFT.", 960, 200, 62, TXT, 0.2)
        h2, j2 = label(f"{sid}_u", "the shift = the distance", 960, 720, 56, GOLD, d * 0.75)
        html += txt(f"{sid}_z", "z ≈ 13", 960, 290, 90, GOLD, 900, 800)
        js.append(pop(f"#{sid}_z", d * 0.78, 0.5, 1.6, "expo.out"))
    return html + h + h2, J(*js, j, j2)


def sand(sid, d, **p):
    rnd = random.Random(23)
    html = (f'<svg class="abs" width="1920" height="1080"><ellipse cx="260" cy="520" rx="70" ry="44" fill="#e8f4ff"/><circle cx="276" cy="520" r="26" fill="#2a7fd0"/><circle cx="282" cy="516" r="11" fill="#06121f"/>'
            f'<polygon id="{sid}_cone" points="330,520 1180,470 1180,570" fill="rgba(255,209,102,.12)" stroke="{GOLD}" stroke-width="2" stroke-dasharray="10 10"/></svg>'
            f'{dotdiv(sid + "_gr", 1180, 520, 9, "radial-gradient(circle at 35% 30%,#fff3c8,#d9a441)", "box-shadow:0 0 18px #ffd166")}')
    field = "".join(f'<div class="dot" style="left:{rnd.randint(0, 560)}px;top:{rnd.randint(0, 560)}px;width:{rnd.randint(3, 11)}px;height:{rnd.randint(3, 9)}px;background:{rnd.choice(["#ffd9a0", "#ff9e6e", "#cfe6ff", "#ffffff", "#ff7a5a"])};box-shadow:0 0 8px #ffb37a;border-radius:50%"></div>' for _ in range(150))
    html += f'<div id="{sid}_f" style="position:absolute;left:1180px;top:240px;width:560px;height:560px;border-radius:50%;overflow:hidden;background:#04070d;border:4px solid {GOLD};opacity:0"><div style="position:absolute;left:0;top:0;width:560px;height:560px">{field}</div></div>'
    h, j = label(f"{sid}_l", "A GRAIN OF SAND AT ARM'S LENGTH", 960, 140, 56, TXT, 0.2)
    h2, j2 = label(f"{sid}_m", "…held THOUSANDS of galaxies", 1460, 830, 48, GOLD, d * 0.6, 700, "center", 800)
    js = [st(f"#{sid}_f", "opacity:0,scale:.03,x:-280,y:0", 0), tw(f"#{sid}_f", "opacity:1,scale:1,x:0", d * 0.38, 1.1, "expo.out"), tw(f"#{sid}_f", "rotation:12", d * 0.38, d, "none"),
          tw(f"#{sid}_gr", "scale:2.2", d * 0.3, 0.4, "power2.in")]
    return html + h + h2, J(*js, j, j2)


def candidates(sid, d, **p):
    html = dotdiv(f"{sid}_d", 960, 470, 26, "radial-gradient(circle,#fff,#ff6a3d 60%)", "box-shadow:0 0 60px 16px #ff6a3d")
    html += txt(f"{sid}_q", "?", 960, 300, 120, "#fff", 900, 400)
    html += box(f"{sid}_a", 160, 600, 700, 200, CYAN, inner=f'<div class="lbl" style="left:0;top:40px;width:692px;text-align:center;font-size:52px;font-weight:900;color:{CYAN}">VERY FAR & YOUNG</div><div class="lbl" style="left:0;top:115px;width:692px;text-align:center;font-size:32px;color:{DIM}">the exciting option</div>')
    html += box(f"{sid}_b", 1060, 600, 700, 200, AMBER, inner=f'<div class="lbl" style="left:0;top:40px;width:692px;text-align:center;font-size:52px;font-weight:900;color:{AMBER}">CLOSER, IN DISGUISE</div><div class="lbl" style="left:0;top:115px;width:692px;text-align:center;font-size:32px;color:{DIM}">dusty, nearby, red</div>')
    h, j = label(f"{sid}_l", "CANDIDATES, AT FIRST", 960, 130, 60, TXT, 0.2)
    js = [st(f"#{sid}_d", "scale:.6", 0), tw(f"#{sid}_d", "scale:1.25", 0, d / 2, "sine.inOut"), tw(f"#{sid}_d", "scale:1", d / 2, d / 2, "sine.inOut"),
          pop(f"#{sid}_q", 0.5), pop(f"#{sid}_a", d * 0.3, 0.6, 0.6), pop(f"#{sid}_b", d * 0.55, 0.6, 0.6)]
    return html + h, J(*js, j)


def pctgrid(sid, d, **p):
    html, js = "", []
    for i in range(100):
        r, c = divmod(i, 10); x, y = 640 + c * 64, 230 + r * 58
        hot = i in (0, 1)
        html += f'<div id="{sid}_s{i}" style="position:absolute;left:{x}px;top:{y}px;width:52px;height:46px;border-radius:8px;background:{RED if hot else "#183049"};{"box-shadow:0 0 30px " + RED if hot else ""};opacity:0"></div>'
        js += [st(f"#{sid}_s{i}", "opacity:0,scale:.3", 0), tw(f"#{sid}_s{i}", "opacity:1,scale:1", 0.2 + (i % 10) * 0.03 + r * 0.05, 0.3)]
    html += txt(f"{sid}_n", "2%", 340, 380, 190, RED, 900, 500, extra=f"text-shadow:0 0 60px {RED}")
    html += txt(f"{sid}_m", "of the universe's<br>current age", 340, 610, 40, TXT, 600, 500)
    js += [pop(f"#{sid}_n", 1.2, 0.6, 1.8, "expo.out"), rise(f"#{sid}_m", 1.6), tw(f"#{sid}_s0", "scale:1.2", 1.4, 0.6, "sine.inOut"), tw(f"#{sid}_s1", "scale:1.2", 1.5, 0.6, "sine.inOut")]
    return html, J(*js)


def atomforge(sid, d, **p):
    html = box(f"{sid}_l", 180, 260, 700, 470, "#ffffff", "rgba(255,255,255,.04)") + box(f"{sid}_r", 1040, 260, 700, 470, GOLD, "rgba(255,209,102,.05)")
    html += txt(f"{sid}_lt", "THE BIG BANG MADE", 530, 290, 40, TXT, 800, 680) + txt(f"{sid}_rt", "STARS MADE", 1390, 290, 40, GOLD, 800, 680)
    for i, (sym, c, x) in enumerate([("H", "#cfe6ff", 400), ("He", "#ffe0f0", 660)]):
        html += dotdiv(f"{sid}_a{i}", x, 520, 80, f"radial-gradient(circle at 35% 30%,#fff,{c} 70%)", f"box-shadow:0 0 40px {c}") + f'<div class="lbl" id="{sid}_as{i}" style="left:{x - 80}px;top:478px;width:160px;text-align:center;font-size:64px;font-weight:900;color:#1a2a3a;opacity:0">{sym}</div>'
    html += glowdiv(f"{sid}_sg", 1390, 520, 230, "255,190,80", .55) + dotdiv(f"{sid}_o", 1390, 520, 96, f"radial-gradient(circle at 35% 30%,#fff,{RED} 70%)", f"box-shadow:0 0 70px {RED}")
    html += f'<div class="lbl" id="{sid}_os" style="left:1310px;top:470px;width:160px;text-align:center;font-size:84px;font-weight:900;color:#fff;opacity:0">O</div>'
    html += txt(f"{sid}_x", "NOT HERE", 530, 650, 40, RED, 900, 600) + txt(f"{sid}_y", "OXYGEN", 1390, 650, 44, GOLD, 900, 600)
    js = [pop(f"#{sid}_l", 0.1, 0.5, 0.8), pop(f"#{sid}_r", 0.3, 0.5, 0.8), rise(f"#{sid}_lt", 0.4), rise(f"#{sid}_rt", 0.6),
          pop(f"#{sid}_a0", 0.6), pop(f"#{sid}_as0", 0.7), pop(f"#{sid}_a1", 0.9), pop(f"#{sid}_as1", 1.0),
          st(f"#{sid}_sg", "opacity:0,scale:.3", 0), tw(f"#{sid}_sg", "opacity:1,scale:1.2", d * 0.35, 1.0), pop(f"#{sid}_o", d * 0.4, 0.7, 0.2, "back.out(2.4)"), pop(f"#{sid}_os", d * 0.45),
          rise(f"#{sid}_x", d * 0.25), rise(f"#{sid}_y", d * 0.5), tw(f"#{sid}_o", "rotation:360", d * 0.4, d * 0.6, "none")]
    return html, J(*js)


def countbars(sid, d, **p):
    html = (f'<div class="bar" style="left:640px;top:330px;width:1000px;height:110px"><div class="fill" id="{sid}_a" style="width:100%;background:{DIM};transform-origin:0 50%"></div></div>'
            f'<div class="bar" style="left:640px;top:560px;width:1000px;height:110px"><div class="fill" id="{sid}_b" style="width:100%;background:linear-gradient(90deg,{AMBER},{RED});transform-origin:0 50%"></div></div>')
    html += txt(f"{sid}_la", "PREDICTED", 380, 355, 52, DIM, 900, 460) + txt(f"{sid}_lb", "OBSERVED", 380, 585, 52, AMBER, 900, 460)
    html += txt(f"{sid}_x", "SEVERAL TIMES MORE", 960, 760, 70, RED, 900, 1400, extra=f"text-shadow:0 0 40px {RED}")
    h, j = label(f"{sid}_l", "BRIGHT GALAXIES IN THE FIRST FEW HUNDRED MILLION YEARS", 960, 170, 46, TXT, 0.1)
    vals = ["×1", "×2", "×3", "×4", "×5+"]
    hs, js_ = seq(sid, vals, d * 0.35, d * 0.4, f"left:1660px;top:575px;width:240px;text-align:left;font-size:70px;color:{RED}")
    js = [rise(f"#{sid}_la", 0.3), rise(f"#{sid}_lb", 0.5), st(f"#{sid}_a", "scaleX:0", 0), tw(f"#{sid}_a", "scaleX:.18", 0.5, 0.9), st(f"#{sid}_b", "scaleX:0", 0), tw(f"#{sid}_b", "scaleX:.95", d * 0.35, d * 0.4, "power2.inOut"),
          pop(f"#{sid}_x", d * 0.78, 0.5, 1.5, "expo.out")]
    return html + h + hs, J(*js, j, js_)


def headline_wrong(sid, d, **p):
    html = clipping(f"{sid}_c", "BIG BANG<br>BROKEN?", "telescope finds 'impossible' galaxies", 960, 470, 760, -4)
    html += f'<div class="stamp" id="{sid}_s" style="right:auto;bottom:auto;left:820px;top:540px;color:{RED};border-color:{RED};font-size:84px">WRONG QUESTION</div>'
    html += f'<div class="ring" id="{sid}_r" style="left:1160px;top:400px;width:400px;height:400px;border-color:{RED}"></div>'
    js = [st(f"#{sid}_c", "opacity:0,scale:.1,rotation:-600", 0), tw(f"#{sid}_c", "opacity:1,scale:1,rotation:-4", 0, 1.0, "power3.out"), tw(f"#{sid}_c", "scale:1.06", 1.0, d, "sine.inOut"),
          st(f"#{sid}_s", "opacity:0,scale:3,rotation:-16", 0), tw(f"#{sid}_s", "opacity:1,scale:1,rotation:-9", d * 0.5, 0.2, "power4.in"),
          st(f"#{sid}_r", "opacity:0", 0), st(f"#{sid}_r", "scale:.4,opacity:.9", d * 0.5 + 0.2), tw(f"#{sid}_r", "scale:3,opacity:0", d * 0.5 + 0.2, 1.2)]
    return html, J(*js)


PILLARS = [("SPACE IS<br>EXPANDING", CYAN), ("A HOT, DENSE<br>BEGINNING", AMBER), ("THE LEFTOVER<br>GLOW", PINK), ("HYDROGEN &<br>HELIUM AMOUNTS", TEAL)]


def pillars(sid, d, upto=4, verdict=False, **p):
    html, js = "", []
    html += f'<div style="position:absolute;left:250px;top:250px;width:1420px;height:40px;background:#c9d4e0;border-radius:8px;opacity:.9"></div><div style="position:absolute;left:220px;top:780px;width:1480px;height:44px;background:#8fa7bd;border-radius:8px"></div>'
    html += txt(f"{sid}_roof", "THE BIG BANG MODEL", 960, 165, 54, "#fff", 900, 1400)
    for i, (t, c) in enumerate(PILLARS):
        x = 330 + i * 360
        lit = i < upto
        tt = 0.3 + i * (d * 0.6) / 4
        html += f'<div id="{sid}_p{i}" style="position:absolute;left:{x}px;top:290px;width:180px;height:490px;border-radius:10px;background:linear-gradient(90deg,#2a3f55,#5c7a96 45%,#2a3f55);box-shadow:0 0 0 rgba(0,0,0,0)"></div>'
        html += f'<div class="lbl" id="{sid}_t{i}" style="left:{x - 80}px;top:470px;width:340px;text-align:center;font-size:34px;font-weight:900;color:{c};line-height:1.15;opacity:0;text-shadow:0 0 18px #000,0 0 6px #000">{t}</div>'
        if lit:
            js += [tw(f"#{sid}_p{i}", f"boxShadow:'0 0 60px {c}',background:'linear-gradient(90deg,#2a3f55,{c} 45%,#2a3f55)'", tt, 0.6), rise(f"#{sid}_t{i}", tt + 0.1, 30)]
        else:
            js.append(st(f"#{sid}_t{i}", "opacity:.5", 0))
        if verdict:
            html += f'<div class="lbl" id="{sid}_v{i}" style="left:{x - 30}px;top:640px;width:240px;text-align:center;font-size:80px;color:{TEAL};opacity:0">✓</div>'
            js.append(pop(f"#{sid}_v{i}", d * 0.45 + i * 0.25))
    if verdict:
        h, j = label(f"{sid}_l", "WEBB TOUCHED NONE OF THEM", 960, 50, 58, TEAL, d * 0.6)
        html += h; js.append(j)
    js.append(rise(f"#{sid}_roof", 0.1, 30))
    return html, J(*js)


def assembly(sid, d, **p):
    rnd = random.Random(34)
    html = txt(f"{sid}_a", "NOT: how the universe began", 960, 150, 52, DIM, 700, 1400) + f'<div id="{sid}_x" style="position:absolute;left:600px;top:184px;width:720px;height:6px;background:{RED};transform-origin:0 50%"></div>'
    html += txt(f"{sid}_b", "BUT: HOW GALAXIES GET BUILT", 960, 250, 72, GOLD, 900, 1600)
    js = [rise(f"#{sid}_a", 0.1), st(f"#{sid}_x", "scaleX:0", 0), tw(f"#{sid}_x", "scaleX:1", 0.8, 0.4), rise(f"#{sid}_b", 1.2)]
    for i in range(14):
        a = i / 14 * 6.283; R = rnd.randint(260, 420)
        x, y = 960 + math.cos(a) * R * 1.4, 620 + math.sin(a) * R * .55
        c = rnd.choice([CYAN, VIOLET, PINK, GOLD])
        html += dotdiv(f"{sid}_g{i}", x, y, rnd.randint(14, 26), f"radial-gradient(circle,#fff,{c} 65%)", f"box-shadow:0 0 24px {c}")
        js.append(tw(f"#{sid}_g{i}", f"x:{960 - x:.0f},y:{620 - y:.0f},scale:.4", 1.4 + rnd.uniform(0, 1.2), d * 0.5, "power2.in"))
    html += glowdiv(f"{sid}_c", 960, 620, 230, "255,214,140", .9)
    js += [st(f"#{sid}_c", "opacity:0,scale:.2", 0), tw(f"#{sid}_c", "opacity:1,scale:1", 1.4 + d * 0.5, 0.8, "back.out(2)")]
    return html, J(*js)


def gauge(sid, d, pct=50, **p):
    R, cx, cy = 360, 960, 700
    arc = math.pi * R
    html = (f'<svg class="abs" width="1920" height="1080"><path d="M{cx - R},{cy} A{R},{R} 0 0 1 {cx + R},{cy}" fill="none" stroke="#183049" stroke-width="56"/>'
            f'<path id="{sid}_a" d="M{cx - R},{cy} A{R},{R} 0 0 1 {cx + R},{cy}" fill="none" stroke="url(#{sid}_gr)" stroke-width="56" stroke-dasharray="{arc:.0f}" stroke-dashoffset="{arc:.0f}"/>'
            f'<defs><linearGradient id="{sid}_gr"><stop offset="0" stop-color="{TEAL}"/><stop offset=".5" stop-color="{AMBER}"/><stop offset="1" stop-color="{RED}"/></linearGradient></defs>'
            f'<line x1="{cx - R * math.cos(math.radians(36)):.0f}" y1="{cy - R * math.sin(math.radians(36)):.0f}" x2="{cx - (R + 70) * math.cos(math.radians(36)):.0f}" y2="{cy - (R + 70) * math.sin(math.radians(36)):.0f}" stroke="{DIM}" stroke-width="5"/>'
            f'<g id="{sid}_n" style="transform-origin:{cx}px {cy}px"><line x1="{cx}" y1="{cy}" x2="{cx - R + 40}" y2="{cy}" stroke="#fff" stroke-width="12" stroke-linecap="round"/></g><circle cx="{cx}" cy="{cy}" r="26" fill="#fff"/></svg>')
    html += txt(f"{sid}_t", "GAS TURNED INTO STARS", 960, 130, 56, TXT, 900, 1400)
    html += txt(f"{sid}_v", "≈ 50%", 960, 470, 130, AMBER, 900, 800, extra=f"text-shadow:0 0 50px {AMBER}")
    html += txt(f"{sid}_k", "later galaxies", cx - R - 170, cy - R * .62 - 60, 32, DIM, 700, 300)
    html += txt(f"{sid}_m", "2–3× MORE EFFICIENT", 960, 770, 62, RED, 900, 1400)
    js = [rise(f"#{sid}_t", 0.1), tw(f"#{sid}_a", f"strokeDashoffset:{arc * (1 - pct / 100):.0f}", 0.5, d * 0.45, "power2.inOut"),
          tw(f"#{sid}_n", f"rotation:{180 * pct / 100:.0f}", 0.5, d * 0.45, "power2.inOut"), rise(f"#{sid}_k", 0.6), pop(f"#{sid}_v", 0.5 + d * 0.45, 0.5, 1.6, "expo.out"), rise(f"#{sid}_m", d * 0.7)]
    return html, J(*js)


SUSPECT_ICONS = {
    1: lambda sid, c: f'<svg width="260" height="220"><rect x="20" y="120" width="220" height="44" rx="6" fill="none" stroke="{c}" stroke-width="7"/>' + "".join(f'<line x1="{36 + k * 22}" y1="120" x2="{36 + k * 22}" y2="{150 if k % 2 else 140}" stroke="{c}" stroke-width="5"/>' for k in range(10)) + f'<circle cx="130" cy="70" r="38" fill="none" stroke="{c}" stroke-width="7"/><text x="130" y="86" fill="{c}" font-family="Segoe UI" font-size="46" font-weight="900" text-anchor="middle">?</text></svg>',
    2: lambda sid, c: f'<svg width="260" height="220"><circle cx="90" cy="110" r="70" fill="{c}" opacity=".9"/><circle cx="190" cy="140" r="30" fill="{GOLD}"/><circle cx="215" cy="70" r="18" fill="{GOLD}"/></svg>',
    3: lambda sid, c: f'<svg width="260" height="220"><path d="M90,30 h80 v40 l40,120 a10,10 0 0 1 -10,14 h-140 a10,10 0 0 1 -10,-14 l40,-120z" fill="none" stroke="{c}" stroke-width="8"/><path d="M60,150 h140 l12,40 h-164z" fill="{c}" opacity=".7"/></svg>',
    4: lambda sid, c: f'<svg width="260" height="220"><ellipse cx="130" cy="110" rx="110" ry="36" fill="none" stroke="{c}" stroke-width="6"/><ellipse cx="130" cy="110" rx="110" ry="36" fill="none" stroke="{c}" stroke-width="6" transform="rotate(60 130 110)"/><ellipse cx="130" cy="110" rx="110" ry="36" fill="none" stroke="{c}" stroke-width="6" transform="rotate(-60 130 110)"/><circle cx="130" cy="110" r="20" fill="{c}"/></svg>',
}
SUSPECTS = {1: ("THE MEASUREMENTS", "maybe they're not that massive", CYAN), 2: ("THE STARS THEMSELVES", "a crowd of giants?", GOLD),
            3: ("A MISSING INGREDIENT", "collapse with no brakes", PINK), 4: ("NEW PHYSICS", "the wildest option", VIOLET)}


def suspect(sid, d, n=1, **p):
    t, s, c = SUSPECTS[n]
    html = (f'<div id="{sid}_cd" style="position:absolute;left:460px;top:170px;width:1000px;height:600px;border-radius:24px;background:linear-gradient(160deg,#16314c,#0b1a2b);border:4px solid {c};box-shadow:0 30px 90px rgba(0,0,0,.7),0 0 60px {c}44;opacity:0">'
            f'<div style="position:absolute;left:0;top:0;width:100%;height:90px;background:{c}22;border-bottom:3px solid {c}55;border-radius:20px 20px 0 0"></div>'
            f'<div class="lbl" style="left:40px;top:18px;font-size:46px;font-weight:900;color:{c};letter-spacing:6px">SUSPECT #{n}</div>'
            f'<div class="lbl" style="right:40px;left:auto;top:26px;font-size:30px;color:{DIM};letter-spacing:4px">CASE: IMPOSSIBLE GALAXIES</div>'
            f'<div id="{sid}_ic" style="position:absolute;left:60px;top:150px;width:300px;height:300px;border-radius:16px;background:#071320;border:3px solid #24425e;display:flex;align-items:center;justify-content:center">{SUSPECT_ICONS[n](sid, c)}</div>'
            f'<div class="lbl" style="left:400px;top:190px;width:560px;font-size:62px;font-weight:900;color:#fff;line-height:1.05">{t}</div>'
            f'<div class="lbl" style="left:400px;top:360px;width:560px;font-size:38px;color:{DIM}">{s}</div>'
            + "".join(f'<div style="position:absolute;left:400px;top:{450 + k * 30}px;width:{480 - k * 70}px;height:12px;border-radius:6px;background:#22405c"></div>' for k in range(3)) + '</div>')
    html += f'<div class="sweep" id="{sid}_sw"></div>'
    js = [st(f"#{sid}_cd", "opacity:0,rotationY:-70,x:-300", 0), tw(f"#{sid}_cd", "opacity:1,rotationY:0,x:0", 0.05, 0.8, "power3.out"), tw(f"#{sid}_cd", "rotationY:6,scale:1.04", 0.85, d, "sine.inOut"),
          st(f"#{sid}_ic", "scale:.6", 0), tw(f"#{sid}_ic", "scale:1", 0.5, 0.6, "back.out(2)"), st(f"#{sid}_sw", "x:0", 0), tw(f"#{sid}_sw", "x:2800", 0.9, 1.0, "power1.inOut")]
    return html, J(*js)


def verdict(sid, d, n=2, stamps=(("PLAUSIBLE", AMBER), ("NOT PROVEN", RED)), **p):
    t, s, c = SUSPECTS[n]
    html = (f'<div id="{sid}_cd" style="position:absolute;left:510px;top:200px;width:900px;height:520px;border-radius:24px;background:linear-gradient(160deg,#16314c,#0b1a2b);border:4px solid {c};opacity:0">'
            f'<div class="lbl" style="left:0;top:40px;width:892px;text-align:center;font-size:40px;font-weight:900;color:{c};letter-spacing:6px">SUSPECT #{n}</div>'
            f'<div class="lbl" style="left:0;top:110px;width:892px;text-align:center;font-size:62px;font-weight:900;color:#fff">{t}</div></div>')
    js = [st(f"#{sid}_cd", "opacity:0,y:60", 0), tw(f"#{sid}_cd", "opacity:1,y:0", 0, 0.5), tw(f"#{sid}_cd", "scale:1.04", 0.5, d, "sine.inOut")]
    for i, (w, col) in enumerate(stamps):
        tt = 0.7 + i * max(0.9, d * 0.32)
        html += f'<div class="stamp" id="{sid}_s{i}" style="right:auto;bottom:auto;left:{560 + i * 330}px;top:{450 + i * 70}px;color:{col};border-color:{col};font-size:78px">{w}</div>'
        js += [st(f"#{sid}_s{i}", "opacity:0,scale:3,rotation:-16", 0), tw(f"#{sid}_s{i}", f"opacity:1,scale:1,rotation:{-9 + i * 5}", tt, 0.18, "power4.in"),
               tw(f"#{sid}_cd", "y:8", tt + 0.18, 0.05, "none"), tw(f"#{sid}_cd", "y:0", tt + 0.23, 0.12, "none")]
    return html, J(*js)


def suspects_title(sid, d, **p):
    html, js = "", []
    for i in range(4):
        c = SUSPECTS[i + 1][2]; x = 300 + i * 440
        html += f'<div id="{sid}_c{i}" style="position:absolute;left:{x - 170}px;top:330px;width:340px;height:420px;border-radius:22px;background:linear-gradient(160deg,#16314c,#0b1a2b);border:4px solid {c};opacity:0">'
        html += f'<div class="lbl" style="left:0;top:60px;width:332px;text-align:center;font-size:200px;font-weight:900;color:{c};opacity:.85">?</div><div class="lbl" style="left:0;top:330px;width:332px;text-align:center;font-size:36px;font-weight:900;color:{c}">#{i + 1}</div></div>'
        js += [st(f"#{sid}_c{i}", "opacity:0,y:-500,rotation:" + str(-20 + i * 12), 0), tw(f"#{sid}_c{i}", "opacity:1,y:0,rotation:" + str(-4 + i * 3), 0.3 + i * 0.35, 0.7, "bounce.out")]
    h, j = label(f"{sid}_l", "THE SUSPECTS", 960, 140, 110, TXT, 0.1, 900)
    return html + h, J(*js, j)


def weigh(sid, d, **p):
    html = f'<svg class="abs" width="1920" height="1080"><rect x="935" y="330" width="50" height="400" fill="#c9d4e0"/><rect x="790" y="730" width="340" height="30" rx="8" fill="#8fa7bd"/>' \
           f'<g id="{sid}_b" style="transform-origin:960px 330px"><rect x="390" y="322" width="1140" height="16" rx="8" fill="{GOLD}"/>' \
           f'<line x1="440" y1="338" x2="440" y2="480" stroke="#c9d4e0" stroke-width="5"/><ellipse cx="440" cy="490" rx="150" ry="22" fill="{CYAN}"/>' \
           f'<line x1="1480" y1="338" x2="1480" y2="480" stroke="#c9d4e0" stroke-width="5"/><ellipse cx="1480" cy="490" rx="150" ry="22" fill="{AMBER}"/></g></svg>'
    html += f'<div id="{sid}_lp" style="position:absolute;left:340px;top:330px;width:200px;height:140px">'
    for k in range(5):
        html += dotdiv(f"{sid}_s{k}", 30 + k * 36, 100 - (k % 2) * 30, 15, f"radial-gradient(circle,#fff,{GOLD} 70%)", f"box-shadow:0 0 16px {GOLD}")
    html += '</div>'
    html += f'<div id="{sid}_rp" style="position:absolute;left:1380px;top:330px;width:200px;height:140px">' + dotdiv(f"{sid}_bh", 100, 90, 44, "radial-gradient(circle,#000 45%,#ff7a3d 60%,rgba(255,122,61,0) 72%)", "box-shadow:0 0 60px #ff7a3d") + '</div>'
    html += txt(f"{sid}_a", "STARLIGHT", 440, 600, 40, CYAN, 900, 400) + txt(f"{sid}_c", "EXTRA LIGHT?", 1480, 640, 40, AMBER, 900, 500)
    h, j = label(f"{sid}_l", "WE WEIGH A GALAXY BY ITS LIGHT", 960, 130, 58, TXT, 0.1)
    h2, j2 = label(f"{sid}_m", "more light → more stars counted → looks heavier", 960, 770, 44, GOLD, d * 0.62, 600, "center", 1600)
    js = [st(f"#{sid}_b", "rotation:0", 0), tw(f"#{sid}_b", "rotation:-7", 0.4, 1.0, "power2.inOut"), rise(f"#{sid}_a", 0.5), pop(f"#{sid}_rp", d * 0.4, 0.6, 0.2), rise(f"#{sid}_c", d * 0.4 + 0.2),
          tw(f"#{sid}_b", "rotation:9", d * 0.42, 1.4, "elastic.out(1,.5)")] + [pop(f"#{sid}_s{k}", 0.3 + k * 0.12, 0.4) for k in range(5)]
    js.append(tw(f"#{sid}_lp", "y:-50", 0.4, 1.0, "power2.inOut")); js.append(tw(f"#{sid}_lp", "y:-70", d * 0.42, 1.4, "elastic.out(1,.5)"))
    js.append(tw(f"#{sid}_rp", "y:50", 0.4, 1.0, "power2.inOut")); js.append(tw(f"#{sid}_rp", "y:75", d * 0.42, 1.4, "elastic.out(1,.5)"))
    return html + h + h2, J(*js, j, j2)


def massbars(sid, d, **p):
    html, js = "", []
    today = [0.95, 0.7, 0.45, 0.25, 0.12, 0.05]
    early = [0.25, 0.3, 0.45, 0.6, 0.8, 0.95]
    for side, (vals, X, t, c) in enumerate([(today, 230, "STARS TODAY", CYAN), (early, 1030, "EARLY UNIVERSE?", AMBER)]):
        html += txt(f"{sid}_t{side}", t, X + 330, 180, 50, c, 900, 700)
        for k, v in enumerate(vals):
            x = X + k * 110
            html += f'<div id="{sid}_b{side}{k}" style="position:absolute;left:{x}px;top:{760 - 440 * v:.0f}px;width:80px;height:{440 * v:.0f}px;border-radius:10px 10px 0 0;background:linear-gradient(0deg,{c}55,{c});transform-origin:50% 100%"></div>'
            js += [st(f"#{sid}_b{side}{k}", "scaleY:0", 0), tw(f"#{sid}_b{side}{k}", "scaleY:1", 0.4 + side * d * 0.35 + k * 0.08, 0.6, "back.out(1.5)")]
        html += txt(f"{sid}_x{side}", "small stars → giant stars", X + 330, 785, 32, DIM, 600, 700)
        js += [rise(f"#{sid}_t{side}", 0.2 + side * d * 0.35), rise(f"#{sid}_x{side}", 0.4 + side * d * 0.35)]
    h2, j2 = label(f"{sid}_m", "TOP-HEAVY: SHINES BRIGHTER FOR ITS WEIGHT", 960, 90, 46, GOLD, d * 0.7)
    return html + h2, J(*js, j2)


def starburst(sid, d, **p):
    hp, jp = particles(sid, 220, "spiral", 960, 540, 0.0, d * 0.8, (PINK, "#ffd0e8", CYAN, "#ffffff"), 40, 760, (4, 10), seed=42)
    html = hp + glowdiv(f"{sid}_g", 960, 540, 320, "255,170,220", .9)
    js = [jp, st(f"#{sid}_g", "opacity:0,scale:.1", 0), tw(f"#{sid}_g", "opacity:1,scale:1.3", d * 0.55, 0.9, "expo.out")]
    for k in range(12):
        a = k / 12 * 6.283
        html += dotdiv(f"{sid}_s{k}", 960 + math.cos(a) * 110, 540 + math.sin(a) * 90, 10, "#fff", f"box-shadow:0 0 30px 10px {PINK}")
        js += [st(f"#{sid}_s{k}", "opacity:0,scale:0", 0), tw(f"#{sid}_s{k}", "opacity:1,scale:1.5", d * 0.58 + k * 0.05, 0.4, "back.out(3)")]
    h, j = label(f"{sid}_l", "COLLAPSE FASTER THAN STARS CAN DIE", 960, 110, 56, TXT, 0.2)
    h2, j2 = label(f"{sid}_m", "A STARBURST WITH NO BRAKES", 960, 780, 60, PINK, d * 0.62, 900)
    return html + h + h2, J(*js, j, j2)


def feedback(sid, d, **p):
    html, js = "", []
    html += '<div style="position:absolute;left:958px;top:180px;width:4px;height:640px;background:#2b4a6a"></div>'
    for side, (cx, t, c) in enumerate([(480, "NORMAL: FEEDBACK", AMBER), (1440, "FEEDBACK-FREE", PINK)]):
        html += txt(f"{sid}_t{side}", t, cx, 150, 48, c, 900, 900)
        hp, jp = particles(f"{sid}_i{side}", 80, "in", cx, 520, 0.2, d * 0.45, (c, "#ffffff"), 30, 330, (4, 9), seed=60 + side)
        html += hp; js += [jp, rise(f"#{sid}_t{side}", 0.1)]
        if side == 0:
            ho, jo = particles(f"{sid}_o", 90, "out", cx, 520, d * 0.52, d * 0.45, (AMBER, RED, "#fff"), 20, 420, (4, 10), seed=70)
            html += ho + glowdiv(f"{sid}_x", cx, 520, 200, "255,140,60", .9) + txt(f"{sid}_b", "BOOM: gas blown away", cx, 760, 40, AMBER, 700, 800)
            js += [jo, st(f"#{sid}_x", "opacity:0,scale:.2", 0), tw(f"#{sid}_x", "opacity:1,scale:1.6", d * 0.5, 0.25, "power4.out"), tw(f"#{sid}_x", "opacity:0", d * 0.5 + 0.3, 0.9), rise(f"#{sid}_b", d * 0.55)]
        else:
            html += glowdiv(f"{sid}_y", cx, 520, 230, "255,170,220", .95) + txt(f"{sid}_c", "stars keep forming", cx, 760, 40, PINK, 700, 800)
            js += [st(f"#{sid}_y", "opacity:0,scale:.2", 0), tw(f"#{sid}_y", "opacity:1,scale:1.2", d * 0.55, 1.0, "expo.out"), rise(f"#{sid}_c", d * 0.6)]
    return html, J(*js)


def lineup(sid, d, **p):
    html, js = "", []
    for i in range(4):
        t, s, c = SUSPECTS[i + 1]; x = 270 + i * 460
        html += f'<div id="{sid}_c{i}" style="position:absolute;left:{x - 200}px;top:250px;width:400px;height:420px;border-radius:22px;background:linear-gradient(160deg,#16314c,#0b1a2b);border:4px solid {c};opacity:0">'
        html += f'<div class="lbl" style="left:0;top:40px;width:392px;text-align:center;font-size:34px;font-weight:900;color:{c}">#{i + 1}</div><div class="lbl" style="left:20px;top:110px;width:352px;text-align:center;font-size:44px;font-weight:900;color:#fff;line-height:1.08">{t}</div></div>'
        html += f'<div class="stamp" id="{sid}_s{i}" style="right:auto;bottom:auto;left:{x - 190}px;top:540px;color:{RED};border-color:{RED};font-size:40px;border-width:7px;padding:0 14px">NOT CONVICTED</div>'
        js += [rise(f"#{sid}_c{i}", 0.1 + i * 0.2, 60), st(f"#{sid}_s{i}", "opacity:0,scale:3", 0), tw(f"#{sid}_s{i}", "opacity:1,scale:1,rotation:-8", d * 0.3 + i * 0.3, 0.18, "power4.in")]
    h, j = label(f"{sid}_l", "SEVERAL SUSPECTS. NONE CONVICTED.", 960, 120, 60, TXT, 0.2)
    h2, j2 = label(f"{sid}_m", "…maybe all partly guilty", 960, 760, 58, GOLD, d * 0.72)
    return html + h + h2, J(*js, j, j2)


def conference(sid, d, **p):
    rnd = random.Random(47)
    html = (f'<div id="{sid}_sc" style="position:absolute;left:360px;top:110px;width:1200px;height:520px;border-radius:14px;background:linear-gradient(160deg,#0f2742,#081626);border:6px solid #33536f;box-shadow:0 0 120px rgba(79,195,247,.25);opacity:0">'
            f'<div class="lbl" style="left:0;top:50px;width:1188px;text-align:center;font-size:34px;color:{DIM};letter-spacing:8px">APRIL 2025 · MAJOR PHYSICS MEETING · SESSION</div>'
            f'<div class="lbl" id="{sid}_tt" style="left:40px;top:150px;width:1108px;text-align:center;font-size:96px;font-weight:900;color:#fff;line-height:1.08">Does JWST break cosmology<span id="{sid}_q" style="color:{AMBER};display:inline-block">?</span></div></div>')
    html += f'<div style="position:absolute;left:1500px;top:560px;width:150px;height:200px;background:linear-gradient(#3a536b,#1d2c3b);border-radius:10px 10px 0 0"></div>'
    heads = "".join(f'<div class="dot" style="left:{x}px;top:{800 + rnd.randint(-10, 30)}px;width:{rnd.randint(70, 90)}px;height:{rnd.randint(80, 100)}px;background:#0a121c;border-radius:50% 50% 30% 30%"></div>' for x in range(-20, 1960, 82))
    html += f'<div id="{sid}_au" class="abs" style="width:1920px;height:1080px">{heads}</div>'
    html += f'<div class="glow" id="{sid}_spot" style="left:260px;top:-200px;width:1400px;height:1100px;background:radial-gradient(ellipse at 50% 30%,rgba(255,240,200,.18),rgba(255,240,200,0) 60%)"></div>'
    js = [st(f"#{sid}_sc", "opacity:0,scale:.92", 0), tw(f"#{sid}_sc", "opacity:1,scale:1", 0.1, 0.8, "power2.out"), st(f"#{sid}_au", "y:120", 0), tw(f"#{sid}_au", "y:0", 0, 1.2, "power2.out"),
          st(f"#{sid}_q", "scale:1", 0), tw(f"#{sid}_q", "scale:1.5,rotation:12", d * 0.7, 0.5, "back.out(3)"), tw(f"#{sid}_spot", "opacity:.5", 0, d, "sine.inOut")]
    return html, J(*js)


def qmark(sid, d, **p):
    html = txt(f"{sid}_q", "?", 960, 60, 720, AMBER, 900, 900, extra=f"text-shadow:0 0 120px {AMBER},0 0 30px {AMBER}")
    html += txt(f"{sid}_l", "REAL SCIENTISTS DO NOT AGREE", 960, 120, 56, TXT, 900, 1500)
    js = [st(f"#{sid}_q", "opacity:0,scale:3,rotation:-30", 0), tw(f"#{sid}_q", "opacity:1,scale:1,rotation:0", 0, 0.7, "expo.out"), tw(f"#{sid}_q", "rotation:8,scale:1.05", 0.7, d, "sine.inOut"),
          rise(f"#{sid}_l", 0.9)]
    return html, J(*js)


def pile(sid, d, **p):
    items = ["TOO MANY BRIGHT GALAXIES", "TOO MUCH OXYGEN, TOO SOON", "STARS TOO EFFICIENT", "LITTLE RED DOTS", "BLACK HOLES TOO BIG", "…"]
    html, js = "", []
    for i, t in enumerate(items):
        y = 760 - i * 100; w = 760 - i * 40
        c = [CYAN, TEAL, GOLD, RED, VIOLET, DIM][i]
        html += f'<div id="{sid}_k{i}" style="position:absolute;left:{960 - w / 2}px;top:{y}px;width:{w}px;height:86px;border-radius:12px;background:#10263a;border:4px solid {c};opacity:0"><div class="lbl" style="left:0;top:16px;width:{w - 8}px;text-align:center;font-size:40px;font-weight:900;color:{c}">{t}</div></div>'
        tt = 0.3 + i * (d * 0.6) / len(items)
        js += [st(f"#{sid}_k{i}", "opacity:0,y:-600", 0), tw(f"#{sid}_k{i}", "opacity:1,y:0", tt, 0.55, "bounce.out")]
    html = f'<div id="{sid}_st" class="abs" style="width:1920px;height:1080px;transform-origin:960px 860px">{html}</div>'
    js += [tw(f"#{sid}_st", "rotation:-2.5", d * 0.65, 0.5, "sine.inOut"), tw(f"#{sid}_st", "rotation:2", d * 0.65 + 0.5, 0.6, "sine.inOut"), tw(f"#{sid}_st", "rotation:-1", d * 0.65 + 1.1, 0.7, "sine.inOut")]
    h, j = label(f"{sid}_l", "THE PILE OF SURPRISES", 960, 60, 54, TXT, 0.1)
    return html + h, J(*js, j)


def recipefail(sid, d, **p):
    steps = ["1. Gravity", "2. Gas falls in", "3. Stars switch on", "4. Gas → stars, slowly", "5. Galaxies merge"]
    html = '<div class="paperwrap" id="' + sid + '_pw"><div class="paper" style="width:900px;height:640px;left:-450px;top:-330px"><div class="mast" style="font-size:44px">THE RECIPE</div><div class="rule"></div>'
    html += "".join(f'<div style="position:absolute;left:80px;top:{150 + i * 90}px;font-size:48px;font-family:Georgia,serif">{s}</div>' for i, s in enumerate(steps))
    html += f'<svg style="position:absolute;left:40px;top:395px" width="680" height="120"><ellipse id="{sid}_c" cx="330" cy="58" rx="320" ry="50" fill="none" stroke="{RED}" stroke-width="8" stroke-dasharray="2100" stroke-dashoffset="2100"/></svg></div></div>'
    h, j = label(f"{sid}_l", "FIND THE EXACT PLACE IT FAILS", 960, 60, 56, TXT, 0.2)
    h2, j2 = label(f"{sid}_m", "→ that's how<br>science moves forward", 1670, 520, 40, TEAL, d * 0.6, 700, "center", 480)
    js = [st(f"#{sid}_pw", "opacity:0,scale:.85,rotation:-4", 0), tw(f"#{sid}_pw", "opacity:1,scale:1,rotation:-1.5", 0, 0.7, "power3.out"), tw(f"#{sid}_pw", "scale:1.05", 0.7, d, "sine.inOut"),
          tw(f"#{sid}_c", "strokeDashoffset:0", d * 0.3, 0.9, "power2.inOut")]
    return html + h + h2, J(*js, j, j2)


def reddots_many(sid, d, **p):
    rnd = random.Random(51)
    html, js = "", []
    for i in range(170):
        x, y = rnd.randint(60, 1860), rnd.randint(60, 860)
        s = rnd.choice([6, 7, 8, 10, 12])
        html += f'<div class="dot" id="{sid}_d{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:radial-gradient(circle,#ffd0c0,#ff2a1a 60%);box-shadow:0 0 {s + 6}px #ff3b2a;opacity:0"></div>'
        js += [st(f"#{sid}_d{i}", "opacity:0,scale:0", 0), tw(f"#{sid}_d{i}", "opacity:1,scale:1", 0.2 + (d * 0.6) * (i / 170) ** 1.5, 0.25, "back.out(3)")]
    vals = ["1", "12", "40", "95", "160", "230", "300+"]
    h, j = seq(sid, vals, 0.2, d * 0.6, f"left:0;top:360px;width:1920px;text-align:center;font-size:180px;color:#fff;text-shadow:0 0 50px #ff3b2a")
    h2, j2 = label(f"{sid}_l", "“LITTLE RED DOTS”", 960, 600, 80, "#ff6b5a", d * 0.62, 900)
    return html + h + h2, J(*js, j, j2)


def impossible2(sid, d, **p):
    html = glowdiv(f"{sid}_g", 960, 470, 300, "255,60,40", .6) + dotdiv(f"{sid}_d", 960, 470, 70, "radial-gradient(circle,#ffe0d0,#ff2a1a 55%,#7a0a05)", "box-shadow:0 0 80px #ff3b2a")
    html += txt(f"{sid}_l", "MONSTER GALAXY?", 960, 120, 80, TXT, 900, 1400)
    html += f'<div class="stamp" id="{sid}_s" style="right:auto;bottom:auto;left:520px;top:640px;color:{AMBER};border-color:{AMBER};font-size:70px">IMPOSSIBLE #2</div>'
    js = [st(f"#{sid}_d", "scale:.2", 0), tw(f"#{sid}_d", "scale:2.2", 0.2, d * 0.5, "power2.inOut"), st(f"#{sid}_g", "scale:.3", 0), tw(f"#{sid}_g", "scale:1.6", 0.2, d * 0.5, "power2.inOut"),
          rise(f"#{sid}_l", 0.3), st(f"#{sid}_s", "opacity:0,scale:3", 0), tw(f"#{sid}_s", "opacity:1,scale:1,rotation:-7", d * 0.55, 0.18, "power4.in")]
    return html, J(*js)


def signature(sid, d, **p):
    W0, Y = 260, 650
    def path(f):
        return "M" + " L".join(f"{W0 + i * 3.5:.0f},{Y - f(i / 400):.1f}" for i in range(401))
    stars = path(lambda x: 120 + 40 * x - 30 * math.exp(-((x - .3) / .02) ** 2) - 25 * math.exp(-((x - .62) / .02) ** 2))
    bh = path(lambda x: 110 + 20 * x + 260 * math.exp(-((x - .55) / .035) ** 2) + 60 * math.exp(-((x - .55) / .12) ** 2))
    html = (f'<svg class="abs" width="1920" height="1080"><line x1="{W0}" y1="{Y}" x2="{W0 + 1400}" y2="{Y}" stroke="#35506b" stroke-width="3"/>'
            f'<path id="{sid}_a" d="{stars}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-dasharray="2400" stroke-dashoffset="2400" opacity=".9"/>'
            f'<path id="{sid}_b" d="{bh}" fill="none" stroke="#ff4a3a" stroke-width="7" stroke-dasharray="2600" stroke-dashoffset="2600" style="filter:drop-shadow(0 0 10px #ff4a3a)"/></svg>')
    html += txt(f"{sid}_la", "expected from stars", 560, 720, 40, GOLD, 700, 600) + txt(f"{sid}_lb", "what the light showed:<br>gas falling into a black hole", 1490, 300, 40, "#ff6b5a", 800, 640, extra="line-height:1.25")
    h, j = label(f"{sid}_l", "NOT STARS.", 560, 110, 72, TXT, d * 0.55, 900, "center", 700)
    js = [tw(f"#{sid}_a", "strokeDashoffset:0", 0.2, d * 0.35, "none"), rise(f"#{sid}_la", 0.6), tw(f"#{sid}_b", "strokeDashoffset:0", d * 0.35, d * 0.4, "none"), rise(f"#{sid}_lb", d * 0.5),
          tw(f"#{sid}_a", "opacity:.3", d * 0.6, 0.5)]
    return html + h, J(*js, j)


def cocoon(sid, d, **p):
    cx, cy = 960, 520
    html = glowdiv(f"{sid}_cg", cx, cy, 480, "200,40,30", .55)
    html += f'<div id="{sid}_disk" style="position:absolute;left:{cx - 330}px;top:{cy - 330}px;width:660px;height:660px;border-radius:50%;background:conic-gradient(from 0deg,#ffb24a,#ff4a2a,#ffd27a,#ff6a2a,#ffb24a);-webkit-mask-image:radial-gradient(circle,transparent 26%,#000 30%,#000 52%,transparent 70%);transform:scaleY(.32)"></div>'
    html += f'<div id="{sid}_dk" style="position:absolute;left:{cx - 330}px;top:{cy - 330}px;width:660px;height:660px"><div style="width:660px;height:660px;border-radius:50%;background:conic-gradient(from 90deg,rgba(255,255,255,.0),rgba(255,240,200,.55),rgba(255,255,255,0) 30%);-webkit-mask-image:radial-gradient(circle,transparent 26%,#000 30%,#000 52%,transparent 70%)"></div></div>'
    html += dotdiv(f"{sid}_bh", cx, cy, 90, "#000", "box-shadow:0 0 0 6px rgba(255,170,90,.6),0 0 60px rgba(255,120,60,.7)")
    hp, jp = particles(sid + "q", 110, "spiral", cx, cy, 0.0, d, ("#ff7a4a", "#ffb07a", "#ff3b2a"), 90, 520, (5, 11), seed=53)
    html += hp
    fog = "".join(f'<div class="glow" id="{sid}_f{k}" style="left:{cx - 420 + 300 * math.cos(k):.0f}px;top:{cy - 300 + 200 * math.sin(k):.0f}px;width:520px;height:420px;background:radial-gradient(circle,rgba(170,30,30,.45),rgba(170,30,30,0) 66%)"></div>' for k in range(7))
    html += fog
    html += txt(f"{sid}_l1", "BLACK HOLE", cx, 830 - 10, 40, "#fff", 900, 600) + txt(f"{sid}_l2", "THICK COCOON OF GAS", 1560, 230, 38, "#ff8a80", 900, 600) + txt(f"{sid}_l3", "GAS SPIRALLING IN", 360, 230, 38, GOLD, 900, 600)
    js = [jp, tw(f"#{sid}_dk", "rotation:720", 0, d, "none"), st(f"#{sid}_dk", "scaleY:.32", 0), rise(f"#{sid}_l1", 0.5), rise(f"#{sid}_l2", d * 0.4), rise(f"#{sid}_l3", d * 0.2),
          st(f"#{sid}_cg", "scale:.8", 0), tw(f"#{sid}_cg", "scale:1.15", 0, d, "sine.inOut")]
    js += [tw(f"#{sid}_f{k}", f"x:{60 * math.cos(k * 2):.0f},y:{40 * math.sin(k * 3):.0f}", 0, d, "sine.inOut") for k in range(7)]
    return html, J(*js)


def tension(sid, d, **p):
    html = (f'<div class="bar" style="left:300px;top:330px;width:1320px;height:80px"><div class="fill" id="{sid}_a" style="width:100%;background:{AMBER};transform-origin:0 50%"></div></div>'
            f'<div class="bar" style="left:300px;top:590px;width:1320px;height:80px"><div class="fill" id="{sid}_b" style="width:100%;background:{RED};transform-origin:0 50%"></div></div>')
    html += txt(f"{sid}_la", "TENSION 1: GALAXIES TOO MASSIVE", 960, 250, 46, AMBER, 900, 1400) + txt(f"{sid}_lb", "TENSION 2: BLACK HOLES TOO BIG, TOO EARLY", 960, 510, 46, RED, 900, 1500)
    js = [rise(f"#{sid}_la", 0.1), st(f"#{sid}_a", "scaleX:.9", 0), tw(f"#{sid}_a", "scaleX:.3", 0.6, d * 0.4, "power2.inOut"), rise(f"#{sid}_lb", d * 0.4),
          st(f"#{sid}_b", "scaleX:0", 0), tw(f"#{sid}_b", "scaleX:.92", d * 0.45, d * 0.4, "power2.inOut")]
    return html, J(*js)


def uhz1(sid, d, **p):
    html = glowdiv(f"{sid}_x", 560, 500, 300, "120,170,255", .7) + dotdiv(f"{sid}_bh", 560, 500, 70, "#000", "box-shadow:0 0 0 5px rgba(150,190,255,.7),0 0 80px 20px rgba(120,170,255,.8)")
    html += txt(f"{sid}_n", "UHZ1", 1240, 180, 130, "#fff", 900, 900, extra="letter-spacing:10px")
    html += txt(f"{sid}_a", "seen 470 MILLION YEARS after the beginning", 1240, 380, 40, CYAN, 700, 900)
    vals = ["1,000", "100,000", "1,000,000", "10,000,000", "40,000,000"]
    hs, js_ = seq(sid, vals, 1.2, d * 0.5, f"left:790px;top:480px;width:900px;text-align:center;font-size:110px;color:{GOLD}")
    html += txt(f"{sid}_s", "× THE MASS OF OUR SUN", 1240, 620, 46, GOLD, 800, 900)
    html += txt(f"{sid}_k", "X-RAYS: CHANDRA · INFRARED: WEBB", 560, 760, 34, DIM, 700, 800)
    js = [st(f"#{sid}_x", "scale:.6", 0), tw(f"#{sid}_x", "scale:1.3", 0, d, "sine.inOut"), rise(f"#{sid}_n", 0.2), rise(f"#{sid}_a", 0.7), rise(f"#{sid}_s", 1.2), rise(f"#{sid}_k", 1.6)]
    return html + hs, J(*js, js_)


def growth(sid, d, **p):
    X0, Y0, W, Hh = 300, 800, 1300, 560
    def pt(t, m): return X0 + W * t / 600, Y0 - Hh * m / 8
    curve = "M" + " L".join("%.0f,%.0f" % pt(t, 1 + 3.4 * t / 470) for t in range(0, 601, 10))
    html = (f'<svg class="abs" width="1920" height="1080"><line x1="{X0}" y1="{Y0}" x2="{X0 + W}" y2="{Y0}" stroke="#5d7a96" stroke-width="4"/><line x1="{X0}" y1="{Y0}" x2="{X0}" y2="{Y0 - Hh}" stroke="#5d7a96" stroke-width="4"/>'
            f'<line x1="{pt(470, 0)[0]:.0f}" y1="{Y0}" x2="{pt(470, 0)[0]:.0f}" y2="{Y0 - Hh}" stroke="{RED}" stroke-width="5" stroke-dasharray="14 10"/>'
            f'<line x1="{X0}" y1="{pt(0, 7.6)[1]:.0f}" x2="{X0 + W}" y2="{pt(0, 7.6)[1]:.0f}" stroke="{GOLD}" stroke-width="4" stroke-dasharray="10 10"/>'
            f'<path id="{sid}_c" d="{curve}" fill="none" stroke="{CYAN}" stroke-width="8" stroke-dasharray="1600" stroke-dashoffset="1600"/></svg>')
    html += txt(f"{sid}_g", "UHZ1's SIZE (40 million suns)", X0 + 520, pt(0, 7.6)[1] - 52, 34, GOLD, 800, 700)
    html += txt(f"{sid}_r", "TIME AVAILABLE", pt(470, 0)[0] + 10, Y0 - Hh - 50, 34, RED, 800, 400)
    html += txt(f"{sid}_s", "start: one dead star", X0 + 24, Y0 - 250, 30, CYAN, 700, 400, "left")
    html += txt(f"{sid}_x", "NOT ENOUGH TIME", 1130, 560, 64, RED, 900, 900, extra=f"text-shadow:0 0 30px {RED}")
    html += txt(f"{sid}_ax", "time after the Big Bang →", 950, Y0 + 20, 30, DIM, 600, 800) + txt(f"{sid}_ay", "black-hole mass ↑", X0 + 10, Y0 - Hh - 50, 30, DIM, 600, 400, "left")
    js = [rise(f"#{sid}_g", 0.2), rise(f"#{sid}_r", 0.5), rise(f"#{sid}_s", 0.6), rise(f"#{sid}_ax", 0.3), rise(f"#{sid}_ay", 0.3), tw(f"#{sid}_c", "strokeDashoffset:0", 0.8, d * 0.5, "none"), pop(f"#{sid}_x", 0.8 + d * 0.5, 0.5, 1.5, "expo.out")]
    return html, J(*js)


def seeds(sid, d, **p):
    html, js = '<div style="position:absolute;left:958px;top:180px;width:4px;height:600px;background:#2b4a6a"></div>', []
    html += txt(f"{sid}_a", "LIGHT SEED", 480, 150, 56, CYAN, 900, 800) + txt(f"{sid}_b", "HEAVY SEED", 1440, 150, 56, GOLD, 900, 800)
    html += txt(f"{sid}_a2", "a dead star → grows slowly", 480, 750, 38, DIM, 700, 800) + txt(f"{sid}_b2", "a giant cloud collapses directly", 1440, 750, 38, DIM, 700, 800)
    html += dotdiv(f"{sid}_l", 480, 470, 16, "#000", f"box-shadow:0 0 0 3px {CYAN},0 0 20px {CYAN}")
    hp, jp = particles(sid + "c", 160, "in", 1440, 470, 0.4, d * 0.5, (GOLD, "#ffe7b0", "#fff"), 30, 380, (5, 11), seed=58)
    html += hp + dotdiv(f"{sid}_h", 1440, 470, 90, "#000", f"box-shadow:0 0 0 6px {GOLD},0 0 80px {GOLD}")
    js += [rise(f"#{sid}_a", 0.1), rise(f"#{sid}_b", 0.3), rise(f"#{sid}_a2", 0.6), rise(f"#{sid}_b2", 0.8), jp,
           st(f"#{sid}_l", "scale:.6", 0), tw(f"#{sid}_l", "scale:1.6", 0.5, d * 0.9, "power1.in"),
           st(f"#{sid}_h", "scale:0", 0), tw(f"#{sid}_h", "scale:1", d * 0.5, 0.8, "back.out(2)")]
    h, j = label(f"{sid}_m", "BORN BIG", 1440, 610, 64, GOLD, d * 0.62, 900, "center", 600)
    return html + h, J(*js, j)


def nested(sid, d, **p):
    html = box(f"{sid}_o", 260, 180, 1400, 640, CYAN, "rgba(10,24,40,.6)", inner=f'<div class="lbl" style="left:40px;top:28px;font-size:46px;font-weight:900;color:{CYAN}">GALAXY PROBLEM</div>')
    html += box(f"{sid}_i", 660, 360, 600, 300, RED, "rgba(60,10,10,.7)", inner=f'<div class="lbl" style="left:0;top:110px;width:592px;text-align:center;font-size:50px;font-weight:900;color:#ff8a80">BLACK HOLE PROBLEM</div>')
    js = [pop(f"#{sid}_o", 0.1, 0.6, 0.8), st(f"#{sid}_i", "opacity:0,scale:.2", 0), tw(f"#{sid}_i", "opacity:1,scale:1", d * 0.35, 0.7, "back.out(1.6)"),
          tw(f"#{sid}_i", "scale:1.5", d * 0.65, d * 0.35, "power2.inOut"), tw(f"#{sid}_o", "opacity:.5", d * 0.65, 0.6)]
    return html, J(*js)


ANSWERS = {"A": ("LIGHTER THAN THEY LOOK", "a black hole faking the weight", RED), "B": ("REALLY FORMED FASTER", "early gas behaved differently", PINK),
           "C": ("SOMETHING NEW", "nobody has thought of it yet", VIOLET)}


def answer(sid, d, k="A", **p):
    t, s, c = ANSWERS[k]
    html = (f'<div id="{sid}_cd" style="position:absolute;left:330px;top:220px;width:1260px;height:470px;border-radius:28px;background:linear-gradient(160deg,#16314c,#0b1a2b);border:5px solid {c};box-shadow:0 0 80px {c}55;opacity:0">'
            f'<div style="position:absolute;left:50px;top:95px;width:270px;height:270px;border-radius:50%;background:{c};display:flex;align-items:center;justify-content:center;font-size:190px;font-weight:900;color:#0b1a2b;font-family:{FONT}">{k}</div>'
            f'<div class="lbl" style="left:370px;top:120px;width:860px;font-size:72px;font-weight:900;color:#fff;line-height:1.05">{t}</div>'
            f'<div class="lbl" style="left:370px;top:300px;width:860px;font-size:44px;color:{DIM}">{s}</div></div>')
    h, j = label(f"{sid}_l", "OUR BEST ANSWER, RIGHT NOW", 960, 110, 46, AMBER, 0.1)
    js = [st(f"#{sid}_cd", "opacity:0,rotationX:80,y:80", 0), tw(f"#{sid}_cd", "opacity:1,rotationX:0,y:0", 0.1, 0.8, "power3.out"), tw(f"#{sid}_cd", "scale:1.04", 0.9, d, "sine.inOut")]
    return html + (h if k == "A" else ""), J(*js, j if k == "A" else "")


def finecheck(sid, d, **p):
    html = txt(f"{sid}_a", "THE BIG BANG: <span style='color:" + TEAL + "'>FINE ✓</span>", 960, 260, 92, "#fff", 900, 1700)
    html += txt(f"{sid}_b", "OUR CONFIDENCE ABOUT HOW IT GREW UP:", 960, 470, 48, TXT, 800, 1500)
    html += f'<div class="bar" style="left:460px;top:580px;width:1000px;height:70px"><div class="fill" id="{sid}_f" style="width:100%;background:linear-gradient(90deg,{AMBER},{RED});transform-origin:0 50%"></div></div>'
    html += txt(f"{sid}_c", "a little too high", 960, 700, 52, AMBER, 800, 1000)
    js = [pop(f"#{sid}_a", 0.1, 0.6, 1.5, "expo.out"), rise(f"#{sid}_b", d * 0.4), st(f"#{sid}_f", "scaleX:1", 0), tw(f"#{sid}_f", "scaleX:.62", d * 0.5, 1.2, "power2.inOut"), st(f"#{sid}_c", "opacity:0", 0), tw(f"#{sid}_c", "opacity:1", d * 0.6, 0.5)]
    return html, J(*js)


def wrongwhere(sid, d, **p):
    html = (f'<svg class="abs" width="1920" height="1080"><g id="{sid}_x" style="transform-origin:960px 470px"><circle cx="960" cy="470" r="230" fill="none" stroke="{RED}" stroke-width="6"/>'
            f'<circle cx="960" cy="470" r="120" fill="none" stroke="{RED}" stroke-width="4" stroke-dasharray="12 10"/><line x1="960" y1="190" x2="960" y2="750" stroke="{RED}" stroke-width="4"/><line x1="680" y1="470" x2="1240" y2="470" stroke="{RED}" stroke-width="4"/></g></svg>')
    html += dotdiv(f"{sid}_d", 960, 470, 16, "#fff", f"box-shadow:0 0 30px 10px {RED}")
    html += txt(f"{sid}_t", "TELL US EXACTLY WHERE WE WERE WRONG", 960, 780 - 20, 60, "#fff", 900, 1800)
    js = [st(f"#{sid}_x", "scale:2.5,rotation:-90,opacity:0", 0), tw(f"#{sid}_x", "scale:1,rotation:0,opacity:1", 0.1, 1.0, "power3.out"), tw(f"#{sid}_x", "rotation:30", 1.1, d, "none"),
          pop(f"#{sid}_d", 1.0), rise(f"#{sid}_t", 1.2)]
    return html, J(*js)


ELEM = {"H": ("#cfe6ff", "1"), "He": ("#ffe0f0", "2"), "O": (RED, "8"), "Fe": ("#c0c8d0", "26"), "Au": (GOLD, "79")}


def elements(sid, d, mode="cook", **p):
    html, js = "", []
    if mode == "cook":
        for i, e in enumerate(["H", "He"]):
            x = 420 + i * 260; c, z = ELEM[e]
            html += f'<div id="{sid}_e{i}" style="position:absolute;left:{x - 110}px;top:360px;width:220px;height:240px;border-radius:18px;border:5px solid {c};background:{c}22;opacity:0"><div class="lbl" style="left:14px;top:10px;font-size:34px;color:{c}">{z}</div><div class="lbl" style="left:0;top:60px;width:210px;text-align:center;font-size:110px;font-weight:900;color:#fff">{e}</div></div>'
            js.append(pop(f"#{sid}_e{i}", 0.2 + i * 0.3))
        html += glowdiv(f"{sid}_sg", 960, 480, 200, "255,200,90", .9) + dotdiv(f"{sid}_s", 960, 480, 70, "radial-gradient(circle,#fff,#ffc23d 60%,#e07b00)", "box-shadow:0 0 90px #ffb03d")
        html += f'<div class="lbl" id="{sid}_ar" style="left:760px;top:420px;width:120px;font-size:80px;color:{DIM};opacity:0">➜</div><div class="lbl" id="{sid}_ar2" style="left:1060px;top:420px;width:120px;font-size:80px;color:{DIM};opacity:0">➜</div>'
        js += [pop(f"#{sid}_s", 0.9), st(f"#{sid}_sg", "scale:.8", 0), tw(f"#{sid}_sg", "scale:1.3", 0.9, d, "sine.inOut"), rise(f"#{sid}_ar", 0.8, 0), rise(f"#{sid}_ar2", 1.4, 0)]
        for i, e in enumerate(["O", "Fe", "Au"]):
            x, y = 1330 + (i % 2) * 230, 300 + i * 130; c, z = ELEM[e]
            html += f'<div id="{sid}_o{i}" style="position:absolute;left:{x - 90}px;top:{y}px;width:180px;height:180px;border-radius:16px;border:5px solid {c};background:{c}22;opacity:0"><div class="lbl" style="left:10px;top:6px;font-size:28px;color:{c}">{z}</div><div class="lbl" style="left:0;top:44px;width:170px;text-align:center;font-size:80px;font-weight:900;color:#fff">{e}</div></div>'
            js.append(pop(f"#{sid}_o{i}", 1.6 + i * 0.4))
        h, j = label(f"{sid}_l", "COOKED INSIDE STARS INTO EVERYTHING ELSE", 960, 150, 52, TXT, 0.1)
        h2, j2 = label(f"{sid}_m", "from the Big Bang", 550, 640, 38, DIM, 0.8, 700, "center", 600)
        return html + h + h2, J(*js, j, j2)
    # mode == "you": your phone (gold), blood (iron), ground (planet)
    for i, (e, w) in enumerate([("Au", "the gold in your phone"), ("Fe", "the iron in your blood"), ("O", "the ground under your feet")]):
        x = 380 + i * 580; c, z = ELEM[e]
        html += f'<div id="{sid}_o{i}" style="position:absolute;left:{x - 150}px;top:280px;width:300px;height:300px;border-radius:22px;border:6px solid {c};background:{c}22;box-shadow:0 0 50px {c}55;opacity:0"><div class="lbl" style="left:16px;top:10px;font-size:40px;color:{c}">{z}</div><div class="lbl" style="left:0;top:70px;width:288px;text-align:center;font-size:140px;font-weight:900;color:#fff">{e}</div></div>'
        html += txt(f"{sid}_w{i}", w, x, 620, 40, c, 700, 560)
        js += [pop(f"#{sid}_o{i}", 0.3 + i * (d * 0.25)), rise(f"#{sid}_w{i}", 0.5 + i * (d * 0.25)), tw(f"#{sid}_o{i}", "rotationY:360", 0.3 + i * (d * 0.25), 1.2, "power2.inOut")]
    h, j = label(f"{sid}_l", "WHERE DID IT ACTUALLY COME FROM?", 960, 130, 58, TXT, 0.1)
    return html + h, J(*js, j)


def lungs(sid, d, **p):
    html = glowdiv(f"{sid}_gg", 300, 300, 180, "255,160,200", .6) + dotdiv(f"{sid}_gal", 300, 300, 40, "radial-gradient(circle,#fff,#ff8ac0 60%)", "box-shadow:0 0 50px #ff8ac0")
    html += txt(f"{sid}_gl", "290 MILLION YEARS AFTER THE BIG BANG", 420, 400, 30, "#ff9ec8", 700, 700)
    html += (f'<svg class="abs" width="1920" height="1080"><g transform="translate(1340 250)" opacity=".95"><circle cx="160" cy="70" r="62" fill="#2a4a68"/><path d="M60,170 Q160,130 260,170 L290,560 L30,560Z" fill="#2a4a68"/>'
             f'<path id="{sid}_lu" d="M150,210 C80,220 70,330 85,420 C100,470 150,460 150,400Z M170,210 C240,220 250,330 235,420 C220,470 170,460 170,400Z" fill="#ff7a8a" opacity=".85"/></g>'
             f'<path id="{sid}_tr" d="M300,300 C700,100 1100,700 1495,550" fill="none" stroke="{RED}" stroke-width="4" stroke-dasharray="1600" stroke-dashoffset="1600" opacity=".7"/></svg>')
    html += f'<div id="{sid}_o" style="position:absolute;left:274px;top:274px;width:52px;height:52px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff,{RED} 70%);box-shadow:0 0 30px {RED};font:900 30px {FONT};color:#fff;text-align:center;line-height:52px">O</div>'
    html += txt(f"{sid}_t", "THE SAME OXYGEN IS IN YOUR LUNGS", 960, 790, 56, "#fff", 900, 1700)
    js = [tw(f"#{sid}_tr", "strokeDashoffset:0", 0.4, d * 0.55, "power1.inOut"), tw(f"#{sid}_o", "x:1221", 0.4, d * 0.55, "power1.inOut"), tw(f"#{sid}_o", "y:-160", 0.4, d * 0.27, "sine.out"), tw(f"#{sid}_o", "y:276", 0.4 + d * 0.27, d * 0.28, "sine.in"),
          rise(f"#{sid}_gl", 0.2), st(f"#{sid}_lu", "scale:1,transformOrigin:'50% 50%'", 0), tw(f"#{sid}_lu", "scale:1.06", d * 0.5, 0.8, "sine.inOut"), tw(f"#{sid}_lu", "scale:1", d * 0.5 + 0.8, 0.8, "sine.inOut"),
          rise(f"#{sid}_t", d * 0.6)]
    return html, J(*js)


def dontknow(sid, d, **p):
    html = txt(f"{sid}_a", "WHICH ONE?", 960, 300, 170, "#fff", 900, 1700, extra=f"text-shadow:0 0 60px {VIOLET}") + txt(f"{sid}_b", "we still do not know", 960, 560, 60, VIOLET, 700, 1200)
    js = [st(f"#{sid}_a", "opacity:0,scale:.6,filter:'blur(20px)'", 0), tw(f"#{sid}_a", "opacity:1,scale:1,filter:'blur(0px)'", 0.05, 0.7, "power3.out"), rise(f"#{sid}_b", 0.8), tw(f"#{sid}_a", "scale:1.08", 0.7, d, "sine.inOut")]
    return html, J(*js)


def twist(sid, d, **p):
    hb, jb = stars_burst(sid + "b", 80, 0.0, min(d, 4), seed=50)
    html = txt(f"{sid}_t", "THE TWIST", 960, 360, 190, AMBER, 900, 1700, extra=f"text-shadow:0 0 80px {AMBER}")
    js = [st(f"#{sid}_t", "opacity:0,scale:3,scaleX:4.5", 0), tw(f"#{sid}_t", "opacity:1,scale:1,scaleX:1", 0.05, 0.6, "expo.out"), tw(f"#{sid}_t", "scale:1.08", 0.65, d, "sine.inOut")]
    return hb + html, J(jb, *js)


KINDS2 = {k: v for k, v in globals().items() if callable(v) and k in (
    "bigword tooearly qcard crossout lightruler androline counter13 agebar cmbfog clump recipe smalldim nobody redshift spectrum sand candidates pctgrid "
    "atomforge countbars headline_wrong pillars assembly gauge suspect verdict suspects_title weigh massbars starburst feedback lineup conference qmark pile "
    "recipefail reddots_many impossible2 signature cocoon tension uhz1 growth seeds nested answer finecheck wrongwhere elements lungs dontknow twist").split()}
