"""Native (code-built) animated scenes for Cosmic History Ep.1, HyperFrames HTML + GSAP.
Every kind(sid, d, **p) -> (html, js). `js` uses local time offsets via T(t) which the builder rewrites to absolute.
Rules: no callbacks (seek-safe), no infinite repeats, text changes done with stacked spans toggled by tl.set.
"""
import math, random

TEAL, CYAN, AMBER, RED, TXT, DIM = "#1de9b6", "#4fc3f7", "#ffb74d", "#ef5350", "#e8f4ff", "#8fa7bd"
FONT = "'Segoe UI', system-ui, sans-serif"


def tw(sel, props, t, d, ease="power2.out"):
    return f'tl.to("{sel}",{{{props},duration:{d:.3f},ease:"{ease}"}},T({t:.3f}));'


def st(sel, props, t):
    return f'tl.set("{sel}",{{{props}}},T({t:.3f}));'


def seq(sid, vals, t0, d, style="", cls="num"):
    """Stacked spans, one visible at a time -> text 'animation' without callbacks."""
    n = len(vals)
    html = "".join(f'<span class="{cls} {sid}_q" id="{sid}_q{i}" style="opacity:0;{style}">{v}</span>' for i, v in enumerate(vals))
    js = []
    for i in range(n):
        a = t0 + d * i / n
        js.append(st(f"#{sid}_q{i}", "opacity:1", a))
        if i < n - 1:
            js.append(st(f"#{sid}_q{i}", "opacity:0", t0 + d * (i + 1) / n))
    return html, "\n".join(js)


def stars_burst(sid, n, t0, d, cx=960, cy=540, rmax=1100, seed=1):
    rnd = random.Random(seed)
    html, js = [], []
    for i in range(n):
        a = rnd.uniform(0, 6.283)
        L = rnd.uniform(160, 420)
        r0 = rnd.uniform(40, 300)
        r1 = rmax + rnd.uniform(0, 300)
        dl = rnd.uniform(0, d * 0.5)
        html.append(
            f'<div class="streak" id="{sid}_s{i}" style="left:{cx}px;top:{cy}px;width:{L:.0f}px;transform:rotate({math.degrees(a):.1f}deg) translateX({r0:.0f}px);opacity:0"></div>')
        js.append(f'tl.fromTo("#{sid}_s{i}",{{x:0,opacity:0,immediateRender:false}},{{x:{r1 - r0:.0f},opacity:1,duration:{d * 0.6:.2f},ease:"power2.in"}},T({t0 + dl:.3f}));')
        js.append(tw(f"#{sid}_s{i}", "opacity:0", t0 + dl + d * 0.55, d * 0.25, "none"))
    return "".join(html), "\n".join(js)


def label(sid, text, x, y, size=44, color=TXT, t=0.0, weight=700, align="center", w=1200, d_in=0.5):
    html = f'<div class="lbl" id="{sid}" style="left:{x - w / 2 if align == "center" else x}px;top:{y}px;width:{w}px;text-align:{align};font-size:{size}px;color:{color};font-weight:{weight};opacity:0">{text}</div>'
    js = st(f"#{sid}", "opacity:0,y:20", t) + "\n" + tw(f"#{sid}", "opacity:1,y:0", t, d_in)
    return html, js


def cat(*parts):
    return "".join(p[0] for p in parts), "\n".join(p[1] for p in parts)


# ---------------------------------------------------------------- scenes
def counter99(sid, d, **p):
    vals = [f"{v:.1f}%" for v in [0, 4.2, 11.6, 19.8, 31.5, 44.0, 56.3, 67.9, 78.4, 87.1, 93.6, 97.2, 99.0, 99.5, 99.7]]
    h, j = seq(sid, vals, 0.3, 3.4, f"left:0;top:330px;width:1920px;text-align:center;font-size:250px;color:{TEAL}")
    circ = 2 * math.pi * 330
    html = f"""<svg class="abs" width="1920" height="1080"><circle cx="960" cy="470" r="330" fill="none" stroke="#14314a" stroke-width="22"/>
<circle id="{sid}_ring" cx="960" cy="470" r="330" fill="none" stroke="{TEAL}" stroke-width="22" stroke-linecap="round" stroke-dasharray="{circ:.0f}" stroke-dashoffset="{circ:.0f}" transform="rotate(-90 960 470)"/></svg>{h}"""
    js = [j, tw(f"#{sid}_ring", f"strokeDashoffset:{circ * 0.003:.1f}", 0.3, 3.4, "power2.inOut"),
          st(f"#{sid}_glow", "opacity:0", 0), tw(f"#{sid}_glow", "opacity:1,scale:1.15", 3.7, 1.0, "sine.inOut")]
    html += f'<div class="glow" id="{sid}_glow" style="left:610px;top:90px;width:700px;height:700px;background:radial-gradient(circle,rgba(29,233,182,.35),rgba(29,233,182,0) 65%)"></div>'
    h2, j2 = label(f"{sid}_l", "CLAIMED CONFIDENCE", 960, 830, 40, DIM, 1.2)
    return html + h2, "\n".join(js) + j2


def news(sid, d, head="ALIEN LIFE<br>FOUND?", sub="STRONGEST SIGN EVER", **p):
    cols = "".join(f'<div class="gbar" style="left:{60 + (i % 3) * 300}px;top:{650 + (i // 3) * 38}px;width:{250 - (i * 17) % 90}px"></div>' for i in range(12))
    html = f"""<div class="paperwrap" id="{sid}_pw"><div class="paper" id="{sid}_p">
<div class="mast">THE DAILY ORBIT</div><div class="rule"></div><div class="head">{head}</div><div class="rule"></div>
<div class="pic"><div class="pdot"></div></div><div class="sub">{sub}</div>{cols}</div></div>
<div class="flash" id="{sid}_f"></div>"""
    js = [st(f"#{sid}_pw", "scale:0.05,rotation:-900,opacity:0", 0), tw(f"#{sid}_pw", "scale:1.3,rotation:-4,opacity:1", 0, 1.3, "power3.out"),
          st(f"#{sid}_f", "opacity:0", 0), tw(f"#{sid}_f", "opacity:.8", 1.2, 0.08, "none"), tw(f"#{sid}_f", "opacity:0", 1.3, 0.7),
          tw(f"#{sid}_pw", "scale:1.4,rotation:-1.5", 1.4, max(1, d - 1.4), "sine.inOut")]
    return html, "\n".join(js)


def titlecard(sid, d, text="THE TWIST", sub="", color=AMBER, **p):
    h, j = stars_burst(sid, 70, 0.0, min(d, 5), seed=7)
    h2, j2 = label(f"{sid}_t", text, 960, 380, 150, color, 0.5, 800)
    h3, j3 = label(f"{sid}_u", sub, 960, 590, 52, DIM, 1.4) if sub else ("", "")
    return h + h2 + h3, j + "\n" + j2 + "\n" + j3


def glare(sid, d, **p):
    html = f"""<div class="glow" id="{sid}_g" style="left:560px;top:140px;width:800px;height:800px;background:radial-gradient(circle,#fff 0%,rgba(255,244,214,.9) 10%,rgba(255,220,150,.35) 30%,rgba(255,200,120,0) 62%)"></div>
<div class="dot" id="{sid}_pl" style="left:1210px;top:560px;width:20px;height:20px;background:#0b1522;box-shadow:0 0 0 2px rgba(255,255,255,.15)"></div>"""
    h, j = label(f"{sid}_l", "1,000,000,000× BRIGHTER", 960, 130, 56, AMBER, 0.6)
    h2, j2 = label(f"{sid}_m", "and the planet is a speck in its glare", 960, 220, 38, DIM, 1.4, 500)
    js = [st(f"#{sid}_g", "scale:.7,opacity:.6", 0), tw(f"#{sid}_g", "scale:1.12,opacity:1", 0, d, "sine.inOut"),
          st(f"#{sid}_pl", "opacity:0", 0), tw(f"#{sid}_pl", "opacity:1", 1.0, 0.6), tw(f"#{sid}_pl", "x:-18", 1.0, d - 1.0, "none")]
    return html + h + h2, "\n".join(js) + "\n" + j + j2


def lighthouse(sid, d, **p):
    html = f"""<svg class="abs" width="1920" height="1080">
<defs><linearGradient id="{sid}_bm" x1="0" x2="1"><stop offset="0" stop-color="#fff6d0" stop-opacity=".9"/><stop offset="1" stop-color="#fff6d0" stop-opacity="0"/></linearGradient></defs>
<g id="{sid}_beam" transform="translate(1450 420)"><polygon points="0,-18 -1100,-170 -1100,170 0,18" fill="url(#{sid}_bm)"/></g>
<polygon points="1420,780 1480,780 1465,420 1435,420" fill="#e8eef5"/><rect x="1428" y="590" width="44" height="40" fill="#ef5350"/><rect x="1418" y="380" width="64" height="44" fill="#ffd77a"/>
<polygon points="1410,380 1490,380 1450,340" fill="#ef5350"/>
<rect x="260" y="780" width="46" height="70" rx="6" fill="#e8d9c0"/><ellipse id="{sid}_fl" cx="283" cy="758" rx="13" ry="26" fill="{AMBER}"/></svg>"""
    h, j = label(f"{sid}_l", "A CANDLE NEXT TO A LIGHTHOUSE", 960, 130, 54, TXT, 0.4)
    js = [st(f"#{sid}_beam", "rotation:8", 0), tw(f"#{sid}_beam", "rotation:-6", 0, d, "sine.inOut"),
          st(f"#{sid}_fl", "scaleY:1,transformOrigin:'50% 100%'", 0), tw(f"#{sid}_fl", "scaleY:1.35", 0, 0.5, "sine.inOut"), tw(f"#{sid}_fl", "scaleY:.9", 0.5, 0.5, "sine.inOut"),
          tw(f"#{sid}_fl", "scaleY:1.3", 1.0, 0.5, "sine.inOut")]
    return html + h, "\n".join(js) + "\n" + j


def _curve(pts, w=1300, h=260):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def dipgraph(sid, d, repeats=1, **p):
    W, H = 1300, 300
    pts = []
    n = 400
    for i in range(n + 1):
        x = i / n
        y = 0
        for r in range(repeats):
            c = (r + 0.5) / repeats
            wdt = 0.06 / repeats
            y += math.exp(-((x - c) / wdt) ** 8) * 1.0
        pts.append((x * W, 60 + y * 150 + math.sin(i * 1.7) * 1.2))
    path = _curve(pts)
    html = f"""<svg class="abs" width="1920" height="1080"><g transform="translate(310 330)">
<line x1="0" y1="0" x2="0" y2="{H}" stroke="#35506b" stroke-width="3"/><line x1="0" y1="{H}" x2="{W}" y2="{H}" stroke="#35506b" stroke-width="3"/>
<path id="{sid}_c" d="{path}" fill="none" stroke="{CYAN}" stroke-width="6" stroke-linejoin="round" stroke-dasharray="3000" stroke-dashoffset="3000"/>
<circle id="{sid}_dot" r="12" fill="{AMBER}" cx="0" cy="60"/></g></svg>"""
    h, j = label(f"{sid}_a", "STARLIGHT", 960, 190, 50, CYAN, 0.3)
    h2, j2 = label(f"{sid}_b", "−0.01%" if repeats == 1 else "…AGAIN. AND AGAIN. ON A STEADY RHYTHM.", 960, 720, 54, AMBER, d * 0.45)
    js = [tw(f"#{sid}_c", "strokeDashoffset:0", 0.4, d - 1.0, "none"), tw(f"#{sid}_dot", f"x:{W}", 0.4, d - 1.0, "none")]
    return html + h + h2, "\n".join(js) + "\n" + j + j2


def transit(sid, d, **p):
    html = f"""<div class="glow" style="left:560px;top:90px;width:800px;height:800px;background:radial-gradient(circle,rgba(255,150,90,.3),rgba(255,150,90,0) 66%)"></div>
<div class="dot" id="{sid}_star" style="left:700px;top:230px;width:520px;height:520px;background:radial-gradient(circle at 40% 38%,#ffd9a0,#ff8a4c 70%,#d64d22);box-shadow:0 0 120px rgba(255,140,80,.55)"></div>
<div class="dot" id="{sid}_pl" style="left:300px;top:450px;width:120px;height:120px;background:radial-gradient(circle at 35% 30%,#2b8aa6,#0e3a52);"></div>
<svg class="abs" width="1920" height="1080"><g transform="translate(260 820)"><path d="M0,40 L1400,40" stroke="#35506b" stroke-width="3"/>
<path id="{sid}_lc" d="M0,40 L560,40 L610,95 L850,95 L900,40 L1400,40" fill="none" stroke="{CYAN}" stroke-width="7" stroke-dasharray="1700" stroke-dashoffset="1700"/></g></svg>"""
    h, j = label(f"{sid}_l", "A PLANET CROSSES ITS STAR", 960, 90, 54, TXT, 0.3)
    js = [tw(f"#{sid}_pl", "x:1050", 0.4, d - 0.8, "none"), tw(f"#{sid}_lc", "strokeDashoffset:0", 0.4, d - 0.8, "none"),
          st(f"#{sid}_star", "scale:1", 0), tw(f"#{sid}_star", "scale:1.06", 0, d, "sine.inOut")]
    return html + h, "\n".join(js) + "\n" + j


def align3(sid, d, **p):
    html = f"""<svg class="abs" width="1920" height="1080"><line id="{sid}_ln" x1="300" y1="470" x2="1620" y2="470" stroke="{AMBER}" stroke-width="5" stroke-dasharray="1400" stroke-dashoffset="1400"/>
<circle cx="300" cy="470" r="64" fill="#ff9a56"/><circle id="{sid}_p" cx="900" cy="560" r="26" fill="{TEAL}"/><circle cx="1620" cy="470" r="38" fill="{CYAN}"/>
<text x="300" y="590" fill="{TXT}" font-family="{FONT}" font-size="36" text-anchor="middle">STAR</text><text x="1620" y="560" fill="{TXT}" font-family="{FONT}" font-size="36" text-anchor="middle">US</text></svg>"""
    h, j = label(f"{sid}_l", "IT ONLY WORKS IF THEY LINE UP PERFECTLY", 960, 140, 54, TXT, 0.4)
    h2, j2 = label(f"{sid}_m", "pure chance", 960, 700, 70, AMBER, d * 0.55)
    js = [tw(f"#{sid}_p", "attr:{cy:470}", d * 0.35, 1.2, "power2.inOut"), tw(f"#{sid}_ln", "strokeDashoffset:0", d * 0.5, 1.2, "power2.out")]
    return html + h + h2, "\n".join(js) + "\n" + j + j2


def rocket(sid, d, **p):
    rnd = random.Random(3)
    sl = "".join(f'<div class="streak" id="{sid}_k{i}" style="left:1920px;top:{rnd.randint(60, 1000)}px;width:{rnd.randint(120, 380)}px;opacity:.6"></div>' for i in range(34))
    html = f"""{sl}<div id="{sid}_r" style="position:absolute;left:760px;top:420px;width:400px;height:200px">
<svg width="400" height="200" viewBox="0 0 400 200"><path d="M40,100 L90,60 L90,140Z" fill="#ef5350"/><ellipse cx="80" cy="100" rx="40" ry="26" id="{sid}_fl" fill="#ffb74d"/>
<path d="M90,50 Q250,20 360,100 Q250,180 90,150Z" fill="#f4f7fb"/><circle cx="250" cy="100" r="26" fill="#4fc3f7" stroke="#8fa7bd" stroke-width="6"/>
<path d="M300,60 Q340,70 360,100 Q300,100 300,60Z" fill="#ef5350"/><path d="M110,50 L150,0 L170,52Z" fill="#ef5350"/><path d="M110,150 L150,200 L170,148Z" fill="#ef5350"/></svg></div>"""
    js = []
    for i in range(34):
        js.append(f'tl.to("#{sid}_k{i}",{{x:-2600,duration:{random.Random(i).uniform(0.7, 1.6):.2f},ease:"none",repeat:{max(1, int(d / 1.2))}}},T({random.Random(i + 9).uniform(0, .6):.2f}));')
    js += [st(f"#{sid}_r", "y:0,scale:1.6", 0), tw(f"#{sid}_r", "y:-60", 0, d / 2, "sine.inOut"), tw(f"#{sid}_r", "y:40", d / 2, d / 2, "sine.inOut"),
           tw(f"#{sid}_r", "rotation:-4", 0, d, "sine.inOut"),
           tw(f"#{sid}_fl", "scaleX:1.6", 0, 0.12, "none"), tw(f"#{sid}_fl", "scaleX:.8", 0.12, 0.12, "none"), tw(f"#{sid}_fl", "scaleX:1.5", 0.24, 0.12, "none")]
    return html, "\n".join(js)


def planetfield(sid, d, **p):
    rnd = random.Random(5)
    dots, js = [], []
    for i in range(110):
        x, y = rnd.randint(140, 1780), rnd.randint(120, 900)
        col = rnd.choice([TEAL, CYAN, AMBER, "#c9a0ff"])
        r = rnd.randint(7, 16)
        dots.append(f'<div class="dot" id="{sid}_d{i}" style="left:{x}px;top:{y}px;width:{r}px;height:{r}px;background:{col};opacity:0;box-shadow:0 0 14px {col}"></div>')
        js.append(tw(f"#{sid}_d{i}", "opacity:1,scale:1", 0.2 + i * (d * 0.75) / 110, 0.3))
    h, j = seq(sid, ["0", "180", "400", "760", "1,100", "1,500", "1,900", "2,300+"], 0.2, d * 0.75, f"left:0;top:420px;width:1920px;text-align:center;font-size:230px;color:{TXT};text-shadow:0 0 40px rgba(0,0,0,.9)")
    h2, j2 = label(f"{sid}_l", "PLANETS CONFIRMED BY ONE TELESCOPE", 960, 700, 52, AMBER, d * 0.5)
    return "".join(dots) + h + h2, "\n".join(js) + "\n" + j + "\n" + j2


def wheels(sid, d, **p):
    items, js = [], []
    for i in range(4):
        x = 420 + i * 360
        items.append(f'<div class="wheel" id="{sid}_w{i}" style="left:{x - 100}px;top:380px"><div class="spoke"></div><div class="spoke s2"></div></div>')
        js.append(tw(f"#{sid}_w{i}", f"rotation:{(1 if i % 2 else -1) * 720}", 0.2, d * 0.45, "none"))
        if i in (1, 3):
            js.append(tw(f"#{sid}_w{i}", f"borderColor:'{RED}',backgroundColor:'rgba(239,83,80,.2)'", d * 0.45, 0.4))
            js.append(tw(f"#{sid}_w{i}", f"rotation:{(1 if i % 2 else -1) * 740}", d * 0.45, d * 0.55, "power3.out"))
    h, j = label(f"{sid}_l", "2013: TWO OF FOUR STEERING WHEELS FAIL", 960, 170, 56, RED, d * 0.45)
    h2, j2 = label(f"{sid}_m", "engineers use sunlight as the third wheel", 960, 700, 50, AMBER, d * 0.7)
    return "".join(items) + h + h2, "\n".join(js) + "\n" + j + j2


def orbit_fast(sid, d, **p):
    html = f"""<div class="dot" style="left:760px;top:300px;width:400px;height:400px;background:radial-gradient(circle at 40% 38%,#ffd9a0,#ff7a45 70%,#c8421d);box-shadow:0 0 120px rgba(255,120,70,.5)"></div>
<div class="orb" id="{sid}_o" style="left:410px;top:-50px;width:1100px;height:1100px"><div class="dot" style="left:-30px;top:520px;width:76px;height:76px;background:radial-gradient(circle at 35% 30%,#7be8d6,#168a9b);box-shadow:0 0 30px {TEAL}"></div></div>
<svg class="abs" width="1920" height="1080"><circle cx="960" cy="500" r="550" fill="none" stroke="#35506b" stroke-width="2" stroke-dasharray="8 12"/></svg>"""
    vals = [f"DAY {v}" for v in [1, 4, 8, 12, 16, 20, 24, 28, 33]]
    h, j = seq(sid, vals, 0.2, d - 0.6, f"left:0;top:900px;width:1920px;text-align:center;font-size:70px;color:{TEAL}", "num")
    h2, j2 = label(f"{sid}_l", "ONE FULL YEAR = 33 DAYS", 960, 70, 60, TXT, 0.3)
    return html + h + h2, tw(f"#{sid}_o", "rotation:900", 0.0, d, "none") + "\n" + j + "\n" + j2


def triple(sid, d, **p):
    words = [("MOTIVE", "a star that keeps it warm"), ("MEANS", "a deep hydrogen ocean"), ("OPPORTUNITY", "close enough to study")]
    html, js = "", []
    for i, (a, b) in enumerate(words):
        x = 130 + i * 590
        html += f'<div class="card" id="{sid}_c{i}" style="left:{x}px;top:300px;width:540px;height:420px;opacity:0"><div class="ct" style="color:{[CYAN, TEAL, AMBER][i]}">{a}</div><div class="cs">{b}</div><div class="chk">✓</div></div>'
        js.append(st(f"#{sid}_c{i}", "opacity:0,y:60", 0))
        js.append(tw(f"#{sid}_c{i}", "opacity:1,y:0", 0.4 + i * (d / 3.4), 0.6, "back.out(1.6)"))
    return html, "\n".join(js)


def bigtext(sid, d, text="5σ", color=AMBER, sub="", size=420, **p):
    html = f'<div class="lbl" id="{sid}_t" style="left:0;top:{330 if not sub else 250}px;width:1920px;text-align:center;font-size:{size}px;font-weight:900;color:{color};text-shadow:0 0 80px {color}66;opacity:0">{text}</div>'
    h2, j2 = label(f"{sid}_u", sub, 960, 700, 56, TXT, 0.9, 600) if sub else ("", "")
    ring = f'<div class="ring" id="{sid}_r" style="left:760px;top:340px;width:400px;height:400px;border-color:{color}"></div>'
    js = [st(f"#{sid}_t", "opacity:0,scale:2.6", 0), tw(f"#{sid}_t", "opacity:1,scale:1", 0, 0.45, "expo.out"),
          tw(f"#{sid}_t", "x:-8", 0.45, 0.05, "none"), tw(f"#{sid}_t", "x:8", 0.5, 0.05, "none"), tw(f"#{sid}_t", "x:0", 0.55, 0.05, "none"),
          tw(f"#{sid}_t", "scale:1.05", 0.6, d, "sine.inOut"), st(f"#{sid}_r", "scale:.6,opacity:.9", 0.4), tw(f"#{sid}_r", "scale:3,opacity:0", 0.4, 1.4)]
    return html + ring + h2, "\n".join(js) + "\n" + j2


def fade_signal(sid, d, **p):
    html = f"""<svg class="abs" width="1920" height="1080"><g transform="translate(300 360)"><line x1="0" y1="400" x2="1320" y2="400" stroke="#35506b" stroke-width="3"/>
<g id="{sid}_g" style="transform-origin:660px 400px"><path d="M0,380 L500,380 L600,120 L660,380 L1320,380" fill="none" stroke="{AMBER}" stroke-width="8" stroke-linejoin="round"/></g></g></svg>"""
    h, j = label(f"{sid}_l", "PHOSPHINE ON VENUS", 960, 140, 58, AMBER, 0.3)
    h2, j2 = label(f"{sid}_m", "re-analysed… the signal fades", 960, 790, 52, DIM, d * 0.35)
    js = [st(f"#{sid}_g", "scaleY:0.05", 0), tw(f"#{sid}_g", "scaleY:1", 0.2, 0.9, "back.out(1.5)"), tw(f"#{sid}_g", "scaleY:0.08,opacity:.5", d * 0.45, d * 0.35, "power2.inOut")]
    return html + h + h2, "\n".join(js) + "\n" + j + j2


def trust(sid, d, **p):
    html = f"""<div class="bar" style="left:360px;top:470px;width:1200px;height:70px"><div class="fill" id="{sid}_f" style="width:100%;background:{TEAL}"></div></div>"""
    h, j = label(f"{sid}_l", "PUBLIC TRUST IN 'LIFE FOUND!' ANNOUNCEMENTS", 960, 300, 52, TXT, 0.3)
    h2, j2 = label(f"{sid}_m", "each false alarm costs the next real one", 960, 640, 50, RED, d * 0.5)
    js = [tw(f"#{sid}_f", f"width:'12%',backgroundColor:'{RED}'", 0.8, d - 1.4, "power2.inOut")]
    return html + h + h2, "\n".join(js) + "\n" + j + j2


def bell(sid, d, **p):
    pts = [(x, 640 - 520 * math.exp(-((x - 960) / 260) ** 2 / 2 * 1)) for x in range(160, 1761, 8)]
    path = "M" + " L".join(f"{x},{y:.1f}" for x, y in pts)
    tail = "M" + " L".join(f"{x},{y:.1f}" for x, y in pts if x >= 1480) + " L1760,640 L1480,640Z"
    ticks = "".join(f'<line x1="{960 + k * 140}" y1="640" x2="{960 + k * 140}" y2="660" stroke="#8fa7bd" stroke-width="3"/><text x="{960 + k * 140}" y="700" fill="{TXT}" font-family="{FONT}" font-size="30" text-anchor="middle">{k}σ</text>' for k in range(-3, 6) if 160 <= 960 + k * 140 <= 1760 and k >= 0)
    html = f"""<svg class="abs" width="1920" height="1080"><line x1="160" y1="640" x2="1760" y2="640" stroke="#35506b" stroke-width="3"/>
<path id="{sid}_c" d="{path}" fill="none" stroke="{CYAN}" stroke-width="7" stroke-dasharray="3000" stroke-dashoffset="3000"/>
<path id="{sid}_t" d="{tail}" fill="{RED}" opacity="0"/>{ticks}</svg>"""
    h, j = label(f"{sid}_l", "FIVE-SIGMA: A 1 IN 3.5 MILLION FLUKE", 960, 120, 60, TXT, 0.3)
    js = [tw(f"#{sid}_c", "strokeDashoffset:0", 0.3, 2.0, "power1.inOut"), tw(f"#{sid}_t", "opacity:.85", 2.6, 0.7)]
    return html + h, "\n".join(js) + "\n" + j


def docquote(sid, d, text="statistically unstable", who="a published critique", **p):
    html = f"""<div class="paperwrap" id="{sid}_pw"><div class="paper" style="width:1100px;height:560px;left:-550px;top:-280px"><div class="mast" style="font-size:34px">ARXIV · REANALYSIS</div><div class="rule"></div>
<div class="para">The reported detection depends heavily on data binning and model choice, making the result <span class="hl" id="{sid}_h">{text}</span> under reasonable alternatives…</div>
<div class="sub" style="font-size:30px;left:60px;bottom:30px">— {who}</div></div></div>"""
    js = [st(f"#{sid}_pw", "scale:.7,opacity:0,rotation:-6", 0), tw(f"#{sid}_pw", "scale:1,opacity:1,rotation:-1.5", 0, 0.8, "power3.out"),
          st(f"#{sid}_h", "backgroundSize:'0% 100%'", 0), tw(f"#{sid}_h", "backgroundSize:'100% 100%'", 1.2, 1.0, "power2.inOut"), tw(f"#{sid}_pw", "scale:1.07", 0.8, d, "sine.inOut")]
    return html, "\n".join(js)


def bars(sid, d, **p):
    html = f"""<div class="bar" style="left:420px;top:330px;width:1100px;height:78px"><div class="fill" id="{sid}_a" style="width:0;background:{TEAL}"></div></div>
<div class="bar" style="left:420px;top:560px;width:1100px;height:78px"><div class="fill" id="{sid}_b" style="width:0;background:{RED}"></div></div>"""
    h1, j1 = label(f"{sid}_l1", "METHANE — 4σ  ✓ SOLID", 960, 240, 50, TEAL, 0.3)
    h2, j2 = label(f"{sid}_l2", "DIMETHYL SULFIDE — NOT STATISTICALLY SIGNIFICANT", 960, 470, 50, RED, d * 0.5)
    js = [tw(f"#{sid}_a", "width:'80%'", 0.4, 1.4, "power2.out"), tw(f"#{sid}_b", "width:'7%'", d * 0.5, 1.2, "power2.out")]
    return html + h1 + h2, "\n".join(js) + "\n" + j1 + j2


def binning(sid, d, **p):
    rnd = random.Random(11)
    dots, js = [], []
    for i in range(26):
        x = 260 + i * 56
        y1 = 560 - i * 6 + rnd.randint(-70, 70)
        y2 = 430 + rnd.randint(-70, 70)
        dots.append(f'<div class="dot" id="{sid}_d{i}" style="left:{x}px;top:{y1}px;width:20px;height:20px;background:{CYAN}"></div>')
        js.append(tw(f"#{sid}_d{i}", f"y:{y2 - y1}", d * 0.5, 1.1, "power2.inOut"))
    html = "".join(dots) + f"""<svg class="abs" width="1920" height="1080"><line id="{sid}_l1" x1="240" y1="620" x2="1700" y2="410" stroke="{AMBER}" stroke-width="7"/>
<line id="{sid}_l2" x1="240" y1="440" x2="1700" y2="440" stroke="{RED}" stroke-width="7" opacity="0"/></svg>"""
    h, j = label(f"{sid}_l", "SAME DATA. DIFFERENT GROUPING.", 960, 140, 58, TXT, 0.3)
    h2, j2 = label(f"{sid}_m", "the 'signal' changes", 960, 800, 54, AMBER, d * 0.55)
    js += [tw(f"#{sid}_l1", "opacity:0", d * 0.5, 0.8), tw(f"#{sid}_l2", "opacity:1", d * 0.55, 0.8)]
    return html + h + h2, "\n".join(js) + "\n" + j + j2


def stampbig(sid, d, text="REOPENED", color=RED, **p):
    html = f"""<div class="paperwrap" id="{sid}_pw"><div class="paper" style="width:900px;height:620px;left:-450px;top:-310px"><div class="mast">CASE FILE K2-18b</div><div class="rule"></div>
<div class="gbar" style="left:60px;top:200px;width:700px"></div><div class="gbar" style="left:60px;top:250px;width:620px"></div><div class="gbar" style="left:60px;top:300px;width:740px"></div>
<div class="stamp" id="{sid}_s" style="color:{color};border-color:{color}">{text}</div></div></div><div class="ring" id="{sid}_r" style="left:760px;top:340px;width:400px;height:400px;border-color:{color}"></div>"""
    js = [st(f"#{sid}_pw", "scale:.8,opacity:0", 0), tw(f"#{sid}_pw", "scale:1,opacity:1", 0, 0.5), st(f"#{sid}_s", "scale:3,opacity:0,rotation:-14", 0),
          tw(f"#{sid}_s", "scale:1,opacity:1,rotation:-9", 1.0, 0.18, "power4.in"), tw(f"#{sid}_pw", "y:10", 1.18, 0.06, "none"), tw(f"#{sid}_pw", "y:0", 1.24, 0.1, "none"),
          st(f"#{sid}_r", "scale:.5,opacity:.9", 1.18), tw(f"#{sid}_r", "scale:3.4,opacity:0", 1.18, 1.3), tw(f"#{sid}_pw", "scale:1.06", 1.4, d, "sine.inOut")]
    return html, "\n".join(js)


def radar(sid, d, **p):
    rings = "".join(f'<div class="ring" id="{sid}_r{i}" style="left:760px;top:340px;width:400px;height:400px;border-color:{CYAN}"></div>' for i in range(4))
    html = rings + f'<div class="dot" id="{sid}_b" style="left:1180px;top:430px;width:30px;height:30px;background:{AMBER};box-shadow:0 0 30px {AMBER};opacity:0"></div>'
    js = []
    for i in range(4):
        js.append(st(f"#{sid}_r{i}", "scale:.2,opacity:.8", i * 0.7))
        js.append(tw(f"#{sid}_r{i}", "scale:3.2,opacity:0", i * 0.7, 2.2, "power1.out"))
    js.append(tw(f"#{sid}_b", "opacity:1,scale:1.6", d * 0.55, 0.4))
    h, j = label(f"{sid}_l", "SOMETHING ELSE SURFACES…", 960, 130, 56, CYAN, d * 0.4)
    return html + h, "\n".join(js) + "\n" + j


def archive(sid, d, **p):
    html, js = "", []
    for i in range(7):
        html += f'<div class="card" id="{sid}_c{i}" style="left:{300 + i * 190}px;top:{360 + (i % 2) * 40}px;width:160px;height:300px;opacity:0"><div class="cs" style="font-size:22px">ROSETTA<br>DATA {2014 + i % 3}</div></div>'
        js.append(st(f"#{sid}_c{i}", "opacity:0,y:60", 0)); js.append(tw(f"#{sid}_c{i}", "opacity:.9,y:0", 0.15 * i, 0.5))
    h, j = label(f"{sid}_l", "OLD DATA. SITTING QUIETLY. FOR OVER A YEAR.", 960, 130, 52, TXT, 0.3)
    return html + h, "\n".join(js) + "\n" + j


def reveal(sid, d, **p):
    h, j = label(f"{sid}_a", "THE SAME MOLECULE…", 960, 300, 78, TEAL, 0.3)
    h2, j2 = label(f"{sid}_b", "…FOUND SOMEWHERE LIFELESS", 960, 480, 78, AMBER, d * 0.5)
    glow = f'<div class="glow" id="{sid}_g" style="left:460px;top:60px;width:1000px;height:1000px;background:radial-gradient(circle,rgba(255,183,77,.25),rgba(255,183,77,0) 62%)"></div>'
    return glow + h + h2, st(f"#{sid}_g", "scale:.6,opacity:0", 0) + tw(f"#{sid}_g", "scale:1.1,opacity:1", 0, d, "sine.inOut") + "\n" + j + "\n" + j2


def equation(sid, d, **p):
    parts = [("5σ", AMBER, 0), ("+", DIM, 1), ("DMS", TEAL, 2), ("≠", RED, 3), ("LIFE", TXT, 4)]
    html, js = "", []
    for i, (t, c, k) in enumerate(parts):
        html += f'<div class="lbl" id="{sid}_e{i}" style="left:{110 + i * 350}px;top:360px;width:330px;text-align:center;font-size:150px;font-weight:900;color:{c};opacity:0">{t}</div>'
        js.append(st(f"#{sid}_e{i}", "opacity:0,y:50,scale:.6", 0)); js.append(tw(f"#{sid}_e{i}", "opacity:1,y:0,scale:1", 0.3 + k * (d / 6.5), 0.5, "back.out(1.8)"))
    h, j = label(f"{sid}_l", "EVEN A PERFECT SCORE WOULDN'T PROVE LIFE", 960, 180, 50, DIM, d * 0.7)
    return html + h, "\n".join(js) + "\n" + j


def scales(sid, d, left="CLAIM", right="EVIDENCE", **p):
    html = f"""<svg class="abs" width="1920" height="1080"><rect x="935" y="320" width="50" height="420" fill="#c9d4e0"/><rect x="800" y="740" width="320" height="30" rx="8" fill="#8fa7bd"/>
<g id="{sid}_b" style="transform-origin:960px 320px"><rect x="360" y="312" width="1200" height="16" rx="8" fill="{AMBER}"/>
<line x1="400" y1="328" x2="400" y2="470" stroke="#c9d4e0" stroke-width="5"/><ellipse cx="400" cy="480" rx="150" ry="22" fill="{CYAN}"/><text x="400" y="560" text-anchor="middle" fill="{TXT}" font-family="{FONT}" font-size="40">{left}</text>
<line x1="1520" y1="328" x2="1520" y2="470" stroke="#c9d4e0" stroke-width="5"/><ellipse cx="1520" cy="480" rx="150" ry="22" fill="{TEAL}"/><text x="1520" y="560" text-anchor="middle" fill="{TXT}" font-family="{FONT}" font-size="40">{right}</text></g></svg>"""
    js = [st(f"#{sid}_b", "rotation:-9", 0), tw(f"#{sid}_b", "rotation:6", 0.2, d * 0.35, "sine.inOut"), tw(f"#{sid}_b", "rotation:-3", d * 0.35, d * 0.3, "sine.inOut"), tw(f"#{sid}_b", "rotation:0", d * 0.65, d * 0.3, "elastic.out(1,.5)")]
    return html, "\n".join(js)


def checklist(sid, d, **p):
    items = ["Repeat it", "Independent teams", "Rule out lifeless causes", "Reach five-sigma", "Survive years of scrutiny"]
    html, js = "", []
    for i, t in enumerate(items):
        html += f'<div class="lbl" id="{sid}_i{i}" style="left:520px;top:{210 + i * 130}px;width:1000px;text-align:left;font-size:62px;color:{TXT};opacity:0"><span style="color:{TEAL}">✓</span>&nbsp; {t}</div>'
        js.append(st(f"#{sid}_i{i}", "opacity:0,x:-80", 0)); js.append(tw(f"#{sid}_i{i}", "opacity:1,x:0", 0.4 + i * (d - 1.2) / 5, 0.5))
    return html, "\n".join(js)


def atoms(sid, d, **p):
    rnd = random.Random(2)
    html, js = "", []
    for i in range(60):
        c = [("#9aa7b4", "C"), ("#e8f4ff", "H"), (RED, "O")][i % 3]
        x, y = rnd.randint(100, 1800), rnd.randint(100, 900)
        html += f'<div class="dot" id="{sid}_a{i}" style="left:{x}px;top:{y}px;width:{36 + (i % 3) * 8}px;height:{36 + (i % 3) * 8}px;background:{c[0]};opacity:.9;box-shadow:0 0 18px {c[0]}"></div>'
        js.append(tw(f"#{sid}_a{i}", f"x:{rnd.randint(-120, 120)},y:{rnd.randint(-120, 120)}", 0, d, "sine.inOut"))
    h, j = label(f"{sid}_l", "CARBON · HYDROGEN · OXYGEN", 960, 130, 64, TXT, 0.4)
    h2, j2 = label(f"{sid}_m", "common everywhere", 960, 860, 54, AMBER, d * 0.4)
    return html + h + h2, "\n".join(js) + "\n" + j + j2


def collide(sid, d, **p):
    html = f"""<div class="orb" id="{sid}_o" style="left:410px;top:-60px;width:1100px;height:1100px">
<div class="dot" id="{sid}_a" style="left:100px;top:520px;width:90px;height:90px;background:radial-gradient(circle at 35% 30%,#fff,#7ec8ff);box-shadow:0 0 40px #7ec8ff"></div>
<div class="dot" id="{sid}_b" style="left:910px;top:520px;width:90px;height:90px;background:radial-gradient(circle at 35% 30%,#fff,#7ec8ff);box-shadow:0 0 40px #7ec8ff"></div></div>
<div class="flash" id="{sid}_f"></div><div class="glow" id="{sid}_g" style="left:560px;top:140px;width:800px;height:800px;background:radial-gradient(circle,rgba(255,200,80,.9),rgba(255,160,40,0) 62%);opacity:0"></div>"""
    t1 = d * 0.6
    h, j = label(f"{sid}_l", "TWO DEAD STARS COLLIDE", 960, 90, 60, TXT, 0.3)
    h2, j2 = label(f"{sid}_m", "THE FORGE OF GOLD", 960, 900, 64, AMBER, t1 + 0.4)
    js = [tw(f"#{sid}_o", "rotation:1300", 0, t1, "power2.in"), tw(f"#{sid}_a", "x:340", 0, t1, "power2.in"), tw(f"#{sid}_b", "x:-340", 0, t1, "power2.in"),
          st(f"#{sid}_f", "opacity:0", 0), tw(f"#{sid}_f", "opacity:.9", t1, 0.1, "none"), tw(f"#{sid}_f", "opacity:0", t1 + 0.1, 1.0),
          tw(f"#{sid}_g", "opacity:1,scale:1.3", t1, 1.2), tw(f"#{sid}_a", "opacity:0", t1, 0.05, "none"), tw(f"#{sid}_b", "opacity:0", t1, 0.05, "none")]
    return html + h + h2, "\n".join(js) + "\n" + j + j2


def scale_tg(sid, d, **p):
    html = f"""<svg class="abs" width="1920" height="1080"><rect x="935" y="360" width="50" height="380" fill="#c9d4e0"/><rect x="800" y="740" width="320" height="30" rx="8" fill="#8fa7bd"/>
<g id="{sid}_b" style="transform-origin:960px 360px"><rect x="400" y="352" width="1120" height="16" rx="8" fill="{AMBER}"/>
<g transform="translate(560 430)"><rect x="-8" y="0" width="16" height="70" fill="#6b4630"/><circle cx="0" cy="-20" r="55" fill="{TEAL}"/><circle cx="-38" cy="10" r="35" fill="#16c9a0"/><circle cx="38" cy="10" r="35" fill="#16c9a0"/></g>
<g transform="translate(1360 450)"><polygon points="-60,40 -30,-30 40,-40 70,20 20,50" fill="{AMBER}"/><polygon points="-30,-30 40,-40 20,0" fill="#ffd98a"/></g></g></svg>"""
    h, j = label(f"{sid}_l", "WHICH IS RARER?", 960, 130, 66, TXT, 0.3)
    h2, j2 = label(f"{sid}_m", "an ordinary tree may outweigh gold", 960, 860, 54, TEAL, d * 0.55)
    js = [st(f"#{sid}_b", "rotation:0", 0), tw(f"#{sid}_b", "rotation:-8", d * 0.5, 1.6, "elastic.out(1,.6)")]
    return html + h + h2, "\n".join(js) + "\n" + j + j2


def twodots(sid, d, **p):
    html = f"""<svg class="abs" width="1920" height="1080"><line id="{sid}_ln" x1="560" y1="470" x2="1360" y2="470" stroke="{TEAL}" stroke-width="5" stroke-dasharray="800" stroke-dashoffset="800"/></svg>
<div class="dot" id="{sid}_a" style="left:480px;top:390px;width:160px;height:160px;background:radial-gradient(circle at 35% 30%,#9fe8ff,#2a7fd0);box-shadow:0 0 60px #4fc3f7"></div>
<div class="dot" id="{sid}_b" style="left:1280px;top:390px;width:160px;height:160px;background:radial-gradient(circle at 35% 30%,#7be8d6,#168a9b);box-shadow:0 0 60px {TEAL}"></div>"""
    h, j = label(f"{sid}_l", "THE UNIVERSE DID THE RARE THING — TWICE", 960, 750, 56, AMBER, d * 0.45)
    js = [st(f"#{sid}_b", "opacity:0,scale:.3", 0), tw(f"#{sid}_b", "opacity:1,scale:1", d * 0.2, 0.9, "back.out(1.5)"), tw(f"#{sid}_ln", "strokeDashoffset:0", d * 0.35, 1.0)]
    return html + h, "\n".join(js) + "\n" + j


def instruments(sid, d, **p):
    html, js = "", []
    for i, (n, c) in enumerate([("NIRISS", CYAN), ("NIRSpec", TEAL), ("MIRI", AMBER)]):
        html += f'<div class="card" id="{sid}_c{i}" style="left:{200 + i * 560}px;top:330px;width:480px;height:300px;opacity:0"><div class="ct" style="color:{c};font-size:68px">{n}</div><div class="cs">JWST instrument {i + 1}</div></div>'
        js.append(st(f"#{sid}_c{i}", "opacity:0,y:50", 0)); js.append(tw(f"#{sid}_c{i}", "opacity:1,y:0", 0.3 + i * (d / 3.6), 0.5, "back.out(1.6)"))
    h, j = label(f"{sid}_l", "ONE PLANET. THREE INSTRUMENTS. AGAIN AND AGAIN.", 960, 150, 52, TXT, 0.3)
    return html + h, "\n".join(js) + "\n" + j


def ladder(sid, d, **p):
    html = f"""<div class="bar" style="left:860px;top:110px;width:200px;height:620px"><div class="fill" id="{sid}_f" style="bottom:0;top:auto;width:100%;height:5%;background:{TEAL}"></div></div>"""
    h, j = label(f"{sid}_l", "BIOSIGNATURE STRENGTH", 960, 760, 50, TXT, 0.3)
    h2, j2 = label(f"{sid}_m", "STRONGEST EVER PROPOSED", 1480, 130, 46, AMBER, d * 0.7, 700, "center", 700)
    return html + h + h2, tw(f"#{sid}_f", "height:'96%'", 0.4, d * 0.7, "power2.inOut") + "\n" + j + "\n" + j2


def gauge(sid, d, **p):
    html = f"""<div class="bar" style="left:260px;top:430px;width:1400px;height:80px"><div class="fill" id="{sid}_f" style="width:0;background:{AMBER}"></div></div>
<div class="tick" style="left:{260 + 1400 * 3 / 5:.0f}px;top:400px;height:140px;background:{AMBER}"></div><div class="tick" style="left:1658px;top:400px;height:140px;background:{RED}"></div>"""
    h1, j1 = label(f"{sid}_a", "WHAT THEY HAVE: 3σ", 260 + 1400 * 3 / 5, 320, 46, AMBER, 1.8, 700, "center", 600)
    h2, j2 = label(f"{sid}_b", "THE BAR: 5σ", 1500, 320, 46, RED, 2.6, 700, "center", 600)
    h3, j3 = label(f"{sid}_c", "nowhere near the bar", 960, 650, 66, TXT, d * 0.6)
    return html + h1 + h2 + h3, tw(f"#{sid}_f", "width:'60%'", 0.4, 1.6, "power2.inOut") + "\n" + j1 + j2 + j3


def target(sid, d, **p):
    rnd = random.Random(8)
    html, js = "", []
    for i in range(70):
        html += f'<div class="dot" style="left:{rnd.randint(120, 1800)}px;top:{rnd.randint(110, 880)}px;width:{rnd.randint(8, 14)}px;height:{rnd.randint(8, 14)}px;background:#7a93ad;opacity:.6"></div>'
    html += f'<div class="dot" id="{sid}_t" style="left:1180px;top:430px;width:34px;height:34px;background:{TEAL};box-shadow:0 0 36px {TEAL}"></div><div class="ring" id="{sid}_r" style="left:1097px;top:347px;width:200px;height:200px;border-color:{TEAL}"></div>'
    h, j = label(f"{sid}_l", "OF ALL THE WORLDS, ONLY A HANDFUL CAN BE STUDIED THIS WAY", 960, 110, 48, TXT, 0.3)
    js = [st(f"#{sid}_r", "scale:3,opacity:0", 0), tw(f"#{sid}_r", "scale:1,opacity:1", d * 0.35, 0.8, "power3.out"), tw(f"#{sid}_r", "scale:1.3", d * 0.35 + 0.8, d, "sine.inOut")]
    return html + h, "\n".join(js) + "\n" + j


def twotrials(sid, d, **p):
    return bigtext(sid, d, "THE FIRST TRIAL", AMBER, "a bigger one is coming", 190)


KINDS = {k: v for k, v in globals().items() if callable(v) and k in (
    "counter99 news titlecard glare lighthouse dipgraph transit align3 rocket planetfield wheels orbit_fast triple bigtext fade_signal trust bell docquote bars binning "
    "stampbig radar archive reveal equation scales checklist atoms collide scale_tg twodots instruments ladder gauge target twotrials").split()}
