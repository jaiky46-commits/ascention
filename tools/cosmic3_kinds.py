"""Code-built animated scenes for Unsolved Universe Ep.3 "The Planet Still Inside You" (HyperFrames HTML + GSAP).
Copied from the cosmic2_kinds pattern. Every kind(sid, d, at=None, **p) -> (html, js).
`js` uses local times T(t) that the builder rewrites to absolute seconds. `at` = list of LOCAL times (seconds from the
shot start) of the words the scene must hit; the builder resolves them from words.json (within 2 frames).
Rules: no callbacks, no infinite repeats, text 'changes' are stacked spans toggled with tl.set, scene text stays above y=870.
Chapter motifs: chirp line (open/ch3), iron wall (ch1), glowing gold (ch2/3/7), blobs under Africa & Pacific (ch6).
"""
import math, random
from cosmic_kinds import tw, st, seq, stars_burst, label, TEAL, CYAN, AMBER, RED, TXT, DIM, FONT  # noqa
from cosmic2_kinds import J, pop, rise, glowdiv, dotdiv, txt, particles, box, qcard as qcard2, GOLD, VIOLET, PINK, BLUE  # noqa

IRON = "#c7cdd6"
MANTLE = "#d9772b"


def A(at, i, dflt):
    try:
        v = at[i]
        return dflt if v is None else max(0.05, v)
    except (TypeError, IndexError):
        return dflt


def kin(sid, text, x, y, size, col, t, stag=0.06, w=1760, weight=900, extra="", glow=True):
    """Kinetic text built word by word (flip up from below with blur), never a plain centred fade."""
    words = text.split(" ")
    sh = f"text-shadow:0 0 50px {col}88,0 6px 24px rgba(0,0,0,.8);" if glow else ""
    html = f'<div class="lbl" style="left:{x - w / 2:.0f}px;top:{y}px;width:{w}px;text-align:center;font-size:{size}px;font-weight:{weight};color:{col};line-height:1.08;{sh}{extra}">'
    html += "".join(f'<span id="{sid}_k{i}" style="display:inline-block;opacity:0;margin:0 .13em">{wd}</span>' for i, wd in enumerate(words)) + "</div>"
    js = []
    for i in range(len(words)):
        js += [st(f"#{sid}_k{i}", "opacity:0,y:50,rotationX:-80,filter:'blur(8px)'", 0),
               tw(f"#{sid}_k{i}", "opacity:1,y:0,rotationX:0,filter:'blur(0px)'", t + i * stag, 0.45, "back.out(1.6)")]
    return html, J(*js)


def stamp(sid, text, x, y, col, t, size=90, rot=-8):
    html = f'<div class="stamp" id="{sid}" style="left:{x}px;top:{y}px;color:{col};border-color:{col};font-size:{size}px;opacity:0;transform:rotate({rot}deg)">{text}</div>'
    js = J(st(f"#{sid}", "opacity:0,scale:2.6,xPercent:-50", 0), tw(f"#{sid}", "opacity:1,scale:1", t, 0.28, "power4.in"), tw(f"#{sid}", "scale:1.04", t + .3, 1.5, "sine.inOut"))
    return html, js


def hud(sid, text, t, col=CYAN):
    """Small top-left kicker, typed in."""
    n = len(text)
    html = f'<div class="lbl" id="{sid}" style="left:70px;top:64px;font-size:30px;font-weight:800;color:{col};letter-spacing:6px;opacity:0;white-space:nowrap;overflow:hidden">{text}</div>'
    return html, J(st(f"#{sid}", "opacity:1,width:0", 0), tw(f"#{sid}", f"width:{n * 26 + 40}", t, min(1.2, n * .04), "none"))


def atom(sid, x, y, r, sym, col, txtcol="#0b1520", fs=None):
    """A labelled atom as ONE element (the symbol moves/scales with the ball). `sid_s` is kept as an inner hook."""
    fs = fs or int(r * 0.9)
    return (f'<div id="{sid}" style="position:absolute;left:{x - r:.0f}px;top:{y - r:.0f}px;width:{2 * r:.0f}px;height:{2 * r:.0f}px;border-radius:50%;'
            f'background:radial-gradient(circle at 35% 30%,#fff,{col} 62%,#1b2430);box-shadow:0 0 {r}px {col}">'
            f'<div id="{sid}_s" style="position:absolute;left:0;top:{r - fs * .62:.0f}px;width:{2 * r:.0f}px;text-align:center;font-family:Segoe UI,sans-serif;font-size:{fs}px;font-weight:900;color:{txtcol}">{sym}</div></div>')


def tile(sid, x, y, sym, num, col, s=150, name=""):
    return (f'<div id="{sid}" style="position:absolute;left:{x - s / 2:.0f}px;top:{y - s / 2:.0f}px;width:{s}px;height:{s}px;border-radius:16px;border:5px solid {col};'
            f'background:linear-gradient(145deg,rgba(255,255,255,.10),rgba(0,0,0,.35));box-shadow:0 0 40px {col}66;opacity:0">'
            f'<div class="lbl" style="left:12px;top:6px;font-size:{s * .17:.0f}px;color:{col};font-weight:700">{num}</div>'
            f'<div class="lbl" style="left:0;top:{s * .22:.0f}px;width:{s - 10}px;text-align:center;font-size:{s * .44:.0f}px;font-weight:900;color:#fff">{sym}</div>'
            f'<div class="lbl" style="left:0;top:{s * .72:.0f}px;width:{s - 10}px;text-align:center;font-size:{s * .13:.0f}px;color:{DIM};font-weight:700">{name}</div></div>')


def earth_xsec(sid, cx, cy, R, young=False):
    """Cut-away Earth: crust, mantle, outer core, inner core (concentric)."""
    m1, m2 = ("#ff7a2a", "#7a1f05") if young else ("#e8892f", "#8a3a10")
    return (f'<div id="{sid}" style="position:absolute;left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px">'
            f'<div class="dot" style="left:0;top:0;width:{2 * R}px;height:{2 * R}px;background:radial-gradient(circle,{m1} 30%,{m2} 100%);box-shadow:0 0 80px rgba(255,120,40,.35),inset 0 0 0 {R * .03:.0f}px #3d5a73"></div>'
            f'<div class="dot" style="left:{R * .45:.0f}px;top:{R * .45:.0f}px;width:{R * 1.1:.0f}px;height:{R * 1.1:.0f}px;background:radial-gradient(circle,#ffe08a,#f2a33a 70%,#b35f12)"></div>'
            f'<div class="dot" style="left:{R * .8:.0f}px;top:{R * .8:.0f}px;width:{R * .4:.0f}px;height:{R * .4:.0f}px;background:radial-gradient(circle,#fff,#ffe9a8)"></div></div>')


def chirp_path(x0, x1, yc, amp0=8, amp1=230, n=900, cycles=34, ring=0.06):
    """Gravitational-wave chirp: frequency and amplitude climb until the merger, short ring-down, then flat."""
    pts, ph = [], 0.0
    xm = x0 + (x1 - x0) * (1 - ring - 0.08)
    for i in range(n + 1):
        u = i / n; x = x0 + (x1 - x0) * u
        if x <= xm:
            v = (x - x0) / (xm - x0)
            tau = max(1e-3, 1 - v * 0.985)
            f = tau ** (-3 / 8); a = min(amp1, amp0 * tau ** (-1 / 4) * 1.0 + (amp1 - amp0) * v ** 6)
            ph += f * 0.075 * cycles / 34
            y = yc + a * math.sin(ph)
        else:
            k = (x - xm) / ((x1 - x0) * (ring + 0.08))
            a = amp1 * math.exp(-k * 14)
            ph += 1.3
            y = yc + a * math.sin(ph)
        pts.append(f"{x:.1f},{y:.1f}")
    return "M" + " L".join(pts)


# ======================================================================= COLD OPEN
def stretch(sid, d, at=None, **p):
    t_st, t_sq, t_less = A(at, 0, 1.0), A(at, 1, 1.6), A(at, 2, 2.6)
    cx, cy = 520, 760
    html = (f'<svg class="abs" width="1920" height="1080"><defs><linearGradient id="{sid}_lg" x1="0" x2="1"><stop offset="0" stop-color="#ff5b5b"/><stop offset="1" stop-color="#ffb3b3"/></linearGradient></defs>'
            f'<g id="{sid}_ax" style="transform-origin:{cx}px {cy}px"><rect x="{cx}" y="{cy - 18}" width="700" height="36" rx="18" fill="#1b3048" stroke="#4d7194" stroke-width="3"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx + 700}" y2="{cy}" stroke="url(#{sid}_lg)" stroke-width="5" style="filter:drop-shadow(0 0 10px #ff5b5b)"/></g>'
            f'<g id="{sid}_ay" style="transform-origin:{cx}px {cy}px"><rect x="{cx - 18}" y="{cy - 560}" width="36" height="560" rx="18" fill="#1b3048" stroke="#4d7194" stroke-width="3"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - 560}" stroke="#ff5b5b" stroke-width="5" style="filter:drop-shadow(0 0 10px #ff5b5b)"/></g>'
            f'<rect x="{cx - 50}" y="{cy - 50}" width="100" height="100" rx="14" fill="#2a4560" stroke="{CYAN}" stroke-width="4"/></svg>')
    # passing gravitational wave: rings sweeping across
    for q in range(3):
        html += f'<div class="ring" id="{sid}_r{q}" style="left:{1500 - 300}px;top:{300 - 300}px;width:600px;height:600px;border-width:4px;border-color:rgba(179,136,255,.55)"></div>'
    js = []
    for q in range(3):
        t = t_st - 0.6 + q * 0.7
        js += [st(f"#{sid}_r{q}", "opacity:0,scale:.2", 0), tw(f"#{sid}_r{q}", "opacity:.9,scale:1", t, .3, "none"), tw(f"#{sid}_r{q}", "opacity:0,scale:4.5", t + .3, 2.0, "power1.out")]
    # stretch / squeeze, exaggerated "for the eye" with a note
    seqs = [(t_st, "scaleX:1.07", "scaleY:.93"), (t_sq, "scaleX:.93", "scaleY:1.07"), (t_sq + .55, "scaleX:1.05", "scaleY:.95"), (t_sq + 1.1, "scaleX:.97", "scaleY:1.03"), (t_less, "scaleX:1", "scaleY:1")]
    for t, sx, sy in seqs:
        js += [tw(f"#{sid}_ax", sx, t, .45, "sine.inOut"), tw(f"#{sid}_ay", sy, t, .45, "sine.inOut")]
    h1, j1 = kin(f"{sid}_a", "SPACE ITSELF STRETCHES…", 1300, 100, 64, VIOLET, t_st - .2, w=1100)
    h2, j2 = kin(f"{sid}_b", "…AND SQUEEZES", 1300, 190, 64, CYAN, t_sq, w=1100)
    # proton magnifier
    html += (f'<div id="{sid}_mg" style="position:absolute;left:1340px;top:400px;width:420px;height:420px;border-radius:50%;border:6px solid {GOLD};background:radial-gradient(circle,#132a44,#06101c);box-shadow:0 0 60px {GOLD}55;opacity:0">'
             f'<div class="dot" style="left:150px;top:150px;width:120px;height:120px;background:radial-gradient(circle at 35% 30%,#fff,#ff6d6d 60%,#7a1010);box-shadow:0 0 40px #ff6d6d"></div>'
             f'<div style="position:absolute;left:150px;top:300px;width:120px;height:6px;background:{GOLD}"></div>'
             f'<div class="lbl" style="left:0;top:315px;width:420px;text-align:center;font-size:30px;color:{GOLD};font-weight:800">one proton</div></div>')
    h3, j3 = kin(f"{sid}_c", "LESS THAN THE WIDTH OF A PROTON", 1300, 300, 50, GOLD, t_less, w=1100)
    js += [st(f"#{sid}_mg", "opacity:0,scale:.1,rotation:-90", 0), tw(f"#{sid}_mg", "opacity:1,scale:1,rotation:0", t_less - .1, .6, "back.out(1.6)")]
    html += txt(f"{sid}_n", "(motion exaggerated)", 300, 815, 24, DIM, 600, 400)
    js += [rise(f"#{sid}_n", t_st + .3, 10)]
    return html + h1 + h2 + h3, J(*js, j1, j2, j3)


def chirp(sid, d, at=None, mode="open", **p):
    """Motif: the rising chirp line. mode=open: noise -> chirp -> silence. mode=decode: chirp -> 'two neutron stars', distance."""
    X0, X1, Y = 140, 1780, 470
    path = chirp_path(X0, X1, Y)
    rnd = random.Random(5)
    noise = ""
    for q in range(4):
        pts = " L".join(f"{X0 + i * 8},{Y + rnd.uniform(-1, 1) * 26 * (1 + .6 * math.sin(i / 9)):.0f}" for i in range((X1 - X0) // 8 + 1))
        noise += f'<path id="{sid}_n{q}" d="M{pts}" fill="none" stroke="#5f7e9c" stroke-width="2.5" opacity="0"/>'
    html = (f'<svg class="abs" width="1920" height="1080">'
            + "".join(f'<line x1="{X0}" y1="{Y + k * 90}" x2="{X1}" y2="{Y + k * 90}" stroke="#16304a" stroke-width="2"/>' for k in (-3, -2, -1, 1, 2, 3))
            + noise + f'<path id="{sid}_c" d="{path}" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linejoin="round" stroke-dasharray="9000" stroke-dashoffset="9000" style="filter:drop-shadow(0 0 14px {GOLD})"/>'
            f'<line id="{sid}_flat" x1="{X1 - 120}" y1="{Y}" x2="{X1 + 40}" y2="{Y}" stroke="{GOLD}" stroke-width="7" opacity="0"/></svg>'
            + dotdiv(f"{sid}_pen", X0, Y, 13, "#fff", f"box-shadow:0 0 30px 10px {GOLD}"))
    js = []
    if mode == "open":
        t_rise, t_chirp, t_hund, t_stop = A(at, 0, .8), A(at, 1, 3.0), A(at, 2, 4.2), A(at, 3, 6.6)
        for k in range(int(d / 0.1)):
            q = k % 4; t = k * 0.1
            js += [st(f"#{sid}_n{q}", f"opacity:{.85 if t < t_stop else .25}", t), st(f"#{sid}_n{q}", "opacity:0", t + .1)]
        js += [tw(f"#{sid}_c", "strokeDashoffset:600", t_rise, t_stop - t_rise, "power1.in"), tw(f"#{sid}_c", "strokeDashoffset:0", t_stop - .05, .25, "none"),
               st(f"#{sid}_pen", "x:0", 0), tw(f"#{sid}_pen", f"x:{(X1 - X0) * .86:.0f}", t_rise, t_stop - t_rise, "power1.in"), tw(f"#{sid}_pen", "opacity:0", t_stop + .1, .2)]
        h1, j1 = hud(f"{sid}_h", "LIGO · VIRGO  —  DETECTOR OUTPUT", 0.1)
        h2, j2 = kin(f"{sid}_a", "A RISING CHIRP", 960, 110, 74, GOLD, t_chirp - .1, w=1400)
        hs, js_ = seq(f"{sid}_s", ["0 s", "10 s", "25 s", "40 s", "55 s", "70 s", "85 s", "100 s"], t_rise, max(.5, t_stop - t_rise),
                      f"left:1440px;top:640px;width:400px;text-align:right;font-size:72px;color:{CYAN}")
        h3, j3 = kin(f"{sid}_z", "SILENCE.", 960, 700, 90, "#fff", t_stop + .1, w=1200)
        js += [tw(f"#{sid}_c", "opacity:.35", t_stop + .9, .8)]
        return html + h1 + h2 + hs + h3, J(*js, j1, j2, js_, j3)
    t_col, t_two, t_hund = A(at, 0, 1.0), A(at, 1, 2.5), A(at, 2, 4.4)
    js += [tw(f"#{sid}_c", "strokeDashoffset:0", 0.1, max(.6, t_col - .2), "power1.in"), st(f"#{sid}_pen", "opacity:0", 0)]
    html += txt(f"{sid}_l", "the shape = what collided", 960, 70, 48, DIM, 700, 1200)
    js.append(rise(f"#{sid}_l", 0.2))
    for q, xx in enumerate((760, 1160)):
        html += dotdiv(f"{sid}_ns{q}", xx, 210, 46, "radial-gradient(circle at 35% 30%,#fff,#9fd8ff 55%,#2a5e9a)", "box-shadow:0 0 50px #8fd0ff")
        js += [st(f"#{sid}_ns{q}", "opacity:0,scale:0", 0), tw(f"#{sid}_ns{q}", "opacity:1,scale:1", t_two + q * .15, .5, "back.out(2)")]
    h1, j1 = kin(f"{sid}_a", "TWO NEUTRON STARS", 960, 650, 80, CYAN, t_two, w=1500)
    h2, j2 = kin(f"{sid}_b", "≈ 130 MILLION LIGHT YEARS AWAY", 960, 760, 54, GOLD, t_hund, w=1500)
    js += [tw(f"#{sid}_c", "opacity:.4", t_two - .1, .5)]
    return html + h1 + h2, J(*js, j1, j2)


def later17(sid, d, at=None, **p):
    t_one, t_later = A(at, 0, .1), A(at, 1, 1.5)
    X0, X1, Y = 260, 1660, 640
    html = (f'<svg class="abs" width="1920" height="1080"><line x1="{X0}" y1="{Y}" x2="{X1}" y2="{Y}" stroke="#35506b" stroke-width="6" stroke-linecap="round"/>'
            f'<line id="{sid}_tr" x1="{X0}" y1="{Y}" x2="{X1}" y2="{Y}" stroke="{CYAN}" stroke-width="6" stroke-dasharray="{X1 - X0}" stroke-dashoffset="{X1 - X0}"/>'
            f'<path d="M{X0 - 120},{Y} ' + " ".join(f"L{X0 - 120 + i * 3},{Y - math.sin(i * i / 180) * min(60, i * .9):.0f}" for i in range(41)) + f'" stroke="{GOLD}" stroke-width="5" fill="none"/></svg>')
    html += txt(f"{sid}_g", "GRAVITATIONAL WAVE", X0, Y + 40, 30, GOLD, 800, 420) + txt(f"{sid}_m", "GAMMA RAYS?", X1, Y + 40, 30, VIOLET, 800, 420)
    html += f'<div id="{sid}_mk" style="position:absolute;left:{X1 - 5}px;top:{Y - 70}px;width:10px;height:140px;border-radius:5px;background:{VIOLET};box-shadow:0 0 30px {VIOLET};opacity:0"></div>'
    html += dotdiv(f"{sid}_ph", X0, Y, 12, "#fff", f"box-shadow:0 0 24px 8px {CYAN}")
    vals = [f"{v / 10:.1f}" for v in range(18)]
    hs, js_ = seq(f"{sid}_s", vals, t_one, max(.6, t_later - t_one + .2), f"left:0;top:200px;width:1920px;text-align:center;font-size:230px;color:#fff;text-shadow:0 0 60px {CYAN}")
    html += txt(f"{sid}_sec", "SECONDS LATER", 960, 470, 56, CYAN, 900, 1000)
    js = [tw(f"#{sid}_tr", "strokeDashoffset:0", t_one, max(.6, t_later - t_one + .2), "none"), tw(f"#{sid}_ph", f"x:{X1 - X0}", t_one, max(.6, t_later - t_one + .2), "none"),
          rise(f"#{sid}_g", .1, 20), pop(f"#{sid}_mk", t_later + .3, .4, .2), rise(f"#{sid}_m", t_later + .4, 20), rise(f"#{sid}_sec", t_later + .1, 30)]
    h1, j1 = hud(f"{sid}_h", "AUG 17 2017 · 12:41:06 UTC", .05, VIOLET)
    return html + hs + h1, J(*js, js_, j1)


def swing(sid, d, **p):
    tx, ty = 1340, 230
    html = glowdiv(f"{sid}_tg", tx, ty, 160, "255,214,120", .7) + dotdiv(f"{sid}_t", tx, ty, 14, "#fff", "box-shadow:0 0 40px 14px #ffd166")
    js = [st(f"#{sid}_tg", "opacity:0,scale:.3", 0), tw(f"#{sid}_tg", "opacity:1,scale:1", .2, .8), st(f"#{sid}_t", "scale:0", 0), tw(f"#{sid}_t", "scale:1", .2, .5, "back.out(3)")]
    rnd = random.Random(9)
    for q in range(8):
        x = 160 + q * 220; y = 790 - (q % 2) * 30
        ang = math.degrees(math.atan2(tx - x, -(ty - y)))
        a0 = rnd.choice([-70, -50, 40, 65, -30, 55])
        html += (f'<div id="{sid}_b{q}" style="position:absolute;left:{x - 3}px;top:{y - 900}px;width:6px;height:900px;transform-origin:3px 900px;background:linear-gradient(rgba(255,214,120,0),rgba(255,214,120,.35));opacity:0"></div>'
                 f'<div id="{sid}_s{q}" style="position:absolute;left:{x - 30}px;top:{y - 110}px;width:60px;height:110px;transform-origin:30px 110px">'
                 f'<div style="position:absolute;left:14px;top:0;width:32px;height:90px;border-radius:8px;background:linear-gradient(90deg,#9fb7cc,#e8f2fb);box-shadow:0 0 18px rgba(160,200,255,.5)"></div></div>'
                 f'<div style="position:absolute;left:{x - 60}px;top:{y}px;width:120px;height:44px;border-radius:60px 60px 8px 8px;background:#203a54;border:3px solid #3e6283"></div>')
        t = .5 + q * .18
        js += [st(f"#{sid}_s{q}", f"rotation:{a0}", 0), tw(f"#{sid}_s{q}", f"rotation:{ang:.1f}", t, 1.1, "back.out(1.4)"),
               st(f"#{sid}_b{q}", f"rotation:{ang:.1f},opacity:0", 0), tw(f"#{sid}_b{q}", "opacity:1", t + 1.0, .5)]
    h1, j1 = kin(f"{sid}_a", "EVERY MAJOR TELESCOPE TURNS TO LOOK", 760, 120, 58, TXT, .3, w=1300)
    return html + h1, J(*js, j1)


def sixty(sid, d, at=None, **p):
    t60 = A(at, 0, 2.5)
    X0, X1, Y = 260, 1660, 560
    html = (f'<div class="bar" style="left:{X0}px;top:{Y - 30}px;width:{X1 - X0}px;height:60px"><div class="fill" id="{sid}_f" style="width:100%;background:linear-gradient(90deg,{CYAN},{GOLD});transform-origin:0 50%"></div></div>')
    html += txt(f"{sid}_a", "1957", X0 + 60, Y + 60, 54, CYAN, 900, 300) + txt(f"{sid}_b", "2017", X1 - 60, Y + 60, 54, GOLD, 900, 300)
    html += txt(f"{sid}_q", "A QUESTION PHYSICS WAS STUCK ON", 960, 210, 54, TXT, 800, 1600)
    hs, js_ = seq(f"{sid}_n", ["0", "10", "20", "30", "40", "50", "60 YEARS"], .4, max(.8, t60 - .4), f"left:0;top:300px;width:1920px;text-align:center;font-size:150px;color:{GOLD};text-shadow:0 0 50px {GOLD}88")
    js = [st(f"#{sid}_f", "scaleX:0", 0), tw(f"#{sid}_f", "scaleX:1", .4, max(.8, t60 - .4), "power1.inOut"), rise(f"#{sid}_a", .2), rise(f"#{sid}_b", t60), rise(f"#{sid}_q", .1)]
    return html + hs, J(*js, js_)


def threethings(sid, d, at=None, **p):
    tq, tg, ti, tgr = A(at, 0, .1), A(at, 1, 2.6), A(at, 2, 4.9), A(at, 3, 7.3)
    h0, j0 = kin(f"{sid}_q", "WHERE DOES GOLD COME FROM?", 960, 90, 76, GOLD, tq, w=1700)
    html, js = h0, [j0]
    cells = [(400, "THE GOLD", "in your ring", GOLD, tg), (960, "THE IRON", "in your blood", RED, ti), (1520, "THE GROUND", "under your feet", MANTLE, tgr)]
    for q, (x, a, b, c, t) in enumerate(cells):
        inner = ""
        if q == 0:
            inner = (f'<svg width="300" height="300" style="position:absolute;left:0;top:0"><ellipse cx="150" cy="160" rx="110" ry="58" fill="none" stroke="#f6c64a" stroke-width="30"/>'
                     f'<ellipse cx="150" cy="160" rx="110" ry="58" fill="none" stroke="#fff3c0" stroke-width="6" stroke-dasharray="60 420" id="{sid}_gl"/></svg>')
            js.append(tw(f"#{sid}_gl", "strokeDashoffset:-480", t + .3, max(.5, d - t), "none"))
        elif q == 1:
            inner = (f'<svg width="300" height="300" style="position:absolute;left:0;top:0"><path d="M150,40 C200,120 240,170 240,205 A90,90 0 0 1 60,205 C60,170 100,120 150,40 Z" fill="#c62828" stroke="#ff8a80" stroke-width="5"/></svg>'
                     f'<div class="lbl" style="left:0;top:160px;width:300px;text-align:center;font-size:66px;font-weight:900;color:#fff">Fe</div>')
        else:
            inner = "".join(f'<div style="position:absolute;left:30px;top:{70 + k * 50}px;width:240px;height:{46}px;border-radius:8px;background:{["#6b8f3a", "#8a5a2b", "#b0652b", "#d9772b"][k]}"></div>' for k in range(4))
        html += (f'<div id="{sid}_c{q}" style="position:absolute;left:{x - 150}px;top:260px;width:300px;height:520px;opacity:0">{inner}'
                 f'<div class="lbl" style="left:-60px;top:330px;width:420px;text-align:center;font-size:52px;font-weight:900;color:{c}">{a}</div>'
                 f'<div class="lbl" style="left:-60px;top:400px;width:420px;text-align:center;font-size:36px;color:{TXT}">{b}</div></div>')
        js += [st(f"#{sid}_c{q}", "opacity:0,y:120,rotationY:80", 0), tw(f"#{sid}_c{q}", "opacity:1,y:0,rotationY:0", t, .6, "back.out(1.5)"),
               tw(f"#{sid}_c{q}", f"y:{-10 if q % 2 else 10}", t + .6, max(.5, d - t), "sine.inOut")]
    return html, J(*js)


def caseclosed(sid, d, at=None, a="CASE CLOSED?", b="NOT QUITE.", c="", **p):
    ta, tb, tc = A(at, 0, .5), A(at, 1, 2.6), A(at, 2, 4.5)
    sz = min(120, int(1650 / (len(a) * 0.8)))
    lw = min(1750, len(a) * sz * 0.74)
    html = txt(f"{sid}_a", a, 960, 260 + (120 - sz) // 2, sz, DIM, 900, 1800)
    html += f'<div id="{sid}_x" style="position:absolute;left:{960 - lw / 2:.0f}px;top:335px;width:{lw:.0f}px;height:14px;background:{RED};border-radius:7px;transform-origin:0 50%;box-shadow:0 0 24px {RED}"></div>'
    h1, j1 = kin(f"{sid}_b", b, 960, 470, min(120, int(1650 / (len(b) * 0.8))), AMBER, tb, w=1800)
    js = [st(f"#{sid}_a", "opacity:0,scale:1.4", 0), tw(f"#{sid}_a", "opacity:1,scale:1", ta - .3, .5, "expo.out"), st(f"#{sid}_x", "scaleX:0", 0),
          tw(f"#{sid}_x", "scaleX:1", tb - .25, .3, "power3.in"), tw(f"#{sid}_a", "opacity:.4", tb, .3)]
    h2, j2 = ("", "")
    if c:
        h2, j2 = kin(f"{sid}_c", c, 960, 650, 56, TEAL, tc, w=1600)
    return html + h1 + h2, J(*js, j1, j2)


# ======================================================================= CH1 STAR STUFF
def notmadehere(sid, d, at=None, **p):
    ta, te = A(at, 0, .2), A(at, 1, 1.6)
    cx, cy = 960, 560
    hp, jp = particles(sid + "p", 110, "in", cx, cy, 0.0, d, (GOLD, CYAN, PINK, "#fff", RED), 150, 900, (5, 12), seed=4)
    html = hp + dotdiv(f"{sid}_e", cx, cy, 150, "radial-gradient(circle at 35% 30%,#a8e6ff,#2a7fd0 55%,#0f3d6e)", "box-shadow:0 0 70px #4fc3f7")
    html += (f'<svg class="abs" width="1920" height="1080"><path d="M{cx - 70},{cy - 60} q40,-30 80,10 t60,40 M{cx - 110},{cy + 40} q50,20 90,-10" stroke="#5fd38a" stroke-width="18" fill="none" stroke-linecap="round" opacity=".8"/></svg>')
    h1, j1 = kin(f"{sid}_a", "ALMOST NONE OF YOUR ATOMS", 960, 90, 70, "#fff", ta, w=1700)
    h2, j2 = kin(f"{sid}_b", "WERE MADE ON EARTH", 960, 790, 70, AMBER, te, w=1700)
    js = [st(f"#{sid}_e", "scale:.9", 0), tw(f"#{sid}_e", "scale:1.06,rotation:20", 0, d, "sine.inOut")]
    return html + h1 + h2, J(jp, *js, j1, j2)


def bodyatoms(sid, d, at=None, **p):
    tc, to, tca, tb = A(at, 0, .5), A(at, 1, 2.0), A(at, 2, 3.8), A(at, 3, 5.6)
    bx, by = 620, 160
    body = (f'<svg class="abs" width="1920" height="1080" id="{sid}_body"><g fill="#16324c" stroke="{CYAN}" stroke-width="4">'
            f'<circle cx="{bx}" cy="{by + 70}" r="62"/><rect x="{bx - 110}" y="{by + 150}" width="220" height="300" rx="70"/>'
            f'<rect x="{bx - 170}" y="{by + 170}" width="50" height="250" rx="25"/><rect x="{bx + 120}" y="{by + 170}" width="50" height="250" rx="25"/>'
            f'<rect x="{bx - 90}" y="{by + 440}" width="70" height="260" rx="30"/><rect x="{bx + 20}" y="{by + 440}" width="70" height="260" rx="30"/></g></svg>')
    html = body
    items = [("C", "CARBON", "in your cells", "#9aa7b4", bx + 60, by + 230, tc), ("O", "OXYGEN", "in your lungs", "#ff6d6d", bx - 40, by + 260, to), ("Ca", "CALCIUM", "in your bones", "#e9e2c9", bx + 55, by + 560, tca)]
    js = [st(f"#{sid}_body", "opacity:0,x:-80", 0), tw(f"#{sid}_body", "opacity:1,x:0", .05, .6, "power3.out")]
    for q, (sym, nm, wh, c, x, y, t) in enumerate(items):
        ly = 220 + q * 200
        html += dotdiv(f"{sid}_d{q}", x, y, 16, c, f"box-shadow:0 0 24px {c}")
        html += f'<div id="{sid}_l{q}" style="position:absolute;left:{x}px;top:{y - 2}px;width:{1060 - x}px;height:4px;background:{c};transform-origin:0 50%;transform:rotate({math.degrees(math.atan2(ly + 60 - y, 1060 - x)):.1f}deg)"></div>'
        html += tile(f"{sid}_t{q}", 1150, ly + 60, sym, ["6", "8", "20"][q], c, 140, nm)
        html += txt(f"{sid}_w{q}", wh, 1450, ly + 35, 40, TXT, 600, 500)
        js += [pop(f"#{sid}_d{q}", t, .4, .1), st(f"#{sid}_l{q}", "scaleX:0", 0), tw(f"#{sid}_l{q}", "scaleX:1", t + .1, .35), pop(f"#{sid}_t{q}", t + .3, .5, .3), rise(f"#{sid}_w{q}", t + .4, 20)]
    html += glowdiv(f"{sid}_sg", 1500, 120, 200, "255,214,120", .8)
    h1, j1 = kin(f"{sid}_a", "HAD TO BE BUILT", 1300, 820, 60, GOLD, tb, w=1100)
    js += [st(f"#{sid}_sg", "opacity:0,scale:.3", 0), tw(f"#{sid}_sg", "opacity:1,scale:1.2", tb, .8)]
    return html + h1, J(*js, j1)


def fusionchain(sid, d, at=None, **p):
    th, the, the2, tc = A(at, 0, .1), A(at, 1, 1.1), A(at, 2, 2.6), A(at, 3, 3.6)
    nodes = [("H", "#cfe6ff", 230, th, 60), ("He", "#ffe0f0", 600, the, 78), ("C", "#9aa7b4", 1000, tc, 92), ("O", "#ff6d6d", 1340, tc + .4, 92), ("…", "#ffd166", 1660, tc + 1.2, 70)]
    html, js = "", []
    for q, (sym, c, x, t, r) in enumerate(nodes):
        html += atom(f"{sid}_n{q}", x, 470, r, sym, c)
        js += [pop(f"#{sid}_n{q}", t, .5, .1, "back.out(2.4)"), pop(f"#{sid}_n{q}_s", t + .05, .4, .3), tw(f"#{sid}_n{q}", "y:-12", t + .5, 1.2, "sine.inOut"), tw(f"#{sid}_n{q}", "y:0", t + 1.7, 1.2, "sine.inOut")]
        if q:
            px = nodes[q - 1][2]
            html += f'<div id="{sid}_ar{q}" style="position:absolute;left:{px + nodes[q - 1][4] + 14}px;top:466px;width:{x - px - nodes[q - 1][4] - r - 28}px;height:8px;border-radius:4px;background:linear-gradient(90deg,rgba(255,209,102,.2),{GOLD});transform-origin:0 50%"></div>'
            html += glowdiv(f"{sid}_fx{q}", x, 470, r * 2.2, "255,240,200", .9)
            js += [st(f"#{sid}_ar{q}", "scaleX:0", 0), tw(f"#{sid}_ar{q}", "scaleX:1", t - .35, .35, "power2.in"),
                   st(f"#{sid}_fx{q}", "opacity:0,scale:.2", 0), tw(f"#{sid}_fx{q}", "opacity:1,scale:1.3", t, .18, "none"), tw(f"#{sid}_fx{q}", "opacity:0,scale:1.8", t + .18, .5)]
    h1, j1 = hud(f"{sid}_h", "INSIDE A STAR'S CORE: FUSION", .1, GOLD)
    h2, j2 = kin(f"{sid}_b", "SMALL ATOMS SQUEEZED INTO BIGGER ONES", 960, 700, 52, TXT, the2, w=1600)
    return html + h1 + h2, J(*js, j1, j2)


def ironwall(sid, d, at=None, **p):
    """Motif: the iron wall. Binding-energy curve peaks at iron; a red wall slams down there."""
    ti, ts, tm, te = A(at, 0, .3), A(at, 1, 1.2), A(at, 2, 3.4), A(at, 3, 5.0)
    X0, X1, Y0, Y1 = 220, 1700, 760, 260
    xf = X0 + (X1 - X0) * 0.27
    pts = []
    for i in range(121):
        u = i / 120; x = X0 + (X1 - X0) * u
        v = 1 - math.exp(-u * 16) * 1.0
        v = v - max(0, u - 0.27) * 0.28
        pts.append(f"{x:.0f},{Y0 - (Y0 - Y1) * max(0, v):.0f}")
    html = (f'<svg class="abs" width="1920" height="1080"><line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="#35506b" stroke-width="4"/>'
            f'<path id="{sid}_cv" d="M{" L".join(pts)}" fill="none" stroke="{CYAN}" stroke-width="8" stroke-dasharray="2600" stroke-dashoffset="2600" style="filter:drop-shadow(0 0 10px {CYAN})"/></svg>')
    html += txt(f"{sid}_xl", "lighter atoms  →  heavier atoms", 960, Y0 + 20, 32, DIM, 700, 1000)
    html += txt(f"{sid}_yl", "energy released", X0 + 120, Y1 - 120, 32, CYAN, 700, 400)
    html += (f'<div id="{sid}_w" style="position:absolute;left:{xf - 26:.0f}px;top:150px;width:52px;height:{Y0 - 150}px;background:repeating-linear-gradient(0deg,#b71c1c 0 22px,#e53935 22px 44px);'
             f'box-shadow:0 0 60px rgba(239,83,80,.8);border-radius:6px"></div>')
    html += atom(f"{sid}_fe", xf, Y1 - 10, 52, "Fe", IRON)
    h1, j1 = kin(f"{sid}_a", "AT IRON, FUSION STOPS PAYING", 1180, 120, 58, RED, ts, w=1100)
    h2, j2 = kin(f"{sid}_b", "HEAVIER THAN IRON: COSTS ENERGY", 1220, 470, 48, AMBER, tm, w=900)
    html += f'<div id="{sid}_dn" style="position:absolute;left:1180px;top:560px;width:12px;height:150px;background:linear-gradient({AMBER},rgba(255,183,77,0));opacity:0"></div>'
    js = [tw(f"#{sid}_cv", "strokeDashoffset:0", 0, max(.5, ti), "power1.out"), rise(f"#{sid}_xl", .1, 20), rise(f"#{sid}_yl", .2, 20),
          st(f"#{sid}_w", "y:-900,opacity:1", 0), tw(f"#{sid}_w", "y:0", ti, .32, "power4.in"), tw(f"#{sid}_w", "y:-14", ti + .32, .1, "power1.out"), tw(f"#{sid}_w", "y:0", ti + .42, .2, "bounce.out"),
          pop(f"#{sid}_fe", ti + .1, .5, .2), pop(f"#{sid}_fe_s", ti + .15, .4, .3), st(f"#{sid}_dn", "opacity:0,scaleY:0", 0), tw(f"#{sid}_dn", "opacity:1,scaleY:1", tm + .3, .5)]
    return html + h1 + h2, J(*js, j1, j2)


def endline(sid, d, at=None, **p):
    html = (f'<div id="{sid}_w" style="position:absolute;left:1110px;top:120px;width:70px;height:720px;background:repeating-linear-gradient(0deg,#b71c1c 0 26px,#e53935 26px 52px);box-shadow:0 0 70px rgba(239,83,80,.8);border-radius:8px"></div>')
    html += atom(f"{sid}_fe", 400, 470, 110, "Fe", IRON, fs=110)
    hs, js_ = stars_burst(sid + "b", 30, .8, 1.2, 1110, 470, 500, seed=31)
    h1, j1 = kin(f"{sid}_a", "END OF THE LINE", 960, 760, 96, RED, .2, w=1700)
    js = [st(f"#{sid}_fe", "x:-500", 0), tw(f"#{sid}_fe", "x:560", .1, .8, "power3.in"), tw(f"#{sid}_fe", "x:470,rotation:-25", .9, .3, "power2.out"),
          tw(f"#{sid}_fe", "x:500,rotation:0", 1.2, max(.5, d - 1.2), "sine.inOut"), pop(f"#{sid}_fe_s", 0.1, .3, .5),
          st(f"#{sid}_w", "scaleX:1", 0), tw(f"#{sid}_w", "scaleX:1.25", .9, .1, "none"), tw(f"#{sid}_w", "scaleX:1", 1.0, .4, "elastic.out(1,.4)")]
    return html + hs + h1, J(*js, js_, j1)


def heavier(sid, d, at=None, **p):
    tg, tp, tu = A(at, 0, .3), A(at, 1, 2.9), A(at, 2, 5.2)
    html = (f'<div id="{sid}_w" style="position:absolute;left:420px;top:150px;width:50px;height:660px;background:repeating-linear-gradient(0deg,#b71c1c 0 22px,#e53935 22px 44px);box-shadow:0 0 50px rgba(239,83,80,.7);border-radius:6px"></div>')
    html += atom(f"{sid}_fe", 260, 480, 80, "Fe", IRON, fs=70) + txt(f"{sid}_fl", "26", 260, 580, 34, DIM, 700, 200)
    tiles = [("Au", "79", GOLD, "GOLD", 760, tg), ("Pt", "78", "#d8e1ea", "PLATINUM", 1130, tp), ("U", "92", "#7dff8a", "URANIUM", 1500, tu)]
    js = [pop(f"#{sid}_fe", .05, .4, .5), pop(f"#{sid}_fe_s", .05, .3, .5), rise(f"#{sid}_fl", .1, 10)]
    for q, (sym, n, c, nm, x, t) in enumerate(tiles):
        html += tile(f"{sid}_t{q}", x, 470, sym, n, c, 260, nm)
        js += [st(f"#{sid}_t{q}", "opacity:0,y:-700,rotation:-20", 0), tw(f"#{sid}_t{q}", "opacity:1,y:0,rotation:0", t, .55, "bounce.out"),
               tw(f"#{sid}_t{q}", f"y:{-12 if q % 2 else 12}", t + .6, max(.5, d - t), "sine.inOut")]
    html += glowdiv(f"{sid}_gg", 760, 470, 260, "255,209,102", .55)
    js += [st(f"#{sid}_gg", "opacity:0", 0), tw(f"#{sid}_gg", "opacity:1", tg + .5, .6)]
    h1, j1 = kin(f"{sid}_a", "ALL HEAVIER THAN IRON", 1130, 140, 60, AMBER, tg + .3, w=1300)
    return html + h1, J(*js, j1)


# ======================================================================= CH2 THE SIXTY-YEAR MYSTERY
def paper1957(sid, d, at=None, **p):
    tr, tsq, tfl = A(at, 0, 3.0), A(at, 1, 7.0), A(at, 2, 9.0)
    lines = "".join(f'<div style="position:absolute;left:50px;top:{250 + k * 34}px;width:{500 - (k * 37) % 160}px;height:12px;background:#b9b09a;border-radius:6px"></div>' for k in range(12))
    html = (f'<div id="{sid}_p" style="position:absolute;left:180px;top:120px;width:620px;height:720px;background:#efe6d2;border-radius:6px;box-shadow:0 40px 100px rgba(0,0,0,.7);font-family:Georgia,serif;color:#222">'
            f'<div style="position:absolute;left:0;top:40px;width:620px;text-align:center;font-size:30px;letter-spacing:4px;color:#6b6250">REVIEWS OF MODERN PHYSICS</div>'
            f'<div style="position:absolute;left:0;top:90px;width:620px;text-align:center;font-size:44px;font-weight:900">Synthesis of the<br>Elements in Stars</div>'
            f'<div style="position:absolute;left:0;top:200px;width:620px;text-align:center;font-size:24px;color:#4a4436">Burbidge · Burbidge · Fowler · Hoyle</div>{lines}</div>')
    html += txt(f"{sid}_y", "1957", 1360, 40, 130, GOLD, 900, 700, extra=f"text-shadow:0 0 40px {GOLD}")
    html += txt(f"{sid}_y2", "A FAMOUS PAPER WORKS OUT THE RECIPE", 1360, 190, 36, TXT, 800, 900)
    html += box(f"{sid}_a", 980, 250, 760, 190, RED, inner=f'<div class="lbl" style="left:0;top:30px;width:752px;text-align:center;font-size:52px;font-weight:900;color:{RED}">SQUEEZE ATOMS ✕</div><div class="lbl" style="left:0;top:105px;width:752px;text-align:center;font-size:32px;color:{DIM}">won\'t build the heaviest</div>')
    html += box(f"{sid}_b", 980, 500, 760, 190, TEAL, inner=f'<div class="lbl" style="left:0;top:30px;width:752px;text-align:center;font-size:52px;font-weight:900;color:{TEAL}">FLOOD WITH NEUTRONS ✓</div><div class="lbl" style="left:0;top:105px;width:752px;text-align:center;font-size:32px;color:{DIM}">the recipe</div>')
    js = [st(f"#{sid}_p", "opacity:0,rotationY:-70,x:-200", 0), tw(f"#{sid}_p", "opacity:1,rotationY:-8,x:0", .1, .8, "power3.out"), tw(f"#{sid}_p", "rotationY:6,y:-10", .9, max(.5, d - .9), "sine.inOut"),
          pop(f"#{sid}_y", .5, .5, 1.8, "expo.out"), rise(f"#{sid}_y2", 1.0, 20), pop(f"#{sid}_a", tsq, .5, .6), pop(f"#{sid}_b", tfl, .5, .6)]
    return html, J(*js)


def rprocess(sid, d, at=None, **p):
    """Neutron stream counter: a nucleus swallows neutrons one after another, then turns gold."""
    tf, tdz = A(at, 0, .2), A(at, 1, 3.9)
    cx, cy = 1180, 470
    rnd = random.Random(12)
    nuc = "".join(f'<div class="dot" style="left:{100 + rnd.uniform(-70, 70):.0f}px;top:{100 + rnd.uniform(-70, 70):.0f}px;width:64px;height:64px;background:radial-gradient(circle at 35% 30%,#fff,{rnd.choice(["#ef5350", "#4f8bff"])} 70%)"></div>' for _ in range(26))
    html = glowdiv(f"{sid}_g0", cx, cy, 330, "79,139,255", .35) + glowdiv(f"{sid}_g", cx, cy, 380, "255,209,102", .8) + f'<div id="{sid}_nu" style="position:absolute;left:{cx - 132}px;top:{cy - 132}px;width:264px;height:264px">{nuc}</div>'
    n = 40; span = max(1.5, tdz - tf + .6)
    js = [st(f"#{sid}_nu", "scale:.85", 0), st(f"#{sid}_g", "opacity:0", 0)]
    for q in range(n):
        y0 = cy + rnd.uniform(-120, 120)
        t = tf + span * q / n
        html += dotdiv(f"{sid}_n{q}", 140, y0, 13, "radial-gradient(circle,#fff,#4f8bff 70%)", "box-shadow:0 0 18px #4f8bff;opacity:0")
        js += [st(f"#{sid}_n{q}", "x:0,y:0,opacity:0", 0), tw(f"#{sid}_n{q}", "opacity:1", t, .05, "none"), tw(f"#{sid}_n{q}", f"x:{cx - 140},y:{cy - y0:.0f}", t, .45, "power2.in"),
               st(f"#{sid}_n{q}", "opacity:0", t + .45), tw(f"#{sid}_nu", f"scale:{.85 + .5 * (q + 1) / n:.3f}", t + .43, .08, "none")]
    vals = [f"+{k}" for k in (1, 3, 6, 10, 15, 21, 28, 36, 40)]
    hs, js_ = seq(f"{sid}_c", vals, tf, span, f"left:200px;top:640px;width:500px;text-align:left;font-size:110px;color:{CYAN};text-shadow:0 0 30px {CYAN}")
    html += txt(f"{sid}_nl", "NEUTRONS SWALLOWED", 450, 790, 40, CYAN, 800, 600)
    tg = tf + span + .2
    js += [rise(f"#{sid}_nl", tf + .3, 20), tw(f"#{sid}_g", "opacity:1", tg, .6), tw(f"#{sid}_nu", f"filter:'sepia(1) saturate(4) hue-rotate(-12deg) brightness(1.2)'", tg, .8)]
    h1, j1 = kin(f"{sid}_a", "SO FAST IT CAN'T FALL APART", 1180, 120, 56, GOLD, tdz - .6, w=1300)
    return html + hs + h1, J(*js, js_, j1)


def rapid(sid, d, at=None, **p):
    tr, trec, tk = A(at, 0, 2.8), A(at, 1, 5.3), A(at, 2, 7.6)
    html = txt(f"{sid}_r", "r", 520, 180, 300, GOLD, 900, 400, extra=f"text-shadow:0 0 60px {GOLD}")
    h1, j1 = kin(f"{sid}_a", "= RAPID", 1000, 260, 140, "#fff", tr, w=900)
    for q in range(7):
        html += f'<div id="{sid}_sl{q}" style="position:absolute;left:{300 + q * 30}px;top:{240 + q * 28}px;width:300px;height:5px;border-radius:3px;background:linear-gradient(90deg,rgba(255,209,102,0),{GOLD})"></div>'
    js = [pop(f"#{sid}_r", .1, .5, 2.5, "expo.out")]
    for q in range(7):
        js += [st(f"#{sid}_sl{q}", "opacity:0,x:-300", 0), tw(f"#{sid}_sl{q}", "opacity:1,x:0", tr + q * .04, .25, "power2.out"), tw(f"#{sid}_sl{q}", "opacity:0,x:200", tr + .4 + q * .04, .4)]
    html += box(f"{sid}_b", 300, 560, 600, 200, TEAL, inner=f'<div class="lbl" style="left:0;top:55px;width:592px;text-align:center;font-size:72px;font-weight:900;color:{TEAL}">RECIPE ✓</div>')
    html += box(f"{sid}_c", 1020, 560, 600, 200, RED, inner=f'<div class="lbl" style="left:0;top:55px;width:592px;text-align:center;font-size:72px;font-weight:900;color:{RED}">KITCHEN ?</div>')
    js += [pop(f"#{sid}_b", trec, .5, .5), pop(f"#{sid}_c", tk, .5, .5), tw(f"#{sid}_c", "rotation:-3", tk + .5, .2), tw(f"#{sid}_c", "rotation:3", tk + .7, .2), tw(f"#{sid}_c", "rotation:0", tk + .9, .2)]
    return html + h1, J(*js, j1)


def neutronneed(sid, d, at=None, **p):
    tu, tn = A(at, 0, 1.5), A(at, 1, 3.0)
    rnd = random.Random(21)
    html = ""
    js = []
    for q in range(160):
        x, y = rnd.randint(80, 1840), rnd.randint(260, 860)
        html += dotdiv(f"{sid}_n{q}", x, y, rnd.choice([5, 6, 7]), "radial-gradient(circle,#fff,#4f8bff 70%)", "box-shadow:0 0 10px #4f8bff;opacity:0")
        t = tu + rnd.uniform(0, max(.4, tn - tu + 1.0))
        js += [st(f"#{sid}_n{q}", "opacity:0,scale:0", 0), tw(f"#{sid}_n{q}", "opacity:.9,scale:1", t, .2), tw(f"#{sid}_n{q}", f"x:{rnd.randint(-60, 60)},y:{rnd.randint(-40, 40)}", t, max(.5, d - t), "sine.inOut")]
    h1, j1 = kin(f"{sid}_a", "AN ALMOST UNTHINKABLE NUMBER", 960, 80, 66, TXT, .2, w=1700)
    h2, j2 = kin(f"{sid}_b", "OF FREE NEUTRONS", 960, 170, 66, CYAN, tn - .3, w=1700)
    return html + h1 + h2, J(*js, j1, j2)


def collisionidea(sid, d, at=None, **p):
    t70, tc, tn = A(at, 0, .3), A(at, 1, 5.6), A(at, 2, 7.0)
    html = txt(f"{sid}_y", "1970s", 300, 90, 90, AMBER, 900, 500)
    html += txt(f"{sid}_i", "A STRANGER IDEA", 300, 200, 40, DIM, 800, 500)
    for q, x in enumerate((560, 1360)):
        html += dotdiv(f"{sid}_s{q}", x, 500, 70, "radial-gradient(circle at 35% 30%,#fff,#9fd8ff 55%,#2a5e9a)", "box-shadow:0 0 60px #8fd0ff")
    html += f'<div class="flash" id="{sid}_fl" style="background:radial-gradient(circle at 50% 46%,#fff,rgba(255,220,150,.5) 30%,rgba(255,200,120,0) 60%)"></div>'
    hb, jb = stars_burst(sid + "b", 50, tc, 1.6, 960, 500, 900, seed=17)
    js = [rise(f"#{sid}_y", t70, 40), rise(f"#{sid}_i", t70 + .3, 20),
          tw(f"#{sid}_s0", "x:330", .3, max(.5, tc - .3), "power3.in"), tw(f"#{sid}_s1", "x:-330", .3, max(.5, tc - .3), "power3.in"),
          st(f"#{sid}_fl", "opacity:0", 0), tw(f"#{sid}_fl", "opacity:1", tc, .06, "none"), tw(f"#{sid}_fl", "opacity:0", tc + .06, 1.0),
          st(f"#{sid}_s0", "opacity:1", 0), st(f"#{sid}_s0", "opacity:0", tc + .05), st(f"#{sid}_s1", "opacity:0", tc + .05)]
    h1, j1 = kin(f"{sid}_a", "WHAT IF THE FACTORY IS A COLLISION?", 1100, 740, 56, GOLD, max(.4, tc - 1.4), w=1500)
    return html + hb + h1, J(*js, jb, j1)


def nsscale(sid, d, at=None, **p):
    tcity, th = A(at, 0, 1.2), A(at, 1, 2.0)
    rnd = random.Random(8)
    sky = "".join(f'<rect x="{200 + k * 46}" y="{720 - (h := rnd.randint(60, 230))}" width="40" height="{h}" fill="#1c3550" stroke="#3e6283" stroke-width="2"/>' for k in range(16))
    html = f'<svg class="abs" width="1920" height="1080" id="{sid}_sky"><line x1="150" y1="720" x2="1000" y2="720" stroke="#3e6283" stroke-width="4"/>{sky}</svg>'
    html += glowdiv(f"{sid}_g", 600, 430, 330, "143,208,255", .45) + dotdiv(f"{sid}_ns", 600, 430, 190, "radial-gradient(circle at 35% 30%,#fff,#9fd8ff 50%,#2a5e9a)", "box-shadow:0 0 90px #8fd0ff")
    html += txt(f"{sid}_c", "THE SIZE OF A CITY", 600, 760, 52, CYAN, 900, 800)
    # balance: neutron star outweighs the Sun
    html += (f'<div id="{sid}_bal" style="position:absolute;left:1120px;top:300px;width:700px;height:500px;opacity:0"><svg width="700" height="500">'
             f'<polygon points="330,480 370,480 350,200" fill="#3e6283"/><g id="{sid}_beam" style="transform-origin:350px 200px"><rect x="40" y="192" width="620" height="16" rx="8" fill="#9fb7cc"/>'
             f'<circle cx="90" cy="150" r="44" fill="#9fd8ff"/><circle cx="610" cy="120" r="74" fill="#ffc23d"/></g></svg>'
             f'<div class="lbl" style="left:0;top:440px;width:700px;text-align:center;font-size:44px;font-weight:900;color:{GOLD}">HEAVIER THAN THE SUN</div></div>')
    js = [st(f"#{sid}_sky", "opacity:0,y:60", 0), tw(f"#{sid}_sky", "opacity:1,y:0", .1, .6, "power3.out"), st(f"#{sid}_ns", "scale:.2", 0), tw(f"#{sid}_ns", "scale:1", .2, .8, "back.out(1.6)"),
          st(f"#{sid}_g", "opacity:0", 0), tw(f"#{sid}_g", "opacity:1", .5, .6), rise(f"#{sid}_c", tcity, 30), tw(f"#{sid}_ns", "rotation:90", 0, d, "none"),
          pop(f"#{sid}_bal", th - .2, .5, .7), st(f"#{sid}_beam", "rotation:0", 0), tw(f"#{sid}_beam", "rotation:-14", th + .2, .8, "elastic.out(1,.5)")]
    return html, J(*js)


def inspiral(sid, d, at=None, **p):
    """Two neutron stars spiralling closer (accelerating), the chirp line growing underneath, then the collision flash."""
    tm, tl, tc = A(at, 0, 1.3), A(at, 1, 4.4), A(at, 2, 5.9)
    cx, cy = 960, 400
    html = f'<div id="{sid}_o" style="position:absolute;left:{cx}px;top:{cy}px;width:0;height:0">'
    for q, sgn in enumerate((-1, 1)):
        html += f'<div class="dot" id="{sid}_s{q}" style="left:{sgn * 260 - 40}px;top:-40px;width:80px;height:80px;background:radial-gradient(circle at 35% 30%,#fff,#9fd8ff 55%,#2a5e9a);box-shadow:0 0 50px #8fd0ff"></div>'
    html += "</div>"
    for q in range(4):
        html += f'<div class="ring" id="{sid}_r{q}" style="left:{cx - 200}px;top:{cy - 200}px;width:400px;height:400px;border-width:3px;border-color:rgba(179,136,255,.5)"></div>'
    path = chirp_path(200, 1720, 760, amp0=4, amp1=70, n=600, cycles=30)
    html += f'<svg class="abs" width="1920" height="1080"><path id="{sid}_c" d="{path}" fill="none" stroke="{GOLD}" stroke-width="5" stroke-dasharray="6000" stroke-dashoffset="6000" style="filter:drop-shadow(0 0 8px {GOLD})"/></svg>'
    html += f'<div class="flash" id="{sid}_fl" style="background:radial-gradient(circle at 50% 39%,#fff,rgba(255,220,150,.6) 25%,rgba(255,200,120,0) 60%)"></div>'
    js = []
    steps = 10; rot = 0
    for k in range(steps):
        t0 = (tc - .05) * k / steps; t1 = (tc - .05) * (k + 1) / steps
        rot += 60 + 140 * (k / steps) ** 2.5
        js.append(tw(f"#{sid}_o", f"rotation:{rot:.0f}", t0, t1 - t0, "none"))
    for q, sgn in enumerate((-1, 1)):
        js.append(tw(f"#{sid}_s{q}", f"x:{-sgn * 230}", 0, max(.5, tc - .05), "power3.in"))
    for q in range(4):
        t = q * max(.4, tc / 4)
        js += [st(f"#{sid}_r{q}", "opacity:0,scale:.3", 0), tw(f"#{sid}_r{q}", "opacity:.8,scale:.6", t, .2), tw(f"#{sid}_r{q}", "opacity:0,scale:4", t + .2, 1.6)]
    js += [tw(f"#{sid}_c", "strokeDashoffset:0", 0, max(.5, tc), "power2.in"), st(f"#{sid}_fl", "opacity:0", 0), tw(f"#{sid}_fl", "opacity:1", tc, .06, "none"), tw(f"#{sid}_fl", "opacity:0", tc + .06, .9)]
    h2, j2 = kin(f"{sid}_a", "MILLIONS OF YEARS…", 420, 40, 54, CYAN, tm, w=760)
    h3, j3 = kin(f"{sid}_b", "…THE LAST FEW SECONDS", 1500, 40, 54, GOLD, tl, w=760)
    return html + h2 + h3, J(*js, j2, j3)


def unproven(sid, d, at=None, **p):
    tb, tv, tu, tf = A(at, 0, 2.2), A(at, 1, 3.3), A(at, 2, 4.1), A(at, 3, 6.3)
    h0, j0 = kin(f"{sid}_t", "THE THEORY", 960, 90, 70, TXT, .1, w=1200)
    html, js = h0, [j0]
    for q, (w, c, t) in enumerate((("BEAUTIFUL ✓", TEAL, tb), ("VIOLENT ✓", AMBER, tv), ("UNPROVEN ✕", RED, tu))):
        h, j = stamp(f"{sid}_s{q}", w, 430 + q * 530, 220 + q * 100, c, t, 64, [-8, 5, -4][q]); html += h; js.append(j)
    hs, js_ = seq(f"{sid}_n", ["0", "10", "20", "30", "40"], tf, 1.6, f"left:0;top:560px;width:1920px;text-align:center;font-size:150px;color:{GOLD}")
    html += txt(f"{sid}_y", "YEARS · NOBODY HAD SEEN IT", 960, 740, 52, GOLD, 900, 1400)
    js.append(rise(f"#{sid}_y", tf + .8, 20))
    return html + hs, J(*js, js_)


# ======================================================================= CH3 AUGUST 2017
def twosignals(sid, d, at=None, **p):
    tg, tless, tfirst, tgr, tli = A(at, 0, .2), A(at, 1, 3.0), A(at, 2, 5.6), A(at, 3, 8.1), A(at, 4, 8.9)
    X0, X1 = 260, 1700
    path = chirp_path(X0, X0 + 640, 300, amp0=4, amp1=80, n=400, cycles=26)
    html = (f'<svg class="abs" width="1920" height="1080"><line x1="{X0}" y1="300" x2="{X1}" y2="300" stroke="#24425e" stroke-width="4"/><line x1="{X0}" y1="560" x2="{X1}" y2="560" stroke="#24425e" stroke-width="4"/>'
            f'<path id="{sid}_c" d="{path}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-dasharray="4000" stroke-dashoffset="4000"/>'
            f'<line id="{sid}_ln" x1="{X0 + 640}" y1="560" x2="{X0 + 900}" y2="560" stroke="{VIOLET}" stroke-width="6"/></svg>')
    html += f'<div id="{sid}_gm" style="position:absolute;left:{X0 + 900 - 8}px;top:400px;width:16px;height:160px;border-radius:8px;background:linear-gradient({VIOLET},#fff);box-shadow:0 0 50px {VIOLET}"></div>'
    html += txt(f"{sid}_l1", "GRAVITY (the chirp)", X0, 200, 36, GOLD, 800, 500, "left") + txt(f"{sid}_l2", "LIGHT (gamma rays)", X0, 600, 36, VIOLET, 800, 500, "left")
    html += f'<div id="{sid}_br" style="position:absolute;left:{X0 + 640}px;top:640px;width:260px;height:6px;background:{TXT}"></div>'
    html += txt(f"{sid}_s", "1.7 s", X0 + 770, 660, 46, TXT, 900, 300)
    h1, j1 = kin(f"{sid}_a", "A FIRST", 1450, 300, 80, TEAL, tfirst, w=600)
    h2, j2 = kin(f"{sid}_b", "GRAVITY + LIGHT · ONE EVENT", 960, 770, 66, "#fff", tgr, w=1700)
    js = [rise(f"#{sid}_l1", .1, 20), rise(f"#{sid}_l2", .3, 20), tw(f"#{sid}_c", "strokeDashoffset:0", 0, max(.5, tg + .2), "power1.in"),
          st(f"#{sid}_ln", "opacity:0", 0), tw(f"#{sid}_ln", "opacity:1", tg + .3, .3), st(f"#{sid}_gm", "scaleY:0,transformOrigin:'50% 100%'", 0), tw(f"#{sid}_gm", "scaleY:1", tg + .6, .25, "power4.out"),
          st(f"#{sid}_br", "scaleX:0,transformOrigin:'0 50%'", 0), tw(f"#{sid}_br", "scaleX:1", tless, .5), rise(f"#{sid}_s", tless + .2, 20)]
    return html + h1 + h2, J(*js, j1, j2)


def kilocolor(sid, d, at=None, **p):
    """Motif colour timeline: the new dot glows blue, then fades to red over days."""
    tb, tr, tp = A(at, 0, .8), A(at, 1, 2.4), A(at, 2, 5.7)
    cx, cy = 960, 400
    html = glowdiv(f"{sid}_g", cx, cy, 300, "79,139,255", .9) + dotdiv(f"{sid}_d", cx, cy, 70, "radial-gradient(circle,#fff,#4f8bff 70%)", "box-shadow:0 0 90px #4f8bff")
    html += f'<div id="{sid}_tl" style="position:absolute;left:310px;top:640px;width:1300px;height:30px;border-radius:15px;background:linear-gradient(90deg,#4f8bff,#b388ff 40%,#ef5350 75%,#5a1010)"></div>'
    html += dotdiv(f"{sid}_cur", 310, 655, 22, "#fff", "box-shadow:0 0 20px #fff")
    days = ["DAY 1", "DAY 2", "DAY 3", "DAY 5", "DAY 7", "DAY 10"]
    hs, js_ = seq(f"{sid}_dy", days, tb, max(1.0, tr - tb + 1.4), f"left:0;top:700px;width:1920px;text-align:center;font-size:56px;color:{TXT}")
    html += dotdiv(f"{sid}_d2", cx, cy, 70, "radial-gradient(circle,#fff,#b388ff 70%)", "box-shadow:0 0 90px #b388ff;opacity:0") + dotdiv(f"{sid}_d3", cx, cy, 60, "radial-gradient(circle,#ffd0c0,#ef5350 70%)", "box-shadow:0 0 60px #ef5350;opacity:0")
    html += glowdiv(f"{sid}_g3", cx, cy, 240, "239,83,80", .7)
    js = [st(f"#{sid}_d", "scale:.2", 0), tw(f"#{sid}_d", "scale:1", .1, .5, "back.out(2)"), st(f"#{sid}_d2", "opacity:0", 0), tw(f"#{sid}_d2", "opacity:1", tb + .3, (tr - tb) * .6),
          st(f"#{sid}_d3", "opacity:0", 0), tw(f"#{sid}_d3", "opacity:1", tr - .1, 1.0), tw(f"#{sid}_d", "opacity:0", tr, .8), tw(f"#{sid}_d2", "opacity:0", tr + .2, .8),
          st(f"#{sid}_g3", "opacity:0", 0), tw(f"#{sid}_g3", "opacity:1", tr - .1, 1.0), tw(f"#{sid}_g", "opacity:0", tr - .1, 1.0),
          tw(f"#{sid}_cur", "x:1300", tb, max(1.0, tr - tb + 1.4), "power1.inOut")]
    h1, j1 = kin(f"{sid}_a", "BLUE…", 520, 120, 80, "#7aa8ff", tb - .1, w=600)
    h2, j2 = kin(f"{sid}_b", "…THEN RED", 1400, 120, 80, RED, tr - .1, w=700)
    h3, j3 = kin(f"{sid}_c", "EXACTLY AS PREDICTED", 960, 800, 54, TEAL, tp, w=1400)
    return html + hs + h1 + h2 + h3, J(*js, js_, j1, j2, j3)


def fingerprints(sid, d, at=None, **p):
    tsp, tf, th = A(at, 0, 1.6), A(at, 1, 4.5), A(at, 2, 5.4)
    X0, X1, Y = 200, 1720, 380
    band = "linear-gradient(90deg,#5b2bd6 0%,#2f6bff 14%,#1fc7ff 28%,#25d07a 42%,#ffe34d 56%,#ff9a2e 68%,#ff3b30 80%,#4a0d14 100%)"
    html = glowdiv(f"{sid}_src", 200, 200, 120, "255,140,120", .9)
    html += f'<div id="{sid}_beam" style="position:absolute;left:200px;top:196px;width:700px;height:8px;background:linear-gradient(90deg,#fff,rgba(255,255,255,.2));transform-origin:0 50%;transform:rotate(14deg)"></div>'
    html += f'<div id="{sid}_band" style="position:absolute;left:{X0}px;top:{Y}px;width:{X1 - X0}px;height:170px;border-radius:12px;background:{band};box-shadow:0 0 60px rgba(120,160,255,.25)"></div>'
    rnd = random.Random(3)
    lines = sorted(rnd.uniform(.08, .92) for _ in range(9))
    js = [st(f"#{sid}_beam", "scaleX:0", 0), tw(f"#{sid}_beam", "scaleX:1", .3, .7), st(f"#{sid}_band", "clipPath:'inset(0 100% 0 0)'", 0), tw(f"#{sid}_band", "clipPath:'inset(0 0% 0 0)'", tsp - .3, .9, "power2.inOut")]
    for q, f in enumerate(lines):
        x = X0 + (X1 - X0) * f
        html += f'<div id="{sid}_l{q}" style="position:absolute;left:{x - 4:.0f}px;top:{Y - 14}px;width:8px;height:198px;background:#0a0a12;box-shadow:0 0 0 2px rgba(255,255,255,.7)"></div>'
        js += [st(f"#{sid}_l{q}", "opacity:0,scaleY:0", 0), tw(f"#{sid}_l{q}", "opacity:1,scaleY:1", tf + q * .08, .3, "back.out(2)")]
    h1, j1 = kin(f"{sid}_a", "SPLIT THE LIGHT INTO A SPECTRUM", 960, 110, 56, TXT, .2, w=1600)
    h2, j2 = kin(f"{sid}_b", "FINGERPRINTS OF HEAVY ELEMENTS", 960, 640, 64, GOLD, th, w=1700)
    h3, j3 = kin(f"{sid}_c", "freshly forged · still hot", 960, 740, 44, AMBER, th + 2.2, w=1200)
    return html + h1 + h2 + h3, J(*js, j1, j2, j3)


def earths13k(sid, d, at=None, **p):
    tf, tt = A(at, 0, 2.8), A(at, 1, 6.2)
    html = dotdiv(f"{sid}_sun", 330, 430, 190, "radial-gradient(circle at 42% 40%,#fff6c8,#ffc23d 60%,#e07b00)", "box-shadow:0 0 120px rgba(255,190,60,.8)")
    html += f'<div id="{sid}_wedge" style="position:absolute;left:140px;top:240px;width:380px;height:380px;border-radius:50%;background:conic-gradient({GOLD} 0deg 14.4deg,rgba(0,0,0,0) 14.4deg)"></div>'
    html += txt(f"{sid}_f", "≈ 4/100 OF A SUN", 330, 680, 46, GOLD, 900, 600)
    rnd = random.Random(2)
    grid = "".join(f'<div class="dot" style="left:{(k % 40) * 24}px;top:{(k // 40) * 24}px;width:18px;height:18px;background:radial-gradient(circle at 35% 30%,#a8e6ff,#2a7fd0 60%)"></div>' for k in range(800))
    html += f'<div id="{sid}_g" style="position:absolute;left:760px;top:220px;width:960px;height:480px;overflow:hidden;clip-path:inset(0 0 100% 0)">{grid}</div>'
    hs, js_ = seq(f"{sid}_n", ["1,000", "3,000", "6,000", "9,000", "11,000", "13,000"], tt - 1.2, 1.4, f"left:760px;top:720px;width:960px;text-align:center;font-size:100px;color:#fff;text-shadow:0 0 40px {CYAN}")
    html += txt(f"{sid}_e", "EARTHS' WORTH OF NEW HEAVY ATOMS", 1240, 840, 40, CYAN, 800, 1100)
    js = [st(f"#{sid}_sun", "scale:.3", 0), tw(f"#{sid}_sun", "scale:1", .1, .7, "back.out(1.5)"), st(f"#{sid}_wedge", "opacity:0,rotation:-90", 0), tw(f"#{sid}_wedge", "opacity:1,rotation:0", tf, .6, "power3.out"),
          rise(f"#{sid}_f", tf + .2, 20), tw(f"#{sid}_g", "clipPath:'inset(0 0 0% 0)'", tt - 1.2, 1.4, "power1.in"), rise(f"#{sid}_e", tt + .3, 20)]
    h1, j1 = hud(f"{sid}_h", "HOW MUCH?", .05, GOLD)
    return html + hs + h1, J(*js, js_, j1)


# ======================================================================= CH4 IS THAT THE WHOLE STORY?
def slowclock(sid, d, at=None, **p):
    tr, tb, tdie, tsp = A(at, 0, 1.8), A(at, 1, 5.8), A(at, 2, 6.4), A(at, 3, 7.9)
    nodes = [("BORN", tb, CYAN, 300), ("LIVE", tb + .3, TEAL, 680), ("DIE", tdie, RED, 1060), ("SPIRAL TOGETHER", tsp, GOLD, 1460)]
    html = f'<div class="bar" style="left:200px;top:500px;width:1520px;height:40px"><div class="fill" id="{sid}_f" style="width:100%;background:linear-gradient(90deg,{CYAN},{GOLD});transform-origin:0 50%"></div></div>'
    js = [st(f"#{sid}_f", "scaleX:0", 0), tw(f"#{sid}_f", "scaleX:1", tb, max(1.0, d - tb), "power1.in")]
    for q, (w, t, c, x) in enumerate(nodes):
        html += dotdiv(f"{sid}_d{q}", x, 520, 34, c, f"box-shadow:0 0 30px {c}") + txt(f"{sid}_t{q}", w, x, 400, 44, c, 900, 500)
        js += [pop(f"#{sid}_d{q}", t, .4, .1, "back.out(3)"), rise(f"#{sid}_t{q}", t, 20)]
    html += (f'<svg class="abs" width="1920" height="1080" id="{sid}_clk"><circle cx="960" cy="290" r="90" fill="rgba(10,24,40,.8)" stroke="{AMBER}" stroke-width="8"/>'
             f'<line id="{sid}_hand" x1="960" y1="290" x2="960" y2="215" stroke="{AMBER}" stroke-width="8" stroke-linecap="round" style="transform-origin:960px 290px"/>'
             f'<line id="{sid}_hand2" x1="960" y1="290" x2="1010" y2="290" stroke="#fff" stroke-width="6" stroke-linecap="round" style="transform-origin:960px 290px"/></svg>')
    js += [st(f"#{sid}_clk", "opacity:0,scale:.3,transformOrigin:'960px 290px'", 0), tw(f"#{sid}_clk", "opacity:1,scale:1", .1, .6, "back.out(2)"),
           tw(f"#{sid}_hand", f"rotation:{360 * max(2, int(d))}", .1, d, "none"), tw(f"#{sid}_hand2", "rotation:360", .1, d, "none")]
    h1, j1 = kin(f"{sid}_a", "RARE · AND SLOW", 960, 60, 80, AMBER, tr - .2, w=1400)
    return html + h1, J(*js, j1)


def oldstars(sid, d, at=None, **p):
    ta, th, ts = A(at, 0, .2), A(at, 1, 1.2), A(at, 2, 4.8)
    X0, X1, Y = 200, 1720, 540
    html = (f'<div style="position:absolute;left:{X0}px;top:{Y - 18}px;width:{X1 - X0}px;height:36px;border-radius:18px;background:linear-gradient(90deg,#fff,#ffb74d 6%,#7b3fa0 30%,#0e2240)"></div>')
    html += txt(f"{sid}_bb", "BIG BANG", X0 + 60, Y + 40, 34, "#fff", 800, 300) + txt(f"{sid}_td", "TODAY", X1 - 60, Y + 40, 34, TEAL, 800, 300)
    html += dotdiv(f"{sid}_os", X0 + 140, Y - 120, 26, "radial-gradient(circle,#fff,#ffb74d 70%)", "box-shadow:0 0 40px #ffb74d")
    html += txt(f"{sid}_ol", "AN OLD STAR: ALREADY HAS GOLD-TYPE ELEMENTS", X0 + 600, Y - 250, 40, AMBER, 800, 1000)
    html += f'<div id="{sid}_cl" style="position:absolute;left:{X0 + 140}px;top:{Y + 120}px;width:{X1 - X0 - 140}px;height:24px;border-radius:12px;background:repeating-linear-gradient(90deg,#4fc3f7 0 30px,rgba(79,195,247,.25) 30px 60px);transform-origin:0 50%"></div>'
    html += txt(f"{sid}_cs", "COLLISIONS: MAY BE TOO SLOW", 960, Y + 170, 48, CYAN, 900, 1200)
    js = [pop(f"#{sid}_os", ta, .5, .1, "back.out(3)"), rise(f"#{sid}_ol", th, 20), rise(f"#{sid}_bb", .1, 10), rise(f"#{sid}_td", .2, 10),
          st(f"#{sid}_cl", "scaleX:0", 0), tw(f"#{sid}_cl", "scaleX:.12", ts - .8, max(1.0, d - ts + .8), "power1.inOut"), rise(f"#{sid}_cs", ts, 20)]
    return html, J(*js)


def datestamp(sid, d, at=None, text="APRIL 2025", sub="A NEW CLUE", col=AMBER, **p):
    t = A(at, 0, .3)
    html = f'<div id="{sid}_bar" style="position:absolute;left:0;top:380px;width:1920px;height:260px;background:linear-gradient(90deg,rgba(0,0,0,0),rgba(255,183,77,.14),rgba(0,0,0,0))"></div>'
    html += txt(f"{sid}_t", text, 960, 390, 170, "#fff", 900, 1800, extra=f"letter-spacing:14px;text-shadow:0 0 60px {col}")
    html += txt(f"{sid}_g1", text, 960, 390, 170, CYAN, 900, 1800, extra="letter-spacing:14px;mix-blend-mode:screen") + txt(f"{sid}_g2", text, 960, 390, 170, PINK, 900, 1800, extra="letter-spacing:14px;mix-blend-mode:screen")
    h1, j1 = kin(f"{sid}_s", sub, 960, 620, 56, col, t + .7, w=1400)
    js = [st(f"#{sid}_bar", "scaleX:0", 0), tw(f"#{sid}_bar", "scaleX:1", t - .2, .5), st(f"#{sid}_t", "opacity:0,scale:2.2,filter:'blur(14px)'", 0), tw(f"#{sid}_t", "opacity:1,scale:1,filter:'blur(0px)'", t, .35, "power4.in"),
          tw(f"#{sid}_t", "scale:1.05", t + .4, max(.5, d - t), "sine.inOut")]
    for k, (g, dx) in enumerate(((f"#{sid}_g1", -12), (f"#{sid}_g2", 12))):
        js.append(st(g, "opacity:0", 0))
        for q, tt in enumerate((t + .35, t + .9, t + 1.8)):
            js += [st(g, f"opacity:.7,x:{dx * (1 if q % 2 else -1)}", tt), st(g, "opacity:0,x:0", tt + .08)]
    return html + h1, J(*js, j1)


def magfield(sid, d, at=None, **p):
    tt, tf = A(at, 0, 1.0), A(at, 1, 4.1)
    cx, cy = 540, 470
    lines = ""
    for k in range(7):
        s = .35 + k * .17
        lines += f'<ellipse cx="{cx}" cy="{cy}" rx="{70 * s * 3.2:.0f}" ry="{300 * s:.0f}" fill="none" stroke="#b388ff" stroke-opacity="{.85 - k * .09:.2f}" stroke-width="4"/>'
    html = f'<svg class="abs" width="1920" height="1080"><g id="{sid}_fl" style="transform-origin:{cx}px {cy}px">{lines}</g></svg>'
    html += dotdiv(f"{sid}_s", cx, cy, 46, "radial-gradient(circle at 35% 30%,#fff,#d6b8ff 55%,#5a2ea0)", "box-shadow:0 0 70px #b388ff")
    hs, js_ = seq(f"{sid}_n", ["×1", "×1,000", "×1 MILLION", "×1 BILLION", "×1,000 TRILLION"], tt - 1.0, 1.4,
                  f"left:930px;top:300px;width:980px;text-align:center;font-size:96px;color:#fff;text-shadow:0 0 40px {VIOLET}")
    html += txt(f"{sid}_l", "THE EARTH'S MAGNETIC FIELD", 1420, 450, 40, VIOLET, 800, 900)
    hb, jb = stars_burst(sid + "b", 40, tf, 1.4, cx, cy, 900, seed=41)
    h1, j1 = kin(f"{sid}_a", "A GIANT FLARE", 1420, 620, 80, GOLD, tf, w=900)
    js = [tw(f"#{sid}_fl", "rotation:25,scale:1.08", 0, d, "sine.inOut"), rise(f"#{sid}_l", tt + .5, 20), st(f"#{sid}_s", "scale:1", 0), tw(f"#{sid}_s", "scale:1.6", tf, .15, "power4.out"), tw(f"#{sid}_s", "scale:1", tf + .15, .8)]
    h0, j0 = hud(f"{sid}_h", "MAGNETAR · A NEUTRON STAR", .1, VIOLET)
    return html + hs + hb + h0 + h1, J(*js, js_, jb, j0, j1)


def flaredecay(sid, d, at=None, **p):
    tdec, tsg, tthird = A(at, 0, .8), A(at, 1, 4.0), A(at, 2, 7.2)
    X0, X1, Y0, Y1 = 220, 1100, 760, 260
    rnd = random.Random(6)
    pts = []
    for k in range(14):
        u = (k + .5) / 14; x = X0 + (X1 - X0) * u; v = math.exp(-u * 3.2) * .8 + .08
        pts.append((x, Y0 - (Y0 - Y1) * (v + rnd.uniform(-.04, .04))))
    curve = " L".join(f"{X0 + (X1 - X0) * i / 100:.0f},{Y0 - (Y0 - Y1) * (math.exp(-i / 100 * 3.2) * .8 + .08):.0f}" for i in range(101))
    html = (f'<svg class="abs" width="1920" height="1080"><line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="#35506b" stroke-width="4"/><line x1="{X0}" y1="{Y0}" x2="{X0}" y2="{Y1 - 40}" stroke="#35506b" stroke-width="4"/>'
            f'<path id="{sid}_cv" d="M{curve}" fill="none" stroke="{GOLD}" stroke-width="7" stroke-dasharray="1400" stroke-dashoffset="1400" style="filter:drop-shadow(0 0 10px {GOLD})"/></svg>')
    js = [tw(f"#{sid}_cv", "strokeDashoffset:0", tdec, 1.4, "power1.inOut")]
    for q, (x, y) in enumerate(pts):
        html += dotdiv(f"{sid}_p{q}", x, y, 10, CYAN, f"box-shadow:0 0 14px {CYAN}")
        js.append(pop(f"#{sid}_p{q}", .1 + q * .05, .3, .1))
    html += txt(f"{sid}_xl", "time after the flare →", (X0 + X1) / 2, Y0 + 20, 30, DIM, 700, 700) + txt(f"{sid}_yl", "afterglow", X0 + 100, Y1 - 90, 30, CYAN, 800, 300)
    html += txt(f"{sid}_m", "fits: radioactive decay<br>of new heavy elements", (X0 + X1) / 2 + 150, Y1 - 10, 38, GOLD, 800, 700)
    html += dotdiv(f"{sid}_e", 1500, 470, 170, "radial-gradient(circle at 35% 30%,#a8e6ff,#2a7fd0 55%,#0f3d6e)", "box-shadow:0 0 60px #4fc3f7")
    html += f'<div id="{sid}_w" style="position:absolute;left:1330px;top:300px;width:340px;height:340px;border-radius:50%;background:conic-gradient({GOLD}cc 0deg 120deg,rgba(0,0,0,0) 120deg)"></div>'
    html += txt(f"{sid}_t", "≈ 1/3 OF AN EARTH", 1500, 680, 54, GOLD, 900, 700) + txt(f"{sid}_t2", "from ONE flare (may have)", 1500, 750, 36, TXT, 700, 700)
    js += [rise(f"#{sid}_xl", .1, 10), rise(f"#{sid}_yl", .2, 10), rise(f"#{sid}_m", tdec + .8, 20), pop(f"#{sid}_e", tsg, .5, .3),
           st(f"#{sid}_w", "opacity:0,rotation:-120,scale:.6", 0), tw(f"#{sid}_w", "opacity:1,rotation:0,scale:1", tthird, .6, "back.out(1.5)"), rise(f"#{sid}_t", tthird + .1, 20), rise(f"#{sid}_t2", tthird + .4, 20)]
    return html, J(*js)


def goldpie(sid, d, at=None, **p):
    """Hedged pie: collisions = most; magnetar flares = up to ~10% IF the 2025 result holds (hatched, dashed edge)."""
    tm, tt, tc = A(at, 0, 1.1), A(at, 1, 3.6), A(at, 2, 6.7)
    cx, cy, R = 640, 480, 290
    html = (f'<div id="{sid}_pie" style="position:absolute;left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px;border-radius:50%;'
            f'background:conic-gradient({GOLD} 0deg 324deg,rgba(0,0,0,0) 324deg);box-shadow:0 0 70px rgba(255,209,102,.4)"></div>'
            f'<div id="{sid}_sl" style="position:absolute;left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px;border-radius:50%;'
            f'background:conic-gradient(rgba(0,0,0,0) 0deg 324deg,{VIOLET} 324deg 360deg);-webkit-mask-image:repeating-linear-gradient(45deg,#000 0 14px,rgba(0,0,0,.35) 14px 24px)"></div>')
    html += box(f"{sid}_b1", 1080, 220, 720, 210, VIOLET, inner=f'<div class="lbl" style="left:0;top:26px;width:712px;text-align:center;font-size:48px;font-weight:900;color:{VIOLET}">MAGNETAR FLARES</div><div class="lbl" style="left:0;top:100px;width:712px;text-align:center;font-size:40px;color:{TXT}">up to ~10%? · if the result holds</div>', extra="border-style:dashed")
    html += box(f"{sid}_b2", 1080, 500, 720, 210, GOLD, inner=f'<div class="lbl" style="left:0;top:26px;width:712px;text-align:center;font-size:48px;font-weight:900;color:{GOLD}">NEUTRON-STAR COLLISIONS</div><div class="lbl" style="left:0;top:100px;width:712px;text-align:center;font-size:40px;color:{TXT}">most of the rest</div>')
    js = [st(f"#{sid}_pie", "opacity:0,rotation:-200,scale:.6", 0), tw(f"#{sid}_pie", "opacity:1,rotation:0,scale:1", .1, .9, "power3.out"),
          st(f"#{sid}_sl", "opacity:0,scale:1", 0), tw(f"#{sid}_sl", "opacity:1,scale:1.08", tt, .5, "back.out(2)"), pop(f"#{sid}_b1", tm, .5, .7), pop(f"#{sid}_b2", tc, .5, .7)]
    h1, j1 = hud(f"{sid}_h", "HEAVY ELEMENTS IN OUR GALAXY · ONE POSSIBLE SPLIT", .1, GOLD)
    return html + h1, J(*js, j1)


def caution(sid, d, at=None, **p):
    tn, to, tc, tm = A(at, 0, .5), A(at, 1, 1.8), A(at, 2, 4.0), A(at, 3, 6.6)
    h0, j0 = kin(f"{sid}_t", "A WORD OF CAUTION", 960, 90, 72, AMBER, .05, w=1500)
    html, js = h0, [j0]
    for q, (w, t) in enumerate((("A NEW RESULT", tn), ("FROM ONE EVENT", to), ("STILL BEING CHECKED", tc))):
        y = 270 + q * 150
        html += box(f"{sid}_b{q}", 480, y, 960, 120, AMBER, inner=f'<div class="lbl" style="left:40px;top:24px;font-size:58px;font-weight:900;color:#fff">⚠ {w}</div>')
        js += [st(f"#{sid}_b{q}", "opacity:0,x:-400", 0), tw(f"#{sid}_b{q}", "opacity:1,x:0", t, .5, "power3.out")]
    h1, j1 = kin(f"{sid}_m", "BUT LOOK WHAT IT MEANS…", 960, 760, 56, TEAL, tm, w=1500)
    return html + h1, J(*js, j1)


def onlyway(sid, d, at=None, **p):
    to, tonly = A(at, 0, 1.5), A(at, 1, 3.8)
    path = chirp_path(260, 1660, 380, amp0=4, amp1=110, n=500, cycles=26)
    html = f'<svg class="abs" width="1920" height="1080"><path id="{sid}_c" d="{path}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-dasharray="5000" stroke-dashoffset="5000" style="filter:drop-shadow(0 0 10px {GOLD})"/></svg>'
    h1, j1 = kin(f"{sid}_a", "WE WATCHED GOLD BEING MADE ONCE…", 960, 600, 62, GOLD, to - .5, w=1700)
    h2, j2 = kin(f"{sid}_b", "…WAS IT THE ONLY WAY?", 960, 700, 76, "#fff", tonly - .2, w=1700)
    js = [tw(f"#{sid}_c", "strokeDashoffset:0", .1, max(.8, to), "power1.in"), tw(f"#{sid}_c", "opacity:.3", tonly - .3, .6)]
    hp, jp = particles(sid + "p", 50, "up", 960, 900, .5, d, (GOLD, "#fff3c0", AMBER), 40, 900, (4, 9), seed=7)
    return hp + html + h1 + h2, J(jp, *js, j1, j2)


# ======================================================================= CH5 ARRIVAL ON EARTH
def atomdrift(sid, d, at=None, **p):
    tcol, tfl, tex = A(at, 0, 3.0), A(at, 1, 4.2), A(at, 2, 5.2)
    srcs = [("COLLISIONS", tcol, 200, GOLD), ("FLARES", tfl, 470, VIOLET), ("EXPLOSIONS", tex, 740, RED)]
    html, js = "", []
    cx, cy = 1450, 480
    html += glowdiv(f"{sid}_cl", cx, cy, 420, "150,180,255", .6) + glowdiv(f"{sid}_cl2", cx, cy, 200, "255,220,180", .5)
    js += [st(f"#{sid}_cl", "opacity:.3,scale:.8", 0), tw(f"#{sid}_cl", "opacity:1,scale:1.2", tex, max(1.0, d - tex), "sine.inOut")]
    rnd = random.Random(19)
    for q, (w, t, y, c) in enumerate(srcs):
        html += dotdiv(f"{sid}_s{q}", 200, y, 40, f"radial-gradient(circle,#fff,{c} 70%)", f"box-shadow:0 0 50px {c}") + txt(f"{sid}_t{q}", w, 380, y - 26, 44, c, 900, 400, "left")
        js += [pop(f"#{sid}_s{q}", t, .4, .1, "back.out(3)"), rise(f"#{sid}_t{q}", t, 20)]
        for k in range(18):
            html += dotdiv(f"{sid}_a{q}_{k}", 200, y, 7, c, f"box-shadow:0 0 12px {c};opacity:0")
            tt = t + .2 + k * .18
            js += [st(f"#{sid}_a{q}_{k}", "x:0,y:0,opacity:0", 0), tw(f"#{sid}_a{q}_{k}", "opacity:1", tt, .1, "none"),
                   tw(f"#{sid}_a{q}_{k}", f"x:{cx - 200 + rnd.uniform(-220, 220):.0f},y:{cy - y + rnd.uniform(-200, 200):.0f}", tt, 2.4, "sine.inOut")]
    h1, j1 = hud(f"{sid}_h", "HEAVY ATOMS THROWN INTO SPACE", .1, TEAL)
    return html + h1, J(*js, j1)


def theiaimpact(sid, d, at=None, **p):
    tm, ts = A(at, 0, 3.0), A(at, 1, 4.3)
    ex, ey = 1240, 500
    html = glowdiv(f"{sid}_eg", ex, ey, 340, "255,120,40", .45) + dotdiv(f"{sid}_e", ex, ey, 230, "radial-gradient(circle at 35% 30%,#ffb36b,#d2421c 55%,#5a1206)", "box-shadow:0 0 80px rgba(255,100,40,.7)")
    html += dotdiv(f"{sid}_t", 0, ey - 120, 122, "radial-gradient(circle at 35% 30%,#d9c3a5,#8a6a52 60%,#3a2a20)", "box-shadow:0 0 40px rgba(220,190,150,.4)")
    html += txt(f"{sid}_tl", "MARS-SIZED", 0, ey - 300, 46, AMBER, 900, 500) + txt(f"{sid}_el", "YOUNG EARTH", ex, ey + 250, 40, "#ff9a6a", 900, 500)
    html += f'<div class="flash" id="{sid}_fl" style="background:radial-gradient(circle at 54% 40%,#fff,rgba(255,200,120,.7) 22%,rgba(255,140,60,0) 55%)"></div>'
    hb, jb = particles(sid + "d", 90, "out", ex - 200, ey - 110, ts, max(1.0, d - ts), ("#ffb36b", "#ff6a2a", "#fff1c0"), 20, 700, (5, 14), seed=27)
    js = [st(f"#{sid}_t", "x:-200", 0), tw(f"#{sid}_t", "x:1060", 0, ts, "power2.in"), st(f"#{sid}_tl", "x:-200", 0), tw(f"#{sid}_tl", "x:700", 0, max(.5, tm), "power1.in"), rise(f"#{sid}_tl", tm - .3, 20),
          tw(f"#{sid}_tl", "opacity:0", ts - .4, .3), rise(f"#{sid}_el", .3, 20),
          st(f"#{sid}_t", "opacity:1", 0), st(f"#{sid}_t", "opacity:0", ts + .05), st(f"#{sid}_fl", "opacity:0", 0), tw(f"#{sid}_fl", "opacity:1", ts, .06, "none"), tw(f"#{sid}_fl", "opacity:0", ts + .06, 1.2),
          tw(f"#{sid}_e", "scale:1.08,x:30", ts, .3, "power4.out"), tw(f"#{sid}_e", "scale:1,x:0", ts + .3, 1.5, "elastic.out(1,.4)")]
    h1, j1 = hud(f"{sid}_h", "≈ 4.5 BILLION YEARS AGO · THE LEADING IDEA", .05, AMBER)
    return html + hb + h1, J(*js, jb, j1)


def moonform(sid, d, at=None, **p):
    tr, tco, tm = A(at, 0, .2), A(at, 1, 4.4), A(at, 2, 6.5)
    cx, cy = 960, 470
    html = dotdiv(f"{sid}_e", cx, cy, 170, "radial-gradient(circle at 35% 30%,#ffb36b,#c4421c 55%,#4a1006)", "box-shadow:0 0 70px rgba(255,100,40,.6)")
    rnd = random.Random(33)
    ring = f'<div id="{sid}_rg" style="position:absolute;left:{cx}px;top:{cy}px;width:0;height:0">'
    for k in range(220):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(280, 400)
        s = rnd.choice([6, 8, 10, 12])
        ring += f'<div class="dot" style="left:{math.cos(a) * r:.0f}px;top:{math.sin(a) * r:.0f}px;width:{s}px;height:{s}px;background:{rnd.choice(["#ffb36b", "#ff8a4a", "#d9c3a5", "#fff1c0"])};box-shadow:0 0 8px #ff8a4a"></div>'
    ring += "</div>"
    html += f'<div id="{sid}_tilt" style="position:absolute;left:0;top:0;width:1920px;height:1080px;transform:scaleY(.38);transform-origin:{cx}px {cy}px">{ring}</div>'
    html += dotdiv(f"{sid}_ec", cx, cy, 170, "radial-gradient(circle at 35% 30%,#8fd3ff,#3c74a8 55%,#1a2a44)", "opacity:0")
    html += dotdiv(f"{sid}_m", cx + 340, cy - 40, 64, "radial-gradient(circle at 35% 30%,#f4f4f4,#a8a8a8 60%,#505050)", "box-shadow:0 0 40px rgba(255,255,255,.4)")
    js = [st(f"#{sid}_rg", "opacity:0,scale:.4", 0), tw(f"#{sid}_rg", "opacity:1,scale:1", tr, .8, "power3.out"), tw(f"#{sid}_rg", "rotation:200", tr, max(1.0, d - tr), "none"),
          tw(f"#{sid}_rg", "scale:.6,opacity:.2", tm - .8, 1.0, "power2.in"), st(f"#{sid}_ec", "opacity:0", 0), tw(f"#{sid}_ec", "opacity:1", tco, 2.0),
          st(f"#{sid}_m", "opacity:0,scale:.1", 0), tw(f"#{sid}_m", "opacity:1,scale:1", tm - .6, .8, "back.out(1.6)")]
    h1, j1 = kin(f"{sid}_a", "A RING OF MOLTEN ROCK", 960, 100, 62, AMBER, tr, w=1500)
    h2, j2 = kin(f"{sid}_b", "IT COOLED · IT CLUMPED · THE MOON", 960, 780, 56, "#e8e8e8", tco, w=1600)
    return html + h1 + h2, J(*js, j1, j2)


def whymoon(sid, d, at=None, **p):
    tm, tsp = A(at, 0, 1.2), A(at, 1, 4.2)
    html = dotdiv(f"{sid}_e", 560, 450, 200, "radial-gradient(circle at 35% 30%,#a8e6ff,#2a7fd0 55%,#0f3d6e)", "box-shadow:0 0 60px #4fc3f7")
    html += dotdiv(f"{sid}_m", 900, 330, 55, "radial-gradient(circle at 35% 30%,#f4f4f4,#a8a8a8 60%,#505050)")
    html += txt(f"{sid}_a", "A BIG MOON FOR ITS PLANET", 1400, 260, 54, "#e8e8e8", 900, 900)
    html += (f'<svg class="abs" width="1920" height="1080"><g id="{sid}_sp" style="transform-origin:560px 450px"><path d="M560,210 A240,240 0 1 1 330,520" fill="none" stroke="{TEAL}" stroke-width="10" stroke-linecap="round"/>'
             f'<polygon points="330,520 300,470 360,480" fill="{TEAL}"/></g></svg>')
    html += txt(f"{sid}_b", "A FAST-SPINNING EARTH", 1400, 560, 54, TEAL, 900, 900)
    js = [rise(f"#{sid}_a", tm, 30), pop(f"#{sid}_m", tm - .2, .5, .3), st(f"#{sid}_sp", "opacity:0", 0), tw(f"#{sid}_sp", "opacity:1", tsp - .2, .3), tw(f"#{sid}_sp", "rotation:720", tsp - .2, max(1.0, d - tsp + .2), "power1.in"), rise(f"#{sid}_b", tsp, 30),
          tw(f"#{sid}_e", "rotation:180", 0, d, "none")]
    h1, j1 = hud(f"{sid}_h", "WHAT THE GIANT IMPACT EXPLAINS", .05, TEAL)
    return html + h1, J(*js, j1)


def chemmatch(sid, d, at=None, **p):
    tth, tyet, tid = A(at, 0, 3.4), A(at, 1, 4.8), A(at, 2, 7.1)
    html = (f'<div id="{sid}_pie" style="position:absolute;left:220px;top:260px;width:360px;height:360px;border-radius:50%;background:conic-gradient(#d9a57a 0deg 290deg,#4fa8e0 290deg)"></div>')
    html += txt(f"{sid}_pl", "SIMULATIONS: THE MOON = MOSTLY THEIA", 400, 650, 34, "#d9a57a", 800, 600)
    rnd = random.Random(4)
    vals = [rnd.uniform(.4, 1) for _ in range(6)]
    for side, (x0, c, nm) in enumerate(((900, "#4fa8e0", "EARTH ROCKS"), (1380, "#cfcfcf", "MOON ROCKS"))):
        html += txt(f"{sid}_n{side}", nm, x0 + 190, 200, 38, c, 900, 420)
        for k, v in enumerate(vals):
            vv = v if side == 0 else v * rnd.uniform(.97, 1.03)
            html += f'<div id="{sid}_b{side}_{k}" style="position:absolute;left:{x0 + k * 64}px;top:{640 - 380 * vv:.0f}px;width:46px;height:{380 * vv:.0f}px;border-radius:8px 8px 0 0;background:{c};transform-origin:50% 100%"></div>'
    js = [st(f"#{sid}_pie", "opacity:0,rotation:-180,scale:.5", 0), tw(f"#{sid}_pie", "opacity:1,rotation:0,scale:1", .2, .8, "power3.out"), rise(f"#{sid}_pl", tth - .2, 20)]
    for side in range(2):
        js.append(rise(f"#{sid}_n{side}", tyet - .2 + side * .2, 20))
        for k in range(6):
            js += [st(f"#{sid}_b{side}_{k}", "scaleY:0", 0), tw(f"#{sid}_b{side}_{k}", "scaleY:1", tyet + side * .4 + k * .06, .5, "back.out(1.6)")]
    h1, j1 = stamp(f"{sid}_st", "ALMOST IDENTICAL", 1290, 690, TEAL, tid, 70, -5)
    h0, j0 = hud(f"{sid}_h", "ISOTOPE FINGERPRINTS (ILLUSTRATIVE)", .05, CYAN)
    return html + h1 + h0, J(*js, j1, j0)


def ideas(sid, d, at=None, **p):
    tb, tmx, tn = A(at, 0, 2.6), A(at, 1, 4.9), A(at, 2, 6.9)
    h0, j0 = kin(f"{sid}_t", "SCIENTISTS' IDEAS", 960, 90, 66, TXT, .05, w=1400)
    html = h0 + box(f"{sid}_a", 220, 260, 680, 260, CYAN, inner=f'<div class="lbl" style="left:0;top:50px;width:672px;text-align:center;font-size:52px;font-weight:900;color:{CYAN}">THEIA FORMED<br>RIGHT BESIDE EARTH?</div>')
    html += box(f"{sid}_b", 1020, 260, 680, 260, AMBER, inner=f'<div class="lbl" style="left:0;top:50px;width:672px;text-align:center;font-size:52px;font-weight:900;color:{AMBER}">VIOLENT<br>MIXING?</div>')
    h1, j1 = stamp(f"{sid}_s", "NONE HAS WON", 960, 600, RED, tn, 96, -6)
    js = [j0, pop(f"#{sid}_a", tb, .5, .6), pop(f"#{sid}_b", tmx, .5, .6), tw(f"#{sid}_a", "rotation:-2", tb + .5, max(.5, d - tb), "sine.inOut"), tw(f"#{sid}_b", "rotation:2", tmx + .5, max(.5, d - tmx), "sine.inOut")]
    return html + h1, J(*js, j1)


def wheretheia(sid, d, at=None, **p):
    tms, tfr, trem = A(at, 0, .6), A(at, 1, 2.8), A(at, 2, 5.0)
    html = dotdiv(f"{sid}_th", 600, 470, 170, "radial-gradient(circle at 35% 30%,#d9c3a5,#8a6a52 60%,#3a2a20)", "box-shadow:0 0 40px rgba(220,190,150,.4)")
    html += txt(f"{sid}_tl", "THEIA", 600, 680, 54, AMBER, 900, 500)
    html += dotdiv(f"{sid}_m", 1450, 300, 70, "radial-gradient(circle at 35% 30%,#f4f4f4,#a8a8a8 60%,#505050)") + txt(f"{sid}_ml", "→ THE MOON (a fraction)", 1450, 400, 40, "#e8e8e8", 800, 700)
    html += dotdiv(f"{sid}_pc", 600, 470, 40, "#d9c3a5", "")
    html += txt(f"{sid}_q", "?", 1450, 520, 220, GOLD, 900, 400, extra=f"text-shadow:0 0 60px {GOLD}")
    html += txt(f"{sid}_r", "AND THE REST?", 1450, 780, 56, GOLD, 900, 800)
    js = [pop(f"#{sid}_th", tms - .3, .5, .3), rise(f"#{sid}_tl", tms, 20), st(f"#{sid}_pc", "opacity:0", 0), st(f"#{sid}_pc", "opacity:1", tfr), tw(f"#{sid}_pc", "x:850,y:-170,scale:1.6", tfr, 1.0, "power2.inOut"),
          pop(f"#{sid}_m", tfr + .9, .4, .5), rise(f"#{sid}_ml", tfr + 1.0, 20), pop(f"#{sid}_q", trem, .6, 2.0, "expo.out"), rise(f"#{sid}_r", trem + .3, 20),
          tw(f"#{sid}_q", "scale:1.1", trem + .6, .5, "sine.inOut"), tw(f"#{sid}_q", "scale:1", trem + 1.1, .5, "sine.inOut")]
    return html, J(*js)


# ======================================================================= CH6 THE PLANET INSIDE YOU
def seismic(sid, d, at=None, **p):
    """Earth cross-section: quake rays ring through; near the core-mantle boundary they slow in two regions (motif blobs)."""
    tdeep, tb, tslow, ttwo = A(at, 0, .2), A(at, 1, 1.4), A(at, 2, 4.5), A(at, 3, 5.4)
    cx, cy, R = 760, 470, 380
    html = earth_xsec(f"{sid}_x", cx, cy, R)
    rays = ""
    qx, qy = cx, cy - R
    for k in range(9):
        a = math.radians(-60 + k * 15)
        ex, ey = cx + R * math.sin(a * 2.0), cy + R * math.cos(a * 2.0)
        ctrl_x, ctrl_y = cx + (ex - cx) * .1 + (qx - cx) * .1, cy + R * .25
        rays += f'<path id="{sid}_r{k}" d="M{qx},{qy} Q{ctrl_x:.0f},{ctrl_y:.0f} {ex:.0f},{ey:.0f}" fill="none" stroke="#fff3c0" stroke-width="4" stroke-dasharray="1400" stroke-dashoffset="1400" opacity=".9"/>'
    html += f'<svg class="abs" width="1920" height="1080">{rays}</svg>'
    html += dotdiv(f"{sid}_q", qx, qy, 18, "#fff", f"box-shadow:0 0 40px 14px {GOLD}")
    for q, (bx, by) in enumerate(((cx - 250, cy + 40), (cx + 250, cy - 20))):
        html += f'<div id="{sid}_b{q}" style="position:absolute;left:{bx - 90}px;top:{by - 60}px;width:180px;height:120px;border-radius:50% 50% 45% 55%;background:radial-gradient(circle,rgba(255,60,60,.95),rgba(180,20,40,.6) 70%,rgba(180,20,40,0));box-shadow:0 0 50px rgba(255,60,60,.8)"></div>'
    js = [pop(f"#{sid}_q", .05, .3, .1, "back.out(3)")]
    for k in range(9):
        js += [tw(f"#{sid}_r{k}", "strokeDashoffset:0", .1 + k * .05, 2.0, "power1.out"), tw(f"#{sid}_r{k}", "opacity:.35", tslow, .8)]
    for q in range(2):
        js += [st(f"#{sid}_b{q}", "opacity:0,scale:.2", 0), tw(f"#{sid}_b{q}", "opacity:1,scale:1", ttwo + q * .3, .7, "back.out(1.6)"), tw(f"#{sid}_b{q}", "scale:1.08", ttwo + 1.0, max(.5, d - ttwo - 1), "sine.inOut")]
    html += txt(f"{sid}_m", "mantle", cx, cy - R + 60, 30, "#ffe0c0", 700, 300) + txt(f"{sid}_c", "core", cx, cy - 20, 34, "#5a3000", 900, 300)
    h1, j1 = kin(f"{sid}_a", "DEEP DOWN, AT THE CORE'S EDGE…", 1500, 180, 50, TXT, tdeep, w=760)
    h2, j2 = kin(f"{sid}_b", "THE WAVES SLOW DOWN", 1500, 420, 60, RED, tslow, w=760)
    h3, j3 = kin(f"{sid}_d", "IN TWO ENORMOUS REGIONS", 1500, 600, 50, GOLD, ttwo, w=760)
    js += [rise(f"#{sid}_m", tb, 10), rise(f"#{sid}_c", tb, 10)]
    return html + h1 + h2 + h3, J(*js, j1, j2, j3)


def llvpmap(sid, d, at=None, **p):
    """Motif: the two blobs, one under Africa, one under the Pacific (roughly opposite sides), sitting on the core."""
    tblob, tth, tcore, tl = A(at, 0, .5), A(at, 1, 2.6), A(at, 2, 6.0), A(at, 3, 7.8)
    cx, cy, R = 960, 500, 360
    html = earth_xsec(f"{sid}_x", cx, cy, R)
    html += txt(f"{sid}_af", "AFRICA", cx - R - 40, cy - 200, 44, "#9be27a", 900, 400) + txt(f"{sid}_pa", "PACIFIC", cx + R + 40, cy + 150, 44, "#7ac8ff", 900, 400)
    for q, (bx, by, rot) in enumerate(((cx - 205, cy - 30, 20), (cx + 205, cy + 30, 200))):
        html += f'<div id="{sid}_b{q}" style="position:absolute;left:{bx - 110}px;top:{by - 80}px;width:220px;height:160px;border-radius:55% 45% 50% 50%;transform:rotate({rot}deg);background:radial-gradient(circle,rgba(255,70,70,.95),rgba(170,20,40,.7) 70%,rgba(170,20,40,0));box-shadow:0 0 60px rgba(255,60,60,.8)"></div>'
    js = [st(f"#{sid}_x", "rotation:-20", 0), tw(f"#{sid}_x", "rotation:10", 0, d, "sine.inOut"), rise(f"#{sid}_af", .1, 20), rise(f"#{sid}_pa", .3, 20)]
    for q in range(2):
        js += [st(f"#{sid}_b{q}", "opacity:0,scale:.3", 0), tw(f"#{sid}_b{q}", "opacity:1,scale:1", tblob + q * .25, .6, "back.out(1.7)"), tw(f"#{sid}_b{q}", "scale:1.1", tblob + 1, 1.2, "sine.inOut"), tw(f"#{sid}_b{q}", "scale:1", tblob + 2.2, 1.2, "sine.inOut")]
    h1, j1 = kin(f"{sid}_a", "THOUSANDS OF KM ACROSS", 960, 70, 56, TXT, tth, w=1400)
    h2, j2 = kin(f"{sid}_b", "SITTING ON TOP OF THE CORE", 960, 140, 48, GOLD, tcore, w=1400)
    h3, j3 = kin(f"{sid}_c", "“LLVPs”", 1640, 760, 56, RED, tl, w=500)
    return html + h1 + h2 + h3, J(*js, j1, j2, j3)


def twoideas(sid, d, at=None, **p):
    ta, tp, to = A(at, 0, .3), A(at, 1, 3.4), A(at, 2, 7.6)
    h0, j0 = kin(f"{sid}_t", "NOBODY AGREES WHAT THEY ARE", 960, 80, 64, TXT, ta, w=1700)
    html = h0
    html += box(f"{sid}_a", 160, 230, 760, 520, CYAN, inner=(f'<svg width="760" height="330" style="position:absolute;left:0;top:10px"><rect x="40" y="60" width="680" height="40" fill="#2a5e9a"/>'
                                                              f'<g id="{sid}_slab"><rect x="300" y="100" width="300" height="40" fill="#1f4c7c" transform="rotate(30 300 100)"/></g></svg>'
                                                              f'<div class="lbl" style="left:0;top:340px;width:752px;text-align:center;font-size:46px;font-weight:900;color:{CYAN}">OLD OCEAN FLOOR<br>THAT SANK?</div>'))
    html += box(f"{sid}_b", 1000, 230, 760, 520, GOLD, inner=f'<div class="lbl" style="left:0;top:40px;width:752px;text-align:center;font-size:240px;font-weight:900;color:{GOLD}">?</div><div class="lbl" style="left:0;top:340px;width:752px;text-align:center;font-size:46px;font-weight:900;color:{GOLD}">SOMETHING<br>MUCH OLDER?</div>')
    js = [j0, pop(f"#{sid}_a", tp - .2, .5, .6), st(f"#{sid}_slab", "y:0", 0), tw(f"#{sid}_slab", "y:120,x:40", tp + .3, max(1.0, to - tp), "power1.in"), pop(f"#{sid}_b", to - .2, .5, .6)]
    return html, J(*js)


def sinkblobs(sid, d, at=None, **p):
    tds, tsk, ttwo, tsv = A(at, 0, 1.7), A(at, 1, 3.7), A(at, 2, 5.9), A(at, 3, 7.8)
    cx, cy, R = 760, 490, 380
    html = earth_xsec(f"{sid}_x", cx, cy, R, young=True)
    rnd = random.Random(15)
    js = []
    targets = [(cx - 230, cy + 20), (cx + 230, cy - 10)]
    for k in range(10):
        a = rnd.uniform(-1.2, 1.2) + (math.pi if k % 2 else 0)
        sx, sy = cx + (R - 40) * math.sin(a), cy - (R - 40) * math.cos(a)
        tx, ty = targets[k % 2]
        tx += rnd.uniform(-50, 50); ty += rnd.uniform(-40, 40)
        s = rnd.randint(26, 46)
        html += dotdiv(f"{sid}_b{k}", sx, sy, s, "radial-gradient(circle,#b388ff,#5a2ea0 70%)", "box-shadow:0 0 30px #b388ff;opacity:0")
        t = tds + k * .12
        js += [st(f"#{sid}_b{k}", "opacity:0,scale:.2", 0), tw(f"#{sid}_b{k}", "opacity:1,scale:1", t, .4), tw(f"#{sid}_b{k}", f"x:{tx - sx:.0f},y:{ty - sy:.0f}", tsk, max(1.0, ttwo - tsk + .6), "power2.inOut")]
    hs, js_ = seq(f"{sid}_n", ["0", "1", "2", "3", "4", "4.5 BILLION YEARS"], tsv, 1.6, f"left:1180px;top:520px;width:700px;text-align:center;font-size:72px;color:{GOLD};text-shadow:0 0 30px {GOLD}")
    h0, j0 = hud(f"{sid}_h", "THE 2023 PROPOSAL · SIMULATIONS", .05, VIOLET)
    h1, j1 = kin(f"{sid}_a", "DENSE BLOBS OF THEIA'S MANTLE…", 1520, 140, 46, VIOLET, tds, w=760)
    h2, j2 = kin(f"{sid}_b", "…SANK INTO TWO PILES", 1520, 300, 46, TXT, ttwo - .4, w=760)
    html += txt(f"{sid}_s", "and survived", 1530, 450, 40, DIM, 700, 600)
    js.append(rise(f"#{sid}_s", tsv - .3, 20))
    return html + hs + h0 + h1 + h2, J(*js, js_, j0, j1, j2)


def denser(sid, d, at=None, **p):
    tt, tp, tset = A(at, 0, 2.3), A(at, 1, 3.6), A(at, 2, 7.0)
    html = (f'<div style="position:absolute;left:1100px;top:180px;width:560px;height:640px;border-radius:24px;background:linear-gradient(#e8892f,#8a3a10);border:4px solid #ffb36b;opacity:.95"></div>'
            f'<div style="position:absolute;left:1100px;top:760px;width:560px;height:60px;border-radius:0 0 24px 24px;background:#f2a33a"></div>')
    html += txt(f"{sid}_m", "MANTLE", 1380, 200, 40, "#ffe0c0", 900, 400) + txt(f"{sid}_c", "CORE", 1380, 768, 36, "#5a3000", 900, 400)
    html += f'<div id="{sid}_blob" style="position:absolute;left:1300px;top:240px;width:160px;height:110px;border-radius:50% 50% 45% 55%;background:radial-gradient(circle,#b388ff,#5a2ea0 75%);box-shadow:0 0 40px #b388ff"></div>'
    hs, js_ = seq(f"{sid}_n", ["+0%", "+1%", "+2%", "2 – 3.5%"], tt - .6, 1.2, f"left:120px;top:300px;width:900px;text-align:center;font-size:160px;color:#fff;text-shadow:0 0 50px {VIOLET}")
    html += txt(f"{sid}_d", "DENSER THAN THE REST OF THE MANTLE", 570, 520, 44, VIOLET, 900, 900)
    html += txt(f"{sid}_s", "just enough to settle at the bottom · and stay", 570, 640, 38, TXT, 700, 900)
    js = [st(f"#{sid}_blob", "y:0", 0), tw(f"#{sid}_blob", "y:400", tp, max(1.0, tset - tp + 1.0), "power2.inOut"), tw(f"#{sid}_blob", "scaleY:.8,scaleX:1.15", tset + .8, .6, "power2.out"),
          rise(f"#{sid}_m", .1, 10), rise(f"#{sid}_c", .2, 10), rise(f"#{sid}_d", tp, 20), rise(f"#{sid}_s", tset, 20)]
    h0, j0 = hud(f"{sid}_h", "WHAT THE MODELS FOUND", .05, VIOLET)
    return html + hs + h0, J(*js, js_, j0)


def proposal(sid, d, at=None, **p):
    tpr, tpf, tal, tte, tse, tlu = A(at, 0, .5), A(at, 1, 2.6), A(at, 2, 4.2), A(at, 3, 9.9), A(at, 4, 11.2), A(at, 5, 12.8)
    html = box(f"{sid}_a", 260, 120, 640, 200, TEAL, inner=f'<div class="lbl" style="left:0;top:55px;width:632px;text-align:center;font-size:76px;font-weight:900;color:{TEAL}">PROPOSAL ✓</div>')
    html += box(f"{sid}_b", 1020, 120, 640, 200, RED, inner=f'<div class="lbl" style="left:0;top:55px;width:632px;text-align:center;font-size:76px;font-weight:900;color:{RED}">PROOF ✕</div>')
    h1, j1 = kin(f"{sid}_c", "OTHER EXPLANATIONS ARE STILL ALIVE", 960, 370, 50, AMBER, tal, w=1700)
    js = [pop(f"#{sid}_a", tpr, .5, .6), pop(f"#{sid}_b", tpf, .5, .6)]
    html += txt(f"{sid}_t", "HOW SCIENCE CAN TEST IT:", 960, 480, 44, TXT, 800, 1400)
    js.append(rise(f"#{sid}_t", tte - .6, 20))
    for q, (w, t, c) in enumerate((("BETTER SEISMIC MAPS", tse, CYAN), ("LUNAR CHEMISTRY", tlu, "#e8e8e8"), ("METEORITE CHEMISTRY", tlu + .7, AMBER))):
        html += f'<div class="pill" id="{sid}_p{q}" style="left:{180 + q * 540}px;top:580px;color:{c};border-color:{c};font-size:40px">{w}</div>'
        js += [st(f"#{sid}_p{q}", "opacity:0,y:40", 0), tw(f"#{sid}_p{q}", "opacity:1,y:0", t, .45, "back.out(2)")]
    return html + h1, J(*js, j1)


# ======================================================================= CH7 THE GOLD TWIST
def goldtwist(sid, d, **p):
    hb, jb = stars_burst(sid + "b", 60, 0.0, min(d, 3), seed=52)
    hp, jp = particles(sid + "p", 60, "up", 960, 900, .2, d, (GOLD, "#fff3c0", AMBER), 40, 900, (4, 10), seed=9)
    html = txt(f"{sid}_t", "BACK TO THE GOLD", 960, 300, 150, GOLD, 900, 1800, extra=f"text-shadow:0 0 80px {GOLD}")
    html += txt(f"{sid}_s", "a twist", 960, 500, 70, "#fff", 700, 800)
    js = [st(f"#{sid}_t", "opacity:0,scale:3,scaleX:4.5", 0), tw(f"#{sid}_t", "opacity:1,scale:1,scaleX:1", 0.05, 0.6, "expo.out"), tw(f"#{sid}_t", "scale:1.06", .65, d, "sine.inOut"),
          rise(f"#{sid}_s", 1.3, 30)]
    return hb + hp + html, J(jb, jp, *js)


def coresink(sid, d, at=None, **p):
    ti, tc, tg, tm = A(at, 0, 2.2), A(at, 1, 4.1), A(at, 2, 5.8), A(at, 3, 8.1)
    cx, cy, R = 760, 480, 380
    html = dotdiv(f"{sid}_e", cx, cy, R, "radial-gradient(circle,#ff9a3a 20%,#c4421c 70%,#5a1206)", "box-shadow:0 0 90px rgba(255,100,40,.5)")
    html += dotdiv(f"{sid}_core", cx, cy, 150, "radial-gradient(circle at 35% 30%,#fff,#c7cdd6 50%,#6b7280)", "box-shadow:0 0 50px #c7cdd6")
    rnd = random.Random(23)
    js = [st(f"#{sid}_core", "scale:0", 0), tw(f"#{sid}_core", "scale:1", ti + .4, max(1.0, tc - ti + .8), "power2.out")]
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(220, 340)
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        gold = k % 3 == 0
        c = GOLD if gold else "#c7cdd6"
        html += dotdiv(f"{sid}_d{k}", sx, sy, 12 if gold else 15, c, f"box-shadow:0 0 16px {c};opacity:0")
        t = (tg if gold else ti) + rnd.uniform(0, 1.2)
        js += [st(f"#{sid}_d{k}", "opacity:0", 0), tw(f"#{sid}_d{k}", "opacity:1", t, .2), tw(f"#{sid}_d{k}", f"x:{cx - sx:.0f},y:{cy - sy:.0f},scale:.5", t + .1, 1.6, "power2.in"), tw(f"#{sid}_d{k}", "opacity:0", t + 1.6, .2)]
    h1, j1 = kin(f"{sid}_a", "IRON SANK → THE CORE", 1500, 160, 54, IRON, ti - .2, w=760)
    h2, j2 = kin(f"{sid}_b", "GOLD LOVES IRON", 1500, 380, 70, GOLD, tg, w=760)
    h3, j3 = kin(f"{sid}_c", "MOST OF EARTH'S GOLD WENT DOWN WITH IT", 1500, 560, 44, AMBER, tm - .2, w=760)
    html += dotdiv(f"{sid}_cg", cx, cy, 150, "radial-gradient(circle at 35% 30%,#fff,#ffd166 50%,#a07a20)", "box-shadow:0 0 70px #ffd166;opacity:0")
    js += [st(f"#{sid}_cg", "opacity:0", 0), tw(f"#{sid}_cg", "opacity:.85", tm, 1.2)]
    return html + h1 + h2 + h3, J(*js, j1, j2, j3)


def goldlayer(sid, d, at=None, **p):
    """Core gold layer thickness diagram: enough to coat the whole surface several metres deep; ~3,000 km down."""
    tco, tsv, tun, tth = A(at, 0, 1.8), A(at, 1, 4.6), A(at, 2, 6.9), A(at, 3, 9.1)
    cx, cy, R = 700, 480, 340
    html = earth_xsec(f"{sid}_x", cx, cy, R)
    html += f'<div id="{sid}_shell" style="position:absolute;left:{cx - R - 12}px;top:{cy - R - 12}px;width:{2 * R + 24}px;height:{2 * R + 24}px;border-radius:50%;border:12px solid {GOLD};box-shadow:0 0 50px {GOLD},inset 0 0 30px {GOLD}"></div>'
    html += f'<div id="{sid}_arr" style="position:absolute;left:{cx - 4}px;top:{cy - R}px;width:8px;height:{R * .55:.0f}px;background:linear-gradient({TXT},{GOLD});transform-origin:50% 0"></div>'
    html += txt(f"{sid}_k", "≈ 3,000 KM DOWN", cx + 170, cy - R + 90, 40, TXT, 900, 400)
    h1, j1 = kin(f"{sid}_a", "ENOUGH GOLD IN THE CORE TO COAT THE WHOLE EARTH", 1460, 130, 46, GOLD, .2, w=860)
    h2, j2 = kin(f"{sid}_b", "SEVERAL METRES THICK", 1460, 360, 64, "#fff", tsv, w=860)
    h3, j3 = stamp(f"{sid}_u", "UNREACHABLE", 1460, 560, RED, tun, 84, -6)
    js = [st(f"#{sid}_shell", "opacity:0,scale:.4", 0), tw(f"#{sid}_shell", "opacity:1,scale:1", tco, .9, "power3.out"), tw(f"#{sid}_shell", "opacity:.45", tun, .5),
          st(f"#{sid}_arr", "scaleY:0", 0), tw(f"#{sid}_arr", "scaleY:1", tth - .3, .6, "power2.in"), rise(f"#{sid}_k", tth, 20)]
    return html + h1 + h2 + h3, J(*js, j1, j2, j3)


def veneer(sid, d, at=None, **p):
    tsurf, tlat = A(at, 0, 1.6), A(at, 1, 5.7)
    html = (f'<div style="position:absolute;left:-200px;top:640px;width:2320px;height:900px;border-radius:50%;background:linear-gradient(#7a4a2a,#3a1a0a 30%);box-shadow:0 -10px 60px rgba(255,140,60,.4)"></div>')
    html += f'<div style="position:absolute;left:-200px;top:640px;width:2320px;height:900px;border-radius:50%;border-top:10px solid #b0652b"></div>'
    h0, j0 = kin(f"{sid}_q", "HOW DID ANY REACH THE SURFACE?", 960, 90, 62, TXT, .1, w=1700)
    hd, jd = kin(f"{sid}_dp", "ALMOST ALL OF IT: LOCKED IN THE CORE", 960, 420, 50, AMBER, max(.6, tsurf), w=1500)
    html += h0 + hd
    rnd = random.Random(29)
    js = [j0, jd]
    for k in range(7):
        x = 300 + k * 220 + rnd.randint(-40, 40); t = tlat + k * .3
        html += (f'<div id="{sid}_a{k}" style="position:absolute;left:{x + 500}px;top:-200px;width:60px;height:60px;border-radius:40%;background:radial-gradient(circle at 35% 30%,#bbb,#666 70%);box-shadow:0 0 30px rgba(255,180,90,.6)"></div>'
                 f'<div id="{sid}_t{k}" style="position:absolute;left:{x + 500 + 30}px;top:-170px;width:260px;height:6px;background:linear-gradient(90deg,rgba(255,180,90,.9),rgba(255,180,90,0));transform-origin:0 50%;transform:rotate(-58deg)"></div>')
        js += [st(f"#{sid}_a{k}", "x:0,y:0", 0), tw(f"#{sid}_a{k}", "x:-500,y:850", t, .7, "power2.in"), st(f"#{sid}_t{k}", "x:0,y:0", 0), tw(f"#{sid}_t{k}", "x:-500,y:850", t, .7, "power2.in"),
               st(f"#{sid}_a{k}", "opacity:0", t + .7), st(f"#{sid}_t{k}", "opacity:0", t + .7)]
        for g in range(4):
            gx, gy = x + rnd.randint(-50, 50), 680 + rnd.randint(0, 40)
            html += dotdiv(f"{sid}_g{k}_{g}", gx, gy, 6, GOLD, f"box-shadow:0 0 12px {GOLD};opacity:0")
            js += [st(f"#{sid}_g{k}_{g}", "opacity:0,scale:0", 0), tw(f"#{sid}_g{k}_{g}", "opacity:1,scale:1", t + .7, .3, "back.out(3)")]
    h1, j1 = kin(f"{sid}_l", "THE LEADING IDEA: IT ARRIVED LATER", 960, 200, 52, GOLD, tlat - 1.2, w=1700)
    return html + h1, J(*js, j1)


def lateveneer(sid, d, at=None, **p):
    tl = A(at, 0, .9)
    hp, jp = particles(sid + "p", 50, "drift", 960, 480, 0, d, (GOLD, "#fff3c0"), 40, 820, (3, 7), seed=12)
    html = txt(f"{sid}_t", "THE LATE VENEER", 960, 340, 150, GOLD, 900, 1800, extra=f"text-shadow:0 0 70px {GOLD};letter-spacing:6px")
    html += f'<div id="{sid}_sw" class="sweep" style="left:-300px;top:200px;height:500px"></div>'
    js = [st(f"#{sid}_t", "opacity:0,scaleX:1.5,filter:'blur(20px)'", 0), tw(f"#{sid}_t", "opacity:1,scaleX:1,filter:'blur(0px)'", tl - .3, .8, "power3.out"),
          st(f"#{sid}_sw", "x:0", 0), tw(f"#{sid}_sw", "x:2600", tl + .4, 1.2, "power1.inOut")]
    return hp + html, J(jp, *js)


def ringjourney(sid, d, at=None, **p):
    """Motif: glowing gold path, the journey of the gold in a ring: collision -> galaxy -> cloud -> asteroid -> mine -> ring."""
    tcol, tfl, tfo, tde, tli = A(at, 0, 2.2), A(at, 1, 4.6), A(at, 2, 6.5), A(at, 3, 8.0), A(at, 4, 10.8)
    xs = [190, 520, 850, 1180, 1510, 1780]
    y = 460
    names = ["TWO DEAD STARS COLLIDE", "FLUNG ACROSS A GALAXY", "FOLDED INTO A CLOUD", "DELIVERED BY AN ASTEROID", "LIFTED OUT OF A MINE", ""]
    cols = [CYAN, VIOLET, "#9fb7cc", "#bbbbbb", MANTLE, GOLD]
    times = [tcol, tfl, tfo, tde, tli, tli + 1.2]
    html = f'<svg class="abs" width="1920" height="1080"><path id="{sid}_p" d="M{xs[0]},{y} ' + " ".join(f"Q{(xs[k] + xs[k + 1]) / 2:.0f},{y + (-160 if k % 2 else 160)} {xs[k + 1]},{y}" for k in range(5)) + f'" fill="none" stroke="{GOLD}" stroke-width="7" stroke-dasharray="3000" stroke-dashoffset="3000" style="filter:drop-shadow(0 0 12px {GOLD})"/></svg>'
    js = []
    for k in range(6):
        t = times[k]
        if k < 5:
            html += dotdiv(f"{sid}_n{k}", xs[k], y, 58, f"radial-gradient(circle at 35% 30%,#fff,{cols[k]} 60%,#101a26)", f"box-shadow:0 0 40px {cols[k]}")
            html += txt(f"{sid}_l{k}", names[k], xs[k], y + (110 if k % 2 == 0 else -170), 30, cols[k], 900, 330)
            js += [pop(f"#{sid}_n{k}", t, .5, .1, "back.out(2.5)"), rise(f"#{sid}_l{k}", t + .1, 20)]
        else:
            html += (f'<svg class="abs" width="1920" height="1080" id="{sid}_ring" style="opacity:0;transform-origin:{xs[5]}px {y}px"><ellipse cx="{xs[5]}" cy="{y}" rx="80" ry="44" fill="none" stroke="{GOLD}" stroke-width="22" style="filter:drop-shadow(0 0 20px {GOLD})"/></svg>')
            js += [st(f"#{sid}_ring", "opacity:0,scale:.3", 0), tw(f"#{sid}_ring", "opacity:1,scale:1", t, .7, "back.out(2)")]
    js.append(tw(f"#{sid}_p", "strokeDashoffset:0", tcol, max(2.0, tli + 1.2 - tcol), "none"))
    h1, j1 = kin(f"{sid}_a", "THE GOLD IN A WEDDING RING", 960, 80, 66, GOLD, .1, w=1600)
    return html + h1, J(*js, j1)


# ======================================================================= CH8 THE ANSWER
def origins(sid, d, at=None, **p):
    th = A(at, 0, .6)
    html = tile(f"{sid}_t", 620, 470, "H", "1", "#cfe6ff", 300, "HYDROGEN")
    html += txt(f"{sid}_s", "FROM THE BIG BANG", 1260, 420, 72, "#fff", 900, 900, extra=f"text-shadow:0 0 40px {CYAN}")
    hb, jb = stars_burst(sid + "b", 40, th, 1.4, 620, 470, 900, seed=61)
    js = [st(f"#{sid}_t", "opacity:0,rotationY:180,scale:.4", 0), tw(f"#{sid}_t", "opacity:1,rotationY:0,scale:1", .1, .8, "back.out(1.5)"), rise(f"#{sid}_s", th, 30), tw(f"#{sid}_t", "rotationY:12", .9, max(.5, d - .9), "sine.inOut")]
    h0, j0 = hud(f"{sid}_h", "YOUR ATOMS · WHERE THEY CAME FROM", .05, TEAL)
    return hb + html + h0, J(jb, *js, j0)


def goldsources(sid, d, at=None, **p):
    tg, tc, tp = A(at, 0, 1.2), A(at, 1, 2.4), A(at, 2, 4.4)
    html = tile(f"{sid}_t", 380, 470, "Au", "79", GOLD, 300, "GOLD")
    html += glowdiv(f"{sid}_gg", 380, 470, 300, "255,209,102", .5)
    html += box(f"{sid}_a", 700, 250, 1080, 190, GOLD, inner=f'<div class="lbl" style="left:0;top:50px;width:1072px;text-align:center;font-size:56px;font-weight:900;color:{GOLD}">COLLISIONS OF DEAD STARS</div>')
    html += box(f"{sid}_b", 700, 500, 1080, 190, VIOLET, inner=f'<div class="lbl" style="left:0;top:50px;width:1072px;text-align:center;font-size:56px;font-weight:900;color:{VIOLET}">…AND POSSIBLY MAGNETAR FLARES</div>', extra="border-style:dashed")
    js = [st(f"#{sid}_t", "opacity:0,scale:.4,rotation:-30", 0), tw(f"#{sid}_t", "opacity:1,scale:1,rotation:0", tg - .2, .6, "back.out(2)"), st(f"#{sid}_gg", "opacity:0", 0), tw(f"#{sid}_gg", "opacity:1", tg + .3, .6),
          pop(f"#{sid}_a", tc, .5, .6), pop(f"#{sid}_b", tp, .5, .6)]
    h0, j0 = hud(f"{sid}_h", "A GOOD SHARE OF YOUR GOLD", .05, GOLD)
    return html + h0, J(*js, j0)


def blobcallback(sid, d, at=None, **p):
    tp, tm = A(at, 0, .3), A(at, 1, 3.0)
    cx, cy, R = 960, 520, 300
    html = earth_xsec(f"{sid}_x", cx, cy, R)
    for q, (bx, by) in enumerate(((cx - 170, cy - 20), (cx + 170, cy + 20))):
        html += f'<div id="{sid}_b{q}" style="position:absolute;left:{bx - 90}px;top:{by - 65}px;width:180px;height:130px;border-radius:55% 45% 50% 50%;background:radial-gradient(circle,#b388ff,#5a2ea0 75%,rgba(90,46,160,0));box-shadow:0 0 60px #b388ff"></div>'
    html += dotdiv(f"{sid}_m", 1560, 220, 60, "radial-gradient(circle at 35% 30%,#f4f4f4,#a8a8a8 60%,#505050)")
    h1, j1 = kin(f"{sid}_a", "A PIECE OF THEIA — MAYBE — UNDER YOUR FEET", 960, 90, 52, VIOLET, tp, w=1800)
    js = [st(f"#{sid}_x", "scale:.8", 0), tw(f"#{sid}_x", "scale:1", 0, d, "sine.inOut"), pop(f"#{sid}_m", tm, .5, .3)]
    for q in range(2):
        js += [st(f"#{sid}_b{q}", "opacity:0,scale:.3", 0), tw(f"#{sid}_b{q}", "opacity:1,scale:1", tp + .3 + q * .2, .6, "back.out(1.7)"), tw(f"#{sid}_b{q}", "scale:1.12", tp + 1.2, max(.5, d - tp - 1.2), "sine.inOut")]
    return html + h1, J(*js, j1)


def unknowns(sid, d, at=None, **p):
    tg, tm, tt = A(at, 0, 1.6), A(at, 1, 5.3), A(at, 2, 8.3)
    h0, j0 = kin(f"{sid}_t", "WHAT WE STILL DO NOT KNOW", 960, 70, 66, TXT, .05, w=1700)
    html, js = h0, [j0]
    for q, (w, t, c) in enumerate((("How much gold came from collisions, and how much from flares?", tg, GOLD),
                                   ("Why does the Moon match the Earth so closely?", tm, "#e8e8e8"),
                                   ("Is Theia really sitting at the bottom of the mantle?", tt, VIOLET))):
        y = 220 + q * 190
        html += box(f"{sid}_b{q}", 160, y, 1600, 160, c, inner=f'<div class="lbl" style="left:40px;top:10px;font-size:110px;font-weight:900;color:{c}">?</div><div class="lbl" style="left:150px;top:50px;width:1420px;font-size:42px;font-weight:800;color:#fff;white-space:nowrap">{w}</div>')
        js += [st(f"#{sid}_b{q}", "opacity:0,x:300,rotationY:-40", 0), tw(f"#{sid}_b{q}", "opacity:1,x:0,rotationY:0", t, .6, "power3.out")]
    return html, J(*js)


def betterq(sid, d, at=None, **p):
    ta, tb = A(at, 0, .4), A(at, 1, 1.3)
    html = dotdiv(f"{sid}_r", 960, 760, 30, TEAL, f"box-shadow:0 0 30px {TEAL}")
    js = [pop(f"#{sid}_r", .05, .4, .1)]
    rnd = random.Random(5)
    segs = []
    def branch(x, y, ang, L, depth, t):
        if depth == 0: return
        x2, y2 = x + L * math.sin(ang), y - L * math.cos(ang)
        segs.append((x, y, x2, y2, t, depth))
        for s in (-1, 1):
            branch(x2, y2, ang + s * rnd.uniform(.3, .55), L * .72, depth - 1, t + .35)
    branch(960, 760, 0, 190, 5, ta)
    svg = ""
    for k, (x, y, x2, y2, t, dep) in enumerate(segs):
        Ls = math.hypot(x2 - x, y2 - y)
        svg += f'<line id="{sid}_l{k}" x1="{x:.0f}" y1="{y:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{TEAL}" stroke-width="{dep * 2}" stroke-linecap="round" stroke-dasharray="{Ls:.0f}" stroke-dashoffset="{Ls:.0f}"/>'
        js.append(tw(f"#{sid}_l{k}", "strokeDashoffset:0", t, .35, "none"))
        if dep == 1:
            html += f'<div class="lbl" id="{sid}_q{k}" style="left:{x2 - 20:.0f}px;top:{y2 - 40:.0f}px;width:40px;text-align:center;font-size:44px;font-weight:900;color:{GOLD};opacity:0">?</div>'
            js += [pop(f"#{sid}_q{k}", t + .35, .4, .2)]
    html = f'<svg class="abs" width="1920" height="1080">{svg}</svg>' + html
    h1, j1 = kin(f"{sid}_a", "EVERY ANSWER OPENS A BETTER QUESTION", 960, 820 - 0, 50, "#fff", tb, w=1700)
    return html + h1, J(*js, j1)


def zoomchain(sid, d, at=None, **p):
    """From the first galaxies -> the atoms in your body -> the ground under your shoes -> THE CASE IS STILL OPEN."""
    tg, ta, tgr, tc = A(at, 0, .5), A(at, 1, 2.0), A(at, 2, 3.5), A(at, 3, 6.0)
    html, js = "", []
    scenes = [("THE FIRST GALAXIES", tg, "radial-gradient(circle,#fff,#b388ff 30%,#2a1a5a 70%,rgba(0,0,0,0))", VIOLET),
              ("THE ATOMS IN YOUR BODY", ta, "radial-gradient(circle,#fff,#4fc3f7 25%,#0f3d6e 65%,rgba(0,0,0,0))", CYAN),
              ("THE GROUND UNDER YOUR SHOES", tgr, "radial-gradient(circle,#ffe0a0,#d9772b 35%,#5a2006 70%,rgba(0,0,0,0))", MANTLE)]
    for q, (w, t, bg, c) in enumerate(scenes):
        html += f'<div id="{sid}_c{q}" style="position:absolute;left:660px;top:180px;width:600px;height:600px;border-radius:50%;background:{bg}"></div>'
        html += txt(f"{sid}_t{q}", w, 960, 800, 56, c, 900, 1600)
        tn = scenes[q + 1][1] if q < 2 else tc
        js += [st(f"#{sid}_c{q}", "opacity:0,scale:.1,rotation:-60", 0), tw(f"#{sid}_c{q}", "opacity:1,scale:1,rotation:0", t - .2, .5, "power3.out"),
               tw(f"#{sid}_c{q}", "scale:3.5,opacity:0", tn - .25, .45, "power2.in"), rise(f"#{sid}_t{q}", t, 20), tw(f"#{sid}_t{q}", "opacity:0", tn - .25, .3)]
    h1, j1 = stamp(f"{sid}_st", "THE CASE IS STILL OPEN", 960, 400, GOLD, tc - .1, 92, -5)
    return html + h1, J(*js, j1)


KINDS3 = {k: v for k, v in globals().items() if callable(v) and k in (
    "stretch chirp later17 swing sixty threethings caseclosed notmadehere bodyatoms fusionchain ironwall endline heavier paper1957 rprocess rapid neutronneed "
    "collisionidea nsscale inspiral unproven twosignals kilocolor fingerprints earths13k slowclock oldstars datestamp magfield flaredecay goldpie caution onlyway "
    "atomdrift theiaimpact moonform whymoon chemmatch ideas wheretheia seismic llvpmap twoideas sinkblobs denser proposal goldtwist coresink goldlayer veneer "
    "lateveneer ringjourney origins goldsources blobcallback unknowns betterq zoomchain").split()}
KINDS3["qcard"] = qcard2

# ======================================================================= added after the Flow images arrived (missing prompts -> code)
def hhe(sid, d, at=None, **p):
    th, the = A(at, 0, 2.2), A(at, 1, 3.3)
    html, js = "", []
    for q, (sym, c, x, ne, t) in enumerate((("H", "#cfe6ff", 640, 1, th), ("He", "#ffc0e0", 1280, 2, the))):
        html += glowdiv(f"{sid}_g{q}", x, 470, 260, "160,200,255" if q == 0 else "255,150,200", .5)
        html += atom(f"{sid}_a{q}", x, 470, 70 + q * 16, sym, c)
        for e in range(ne):
            rx = 210 + e * 40
            html += (f'<div class="orb" style="left:{x - rx}px;top:{470 - rx}px;width:{2 * rx}px;height:{2 * rx}px;transform:rotate({30 + e * 70}deg) scaleY(.38)">'
                     f'<div style="position:absolute;left:0;top:0;width:{2 * rx - 6}px;height:{2 * rx - 6}px;border-radius:50%;border:3px solid rgba(200,220,255,.35)"></div>'
                     f'<div class="orb" id="{sid}_e{q}{e}" style="left:0;top:0;width:{2 * rx}px;height:{2 * rx}px"><div class="dot" style="left:{rx - 12}px;top:-12px;width:24px;height:24px;background:radial-gradient(circle,#fff,{CYAN} 70%);box-shadow:0 0 20px {CYAN}"></div></div></div>')
            js.append(tw(f"#{sid}_e{q}{e}", f"rotation:{(1 if e % 2 else -1) * 360 * max(1, int(d / 2))}", 0, d + .5, "none"))
        html += txt(f"{sid}_n{q}", ["HYDROGEN", "HELIUM"][q], x, 720, 56, c, 900, 600)
        js += [st(f"#{sid}_a{q}", "opacity:0,scale:.2", 0), tw(f"#{sid}_a{q}", "opacity:1,scale:1", t - .2, .5, "back.out(2)"), rise(f"#{sid}_n{q}", t, 20),
               st(f"#{sid}_g{q}", "opacity:0", 0), tw(f"#{sid}_g{q}", "opacity:1", t, .6)]
    h1, j1 = kin(f"{sid}_k", "THE UNIVERSE BEGAN WITH ALMOST NOTHING BUT", 960, 80, 52, TXT, .1, w=1800)
    return html + h1, J(*js, j1)


def gammaflash(sid, d, at=None, **p):
    tf = A(at, 0, .15)
    sx, sy = 640, 520
    html = (f'<div id="{sid}_sat" style="position:absolute;left:{sx - 260}px;top:{sy - 120}px;width:520px;height:240px">'
            f'<div style="position:absolute;left:0;top:90px;width:170px;height:60px;background:repeating-linear-gradient(90deg,#1f4c7c 0 20px,#2f6bb0 20px 24px);border:3px solid #7fb0e0"></div>'
            f'<div style="position:absolute;left:350px;top:90px;width:170px;height:60px;background:repeating-linear-gradient(90deg,#1f4c7c 0 20px,#2f6bb0 20px 24px);border:3px solid #7fb0e0"></div>'
            f'<div style="position:absolute;left:180px;top:40px;width:160px;height:160px;border-radius:18px;background:linear-gradient(145deg,#e8d6a0,#b8963c);border:3px solid #fff3c0"></div>'
            f'<div style="position:absolute;left:215px;top:0;width:90px;height:50px;border-radius:12px 12px 0 0;background:#c9d6e2"></div></div>')
    html += glowdiv(f"{sid}_fg", 1450, 300, 420, "200,160,255", .95) + dotdiv(f"{sid}_fc", 1450, 300, 40, "#fff", "box-shadow:0 0 120px 50px #d6b8ff")
    for q in range(8):
        html += f'<div id="{sid}_r{q}" style="position:absolute;left:1450px;top:298px;width:900px;height:5px;background:linear-gradient(90deg,#fff,rgba(214,184,255,0));transform-origin:0 50%;transform:rotate({q * 45 + 10}deg)"></div>'
    bl = math.hypot(1450 - sx - 100, 300 - sy + 60); ba = math.degrees(math.atan2(300 - sy + 60, 1450 - sx - 100))
    html += f'<div id="{sid}_beam" style="position:absolute;left:{sx + 100}px;top:{sy - 60}px;width:{bl:.0f}px;height:6px;background:linear-gradient(90deg,{VIOLET},#fff);transform-origin:0 50%;transform:rotate({ba:.1f}deg)"></div>'
    js = [st(f"#{sid}_sat", "x:-60,rotation:-4", 0), tw(f"#{sid}_sat", "x:40,rotation:3", 0, d + .5, "sine.inOut"),
          st(f"#{sid}_fg", "opacity:0,scale:.2", 0), tw(f"#{sid}_fg", "opacity:1,scale:1.3", tf, .25, "power4.out"), tw(f"#{sid}_fg", "opacity:.5,scale:1", tf + .3, 1.5),
          st(f"#{sid}_fc", "opacity:0,scale:0", 0), tw(f"#{sid}_fc", "opacity:1,scale:1", tf, .2, "power4.out"),
          st(f"#{sid}_beam", "scaleX:0", 0), tw(f"#{sid}_beam", "scaleX:1", tf + .2, .5, "power2.in")]
    for q in range(8):
        js += [st(f"#{sid}_r{q}", "scaleX:0,opacity:1", 0), tw(f"#{sid}_r{q}", "scaleX:1,opacity:0", tf, 1.2, "power2.out")]
    html += txt(f"{sid}_l", "a space telescope in orbit (illustration)", sx, sy + 150, 30, DIM, 700, 700)
    js.append(rise(f"#{sid}_l", .2, 10))
    return html, J(*js)


def goldmade(sid, d, at=None, **p):
    tw_ = A(at, 0, 2.0)
    hp, jp = particles(sid + "p", 120, "out", 960, 470, 0.05, d, (GOLD, "#fff3c0", AMBER, "#ffffff"), 30, 900, (6, 16), seed=71)
    html = glowdiv(f"{sid}_g", 960, 470, 360, "255,209,102", .9) + dotdiv(f"{sid}_c", 960, 470, 60, "#fff", f"box-shadow:0 0 120px 40px {GOLD}")
    h1, j1 = kin(f"{sid}_a", "FOR THE FIRST TIME IN HISTORY", 960, 80, 56, TXT, .1, w=1700)
    h2, j2 = kin(f"{sid}_b", "WE WATCHED A PLACE WHERE GOLD IS MADE", 960, 740, 66, GOLD, tw_ - .1, w=1800)
    js = [st(f"#{sid}_g", "opacity:0,scale:.3", 0), tw(f"#{sid}_g", "opacity:1,scale:1.2", 0, .6, "power4.out"), tw(f"#{sid}_g", "scale:1", .6, d, "sine.inOut"),
          st(f"#{sid}_c", "scale:0", 0), tw(f"#{sid}_c", "scale:1", .05, .3, "back.out(3)")]
    return hp + html + h1 + h2, J(jp, *js, j1, j2)


def endcard(sid, d, at=None, **p):
    """End card: a gold ring with a glowing trail leading back to the stars; channel name."""
    tu = A(at, 0, .5)
    rnd = random.Random(88)
    pts = [(200 + k * 75, 160 + 25 * math.sin(k / 2.0) + k * 14) for k in range(11)]
    path = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts) + " Q900,420 960,470"
    html = f'<svg class="abs" width="1920" height="1080"><path id="{sid}_tr" d="{path}" fill="none" stroke="{GOLD}" stroke-width="5" stroke-dasharray="2000" stroke-dashoffset="2000" stroke-linecap="round" style="filter:drop-shadow(0 0 14px {GOLD})"/></svg>'
    for k, (x, y) in enumerate(pts[:6]):
        html += dotdiv(f"{sid}_s{k}", x, y, rnd.choice([5, 7, 9]), "#fff", f"box-shadow:0 0 18px {GOLD}")
    html += glowdiv(f"{sid}_g", 960, 470, 300, "255,209,102", .7)
    html += (f'<svg class="abs" width="1920" height="1080" id="{sid}_ring" style="transform-origin:960px 470px"><ellipse cx="960" cy="470" rx="150" ry="70" fill="none" stroke="#c99a2e" stroke-width="40"/>'
             f'<ellipse cx="960" cy="470" rx="150" ry="70" fill="none" stroke="#ffe08a" stroke-width="22"/>'
             f'<ellipse id="{sid}_gl" cx="960" cy="470" rx="150" ry="70" fill="none" stroke="#fffbe6" stroke-width="6" stroke-dasharray="70 600"/></svg>')
    hk, jk = kin(f"{sid}_k", "THE CASE IS STILL OPEN", 960, 100, 70, "#fff", .3, w=1700)
    html += hk + txt(f"{sid}_u", "UNSOLVED UNIVERSE", 960, 650, 70, GOLD, 900, 1500, extra=f"letter-spacing:12px;text-shadow:0 0 40px {GOLD}")
    html += txt(f"{sid}_w", "what we do not know yet", 960, 750, 42, TXT, 600, 1400, extra="letter-spacing:4px")
    js = [tw(f"#{sid}_tr", "strokeDashoffset:0", 0, 1.8, "power2.inOut"), st(f"#{sid}_ring", "opacity:0,scale:.3,rotation:-30", 0), tw(f"#{sid}_ring", "opacity:1,scale:1,rotation:0", .8, 1.0, "back.out(1.6)"),
          tw(f"#{sid}_ring", "rotation:8,scale:1.05", 1.8, max(.5, d - 1.8), "sine.inOut"), tw(f"#{sid}_gl", "strokeDashoffset:-670", .8, max(1, d - .8), "none"),
          st(f"#{sid}_g", "opacity:0", 0), tw(f"#{sid}_g", "opacity:1", 1.0, .8), st(f"#{sid}_u", "opacity:0,scaleX:1.5", 0), tw(f"#{sid}_u", "opacity:1,scaleX:1", tu, 1.0, "power3.out"),
          rise(f"#{sid}_w", tu + 1.6, 20), jk]
    for k in range(6):
        js += [st(f"#{sid}_s{k}", "opacity:0,scale:0", 0), tw(f"#{sid}_s{k}", "opacity:1,scale:1", .1 + k * .15, .4, "back.out(3)")]
    return html, J(*js)


KINDS3.update({k: globals()[k] for k in ("hhe", "gammaflash", "goldmade", "endcard")})
