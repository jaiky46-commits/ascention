"""Code-built animated scenes for Unsolved Universe "What Would an Alien Even Be?" Part 1 (HyperFrames HTML + GSAP).
Same contract as cosmic3_kinds.py (imported, not edited): kind(sid, d, at=None, **p) -> (html, js); js uses local T(t) times,
`at` = LOCAL times of the words the scene must hit (resolved from words.json by alien1_build.py).
Rules: no callbacks, no infinite repeats, text changes = stacked spans toggled with tl.set, all scene text above y=860.
Motif for the whole part: THE MIRROR (a glowing vertical/horizontal line that splits 'us' from 'the alien we imagine').
"""
import math, random
from cosmic_kinds import tw, st, TEAL, CYAN, AMBER, RED, TXT, DIM, FONT  # noqa
from cosmic2_kinds import J, pop, rise, glowdiv, dotdiv, txt, particles, GOLD, VIOLET, PINK  # noqa
from cosmic3_kinds import kin, hud, stamp  # noqa

# claim-label colours = the four stones of Flow #7 (green, blue, amber, violet)
LV = {"PROVEN": "#34d399", "MEASURED": "#4fc3f7", "PROPOSED": "#ffb74d", "SPECULATION": "#b388ff"}
MARS = "#e2633a"
SAND = "#e9b44c"


def A(at, i, dflt):
    try:
        v = at[i]
        return dflt if v is None else max(0.05, v)
    except (TypeError, IndexError):
        return dflt


def kinw(sid, words, times, x, y, size, col, w=1760, weight=900, extra=""):
    """Kinetic text: each word flips in ON ITS OWN SPOKEN TIME (times = local seconds, one per word)."""
    sh = f"text-shadow:0 0 50px {col}88,0 6px 24px rgba(0,0,0,.8);"
    html = f'<div class="lbl" style="left:{x - w / 2:.0f}px;top:{y}px;width:{w}px;text-align:center;font-size:{size}px;font-weight:{weight};color:{col};line-height:1.08;{sh}{extra}">'
    html += "".join(f'<span id="{sid}_k{i}" style="display:inline-block;opacity:0;margin:0 .13em">{wd}</span>' for i, wd in enumerate(words)) + "</div>"
    js = []
    for i, t in enumerate(times):
        js += [st(f"#{sid}_k{i}", "opacity:0,y:50,rotationX:-80,filter:'blur(8px)'", 0),
               tw(f"#{sid}_k{i}", "opacity:1,y:0,rotationX:0,filter:'blur(0px)'", t, 0.42, "back.out(1.6)")]
    return html, J(*js)


def tag(sid, level, x, y, t, size=34):
    """An inline claim tag (same colours as the corner chip)."""
    c = LV[level]
    html = (f'<div id="{sid}" style="position:absolute;left:{x}px;top:{y}px;padding:6px 20px 6px 16px;border-radius:10px;border:3px solid {c};'
            f'background:rgba(4,10,18,.8);font-family:{FONT};font-weight:900;font-size:{size}px;letter-spacing:3px;color:{c};white-space:nowrap;opacity:0;'
            f'box-shadow:0 0 30px {c}55"><span style="display:inline-block;width:{size * .45:.0f}px;height:{size * .45:.0f}px;border-radius:50%;background:{c};margin-right:12px;box-shadow:0 0 12px {c}"></span>{level}</div>')
    return html, J(st(f"#{sid}", "opacity:0,scale:1.8,rotation:-6", 0), tw(f"#{sid}", "opacity:1,scale:1,rotation:-3", t, .35, "power3.out"))


def mirrorline(sid, x, t, col=CYAN, h=760, y=60):
    html = (f'<div id="{sid}" style="position:absolute;left:{x - 3}px;top:{y}px;width:6px;height:{h}px;border-radius:3px;'
            f'background:linear-gradient(rgba(255,255,255,0),#fff 20%,#fff 80%,rgba(255,255,255,0));box-shadow:0 0 30px 6px {col}"></div>')
    return html, J(st(f"#{sid}", "scaleY:0,opacity:1", 0), tw(f"#{sid}", "scaleY:1", t, .9, "power3.inOut"))


def person_svg(sid, x, y, s, col, alien=False, op=1):
    """A simple head-and-shoulders outline; alien=True adds big eyes and antennae (the 'reflection')."""
    k = s / 100
    eyes = (f'<ellipse cx="{-17 * k}" cy="{-62 * k}" rx="{13 * k}" ry="{19 * k}" fill="{col}" opacity=".9" transform="rotate(-18 {-17 * k} {-62 * k})"/>'
            f'<ellipse cx="{17 * k}" cy="{-62 * k}" rx="{13 * k}" ry="{19 * k}" fill="{col}" opacity=".9" transform="rotate(18 {17 * k} {-62 * k})"/>'
            f'<path d="M{-20 * k},{-118 * k} Q{-40 * k},{-160 * k} {-55 * k},{-170 * k}" stroke="{col}" stroke-width="{5 * k}" fill="none"/><circle cx="{-55 * k}" cy="{-170 * k}" r="{8 * k}" fill="{col}"/>'
            f'<path d="M{20 * k},{-118 * k} Q{40 * k},{-160 * k} {55 * k},{-170 * k}" stroke="{col}" stroke-width="{5 * k}" fill="none"/><circle cx="{55 * k}" cy="{-170 * k}" r="{8 * k}" fill="{col}"/>') if alien else (
            f'<circle cx="{-16 * k}" cy="{-62 * k}" r="{5 * k}" fill="{col}"/><circle cx="{16 * k}" cy="{-62 * k}" r="{5 * k}" fill="{col}"/>'
            f'<path d="M{-14 * k},{-38 * k} Q0,{-28 * k} {14 * k},{-38 * k}" stroke="{col}" stroke-width="{4 * k}" fill="none"/>')
    head = f'<ellipse cx="0" cy="{-60 * k}" rx="{44 * k if alien else 40 * k}" ry="{58 * k if alien else 52 * k}" fill="rgba(0,0,0,.25)" stroke="{col}" stroke-width="{6 * k}"/>'
    body = f'<path d="M{-110 * k},{120 * k} Q{-100 * k},{20 * k} {-40 * k},{10 * k} L{40 * k},{10 * k} Q{100 * k},{20 * k} {110 * k},{120 * k}" fill="rgba(0,0,0,.25)" stroke="{col}" stroke-width="{6 * k}"/>'
    return (f'<svg id="{sid}" class="abs" width="1920" height="1080" style="opacity:{op};overflow:visible"><g transform="translate({x},{y})" style="filter:drop-shadow(0 0 16px {col})">'
            f'{body}{head}{eyes}</g></svg>')


# ======================================================================= CH1 hook
def titleq(sid, d, at=None, **p):
    """'This is Unsolved Universe ... what would an alien even be?' -- the question builds word-by-word on the voice and is
    reflected in a horizontal 'mirror' line under it (the motif of the whole part)."""
    t_uu, t_two = A(at, 0, .6), A(at, 1, 2.4)
    tw_ = [A(at, 2 + i, 5 + i * .3) for i in range(6)]
    words = ["WHAT", "WOULD", "AN", "ALIEN", "EVEN", "BE?"]
    html, js = "", []
    hp, jp = particles(sid + "m", 70, "drift", 960, 470, 0, d, ("#7ff7e8", "#b388ff", "#ffffff"), 40, 900, (3, 8), seed=4)
    html += hp; js.append(jp)
    h1, j1 = hud(f"{sid}_h", "UNSOLVED UNIVERSE  ·  WHAT WE DON'T KNOW YET", t_uu, TEAL)
    html += h1; js.append(j1)
    # mirror line
    html += (f'<div id="{sid}_ml" style="position:absolute;left:160px;top:560px;width:1600px;height:4px;border-radius:2px;'
             f'background:linear-gradient(90deg,rgba(255,255,255,0),#fff 25%,#fff 75%,rgba(255,255,255,0));box-shadow:0 0 30px 6px {CYAN}"></div>')
    js += [st(f"#{sid}_ml", "scaleX:0", 0), tw(f"#{sid}_ml", "scaleX:1", .2, 1.4, "power3.inOut")]
    h2, j2 = kinw(f"{sid}_q", words, tw_, 960, 400, 128, "#fff", w=1800)
    html += h2; js.append(j2)
    # reflection: same words, flipped, faded, appearing on the same beats
    html += f'<div class="abs" style="left:0;top:0;width:1920px;height:1080px;transform:scaleY(-1);transform-origin:0 562px;opacity:.22;-webkit-mask-image:linear-gradient(rgba(0,0,0,0) 20%,#000 52%)">'
    h3, j3 = kinw(f"{sid}_r", words, tw_, 960, 400, 128, CYAN, w=1800)
    html += h3 + "</div>"; js.append(j3)
    html += (f'<div class="pill" id="{sid}_p" style="left:810px;top:160px;font-size:40px;color:{GOLD};border-color:{GOLD}">PART 1 OF 2</div>')
    js += [st(f"#{sid}_p", "opacity:0,y:20", 0), tw(f"#{sid}_p", "opacity:1,y:0", t_two, .5, "back.out(2)")]
    js += [tw(f"#{sid}_k3", f"color:'{TEAL}'", tw_[3] + .5, .6), tw(f"#{sid}_r", "x:0", 0, .1)]
    return html, J(*js)


def mirror(sid, d, at=None, **p):
    """'That is not science. It is a mirror.' -- a person on the left; across a glowing mirror line, its reflection
    turns into the classic alien. Same shape, just reflected."""
    t_not, t_mir, t_mir2 = A(at, 0, .6), A(at, 1, 2.8), A(at, 2, 5.6)
    html, js = "", []
    hm, jm = mirrorline(f"{sid}_ml", 960, .1)
    html += hm; js.append(jm)
    html += f'<div id="{sid}_L">{person_svg(sid + "_pl", 600, 520, 210, "#ffd9a8")}</div>'
    html += f'<div id="{sid}_R" style="transform-origin:1320px 50%"><div style="transform:scaleX(-1);transform-origin:1320px 50%">{person_svg(sid + "_pr", 1320, 520, 210, "#7ff7c9", alien=True)}</div></div>'
    html += txt(f"{sid}_us", "US", 600, 700, 46, "#ffd9a8", 900, 400, extra="letter-spacing:8px")
    html += txt(f"{sid}_al", "THE ALIEN WE DRAW", 1320, 700, 46, "#7ff7c9", 900, 700, extra="letter-spacing:4px")
    js += [st(f"#{sid}_L", "opacity:0,x:-60", 0), tw(f"#{sid}_L", "opacity:1,x:0", .15, .8, "power3.out"), rise(f"#{sid}_us", .5),
           st(f"#{sid}_R", "opacity:0,x:-360,scaleX:.2", 0), tw(f"#{sid}_R", "opacity:1,x:0,scaleX:1", t_mir - .1, .9, "power3.out"), rise(f"#{sid}_al", t_mir + .5)]
    hs, js_ = stamp(f"{sid}_st", "NOT SCIENCE", 960, 120, RED, t_not, 84, -4)
    html += hs; js.append(js_)
    hk, jk = kin(f"{sid}_k", "IT IS A MIRROR", 960, 770, 66, "#fff", t_mir, w=1400)
    html += hk; js.append(jk)
    js += [tw(f"#{sid}_ml", "scaleX:3", t_mir2, .35, "power2.out"), tw(f"#{sid}_ml", "scaleX:1", t_mir2 + .35, .6, "sine.inOut"),
           tw(f"#{sid}_st", "opacity:.0", t_mir - .2, .4)]
    return html, J(*js)


def rewind(sid, d, at=None, **p):
    """'...go back to a telescope in Italy, in 1877.' Year dial winds back (decelerating, readable) and lands on 1877 on the word."""
    t_it, t_y = A(at, 0, .9), A(at, 1, 1.9)
    years = ["2026", "1990", "1950", "1920", "1900", "1890", "1880", "1877"]
    html, js = "", []
    html += (f'<div id="{sid}_dial" style="position:absolute;left:660px;top:120px;width:600px;height:600px;border-radius:50%;border:4px dashed rgba(255,209,102,.45)"></div>'
             f'<div id="{sid}_dial2" style="position:absolute;left:720px;top:180px;width:480px;height:480px;border-radius:50%;border:3px solid rgba(79,195,247,.35)"></div>')
    js += [st(f"#{sid}_dial", "rotation:0", 0), tw(f"#{sid}_dial", "rotation:-540", 0, t_y + .2, "power3.out"), tw(f"#{sid}_dial", "rotation:-560", t_y + .2, d, "sine.inOut"),
           st(f"#{sid}_dial2", "rotation:0", 0), tw(f"#{sid}_dial2", "rotation:300", 0, d, "power2.out")]
    html += txt(f"{sid}_lab", "YEAR", 960, 250, 34, DIM, 800, 400, extra="letter-spacing:10px")
    js.append(rise(f"#{sid}_lab", .1))
    t0 = 0.15
    span = max(.6, t_y - t0)
    acc = [0, .08, .17, .28, .41, .57, .76, 1.0]   # decelerating: each year holds longer than the last
    for i, y in enumerate(years):
        html += f'<div class="num" id="{sid}_y{i}" style="left:460px;top:300px;width:1000px;text-align:center;font-size:200px;color:{GOLD if i == len(years) - 1 else "#fff"};opacity:0">{y}</div>'
        a = t0 + span * acc[i]
        js.append(st(f"#{sid}_y{i}", "opacity:1", a))
        if i < len(years) - 1: js.append(st(f"#{sid}_y{i}", "opacity:0", t0 + span * acc[i + 1]))
    js += [st(f"#{sid}_y7", "scale:1.25", 0), tw(f"#{sid}_y7", "scale:1", t_y, .5, "back.out(2)")]
    html += f'<div class="pill" id="{sid}_it" style="left:640px;top:600px;font-size:44px;color:{TEAL};border-color:{TEAL}">ITALY · BRERA OBSERVATORY, MILAN</div>'
    js += [st(f"#{sid}_it", "opacity:0,y:20", 0), tw(f"#{sid}_it", "opacity:1,y:0", t_it, .45, "back.out(2)")]
    return html, J(*js)


# ======================================================================= CH2 canals
def channelcanal(sid, d, at=None, **p):
    """'A channel is something nature can carve. A canal is something somebody builds.' Split by the mirror line:
    a meandering river draws itself on the left; a ruler-straight line is ruled on the right."""
    t_ch, t_na, t_ca, t_bu = A(at, 0, .5), A(at, 1, 1.6), A(at, 2, 3.8), A(at, 3, 5.4)
    html, js = "", []
    hm, jm = mirrorline(f"{sid}_ml", 960, .05, AMBER, 700, 120)
    html += hm; js.append(jm)
    for side, x0 in (("l", 140), ("r", 1000)):
        html += f'<div id="{sid}_{side}g" style="position:absolute;left:{x0}px;top:260px;width:780px;height:420px;border-radius:28px;background:linear-gradient(160deg,#b4512c,#7a2e18);box-shadow:inset 0 0 80px rgba(0,0,0,.5),0 30px 80px rgba(0,0,0,.5);opacity:0"></div>'
        js += [st(f"#{sid}_{side}g", "opacity:0,y:40", 0), tw(f"#{sid}_{side}g", "opacity:1,y:0", .1 if side == "l" else t_ca - .6, .6, "power3.out")]
    rnd = random.Random(2)
    pts = []
    for i in range(41):
        x = 180 + i * 17.5; y = 470 + 90 * math.sin(i / 4.2) + rnd.uniform(-10, 10)
        pts.append(f"{x:.0f},{y:.0f}")
    river = "M" + " L".join(pts)
    html += (f'<svg class="abs" width="1920" height="1080"><path id="{sid}_rv" d="{river}" fill="none" stroke="#5fc8ff" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" '
             f'stroke-dasharray="2400" stroke-dashoffset="2400" style="filter:drop-shadow(0 0 12px #5fc8ff)"/>'
             f'<line id="{sid}_cn" x1="1050" y1="470" x2="1730" y2="470" stroke="#5fc8ff" stroke-width="16" stroke-linecap="square" stroke-dasharray="680" stroke-dashoffset="680" style="filter:drop-shadow(0 0 12px #5fc8ff)"/>'
             + "".join(f'<line id="{sid}_tk{q}" x1="{1060 + q * 74}" y1="440" x2="{1060 + q * 74}" y2="500" stroke="#f3e2c0" stroke-width="5" opacity="0"/>' for q in range(10))
             + "</svg>")
    js += [tw(f"#{sid}_rv", "strokeDashoffset:0", t_na - .4, 1.8, "sine.inOut"), tw(f"#{sid}_cn", "strokeDashoffset:0", t_bu - .5, .9, "power1.inOut")]
    for q in range(10):
        js += [tw(f"#{sid}_tk{q}", "opacity:.9", t_bu - .5 + q * .09, .1, "none")]
    # ruler that slides along while the canal is ruled
    html += f'<div id="{sid}_ru" style="position:absolute;left:1040px;top:500px;width:700px;height:46px;border-radius:6px;background:repeating-linear-gradient(90deg,#f3e2c0 0 2px,#e8d3a6 2px 34px);border:3px solid #c9a86a;opacity:0"></div>'
    js += [st(f"#{sid}_ru", "opacity:0,y:40", 0), tw(f"#{sid}_ru", "opacity:1,y:0", t_ca, .5, "power3.out"), tw(f"#{sid}_ru", "opacity:0,y:40", t_bu + 1.0, .6)]
    for nm, x, word, sub, t, col in (("a", 530, "CHANNEL", "NATURE CAN CARVE IT", t_ch, "#9be7ff"), ("b", 1390, "CANAL", "SOMEBODY BUILDS IT", t_ca, GOLD)):
        html += txt(f"{sid}_{nm}1", word, x, 140, 86, col, 900, 760, extra=f"letter-spacing:6px;text-shadow:0 0 40px {col}66")
        html += txt(f"{sid}_{nm}2", sub, x, 700, 44, "#fff", 800, 760, extra="letter-spacing:3px")
        js += [pop(f"#{sid}_{nm}1", t, .5, .5), rise(f"#{sid}_{nm}2", (t_na if nm == "a" else t_bu) - .1)]
    return html, J(*js)


def books(sid, d, at=None, **p):
    """Lowell's popular books, each landing on its spoken year (1895, 1906, 1908), then 'for a generation' a crowd
    lights up with the canal idea."""
    t1, t2, t3, t_gen, t_img = A(at, 0, 2.4), A(at, 1, 3.9), A(at, 2, 5.1), A(at, 3, 6.9), A(at, 4, 9.0)
    html, js = "", []
    h0, j0 = hud(f"{sid}_h", "PERCIVAL LOWELL'S POPULAR BOOKS", .2, AMBER)
    html += h0; js.append(j0)
    B = [("1895", "MARS", "#c0583a"), ("1906", "MARS AND ITS CANALS", "#3f6e8c"), ("1908", "MARS AS THE ABODE OF LIFE", "#6b4f8f")]
    for i, (yr, title, col) in enumerate(B):
        x = 330 + i * 470; t = (t1, t2, t3)[i]
        html += (f'<div id="{sid}_b{i}" style="position:absolute;left:{x}px;top:170px;width:330px;height:430px;border-radius:8px 16px 16px 8px;background:linear-gradient(90deg,rgba(0,0,0,.35) 0 18px,{col} 18px);'
                 f'box-shadow:0 30px 70px rgba(0,0,0,.6),inset -8px 0 0 rgba(255,255,255,.08);opacity:0">'
                 f'<div style="position:absolute;left:40px;top:60px;width:260px;text-align:center;font-family:Georgia,serif;font-weight:700;font-size:{44 if len(title) < 8 else 34}px;line-height:1.15;color:#f6e7c8">{title}</div>'
                 f'<div style="position:absolute;left:40px;top:330px;width:260px;text-align:center;font-family:Georgia,serif;font-size:24px;color:#f6e7c8;opacity:.8">PERCIVAL LOWELL</div></div>')
        html += f'<div class="num" id="{sid}_y{i}" style="left:{x - 40}px;top:612px;width:410px;text-align:center;font-size:76px;color:{GOLD};opacity:0">{yr}</div>'
        js += [st(f"#{sid}_b{i}", "opacity:0,y:-260,rotation:-8", 0), tw(f"#{sid}_b{i}", "opacity:1,y:0,rotation:0", t - .25, .6, "bounce.out"),
               pop(f"#{sid}_y{i}", t, .45, .4)]
    # the generation: a crowd of dots lights up
    rnd = random.Random(8)
    for q in range(36):
        x = 250 + q * 40 + rnd.uniform(-6, 6); y = 760 + rnd.uniform(-8, 8)
        html += dotdiv(f"{sid}_c{q}", x, y, 11, "#5f7e9c")
        js += [st(f"#{sid}_c{q}", "opacity:0,scale:0", 0), tw(f"#{sid}_c{q}", "opacity:1,scale:1", t_gen - .3 + q * .03, .3, "back.out(2)"),
               tw(f"#{sid}_c{q}", f"backgroundColor:'{AMBER}',boxShadow:'0 0 18px {AMBER}'", t_img + q * .02, .4)]
    html += txt(f"{sid}_g", "FOR A GENERATION: CANALS IN THE PUBLIC IMAGINATION", 960, 795, 38, "#fff", 800, 1700, extra="letter-spacing:2px")
    js.append(rise(f"#{sid}_g", t_gen))
    js += [tw(f"#{sid}_b0", "y:-10", t3 + .4, 1.4, "sine.inOut"), tw(f"#{sid}_b2", "y:-10", t3 + .9, 1.4, "sine.inOut")]
    return html, J(*js)


# ======================================================================= CH3 the mirror cracks
def biasdemo(sid, d, at=None, **p):
    """Confirmation bias as a mechanism: a blurry Mars; once you 'believe in canals', a lens draws straight lines between
    the blurry spots, every observation gets a tick, and blurrier makes it worse."""
    t_bel, t_obs, t_proof, t_trap, t_blur, t_conf = (A(at, i, v) for i, v in enumerate((.9, 2.7, 4.1, 6.0, 9.0, 10.4)))
    cx, cy, R = 640, 450, 300
    rnd = random.Random(11)
    spots = [(cx + rnd.uniform(-.7, .7) * R, cy + rnd.uniform(-.7, .7) * R, rnd.uniform(16, 34)) for _ in range(11)]
    spots = [s for s in spots if (s[0] - cx) ** 2 + (s[1] - cy) ** 2 < (R * .82) ** 2][:9]
    html = (f'<div id="{sid}_m" style="position:absolute;left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px;border-radius:50%;'
            f'background:radial-gradient(circle at 38% 35%,#f0a36a,#c8582c 55%,#5a1d0c);box-shadow:0 0 90px rgba(226,99,58,.45);filter:blur(5px);overflow:hidden">'
            + "".join(f'<div style="position:absolute;left:{x - cx + R - r:.0f}px;top:{y - cy + R - r * .7:.0f}px;width:{2 * r:.0f}px;height:{1.4 * r:.0f}px;border-radius:50%;background:rgba(70,25,10,.75)"></div>' for x, y, r in spots)
            + f'<div style="position:absolute;left:{R * .7:.0f}px;top:8px;width:{R * .6:.0f}px;height:{R * .22:.0f}px;border-radius:50%;background:rgba(255,255,255,.85)"></div></div>')
    js = [st(f"#{sid}_m", "filter:'blur(5px)'", 0), tw(f"#{sid}_m", "filter:'blur(14px)'", t_blur - .2, 1.0, "sine.inOut")]
    # straight 'canal' lines between spots, drawn once belief arrives
    lines = ""
    pairs = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (3, 6), (1, 5), (6, 7), (7, 8), (2, 8)]
    pairs = [(a, b) for a, b in pairs if a < len(spots) and b < len(spots)]
    for q, (a, b) in enumerate(pairs):
        (x1, y1, _), (x2, y2, _) = spots[a], spots[b]
        L = math.hypot(x2 - x1, y2 - y1)
        lines += f'<line id="{sid}_l{q}" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#2a0f06" stroke-width="5" stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}" opacity=".9"/>'
        tq = t_bel + .3 + q * .35 if q < 5 else t_blur + (q - 5) * .25
        js.append(tw(f"#{sid}_l{q}", "strokeDashoffset:0", tq, .45, "power1.inOut"))
    html += f'<svg class="abs" width="1920" height="1080">{lines}</svg>'
    # the lens of belief
    html += (f'<div id="{sid}_lens" style="position:absolute;left:{cx - 160}px;top:{cy - 160}px;width:320px;height:320px;border-radius:50%;border:10px solid {GOLD};'
             f'box-shadow:0 0 40px {GOLD}88,inset 0 0 60px rgba(255,209,102,.25)"><div style="position:absolute;left:250px;top:250px;width:150px;height:26px;border-radius:13px;background:{GOLD};transform:rotate(45deg);transform-origin:0 50%"></div></div>')
    js += [st(f"#{sid}_lens", "opacity:0,scale:.4,x:-200,y:-120", 0), tw(f"#{sid}_lens", "opacity:1,scale:1,x:-90,y:-80", t_bel - .2, .7, "back.out(1.6)"),
           tw(f"#{sid}_lens", "x:110,y:40", t_bel + .5, 3.0, "sine.inOut"), tw(f"#{sid}_lens", "x:-40,y:110", t_bel + 3.5, 3.5, "sine.inOut"),
           tw(f"#{sid}_lens", "x:60,y:-60", t_bel + 7.0, max(1, d - t_bel - 7), "sine.inOut")]
    html += txt(f"{sid}_b", "IF YOU ALREADY BELIEVE IN CANALS…", 1420, 150, 46, GOLD, 900, 820, extra="line-height:1.15")
    js.append(rise(f"#{sid}_b", t_bel - .1))
    for q, (label, t) in enumerate((("OBSERVATION", t_obs), ("“PROOF”", t_proof), ("BLURRY DETAIL", t_blur), ("“PROOF”", t_blur + .7))):
        y = 320 + q * 96
        html += (f'<div id="{sid}_r{q}" style="position:absolute;left:1120px;top:{y}px;width:600px;height:74px;border-radius:16px;background:rgba(10,24,40,.85);border:3px solid #35577a;opacity:0">'
                 f'<div class="lbl" style="left:26px;top:10px;font-size:40px;font-weight:800;color:#fff">{label}</div>'
                 f'<div class="lbl" style="left:520px;top:4px;font-size:52px;font-weight:900;color:{TEAL}">✓</div></div>')
        js += [st(f"#{sid}_r{q}", "opacity:0,x:60", 0), tw(f"#{sid}_r{q}", "opacity:1,x:0", t, .4, "power3.out")]
    hk, jk = kin(f"{sid}_k", "EVERYTHING LOOKS LIKE CONFIRMATION", 1420, 720, 50, AMBER, t_conf - .05, w=900)
    html += hk; js.append(jk)
    return html, J(*js)


def rule(sid, d, at=None, **p):
    """'Each era imagines the alien that fits its own idea of life and civilisation.' A hand-mirror: the era's ideas go in on
    the left, the alien comes out inside the mirror."""
    t_era, t_alien, t_life, t_civ = A(at, 0, 3.1), A(at, 1, 4.5), A(at, 2, 6.8), A(at, 3, 8.2)
    html, js = "", []
    hk, jk = kin(f"{sid}_k", "THE MIRROR RULE", 960, 70, 84, "#fff", .1, w=1400)
    html += hk; js.append(jk)
    # hand mirror
    html += (f'<div id="{sid}_mr" style="position:absolute;left:1180px;top:200px;width:420px;height:540px">'
             f'<div style="position:absolute;left:180px;top:470px;width:60px;height:200px;border-radius:20px;background:linear-gradient(90deg,#8a6a2c,#d9b45a,#8a6a2c)"></div>'
             f'<div style="position:absolute;left:0;top:0;width:420px;height:500px;border-radius:50%;border:18px solid #d9b45a;box-sizing:border-box;'
             f'background:radial-gradient(ellipse at 40% 35%,#24476a,#0b1a2b 70%);box-shadow:0 0 60px rgba(217,180,90,.4),inset 0 0 60px rgba(127,247,232,.18)"></div></div>')
    js += [st(f"#{sid}_mr", "opacity:0,rotation:8,y:40", 0), tw(f"#{sid}_mr", "opacity:1,rotation:0,y:0", .3, .9, "power3.out"),
           tw(f"#{sid}_mr", "rotation:-3", 1.2, d, "sine.inOut")]
    html += f'<div id="{sid}_al">{person_svg(sid + "_ap", 1390, 520, 150, "#7ff7c9", alien=True)}</div>'
    js += [st(f"#{sid}_al", "opacity:0,scale:.6", 0), tw(f"#{sid}_al", "opacity:1,scale:1", t_alien, .7, "back.out(1.6)")]
    rows = [("EACH ERA", t_era, "#fff"), ("…ITS IDEA OF LIFE", t_life, TEAL), ("…ITS IDEA OF A CIVILISATION", t_civ, AMBER)]
    for q, (label, t, col) in enumerate(rows):
        y = 280 + q * 150
        html += (f'<div id="{sid}_r{q}" style="position:absolute;left:150px;top:{y}px;width:820px;height:100px;border-radius:20px;background:rgba(10,24,40,.85);border:3px solid {col};opacity:0">'
                 f'<div class="lbl" style="left:34px;top:20px;font-size:46px;font-weight:900;color:{col}">{label}</div></div>')
        html += f'<div id="{sid}_a{q}" style="position:absolute;left:990px;top:{y + 42}px;width:150px;height:14px;border-radius:7px;background:{col};transform-origin:0 50%;box-shadow:0 0 16px {col}"></div>'
        js += [st(f"#{sid}_r{q}", "opacity:0,x:-80", 0), tw(f"#{sid}_r{q}", "opacity:1,x:0", t, .45, "power3.out"),
               st(f"#{sid}_a{q}", "scaleX:0", 0), tw(f"#{sid}_a{q}", "scaleX:1", t + .3, .5, "power2.inOut")]
    html += txt(f"{sid}_o", "→ THE ALIEN IT IMAGINES", 1390, 790, 40, "#7ff7c9", 900, 760)
    js.append(rise(f"#{sid}_o", t_alien + .2))
    return html, J(*js)


def verdict2(sid, d, at=None, **p):
    """'Lowell's canals were speculation. Mariner's craters were proven.' Two cards get their labels on the words."""
    t_s, t_p = A(at, 0, 1.4), A(at, 1, 4.6)
    html, js = "", []
    for q, (title, x, t, lv, icon) in enumerate((("LOWELL'S CANALS", 520, t_s, "SPECULATION", "canal"), ("MARINER'S CRATERS", 1400, t_p, "PROVEN", "crater"))):
        html += (f'<div id="{sid}_c{q}" style="position:absolute;left:{x - 380}px;top:120px;width:760px;height:600px;border-radius:30px;background:rgba(10,24,40,.88);border:3px solid #35577a;opacity:0;box-shadow:0 30px 80px rgba(0,0,0,.6)">'
                 f'<div class="lbl" style="left:0;top:36px;width:760px;text-align:center;font-size:56px;font-weight:900;color:#fff">{title}</div></div>')
        cx, cy = x, 420
        html += dotdiv(f"{sid}_p{q}", cx, cy, 150, "radial-gradient(circle at 38% 35%,#f0a36a,#c8582c 55%,#5a1d0c)", "box-shadow:0 0 50px rgba(226,99,58,.4);opacity:0")
        if icon == "canal":
            ln = "".join(f'<line x1="{cx + a}" y1="{cy + b}" x2="{cx + c}" y2="{cy + e}" stroke="#2a0f06" stroke-width="5"/>' for a, b, c, e in ((-110, -40, 90, -80), (-80, 60, 110, 20), (-30, -120, 10, 130), (-120, 10, 60, 100)))
        else:
            ln = "".join(f'<circle cx="{cx + a}" cy="{cy + b}" r="{r}" fill="rgba(60,20,8,.55)" stroke="#f6b38a" stroke-width="4"/>' for a, b, r in ((-60, -50, 34), (50, 20, 46), (-40, 70, 22), (70, -80, 18), (-100, 20, 14)))
        html += f'<svg id="{sid}_i{q}" class="abs" width="1920" height="1080" style="opacity:0">{ln}</svg>'
        js += [st(f"#{sid}_c{q}", "opacity:0,y:60", 0), tw(f"#{sid}_c{q}", "opacity:1,y:0", .1 + q * .25, .6, "power3.out"),
               st(f"#{sid}_p{q}", "opacity:0,scale:.6", 0), tw(f"#{sid}_p{q}", "opacity:1,scale:1", .3 + q * .25, .7, "back.out(1.4)"),
               tw(f"#{sid}_p{q}", "rotation:25", .3, d, "none"), tw(f"#{sid}_i{q}", "opacity:1", .6 + q * .25, .6)]
        ht, jt = tag(f"{sid}_t{q}", lv, x - (190 if lv == "PROVEN" else 250), 610, t, 44)
        html += ht; js.append(jt)
        js.append(tw(f"#{sid}_c{q}", f"borderColor:'{LV[lv]}'", t, .4))
    return html, J(*js)


# ======================================================================= CH4 the sun god
def belief1968(sid, d, at=None, **p):
    """'That is documented belief. But in 1968 ... Chariots of the Gods, with a different reading.'"""
    t_doc, t_68, t_sw, t_ch, t_rd = A(at, 0, .5), A(at, 1, 3.5), A(at, 2, 4.6), A(at, 3, 7.3), A(at, 4, 9.5)
    html, js = "", []
    html += (f'<div id="{sid}_c0" style="position:absolute;left:150px;top:150px;width:700px;height:560px;border-radius:30px;background:rgba(10,24,40,.88);border:3px solid {LV["PROVEN"]};opacity:0">'
             f'<div class="lbl" style="left:0;top:40px;width:700px;text-align:center;font-size:52px;font-weight:900;color:#fff">RA, THE SUN GOD</div>'
             f'<div class="lbl" style="left:0;top:420px;width:700px;text-align:center;font-size:36px;font-weight:700;color:{DIM}">temples · texts · paintings</div></div>')
    html += dotdiv(f"{sid}_sun", 500, 420, 120, "radial-gradient(circle,#fff6c8,#ffc94a 45%,#e88b1a)", "box-shadow:0 0 90px #ffb33a;opacity:0")
    js += [st(f"#{sid}_c0", "opacity:0,x:-60", 0), tw(f"#{sid}_c0", "opacity:1,x:0", .05, .5, "power3.out"), pop(f"#{sid}_sun", .3, .7, .3),
           tw(f"#{sid}_sun", "scale:1.08", 1, d, "sine.inOut")]
    ht, jt = tag(f"{sid}_t0", "PROVEN", 330, 610, t_doc, 36)
    html += ht; js.append(jt)
    html += txt(f"{sid}_db", "DOCUMENTED BELIEF", 500, 740, 40, LV["PROVEN"], 900, 700, extra="letter-spacing:3px")
    js.append(rise(f"#{sid}_db", t_doc + .3))
    # year flip
    html += f'<div class="num" id="{sid}_yr" style="left:1000px;top:110px;width:760px;text-align:center;font-size:150px;color:{GOLD};opacity:0">1968</div>'
    js += [st(f"#{sid}_yr", "opacity:0,rotationX:90", 0), tw(f"#{sid}_yr", "opacity:1,rotationX:0", t_68 - .1, .5, "back.out(1.6)")]
    # a plain drawn book (our own drawing, not the cover)
    html += (f'<div id="{sid}_bk" style="position:absolute;left:1180px;top:300px;width:400px;height:400px;border-radius:8px 18px 18px 8px;background:linear-gradient(90deg,#3a2a52 0 22px,#57407a 22px);'
             f'box-shadow:0 30px 70px rgba(0,0,0,.6);opacity:0"><div style="position:absolute;left:44px;top:70px;width:330px;text-align:center;font-family:Georgia,serif;font-size:42px;font-weight:700;line-height:1.15;color:#f6e7c8">CHARIOTS OF THE GODS?</div>'
             f'<div style="position:absolute;left:44px;top:300px;width:330px;text-align:center;font-family:Georgia,serif;font-size:26px;color:#f6e7c8;opacity:.85">ERICH VON DÄNIKEN</div></div>')
    js += [st(f"#{sid}_bk", "opacity:0,y:60,rotation:6", 0), tw(f"#{sid}_bk", "opacity:1,y:0,rotation:-2", t_ch - .2, .7, "power3.out")]
    html += txt(f"{sid}_sw", "A SWISS AUTHOR", 1380, 250, 36, DIM, 800, 700, extra="letter-spacing:4px")
    js += [rise(f"#{sid}_sw", t_sw), tw(f"#{sid}_sw", "opacity:0", t_ch - .3, .3)]
    ht2, jt2 = tag(f"{sid}_t1", "PROPOSED", 1240, 720, t_rd, 36)
    html += ht2; js.append(jt2)
    html += txt(f"{sid}_rd", "A DIFFERENT READING", 1380, 800, 40, LV["PROPOSED"], 900, 760)
    js.append(rise(f"#{sid}_rd", t_rd + .3))
    hm, jm = mirrorline(f"{sid}_ml", 940, t_68 - .5, AMBER, 640, 120)
    html += hm; js.append(jm)
    return html, J(*js)


def visitors(sid, d, at=None, **p):
    """'Gods and sky-vehicles in ancient art, he argued, were visitors from space.' An equation that builds on the words,
    ending in a question mark, not a fact."""
    t_g, t_sv, t_ar, t_vi = A(at, 0, .2), A(at, 1, .8), A(at, 2, 2.9), A(at, 3, 3.8)
    html, js = "", []
    # god figure: a seated silhouette with a sun disc
    html += (f'<svg id="{sid}_g" class="abs" width="1920" height="1080" style="opacity:0"><g transform="translate(330,470)" style="filter:drop-shadow(0 0 18px {GOLD})">'
             f'<circle cx="0" cy="-190" r="46" fill="#ffc94a"/><circle cx="0" cy="-118" r="34" fill="none" stroke="{GOLD}" stroke-width="7"/>'
             f'<path d="M-40,-80 L40,-80 L50,60 L-50,60 Z" fill="none" stroke="{GOLD}" stroke-width="7"/><path d="M-60,60 L60,60 L60,140 L-60,140" fill="none" stroke="{GOLD}" stroke-width="7"/></g></svg>')
    html += txt(f"{sid}_gl", "GODS", 330, 640, 46, GOLD, 900, 400)
    html += txt(f"{sid}_p1", "+", 640, 360, 120, "#fff", 900, 200)
    html += (f'<svg id="{sid}_b" class="abs" width="1920" height="1080" style="opacity:0"><g transform="translate(950,450)" style="filter:drop-shadow(0 0 18px {CYAN})">'
             f'<path d="M-180,0 Q0,90 180,0 L150,-10 Q0,50 -150,-10 Z" fill="none" stroke="{CYAN}" stroke-width="7"/><path d="M-180,0 L-210,-60 M180,0 L210,-60" stroke="{CYAN}" stroke-width="7"/>'
             f'<line x1="0" y1="0" x2="0" y2="-130" stroke="{CYAN}" stroke-width="6"/><circle cx="0" cy="-150" r="22" fill="{CYAN}"/></g></svg>')
    html += txt(f"{sid}_bl", "SKY-VEHICLES IN ANCIENT ART", 950, 640, 40, CYAN, 900, 640)
    html += txt(f"{sid}_p2", "=", 1290, 360, 120, "#fff", 900, 200)
    html += f'<div class="num" id="{sid}_q" style="left:1350px;top:220px;width:420px;text-align:center;font-size:260px;color:{LV["PROPOSED"]};opacity:0">?</div>'
    html += txt(f"{sid}_vl", "VISITORS FROM SPACE?", 1560, 640, 46, LV["PROPOSED"], 900, 640)
    js += [pop(f"#{sid}_g", t_g, .5, .5), rise(f"#{sid}_gl", t_g + .1), pop(f"#{sid}_p1", t_sv - .2, .3, .2), pop(f"#{sid}_b", t_sv, .5, .5), rise(f"#{sid}_bl", t_sv + .1),
           pop(f"#{sid}_p2", t_ar, .3, .2), pop(f"#{sid}_q", t_vi, .6, .2, "elastic.out(1,.5)"), rise(f"#{sid}_vl", t_vi + .1),
           tw(f"#{sid}_q", "rotation:10", t_vi + .6, d, "sine.inOut")]
    html += txt(f"{sid}_n", "HIS ARGUMENT · NOT EVIDENCE", 960, 770, 40, DIM, 800, 1200, extra="letter-spacing:4px")
    js.append(rise(f"#{sid}_n", t_ar + .2))
    return html, J(*js)


def notevidence(sid, d, at=None, **p):
    """'But a mirror is not evidence. So what does the evidence say?'"""
    t_m, t_not, t_ev, t_say = A(at, 0, .3), A(at, 1, .9), A(at, 2, 1.2), A(at, 3, 4.2)
    html, js = "", []
    html += (f'<div id="{sid}_mr" style="position:absolute;left:300px;top:150px;width:380px;height:460px;border-radius:50%;border:16px solid #d9b45a;box-sizing:border-box;'
             f'background:radial-gradient(ellipse at 40% 35%,#24476a,#0b1a2b 70%);box-shadow:0 0 50px rgba(217,180,90,.35);opacity:0"></div>')
    html += txt(f"{sid}_ml", "A MIRROR", 490, 640, 52, "#d9b45a", 900, 600)
    html += f'<div class="num" id="{sid}_ne" style="left:760px;top:250px;width:400px;text-align:center;font-size:220px;color:{RED};opacity:0">≠</div>'
    # magnifier over a document = evidence
    html += (f'<div id="{sid}_ev" style="position:absolute;left:1240px;top:170px;width:360px;height:440px;border-radius:12px;background:#efe6d2;opacity:0;box-shadow:0 30px 70px rgba(0,0,0,.6)">'
             + "".join(f'<div style="position:absolute;left:40px;top:{60 + i * 46}px;width:{280 - (i * 37) % 90}px;height:12px;border-radius:6px;background:#b9b09a"></div>' for i in range(7))
             + f'<div style="position:absolute;left:150px;top:150px;width:200px;height:200px;border-radius:50%;border:14px solid {TEAL};box-shadow:0 0 30px {TEAL}"></div></div>')
    html += txt(f"{sid}_el", "EVIDENCE", 1420, 640, 52, TEAL, 900, 600)
    js += [st(f"#{sid}_mr", "opacity:0,x:-60", 0), tw(f"#{sid}_mr", "opacity:1,x:0", t_m - .2, .5, "power3.out"), rise(f"#{sid}_ml", t_m),
           pop(f"#{sid}_ne", t_not, .4, 2.0, "power4.out"), st(f"#{sid}_ev", "opacity:0,x:60", 0), tw(f"#{sid}_ev", "opacity:1,x:0", t_ev, .5, "power3.out"), rise(f"#{sid}_el", t_ev + .1),
           tw(f"#{sid}_mr", "opacity:.35,scale:.9", t_say - 1.2, .8), tw(f"#{sid}_ev", "scale:1.06", t_say - 1.2, 1.5, "sine.inOut")]
    hk, jk = kin(f"{sid}_k", "SO WHAT DOES THE EVIDENCE SAY?", 960, 750, 56, "#fff", t_say - 1.1, w=1700)
    html += hk; js.append(jk)
    return html, J(*js)


# ======================================================================= CH5 the record
def testq(sid, d, at=None, **p):
    """'Here is a test you can use on any extraordinary claim: what would count as evidence?'"""
    t_test, t_ex, t_cnt = A(at, 0, 2.2), A(at, 1, 3.5), A(at, 2, 5.5)
    html, js = "", []
    html += (f'<div id="{sid}_cb" style="position:absolute;left:600px;top:110px;width:720px;height:640px;border-radius:24px;background:#efe6d2;box-shadow:0 40px 90px rgba(0,0,0,.65);opacity:0">'
             f'<div style="position:absolute;left:250px;top:-30px;width:220px;height:70px;border-radius:14px;background:#8a99a8;border:5px solid #c9d3dc"></div>'
             f'<div style="position:absolute;left:0;top:70px;width:720px;text-align:center;font-family:{FONT};font-size:64px;font-weight:900;color:#1d2a36;letter-spacing:4px">THE EVIDENCE TEST</div>'
             f'<div id="{sid}_sub" style="position:absolute;left:0;top:165px;width:720px;text-align:center;font-family:{FONT};font-size:34px;font-weight:800;color:#8a5a1a;opacity:0">FOR ANY EXTRAORDINARY CLAIM</div>'
             + "".join(f'<div style="position:absolute;left:80px;top:{270 + i * 90}px;width:44px;height:44px;border-radius:8px;border:5px solid #6d7c8a"></div>'
                       f'<div style="position:absolute;left:150px;top:{284 + i * 90}px;width:{470 - i * 60}px;height:14px;border-radius:7px;background:#c9bfa6"></div>' for i in range(4))
             + '</div>')
    js += [st(f"#{sid}_cb", "opacity:0,y:120,rotation:-4", 0), tw(f"#{sid}_cb", "opacity:1,y:0,rotation:-1.5", t_test - .3, .7, "power3.out"),
           tw(f"#{sid}_sub", "opacity:1", t_ex, .4), tw(f"#{sid}_cb", "scale:.82,y:-60", t_cnt - .4, .8, "power2.inOut")]
    hp, jp = particles(sid + "m", 40, "drift", 960, 450, 0, d, (TEAL, "#ffffff", GOLD), 40, 900, (3, 6), seed=21)
    hk, jk = kin(f"{sid}_k", "WHAT WOULD COUNT AS EVIDENCE?", 960, 720, 64, GOLD, t_cnt - .1, w=1800)
    return hp + html + hk, J(jp, *js, jk)


def _icon(kind, x, y, col):
    if kind == "metal":
        return f'<polygon points="{x - 50},{y + 30} {x - 20},{y - 45} {x + 40},{y - 30} {x + 55},{y + 25} {x + 5},{y + 45}" fill="#9aa7b4" stroke="{col}" stroke-width="5"/><circle cx="{x + 34}" cy="{y - 40}" r="12" fill="{col}"/>'
    if kind == "record":
        return (f'<rect x="{x - 50}" y="{y - 40}" width="100" height="80" rx="8" fill="#efe6d2" stroke="{col}" stroke-width="5"/>'
                + "".join(f'<line x1="{x - 34}" y1="{y - 20 + i * 18}" x2="{x + 34 - i * 10}" y2="{y - 20 + i * 18}" stroke="#8b7f66" stroke-width="5"/>' for i in range(3)))
    return (f'<path d="M{x - 18},{y - 50} L{x - 18},{y - 10} L{x - 48},{y + 42} Q{x - 52},{y + 50} {x - 40},{y + 50} L{x + 40},{y + 50} Q{x + 52},{y + 50} {x + 48},{y + 42} L{x + 18},{y - 10} L{x + 18},{y - 50} Z" '
            f'fill="rgba(29,233,182,.25)" stroke="{col}" stroke-width="5"/><line x1="{x - 26}" y1="{y - 50}" x2="{x + 26}" y2="{y - 50}" stroke="{col}" stroke-width="6"/>')


ITEMS = [("metal", "METAL THAT CANNOT HAVE COME FROM EARTH"), ("record", "A RECORD OF TECHNOLOGY NOBODY CAN EXPLAIN"), ("lab", "SOMETHING A LABORATORY COULD CHECK")]


def checklist(sid, d, at=None, mode="build", **p):
    """The three tests. mode=build: each item appears on its word. mode=verdict (callback in the verdict line): items are already
    there, two highlight on 'non-terrestrial artifact' / 'documented technology', and on 'Nothing' every item gets NOT REPORTED."""
    html, js = "", []
    col = TEAL
    hk_text = "WHAT WOULD COUNT AS EVIDENCE" if mode == "build" else "THE EVIDENCE TEST · RESULTS"
    h0, j0 = hud(f"{sid}_h", hk_text, .1, GOLD)
    html += h0; js.append(j0)
    ts = [A(at, i, 1 + i * 3) for i in range(3)] if mode == "build" else [.2, .45, .7]
    svg = ""
    for q, (ic, label) in enumerate(ITEMS):
        y = 200 + q * 200; t = ts[q]
        html += (f'<div id="{sid}_r{q}" style="position:absolute;left:200px;top:{y}px;width:1520px;height:150px;border-radius:26px;background:rgba(10,24,40,.88);border:3px solid #35577a;opacity:0;box-shadow:0 20px 60px rgba(0,0,0,.5)">'
                 f'<div class="lbl" style="left:40px;top:28px;font-size:72px;font-weight:900;color:{GOLD}">{q + 1}</div>'
                 f'<div class="lbl" style="left:290px;top:44px;font-size:50px;font-weight:800;color:#fff">{label}</div></div>')
        svg += f'<g id="{sid}_i{q}" style="opacity:0">{_icon(ic, 400, y + 75, col)}</g>'
        js += [st(f"#{sid}_r{q}", "opacity:0,x:-120", 0), tw(f"#{sid}_r{q}", "opacity:1,x:0", t, .5, "power3.out"), tw(f"#{sid}_i{q}", "opacity:1", t + .2, .4)]
    html += f'<svg class="abs" width="1920" height="1080">{svg}</svg>'
    if mode == "verdict":
        t_a, t_b, t_no = A(at, 0, 1.0), A(at, 1, 2.6), A(at, 2, 5.5)
        js += [tw(f"#{sid}_r0", f"borderColor:'{GOLD}',scale:1.03", t_a, .4), tw(f"#{sid}_r0", "scale:1", t_a + .8, .4),
               tw(f"#{sid}_r1", f"borderColor:'{GOLD}',scale:1.03", t_b, .4), tw(f"#{sid}_r1", "scale:1", t_b + .8, .4)]
        for q in range(3):
            hs, jst = stamp(f"{sid}_s{q}", "NOT REPORTED", 1450, 222 + q * 200, RED, t_no + q * .3, 50, -5)
            html += hs; js += [jst, tw(f"#{sid}_r{q}", f"borderColor:'{RED}'", t_no + q * .3, .3)]
    return html, J(*js)


def _map_xy(lon, lat):
    return 260 + (lon - 29.0) * 260, 90 + (31.6 - lat) * 150


def wadimap(sid, d, at=None, **p):
    """'In 2013 ... found papyri at a site called Wadi al-Jarf, on the Red Sea coast.' A simplified map of Egypt's north:
    the Nile, Giza, and the find site on the Gulf of Suez shore (no invented routes)."""
    t_yr, t_fd, t_wa, t_red = A(at, 0, .3), A(at, 1, 4.7), A(at, 2, 6.6), A(at, 3, 8.0)
    P = lambda pts: " ".join(f"{_map_xy(a, b)[0]:.0f},{_map_xy(a, b)[1]:.0f}" for a, b in pts)
    sea = P([(32.55, 29.97), (32.65, 29.1), (32.9, 28.6), (33.3, 28.1), (33.6, 27.6), (33.95, 27.0), (35.2, 27.0), (35.2, 29.6), (34.95, 29.55),
             (34.8, 29.0), (34.5, 28.1), (34.25, 27.73), (33.7, 28.3), (33.3, 28.8), (32.9, 29.4), (32.6, 29.95)])
    med = P([(28.9, 31.0), (29.9, 31.2), (30.3, 31.45), (31.0, 31.55), (31.8, 31.5), (32.3, 31.28), (33.0, 31.1), (34.2, 31.3), (35.3, 31.9), (35.3, 32.3), (28.9, 32.3)])
    nile = "M" + " L".join(f"{_map_xy(a, b)[0]:.0f},{_map_xy(a, b)[1]:.0f}" for a, b in [(31.25, 27.0), (30.9, 27.6), (30.8, 28.1), (30.85, 28.6), (31.0, 29.0), (31.2, 29.6), (31.25, 30.05)])
    br1 = "M" + " L".join(f"{_map_xy(a, b)[0]:.0f},{_map_xy(a, b)[1]:.0f}" for a, b in [(31.25, 30.05), (30.9, 30.6), (30.5, 31.1), (30.4, 31.45)])
    br2 = "M" + " L".join(f"{_map_xy(a, b)[0]:.0f},{_map_xy(a, b)[1]:.0f}" for a, b in [(31.25, 30.05), (31.4, 30.6), (31.7, 31.1), (31.8, 31.45)])
    gx, gy = _map_xy(31.13, 29.98); wx, wy = _map_xy(32.62, 28.95)
    html = (f'<div class="full" style="background:linear-gradient(160deg,#3a2a1a,#5a4126 60%,#4a3420)"></div>'
            f'<svg class="abs" id="{sid}_map" width="1920" height="1080">'
            f'<polygon points="{sea}" fill="#1d5f8a" stroke="#7fc6ff" stroke-width="3"/><polygon points="{med}" fill="#1d5f8a" stroke="#7fc6ff" stroke-width="3"/>'
            f'<path id="{sid}_nl" d="{nile}" fill="none" stroke="#5fc8ff" stroke-width="9" stroke-dasharray="1200" stroke-dashoffset="1200"/>'
            f'<path id="{sid}_b1" d="{br1}" fill="none" stroke="#5fc8ff" stroke-width="6" stroke-dasharray="600" stroke-dashoffset="600"/>'
            f'<path id="{sid}_b2" d="{br2}" fill="none" stroke="#5fc8ff" stroke-width="6" stroke-dasharray="600" stroke-dashoffset="600"/></svg>')
    js = [tw(f"#{sid}_nl", "strokeDashoffset:0", .2, 1.6, "power1.inOut"), tw(f"#{sid}_b1", "strokeDashoffset:0", 1.6, .8), tw(f"#{sid}_b2", "strokeDashoffset:0", 1.6, .8)]
    for nm, x, y, text, t, col, dx in (("g", gx, gy, "GIZA", .9, GOLD, -260), ("w", wx, wy, "WADI AL-JARF", t_wa, "#fff", 40)):
        html += (f'<div id="{sid}_{nm}" style="position:absolute;left:{x - 18:.0f}px;top:{y - 18:.0f}px;width:36px;height:36px;border-radius:50%;background:{col};box-shadow:0 0 0 8px rgba(0,0,0,.35),0 0 30px {col};opacity:0"></div>'
                 f'<div class="lbl" id="{sid}_{nm}t" style="left:{x + dx:.0f}px;top:{y - 30:.0f}px;font-size:46px;font-weight:900;color:{col};opacity:0;white-space:nowrap">{text}</div>')
        js += [pop(f"#{sid}_{nm}", t, .5, 2.2, "power4.out"), st(f"#{sid}_{nm}t", "opacity:0,x:20", 0), tw(f"#{sid}_{nm}t", "opacity:1,x:0", t + .15, .4)]
    html += f'<div class="ring" id="{sid}_wr" style="left:{wx - 70:.0f}px;top:{wy - 70:.0f}px;width:140px;height:140px;border-color:#fff"></div>'
    js += [st(f"#{sid}_wr", "opacity:0,scale:.3", 0), tw(f"#{sid}_wr", "opacity:.9,scale:1", t_wa, .6, "power2.out"), tw(f"#{sid}_wr", "opacity:0,scale:1.6", t_wa + .6, .8)]
    rx, ry = _map_xy(34.45, 27.25)
    html += f'<div class="lbl" id="{sid}_rs" style="left:{rx - 200:.0f}px;top:{ry - 20:.0f}px;width:400px;text-align:center;font-size:40px;font-weight:800;color:#bfe6ff;letter-spacing:6px;opacity:0">RED SEA</div>'
    js.append(rise(f"#{sid}_rs", t_red - .1))
    nx, ny = _map_xy(30.2, 28.4)
    html += f'<div class="lbl" id="{sid}_nn" style="left:{nx - 160:.0f}px;top:{ny:.0f}px;width:240px;text-align:right;font-size:34px;font-weight:800;color:#9fd8ff;letter-spacing:6px;opacity:0">NILE</div>'
    js.append(rise(f"#{sid}_nn", 1.2))
    html += f'<div class="lbl" style="left:70px;top:820px;font-size:22px;color:#c8b48a;letter-spacing:2px">SIMPLIFIED MAP · NOT TO SCALE</div>'
    hk, jk = kinw(f"{sid}_y", ["2013"], [t_yr], 1530, 140, 130, GOLD, w=600)
    html += hk; js.append(jk)
    html += txt(f"{sid}_who", "PIERRE TALLET &amp; GREGORY MAROUARD", 1500, 300, 30, "#fff", 800, 760, extra="letter-spacing:2px")
    js.append(rise(f"#{sid}_who", 1.8))
    return html, J(*js)


def akhet(sid, d, at=None, **p):
    """'...the pyramid by its original name, Akhet-Khufu, the horizon of Khufu.' The akhet sign (a sun between two hills)
    draws itself, then the name lands on the word."""
    t_logs, t_pyr, t_ak, t_hor = A(at, 0, .9), A(at, 1, 1.9), A(at, 2, 4.1), A(at, 3, 5.3)
    html, js = "", []
    html += (f'<div id="{sid}_pap" style="position:absolute;left:180px;top:140px;width:760px;height:560px;border-radius:10px;'
             f'background:repeating-linear-gradient(90deg,#d8c08e 0 9px,#cdb27b 9px 18px),#d3b983;box-shadow:0 30px 80px rgba(0,0,0,.6);opacity:0"></div>')
    js += [st(f"#{sid}_pap", "opacity:0,rotation:-3,y:40", 0), tw(f"#{sid}_pap", "opacity:1,rotation:-1,y:0", .1, .7, "power3.out")]
    # the akhet sign: two hills + sun disc, drawn in ink on the papyrus
    html += (f'<svg class="abs" width="1920" height="1080"><g transform="translate(560,470)">'
             f'<path id="{sid}_hl" d="M-260,90 Q-200,-90 -60,90 M60,90 Q200,-90 260,90 M-300,90 L300,90" fill="none" stroke="#3a2412" stroke-width="18" stroke-linecap="round" stroke-dasharray="1400" stroke-dashoffset="1400"/>'
             f'<circle id="{sid}_sd" cx="0" cy="0" r="78" fill="#b8321c" opacity="0"/></g></svg>')
    js += [tw(f"#{sid}_hl", "strokeDashoffset:0", .5, 1.8, "power1.inOut"), st(f"#{sid}_sd", "opacity:0,y:120", 0), tw(f"#{sid}_sd", "opacity:1,y:0", t_pyr, 1.0, "power2.out")]
    html += txt(f"{sid}_sg", "THE SIGN FOR 'HORIZON'", 560, 640, 34, "#3a2412", 900, 700, extra="letter-spacing:3px")
    js.append(rise(f"#{sid}_sg", t_pyr + .4))
    # the pyramid line-draw on the right
    html += (f'<svg class="abs" width="1920" height="1080"><path id="{sid}_py" d="M1080,620 L1390,250 L1700,620 Z" fill="rgba(233,180,76,.12)" stroke="{SAND}" stroke-width="8" stroke-linejoin="round" '
             f'stroke-dasharray="1500" stroke-dashoffset="1500" style="filter:drop-shadow(0 0 16px {SAND})"/><line x1="1020" y1="620" x2="1760" y2="620" stroke="{SAND}" stroke-width="4" opacity=".6"/></svg>')
    js.append(tw(f"#{sid}_py", "strokeDashoffset:0", t_pyr - .2, 1.4, "power1.inOut"))
    hk, jk = kin(f"{sid}_k", "AKHET-KHUFU", 1390, 670, 84, GOLD, t_ak, w=900)
    html += hk; js.append(jk)
    html += txt(f"{sid}_h", "“THE HORIZON OF KHUFU”", 1390, 780, 46, "#fff", 800, 900)
    js.append(rise(f"#{sid}_h", t_hor))
    return html, J(*js)


def steps(sid, d, at=None, imgs=(), **p):
    """'...developed step by step, from early mastaba tombs to Djoser's step pyramid, to the pyramids of Sneferu, to Khufu's,
    over generations.' A timeline: a drawn mastaba, then the three real photos (unique, each in its own panel) land on their names."""
    t_step, t_mas, t_dj, t_sn, t_kh, t_gen = (A(at, i, v) for i, v in enumerate((1.8, 3.8, 4.9, 7.2, 8.2, 9.3)))
    html, js = "", []
    hk, jk = kin(f"{sid}_k", "STEP BY STEP", 960, 40, 66, "#fff", t_step - .1, w=1200)
    html += hk; js.append(jk)
    X = [250, 660, 1070, 1480]; Y0, PW, PH = 170, 380, 470
    html += f'<div id="{sid}_tl" style="position:absolute;left:150px;top:{Y0 + PH + 70}px;width:1640px;height:8px;border-radius:4px;background:linear-gradient(90deg,#8a6a2c,{SAND});transform-origin:0 50%;box-shadow:0 0 18px {SAND}"></div>'
    js += [st(f"#{sid}_tl", "scaleX:0", 0), tw(f"#{sid}_tl", "scaleX:1", .3, max(1, t_kh), "power1.inOut")]
    labels = [("MASTABA TOMBS", "early", t_mas), ("DJOSER", "c. 2670 BCE", t_dj), ("SNEFERU", "c. 2610 BCE", t_sn), ("KHUFU", "c. 2580 BCE", t_kh)]
    for q, (nm, dt, t) in enumerate(labels):
        x = X[q]
        if q == 0:
            inner = (f'<div style="position:absolute;left:0;top:0;width:{PW}px;height:{PH}px;background:linear-gradient(#f2c27a,#d79a4c 55%,#b07a3a)"></div>'
                     f'<div style="position:absolute;left:60px;top:260px;width:260px;height:120px;background:#8a6233;clip-path:polygon(12% 0,88% 0,100% 100%,0 100%)"></div>'
                     f'<div style="position:absolute;left:0;top:380px;width:{PW}px;height:90px;background:#e7c48d"></div>'
                     f'<div style="position:absolute;left:10px;top:12px;font-family:{FONT};font-size:18px;color:#5a3d16;font-weight:700">ILLUSTRATION</div>')
            cred = ""
        else:
            k, cap, credit, sw, sh = imgs[q - 1]
            s = max(PW / sw, PH / sh) * 1.12
            iw, ih = sw * s, sh * s
            inner = f'<img id="{sid}_im{q}" class="rimg" src="assets/r_{k}.jpg" style="left:{(PW - iw) / 2:.0f}px;top:{(PH - ih) / 2:.0f}px;width:{iw:.0f}px;height:{ih:.0f}px">'
            cred = f'<div class="lbl" style="left:{x}px;top:{Y0 + PH + 4}px;width:{PW}px;font-size:16px;color:#9fb3c8">{credit}</div>'
            js += [st(f"#{sid}_im{q}", "scale:1.0", 0), tw(f"#{sid}_im{q}", f"scale:1.1,x:{(-1) ** q * 14}", t, d - t + .5, "sine.inOut")]
        html += f'<div id="{sid}_p{q}" style="position:absolute;left:{x}px;top:{Y0}px;width:{PW}px;height:{PH}px;border-radius:18px;overflow:hidden;background:#000;box-shadow:0 30px 70px rgba(0,0,0,.6),0 0 0 3px rgba(233,180,76,.5);opacity:0">{inner}</div>{cred}'
        html += dotdiv(f"{sid}_n{q}", x + PW / 2, Y0 + PH + 74, 18, SAND, f"box-shadow:0 0 20px {SAND};opacity:0")
        html += (f'<div class="lbl" id="{sid}_l{q}" style="left:{x}px;top:{Y0 + PH + 104}px;width:{PW}px;text-align:center;font-size:36px;font-weight:900;color:#fff;opacity:0">{nm}'
                 f'<span style="font-size:26px;color:{SAND};font-weight:700"> · {dt}</span></div>')
        js += [st(f"#{sid}_p{q}", "opacity:0,y:140,rotationX:40", 0), tw(f"#{sid}_p{q}", "opacity:1,y:0,rotationX:0", t - .15, .6, "power3.out"),
               pop(f"#{sid}_n{q}", t, .4, .2), rise(f"#{sid}_l{q}", t + .1, 30, .4)]
    hg = txt(f"{sid}_g", "OVER GENERATIONS  ·  ABOUT A CENTURY FROM DJOSER TO KHUFU", 960, 118, 30, SAND, 800, 1600, extra="letter-spacing:2px")
    html += hg; js.append(rise(f"#{sid}_g", t_gen))
    return html, J(*js)


# ======================================================================= CH6 your turn + bridge
def commentq(sid, d, at=None, **p):
    """'Which alien idea do you think said the most about the person who imagined it? Tell us in the comments.'"""
    t_wh, t_said, t_per, t_com = A(at, 0, .2), A(at, 1, 1.8), A(at, 2, 2.8), A(at, 3, 5.6)
    html, js = "", []
    for q, (title, sub, x, col) in enumerate((("CANAL-BUILDING MARTIANS", "IMAGINED IN THE 1890s", 500, MARS), ("ANCIENT ASTRONAUTS", "IMAGINED IN THE 1960s", 1420, CYAN))):
        html += (f'<div id="{sid}_c{q}" style="position:absolute;left:{x - 380}px;top:250px;width:760px;height:300px;border-radius:30px;background:rgba(10,24,40,.88);border:4px solid {col};opacity:0;box-shadow:0 0 50px {col}44">'
                 f'<div class="lbl" style="left:0;top:70px;width:760px;text-align:center;font-size:52px;font-weight:900;color:#fff">{title}</div>'
                 f'<div class="lbl" style="left:0;top:160px;width:760px;text-align:center;font-size:36px;font-weight:700;color:{col}">{sub}</div></div>')
        js += [st(f"#{sid}_c{q}", f"opacity:0,x:{-80 if q == 0 else 80}", 0), tw(f"#{sid}_c{q}", "opacity:1,x:0", t_wh + q * .2, .55, "power3.out"),
               tw(f"#{sid}_c{q}", "y:-12", t_wh + .6, d, "sine.inOut")]
    html += f'<div class="num" id="{sid}_vs" style="left:860px;top:330px;width:200px;text-align:center;font-size:96px;color:{GOLD};opacity:0">?</div>'
    js += [pop(f"#{sid}_vs", t_said, .6, .2, "elastic.out(1,.5)")]
    hk, jk = kin(f"{sid}_k", "WHICH SAYS MORE ABOUT ITS INVENTOR?", 960, 90, 60, "#fff", t_wh, w=1800)
    html += hk; js.append(jk)
    # comment bubble with typing dots
    html += (f'<div id="{sid}_bb" style="position:absolute;left:760px;top:600px;width:400px;height:150px;border-radius:40px;background:#fff;opacity:0;box-shadow:0 20px 60px rgba(0,0,0,.6)">'
             + "".join(f'<div id="{sid}_d{i}" style="position:absolute;left:{120 + i * 60}px;top:55px;width:36px;height:36px;border-radius:50%;background:#2a3a4a"></div>' for i in range(3))
             + '<div style="position:absolute;left:60px;top:130px;width:0;height:0;border-left:30px solid transparent;border-right:30px solid transparent;border-top:44px solid #fff"></div></div>')
    js += [pop(f"#{sid}_bb", t_com - .2, .5, .3)]
    for i in range(3):
        for k in range(4):
            js += [tw(f"#{sid}_d{i}", "y:-14", t_com + .3 + k * .6 + i * .12, .2, "sine.out"), tw(f"#{sid}_d{i}", "y:0", t_com + .5 + k * .6 + i * .12, .2, "sine.in")]
    html += txt(f"{sid}_tc", "TELL US IN THE COMMENTS", 960, 790, 40, GOLD, 900, 1000, extra="letter-spacing:4px")
    js.append(rise(f"#{sid}_tc", t_com))
    return html, J(*js)


KINDS_A = {k: v for k, v in globals().items() if callable(v) and k in (
    "titleq", "mirror", "rewind", "channelcanal", "books", "biasdemo", "rule", "verdict2", "belief1968", "visitors", "notevidence",
    "testq", "checklist", "wadimap", "akhet", "steps", "commentq")}
