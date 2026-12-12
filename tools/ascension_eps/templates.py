"""Ascension Viral-200k-plan HyperFrames templates (asc_*): V2 Arupadai + V1 Meenakshi inserts.
Registered into hf_inserts.TEMPLATES (see the try-import at the bottom of hf_inserts.py). Every time is in SECONDS on the clip
clock (params), so the same entry renders standalone (tools/ascension_hf.py). Content stays above y=860. House look = hf_inserts.CSS
(gold on warm dark, Baloo + Noto Sans Tamil, rendered by Chrome so Tamil is shaped by HarfBuzz)."""
import html
import json
import math


def e(t):
    return html.escape(t, quote=False)


def fro(sel, frm, to, t):
    return f'tl.fromTo("{sel}", {json.dumps(frm)}, {json.dumps(to)}, {t:.2f});'


def tw(sel, vars_, t):
    return f'tl.to("{sel}", {json.dumps(vars_)}, {t:.2f});'


def st(sel, vars_, t):
    return f'tl.set("{sel}", {json.dumps(vars_)}, {t:.2f});'


def appear(sel, t, dur=0.6, y=24, ease="power2.out"):
    return fro(sel, {"opacity": 0, "y": y}, {"opacity": 1, "y": 0, "duration": dur, "ease": ease}, t)


FLAME_CSS = """
.fl { position: absolute; width: 40px; height: 90px; border-radius: 50% 50% 50% 50% / 70% 70% 30% 30%; transform-origin: 50% 100%;
      background: radial-gradient(ellipse at 50% 75%, #fff8d0 0%, #ffd040 35%, #ff7a10 70%, rgba(255,80,0,0) 100%);
      filter: drop-shadow(0 0 22px rgba(255,170,40,.95)); opacity: 0; }
"""


def flicker(sel, t0, t1):
    return (f'for (let k=0;k<Math.floor(({t1:.2f}-{t0:.2f})/0.35);k++) tl.to("{sel}", {{rotation:(k%2?-6:7), scaleY:(k%3?1.08:.94), '
            f'scaleX:(k%2?.94:1.05), duration:.33, ease:"sine.inOut"}}, {t0:.2f}+k*.35);')


def title(p, top=50, size=68, cls="gold", at=0.15):
    return (f'<div id="title" class="c {cls}" style="top:{top}px;font-size:{size}px;font-weight:800;opacity:0">{e(p.get("title", ""))}</div>',
            fro("#title", {"opacity": 0, "y": -26}, {"opacity": 1, "y": 0, "duration": .6}, at))


CHIP = ('<div id="chip" style="position:absolute;left:60px;top:812px;font-size:26px;font-weight:700;color:#ffe9b8;padding:7px 18px;'
        'border-radius:22px;border:1.5px solid rgba(255,214,120,.65);background:rgba(20,9,0,.6);opacity:0">{}</div>')


# ================================================================ map of Tamil Nadu (schematic)
TN = [(13.42, 80.32), (13.08, 80.29), (12.62, 80.19), (11.93, 79.83), (11.4, 79.77), (10.77, 79.84), (10.28, 79.86), (10.4, 79.5),
      (10.34, 79.38), (9.74, 79.02), (9.28, 79.15), (9.22, 79.36), (9.2, 79.1), (9.23, 78.78), (8.8, 78.15), (8.49, 78.12),
      (8.38, 78.05), (8.08, 77.55), (8.15, 77.3), (8.3, 77.2), (8.55, 77.25), (8.9, 77.25), (9.5, 77.3), (9.6, 77.17), (10.0, 77.2),
      (10.3, 77.0), (10.35, 76.95), (10.55, 76.85), (10.78, 76.85), (11.05, 76.75), (11.4, 76.45), (11.65, 76.3), (11.7, 76.6),
      (11.95, 76.8), (11.9, 77.1), (12.1, 77.78), (12.4, 77.95), (12.75, 77.82), (12.95, 78.1), (12.7, 78.6), (13.0, 79.15),
      (13.35, 79.45), (13.35, 79.9), (13.42, 80.32)]
KAVERI = [(12.1, 77.78), (11.8, 77.8), (11.35, 77.75), (11.0, 78.05), (10.85, 78.6), (10.95, 79.1), (10.96, 79.4), (11.1, 79.85)]


def _proj(x0=560, s=130):
    k = math.cos(math.radians(10.8))
    return lambda lat, lon: (x0 + (lon - 76.2) * k * s, 110 + (13.6 - lat) * s)


def t_amap(p, S, dur):
    """Schematic Tamil Nadu: dark relief-style land, numbered gold pins that drop in, a gold route that draws, side tags, captions.
    p: title, x0, pins [{k,n,name,lat,lon,side,at,dy,sub}], refs [{name,lat,lon,side,at}], segs [{a,b,at,dur,pre,bow,via}],
       tags [{text,at}], foots [{text,at,end}], river_at, pulse_at, chip"""
    xy = _proj(p.get("x0", 560))
    pts = [xy(*q) for q in TN]
    poly = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    cx, cy = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    lay = ""
    for sc, op in ((.9, .18), (.8, .13), (.7, .10), (.6, .08), (.5, .06)):
        lay += (f'<polygon points="{poly}" fill="none" stroke="rgba(255,213,106,{op})" stroke-width="2" '
                f'transform="translate({cx:.0f} {cy:.0f}) scale({sc}) translate({-cx:.0f} {-cy:.0f})"/>')
    P = {q["k"]: (xy(q["lat"], q["lon"])[0] + q.get("px", 0), xy(q["lat"], q["lon"])[1] + q.get("py", 0)) for q in p.get("pins", [])}
    segs, sjs = "", []
    for j, sg in enumerate(p.get("segs", [])):
        (ax, ay), (bx, by) = P[sg["a"]], P[sg["b"]]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        dx, dy = bx - ax, by - ay
        bow = sg.get("bow", .08)
        qx, qy = mx - dy * bow, my + dx * bow
        segs += (f'<path id="sg{j}" d="M {ax:.0f} {ay:.0f} Q {qx:.0f} {qy:.0f} {bx:.0f} {by:.0f}" pathLength="1" fill="none" stroke="#ffd56a" '
                 f'stroke-width="7" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="{0 if sg.get("pre") else 1}" '
                 f'style="filter:drop-shadow(0 0 10px rgba(255,190,60,.9))"/>')
        if not sg.get("pre"):
            sjs.append(fro(f"#sg{j}", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": sg.get("dur", 1.5), "ease": "power1.inOut"}, sg["at"]))
    river = ""
    if p.get("river_at") is not None:
        rp = [xy(*q) for q in KAVERI]
        river = (f'<polyline id="rv" points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in rp)}" pathLength="1" fill="none" stroke="#5fb4e6" stroke-width="5" '
                 f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1" stroke-dashoffset="1" opacity=".8"/>')
        sjs.append(fro("#rv", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 1.4, "ease": "power1.inOut"}, p["river_at"]))
        rx, ry = rp[3]
        river += ""
    html_pins, js = "", []
    for i, q in enumerate(p.get("pins", [])):
        x, y = P[q["k"]]
        side = q.get("side", "r")
        dy = q.get("dy", 0)
        lab = f'<div class="pl" id="pl{i}" style="top:{y - 30 + dy:.0f}px;' + (f'left:{x + 36:.0f}px' if side == "r" else f'left:{x - 36 - 420:.0f}px;text-align:right') + f'">{e(q["name"])}'
        if q.get("sub"):
            lab += f'<small>{e(q["sub"])}</small>'
        lab += "</div>"
        html_pins += f'<div class="pin" id="pin{i}" style="left:{x:.0f}px;top:{y:.0f}px"><i>{q.get("n", "")}</i></div>' + lab
        js.append(fro(f"#pin{i}", {"opacity": 0, "y": -90, "scale": .6}, {"opacity": 1, "y": 0, "scale": 1, "duration": .55, "ease": "bounce.out"}, q["at"]))
        js.append(fro(f"#pl{i}", {"opacity": 0, "x": 18 if side == "r" else -18}, {"opacity": 1, "x": 0, "duration": .5}, q["at"] + .25))
    for i, q in enumerate(p.get("refs", [])):
        x, y = xy(q["lat"], q["lon"])
        side = q.get("side", "r")
        html_pins += (f'<div class="rf" id="rf{i}" style="left:{x - 8:.0f}px;top:{y - 8:.0f}px"></div>'
                      f'<div class="rl" id="rt{i}" style="top:{y - 20:.0f}px;' +
                      (f'left:{x + 16:.0f}px' if side == "r" else f'left:{x - 16 - 260:.0f}px;text-align:right') + f'">{e(q["name"])}</div>')
        js.append(fro(f"#rf{i}, #rt{i}", {"opacity": 0}, {"opacity": 1, "duration": .5}, q["at"]))
    tags = ""
    for i, q in enumerate(p.get("tags", [])):
        tags += f'<div class="tg box" id="tgx{i}" style="top:{p.get("tags_top", 250) + i * 118}px">{e(q["text"])}</div>'
        js.append(fro(f"#tgx{i}", {"opacity": 0, "x": 60}, {"opacity": 1, "x": 0, "duration": .55, "ease": "power2.out"}, q["at"]))
    foots = ""
    for i, q in enumerate(p.get("foots", [])):
        foots += f'<div class="ft gold" id="ft{i}" style="top:{p.get("foot_top", 730)}px;font-size:{p.get("foot_size", 44)}px">{e(q["text"])}</div>'
        js.append(appear(f"#ft{i}", q["at"], .6, 20))
        if q.get("end") is not None:
            js.append(tw(f"#ft{i}", {"opacity": 0, "duration": .4}, q["end"]))
    if p.get("pulse_at") is not None:
        js.append(f'tl.to(".pin", {{scale:1.22, duration:.4, yoyo:true, repeat:1, ease:"sine.inOut"}}, {p["pulse_at"]:.2f});')
    ttl, tjs = title(p, 36, 62)
    chip = CHIP.format(e(p.get("chip", "விளக்க வரைபடம் – தோராயம்")))
    body = f"""
<style>
.pin {{ position: absolute; width: 0; height: 0; z-index: 6; opacity: 0; }}
.pin i {{ position: absolute; left: -20px; top: -20px; width: 40px; height: 40px; border-radius: 50%; font-style: normal; text-align: center;
          line-height: 38px; font-size: 26px; font-weight: 800; color: #3a1c00; background: radial-gradient(circle at 35% 30%, #fff6c8, #ffd040 60%, #d99a1e);
          border: 3px solid #fff0c0; box-shadow: 0 0 26px rgba(255,200,70,.95); }}
.pl {{ position: absolute; width: 420px; font-size: 40px; font-weight: 800; color: #fff3d0; text-shadow: 0 3px 10px #000, 0 0 3px #000; line-height: 1.15; opacity: 0; z-index: 6; }}
.pl small {{ display: block; font-size: 28px; color: #ffd56a; font-weight: 700; }}
.rf {{ position: absolute; width: 12px; height: 12px; border-radius: 50%; border: 3px solid #ffe9b8; opacity: 0; }}
.rl {{ position: absolute; width: 260px; font-size: 30px; font-weight: 700; color: #ffe9b8; opacity: 0; text-shadow: 0 2px 8px #000; }}
.tg {{ position: absolute; left: 1290px; width: 460px; font-size: 54px; font-weight: 800; text-align: center; padding: 14px 10px; opacity: 0; }}
.ft {{ position: absolute; left: 1230px; width: 600px; text-align: center; font-size: 44px; line-height: 1.25; font-weight: 800; opacity: 0; }}
</style>
{ttl}
<svg id="mp" width="1920" height="1080" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;opacity:0">
<defs><linearGradient id="land" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a3a1a"/><stop offset="1" stop-color="#241a0a"/></linearGradient></defs>
<polygon points="{poly}" fill="url(#land)" stroke="#ffd56a" stroke-width="3.5" stroke-linejoin="round" style="filter:drop-shadow(0 0 16px rgba(255,200,80,.45))"/>
{lay}{river}{segs}</svg>
{html_pins}{tags}{foots}{chip}"""
    js = [tjs, fro("#mp", {"opacity": 0}, {"opacity": 1, "duration": .9}, .05), fro("#chip", {"opacity": 0}, {"opacity": .9, "duration": .5}, .6)] + sjs + js
    return body, "\n".join(js)


# ================================================================ five line icons
def _bez(p0, p1, p2, n):
    out = []
    for i in range(n):
        t = (i + .5) / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def _icon(key):
    sw = 'fill="none" stroke="#ffd56a" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" class="dr"'
    if key == "garland":
        s = f'<path {sw} d="M 28 62 Q 100 200 172 62"/>'
        for i, (x, y) in enumerate(_bez((28, 62), (100, 200), (172, 62), 7)):
            s += f'<circle {sw} cx="{x:.0f}" cy="{y:.0f}" r="11"/>'
        s += f'<path {sw} d="M 100 132 L 100 176 M 92 176 L 108 176"/>'
        return s
    if key == "staff":
        return (f'<path {sw} d="M 100 52 L 100 188"/><path {sw} d="M 100 52 C 100 14 150 14 150 50"/>'
                f'<path {sw} d="M 78 96 Q 100 112 122 96"/><path {sw} d="M 84 128 Q 100 142 116 128"/>')
    if key == "book":
        return (f'<path {sw} d="M 100 62 L 28 50 L 28 160 L 100 172 Z"/><path {sw} d="M 100 62 L 172 50 L 172 160 L 100 172"/>'
                f'<path {sw} d="M 44 78 L 86 86 M 44 102 L 86 110 M 44 126 L 86 134 M 156 78 L 114 86 M 156 102 L 114 110 M 156 126 L 114 134"/>')
    if key == "olive":
        s = f'<path {sw} d="M 34 172 C 70 130 120 90 172 40"/>'
        for (x, y) in ((62, 138), (92, 108), (122, 80), (150, 56)):
            s += f'<ellipse {sw} cx="{x + 16}" cy="{y + 4}" rx="20" ry="8" transform="rotate(-8 {x + 16} {y + 4})"/>'
            s += f'<ellipse {sw} cx="{x - 6}" cy="{y - 16}" rx="20" ry="8" transform="rotate(-82 {x - 6} {y - 16})"/>'
        return s
    return (f'<path {sw} d="M 100 74 C 40 50 20 120 60 160 C 80 182 120 182 140 160 C 180 120 160 50 100 74 Z"/>'
            f'<path {sw} d="M 100 74 L 108 40"/><path {sw} d="M 108 48 C 128 24 154 34 154 34 C 144 56 118 58 108 48"/>')


def t_icons5(p, S, dur):
    """Five gold line icons in a row; each draws in on its own time with its Tamil word under it. p: title, items [(key, word, at)]."""
    items = p["items"]
    n = len(items)
    w, gap = 316, 24
    x0 = (1920 - (n * w + (n - 1) * gap)) // 2
    cards, js = "", []
    for i, (key, word, at) in enumerate(items):
        cards += (f'<div class="ic box" id="ic{i}" style="left:{x0 + i * (w + gap)}px"><svg width="220" height="220" viewBox="0 0 200 200">{_icon(key)}</svg>'
                  f'<div class="iw gold">{e(word)}</div></div>')
        js.append(fro(f"#ic{i}", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0, "duration": .55, "ease": "power2.out"}, at))
        js.append(fro(f"#ic{i} .dr", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": .9, "ease": "power1.inOut", "stagger": .06}, at + .1))
        js.append(tw(f"#ic{i}", {"borderColor": "#ff4a2a", "boxShadow": "0 0 44px rgba(255,80,40,.85)", "duration": .4}, at + .2))
        js.append(tw(f"#ic{i}", {"borderColor": "#d9a227", "boxShadow": "0 0 24px rgba(255,190,60,.35)", "duration": .6}, at + 1.4))
    ttl, tjs = title(p, 90, 76, "white")
    body = f"""
<style>
.ic {{ position: absolute; top: 280px; width: {w}px; height: 430px; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }}
.iw {{ font-size: 46px; font-weight: 800; margin-top: 18px; white-space: nowrap; }}
</style>
{ttl}{cards}"""
    return body, "\n".join([tjs] + js + [tw(".ic", {"borderColor": "#ffcf5a", "boxShadow": "0 0 40px rgba(255,200,80,.9)", "duration": .6}, max(0.5, dur - 1.0))])


# ================================================================ six letters, six days
def t_letters6(p, S, dur):
    """Chips (six sparks / mothers / faces) then the six letters of a mantra light one by one, then a day counter 1..6.
    p: title, chips [(text, at)], chips_out, letters [..], letters_at, step, flame, days_at, days_step, day_word, foot"""
    lt = p["letters"]
    n = len(lt)
    chips = "".join(f'<div class="cp box" id="cp{i}">{e(t)}</div>' for i, (t, _) in enumerate(p["chips"]))
    w = 190
    x0 = (1920 - (n * w + (n - 1) * 26)) // 2
    tiles = "".join(f'<div class="lt box" id="lt{i}" style="left:{x0 + i * (w + 26)}px">{e(c)}</div>'
                    f'<div class="fl" id="fl{i}" style="left:{x0 + i * (w + 26) + w // 2 - 20}px;top:590px"></div>' for i, c in enumerate(lt))
    nums = "".join(f'<b id="dn{i}">{e(p.get("day_word", "நாள்"))} {i + 1}</b>' for i in range(n))
    dots = "".join(f'<i id="dd{i}"></i>' for i in range(n))
    js = []
    for i, (t, at) in enumerate(p["chips"]):
        js.append(fro(f"#cp{i}", {"opacity": 0, "scale": .6}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "back.out(2)"}, at))
    js.append(tw(".cp", {"opacity": .35, "scale": .9, "duration": .5}, p["letters_at"] - .2))
    for i in range(n):
        t = p["letters_at"] + i * p["step"]
        js.append(fro(f"#lt{i}", {"opacity": 0, "y": 40, "scale": .8}, {"opacity": 1, "y": 0, "scale": 1, "duration": .45, "ease": "back.out(1.6)"}, t))
        js.append(tw(f"#lt{i}", {"borderColor": "#ff4a2a", "boxShadow": "0 0 44px rgba(255,80,40,.85)", "duration": .4}, t + .15))
        js.append(fro(f"#fl{i}", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1, "duration": .4}, t + .2))
        js.append(flicker(f"#fl{i}", t + .6, dur - .1))
    d0, ds = p["days_at"], p["days_step"]
    for i in range(n):
        t = d0 + i * ds
        js.append(st(f"#dn{i}", {"opacity": 1}, t))
        if i < n - 1:
            js.append(st(f"#dn{i}", {"opacity": 0}, t + ds))
        js.append(tw(f"#dd{i}", {"opacity": 1, "backgroundColor": "#ffd56a", "boxShadow": "0 0 20px rgba(255,200,80,.9)", "duration": .25}, t))
    ttl, tjs = title(p, 50, 64, "white")
    body = f"""
<style>
.cp {{ display: inline-block; font-size: 44px; font-weight: 700; padding: 10px 28px; margin: 0 14px; opacity: 0; }}
#chips {{ position: absolute; left: 0; right: 0; top: 160px; text-align: center; }}
.lt {{ position: absolute; top: 330px; width: {w}px; height: 230px; font-size: 100px; font-weight: 800; line-height: 230px; text-align: center; color: #ffe9a8; white-space: nowrap; opacity: 0; }}
#days {{ position: absolute; left: 0; right: 0; top: 690px; height: 110px; }}
#days b {{ position: absolute; left: 0; right: 0; text-align: center; font-size: 84px; font-weight: 800; color: #fff3d0; text-shadow: 0 0 30px rgba(255,160,40,.8); opacity: 0; }}
#dots {{ position: absolute; left: 0; right: 0; top: 810px; text-align: center; }}
#dots i {{ display: inline-block; width: 26px; height: 26px; margin: 0 14px; border-radius: 50%; background: #5a3d12; opacity: .55; }}
{FLAME_CSS}
</style>
{ttl}<div id="chips">{chips}</div>{tiles}<div id="days">{nums}</div><div id="dots">{dots}</div>"""
    return body, "\n".join([tjs] + js)


# ================================================================ list order vs story order
def t_crossing(p, S, dur):
    """Two columns: the list 1..n (gold) and the story order (white) with crossing lines between the entries that moved.
    p: title, left_head, right_head, left [names], right [None | (name, note)], cross [(left_idx, right_idx)], left_at, right_at, cross_at"""
    L, R = p["left"], p["right"]
    top, gap = 235, 88
    rows_l = "".join(f'<div class="rw box" id="lw{i}" style="top:{top + i * gap}px;left:300px"><b class="gold">{i + 1}</b><span>{e(t)}</span></div>' for i, t in enumerate(L))
    rows_r = ""
    for i, q in enumerate(R):
        if q:
            rows_r += (f'<div class="rw box" id="rw{i}" style="top:{top + i * gap}px;left:1050px"><b class="wh">{i + 1}</b><span style="font-size:36px">{e(q[0])}'
                       f'<small>{e(q[1])}</small></span></div>')
        else:
            rows_r += f'<div class="rw em" id="rw{i}" style="top:{top + i * gap}px;left:1050px"><b>{i + 1}</b><span>· · ·</span></div>'
    lines, js = "", []
    for j, (a, b) in enumerate(p["cross"]):
        ya, yb = top + a * gap + 36, top + b * gap + 36
        lines += (f'<path id="cx{j}" d="M 770 {ya} C 900 {ya} 920 {yb} 1050 {yb}" pathLength="1" fill="none" stroke="#ff6a3a" stroke-width="6" '
                  f'stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 8px rgba(255,100,40,.9))"/>')
        js.append(fro(f"#cx{j}", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 1.0, "ease": "power1.inOut"}, p["cross_at"] + j * .25))
    for i in range(len(L)):
        js.append(fro(f"#lw{i}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": .4}, p["left_at"] + i * .12))
    for i in range(len(R)):
        js.append(fro(f"#rw{i}", {"opacity": 0, "x": 40}, {"opacity": 1, "x": 0, "duration": .4}, p["right_at"] + i * .1))
    js.append(fro("#hl", {"opacity": 0}, {"opacity": 1, "duration": .5}, p["left_at"] - .1))
    js.append(fro("#hr", {"opacity": 0}, {"opacity": 1, "duration": .5}, p["right_at"] - .1))
    ttl, tjs = title(p, 36, 56, "white")
    body = f"""
<style>
.rw {{ position: absolute; width: 470px; height: 78px; display: flex; align-items: center; font-size: 40px; font-weight: 800; padding: 0 22px; opacity: 0; border-radius: 16px; }}
.rw b {{ width: 46px; font-size: 44px; }} .rw b.wh {{ color: #fff6e0; }}
.rw small {{ display: block; font-size: 22px; color: #ffd56a; margin-top: -10px; font-weight: 700; line-height: 1.1; }}
.rw.em {{ border: 3px dashed rgba(255,213,106,.35); color: rgba(255,230,168,.45); }}
.hd {{ position: absolute; top: 148px; width: 470px; text-align: center; font-size: 46px; font-weight: 800; opacity: 0; }}
</style>
{ttl}<div class="hd gold" id="hl" style="left:300px">{e(p["left_head"])}</div><div class="hd white" id="hr" style="left:1050px">{e(p["right_head"])}</div>
<svg width="1920" height="1080" style="position:absolute;left:0;top:0">{lines}</svg>{rows_l}{rows_r}"""
    return body, "\n".join([tjs] + js)


# ================================================================ two name cards + foothill temple icon
def t_twocards(p, S, dur):
    """Today's name card and the poem's name card, a dotted line from the second to a small hill-and-temple icon.
    p: a (name, sub, at), b (name, sub, at), icon_label, icon_at, size_a, size_b"""
    a, b = p["a"], p["b"]
    hill = ('<svg width="320" height="190" viewBox="0 0 320 190"><path d="M 10 180 L 120 40 L 190 110 L 240 60 L 312 180 Z" fill="rgba(110,150,60,.30)" '
            'stroke="#ffd56a" stroke-width="5" stroke-linejoin="round"/>'
            '<g transform="translate(140 118)" fill="none" stroke="#ffd56a" stroke-width="5" stroke-linejoin="round"><path d="M 0 60 L 0 24 L 14 24 L 14 8 L 36 8 L 36 24 L 50 24 L 50 60 Z"/>'
            '<path d="M 25 8 L 25 -8"/></g></svg>')
    body = f"""
<style>
.cd {{ position: absolute; top: 220px; width: 640px; height: 340px; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }}
.cd .nm {{ font-weight: 800; line-height: 1.15; }} .cd small {{ font-size: 38px; color: #ffe1a0; margin-top: 16px; font-weight: 700; }}
#ar {{ position: absolute; left: 0; top: 0; }}
#hill {{ position: absolute; left: 1020px; top: 600px; opacity: 0; }}
#hl2 {{ position: absolute; left: 1360px; top: 700px; width: 520px; font-size: 40px; font-weight: 800; color: #fff3d0; opacity: 0; line-height: 1.2; white-space: pre-line; }}
</style>
<div class="cd box" id="ca" style="left:210px"><div class="nm gold" style="font-size:{p.get("size_a", 120)}px">{e(a[0])}</div><small>{e(a[1])}</small></div>
<div class="cd box" id="cb" style="left:1070px"><div class="nm gold" style="font-size:{p.get("size_b", 84)}px">{e(b[0])}</div><small>{e(b[1])}</small></div>
<svg id="ar" width="1920" height="1080"><path id="dl" d="M 1390 566 C 1390 600 1190 590 1180 640" pathLength="1" fill="none" stroke="#ffd56a" stroke-width="5"
 stroke-dasharray="0.04 0.03" stroke-dashoffset="0" opacity="0"/></svg>
<div id="hill">{hill}</div><div id="hl2">{e(p["icon_label"])}</div>"""
    js = [fro("#ca", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, a[2]),
          fro("#cb", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, b[2]),
          tw("#cb", {"borderColor": "#ff4a2a", "boxShadow": "0 0 44px rgba(255,80,40,.85)", "duration": .5}, b[2] + .5),
          fro("#dl", {"opacity": 0}, {"opacity": .9, "duration": .5}, p["icon_at"]),
          fro("#hill", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": .6}, p["icon_at"] + .1),
          appear("#hl2", p["icon_at"] + .4, .6, 16)]
    return body, "\n".join(js)


# ================================================================ name pairs table
def t_pairs(p, S, dur):
    """Rows 'today's name -> the poem's name'; a last blank row with '?'. p: title, head_l, head_r, rows [(l, r)], left_at, right_at, gap, q_row (l, at)"""
    rows = p["rows"]
    top, gap = 290, 125
    h, js = "", []
    for i, (l, r) in enumerate(rows):
        h += (f'<div class="pr box" id="pl{i}" style="top:{top + i * gap}px;left:230px">{e(l)}</div>'
              f'<div class="pr box" id="pr{i}" style="top:{top + i * gap}px;left:1010px">{e(r)}</div>'
              f'<div class="pa" id="pa{i}" style="top:{top + i * gap + 6}px">→</div>')
        js.append(fro(f"#pl{i}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": .5}, p["left_at"][i]))
        js.append(fro(f"#pr{i}", {"opacity": 0, "x": 40}, {"opacity": 1, "x": 0, "duration": .5}, p["right_at"][i]))
        js.append(fro(f"#pa{i}", {"opacity": 0}, {"opacity": 1, "duration": .4}, p["right_at"][i]))
    q = p["q_row"]
    i = len(rows)
    h += (f'<div class="pr box" id="ql" style="top:{top + i * gap}px;left:230px">{e(q[0])}</div>'
          f'<div class="pr em" id="qr" style="top:{top + i * gap}px;left:1010px">?</div><div class="pa" id="qa" style="top:{top + i * gap + 6}px">→</div>')
    js += [fro("#ql", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": .5}, q[1]),
           fro("#qr, #qa", {"opacity": 0}, {"opacity": 1, "duration": .5}, q[1] + .3),
           fro("#hdl, #hdr", {"opacity": 0}, {"opacity": 1, "duration": .5}, .4)]
    ttl, tjs = title(p, 40, 60, "white")
    body = f"""
<style>
.pr {{ position: absolute; width: 640px; height: 92px; display: flex; align-items: center; justify-content: center; font-size: 54px; font-weight: 800; opacity: 0; border-radius: 16px; }}
.pr.em {{ border: 3px dashed rgba(255,213,106,.5); font-size: 64px; color: #ffd56a; background: rgba(30,12,0,.5); }}
.pa {{ position: absolute; left: 880px; width: 110px; text-align: center; font-size: 66px; font-weight: 800; color: #ffd56a; opacity: 0; }}
.hh {{ position: absolute; top: 160px; width: 640px; text-align: center; font-size: 38px; line-height: 1.15; font-weight: 700; color: #ffe1a0; opacity: 0; }}
</style>
{ttl}<div class="hh" id="hdl" style="left:230px">{e(p["head_l"])}</div><div class="hh" id="hdr" style="left:1010px">{e(p["head_r"])}</div>{h}"""
    return body, "\n".join([tjs] + js)


# ================================================================ 365 steps with moons
def t_stairs365(p, S, dur):
    """A gold staircase of blocks lighting as a counter runs 1..n (ease in-out) with 12 small moons filling. p: n, t0, t1, unit, tag, tag_at"""
    n, t0, t1 = p["n"], p["t0"], p["t1"]
    nb = 36
    bx0, by0, bw, bh = 700, 770, 31, 12
    blocks = "".join(f'<div class="bk" id="bk{i}" style="left:{bx0 + i * bw}px;top:{by0 - (i + 1) * bh}px;height:{(i + 1) * bh}px"></div>' for i in range(nb))
    moons = "".join(f'<i class="mo" id="mo{i}"></i>' for i in range(12))
    js = []
    vals = {}
    steps = 90
    for k in range(steps + 1):
        u = k / steps
        e_ = 0.5 - 0.5 * math.cos(math.pi * u)          # ease in-out
        vals.setdefault(max(1, round(n * e_)), t0 + (t1 - t0) * u)
    ks = sorted(vals)
    nums = "".join(f'<b id="n{i}">{v}</b>' for i, v in enumerate(ks))
    for i, v in enumerate(ks):
        t = vals[v]
        js.append(st(f"#n{i}", {"opacity": 1}, t))
        if i < len(ks) - 1:
            js.append(st(f"#n{i}", {"opacity": 0}, vals[ks[i + 1]]))
    for i in range(nb):
        tt = min(vals, key=lambda v: abs(v - (i + 1) * n / nb))
        js.append(fro(f"#bk{i}", {"opacity": .12}, {"opacity": 1, "duration": .2}, vals[tt]))
    for i in range(12):
        tt = min(vals, key=lambda v: abs(v - (i + 1) * n / 12))
        js.append(tw(f"#mo{i}", {"backgroundColor": "#fff3c0", "boxShadow": "0 0 22px rgba(255,235,160,.95)", "opacity": 1, "duration": .3}, vals[tt]))
    js.append(fro("#bignum", {"scale": 1}, {"scale": 1.12, "duration": .2, "yoyo": True, "repeat": 1}, t1))
    js.append(appear("#cap", p["tag_at"], .6, 20))
    body = f"""
<style>
.bk {{ position: absolute; width: {bw - 3}px; background: linear-gradient(180deg, #ffe48a, #c98d1a 70%, #7a4e0a); border-radius: 4px 4px 0 0; opacity: .12; box-shadow: 0 0 10px rgba(255,200,80,.35); }}
#moons {{ position: absolute; left: 0; right: 0; top: 70px; text-align: center; }}
.mo {{ display: inline-block; width: 46px; height: 46px; margin: 0 16px; border-radius: 50%; background: #4a3512; opacity: .6; border: 2px solid rgba(255,230,160,.5); }}
#bignum {{ position: absolute; left: 90px; top: 250px; width: 560px; height: 330px; }}
#bignum b {{ position: absolute; inset: 0; text-align: center; font-size: 270px; line-height: 330px; font-weight: 800; color: #ff3b2f; -webkit-text-stroke: 5px #fff2c0;
             text-shadow: 0 0 34px rgba(255,80,30,.9); opacity: 0; }}
#unit {{ position: absolute; left: 90px; width: 560px; top: 590px; text-align: center; font-size: 84px; font-weight: 800; }}
#cap {{ position: absolute; left: 0; right: 0; top: 820px; text-align: center; font-size: 46px; font-weight: 800; opacity: 0; }}
</style>
<div id="moons">{moons}</div><div id="bignum">{nums}</div><div id="unit" class="gold">{e(p["unit"])}</div>{blocks}
<div id="cap" class="white" style="top:790px;position:absolute;left:0;right:0">{e(p["tag"])}</div>"""
    js.insert(0, fro("#unit", {"opacity": 0}, {"opacity": 1, "duration": .5}, t0))
    return body.replace('id="cap" class="white"', 'id="cap" class="gold"'), "\n".join(js)


# ================================================================ clues board
def t_board(p, S, dur):
    """Dark board: clue cards appear one by one, then gold threads pull tight to a central question mark.
    p: title, cards [(num, text)], card_at [..], threads_at, q_at, foot, foot_at"""
    cards = p["cards"]
    pos = [(150, 190), (150, 380), (150, 570), (1230, 190), (1230, 380), (1230, 570)]
    cw, ch = 540, 150
    h, th, js = "", "", []
    for i, (num, text) in enumerate(cards):
        x, y = pos[i]
        h += (f'<div class="cc box" id="cc{i}" style="left:{x}px;top:{y}px;width:{cw}px;height:{ch}px"><b class="gold">{num}</b><span>{e(text)}</span><em></em></div>')
        ex = x + cw if x < 900 else x
        ey = y + ch / 2
        th += (f'<path id="th{i}" d="M {ex} {ey} Q {(ex + 960) / 2} {ey + (410 - ey) * .1} 960 410" pathLength="1" fill="none" stroke="#ffd56a" stroke-width="4" '
               f'stroke-dasharray="1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 8px rgba(255,190,60,.8))"/>')
        js.append(fro(f"#cc{i}", {"opacity": 0, "scale": .85, "rotation": -2 if i % 2 else 2}, {"opacity": 1, "scale": 1, "rotation": 0, "duration": .5, "ease": "back.out(1.6)"}, p["card_at"][i]))
        js.append(fro(f"#th{i}", {"strokeDashoffset": 1}, {"strokeDashoffset": 0, "duration": 1.1, "ease": "power2.inOut"}, p["threads_at"] + i * .12))
    js += [fro("#qm", {"opacity": 0, "scale": .3}, {"opacity": 1, "scale": 1, "duration": .8, "ease": "back.out(1.8)"}, p["q_at"]),
           tw("#qm", {"scale": 1.12, "duration": .5, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, p["q_at"] + .9)]
    if p.get("foot"):
        js.append(appear("#ftx", p["foot_at"], .6, 20))
    ttl, tjs = title(p, 36, 58, "white")
    body = f"""
<style>
.cc {{ position: absolute; display: flex; align-items: center; padding: 0 26px; font-size: 40px; font-weight: 700; opacity: 0; line-height: 1.2; background: rgba(30,12,0,.88); }}
.cc b {{ font-size: 64px; width: 70px; }} .cc span {{ flex: 1; }}
#qm {{ position: absolute; left: 810px; top: 280px; width: 300px; height: 260px; text-align: center; font-size: 250px; line-height: 260px; font-weight: 800; color: #ff3b2f;
       -webkit-text-stroke: 5px #fff2c0; text-shadow: 0 0 40px rgba(255,80,30,.9); opacity: 0; }}
#ftx {{ position: absolute; left: 0; right: 0; top: 770px; text-align: center; font-size: 50px; font-weight: 800; opacity: 0; }}
</style>
{ttl}<svg width="1920" height="1080" style="position:absolute;left:0;top:0">{th}</svg>{h}<div id="qm">?</div>
<div id="ftx" class="gold">{e(p.get("foot", ""))}</div>"""
    return body, "\n".join([tjs] + js)


# ================================================================ six gold bars
def t_bars6(p, S, dur):
    """Six horizontal gold bars, one per spoken name. p: title, names [..], at [..], sub"""
    names = p["names"]
    n = len(names)
    top, gap, bh = 175, 106, 88
    h, js = "", []
    for i, nm in enumerate(names):
        h += (f'<div class="b6" id="b{i}" style="top:{top + i * gap}px"><b>{i + 1}</b><span>{e(nm)}</span></div>')
        js.append(fro(f"#b{i}", {"opacity": 0, "scaleX": 0}, {"opacity": 1, "scaleX": 1, "duration": .7, "ease": "power3.out"}, p["at"][i]))
        js.append(fro(f"#b{i} span", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0, "duration": .5}, p["at"][i] + .25))
    ttl, tjs = title(p, 36, 56, "white")
    js.append(tw(".b6", {"boxShadow": "0 0 40px rgba(255,200,80,.9)", "duration": .6}, max(.5, dur - 1.0)))
    body = f"""
<style>
.b6 {{ position: absolute; left: 360px; width: 1200px; height: {bh}px; border-radius: 14px; background: linear-gradient(180deg, #ffe48a, #d49a1c 55%, #8a5a0c);
       display: flex; align-items: center; opacity: 0; transform-origin: left center; box-shadow: 0 0 22px rgba(255,200,80,.4); }}
.b6 b {{ width: 110px; text-align: center; font-size: 56px; font-weight: 800; color: #4a2600; border-right: 3px solid rgba(74,38,0,.35); }}
.b6 span {{ flex: 1; text-align: center; font-size: 56px; font-weight: 800; color: #2a1200; }}
</style>
{ttl}{h}"""
    return body, "\n".join([tjs] + js)


# ================================================================ two readings panels (tent vs footpath)
def t_tworead(p, S, dur):
    """Two panels that light up alternately: a tent (army camp) and a footpath with six stops (guide song).
    p: title, left (name, sub), right (name, sub), events [(t, 'L'|'R'|'B'|'N')], foot, foot_at"""
    tent = ('<svg width="300" height="220" viewBox="0 0 300 220"><g fill="none" stroke="#ffd56a" stroke-width="6" stroke-linejoin="round" stroke-linecap="round">'
            '<path d="M 20 196 L 150 30 L 280 196 Z"/><path d="M 150 30 L 150 196"/><path d="M 150 196 L 110 196 L 150 100 L 190 196 Z"/>'
            '<path d="M 150 30 L 150 8"/><path d="M 150 8 L 190 18 L 150 28"/></g></svg>')
    stops = "".join(f'<circle cx="{x}" cy="{y}" r="12" fill="#ffd56a"/>' for x, y in ((40, 180), (95, 130), (150, 150), (205, 90), (250, 110), (275, 40)))
    foot = ('<svg width="300" height="220" viewBox="0 0 300 220"><path d="M 40 180 C 70 110 120 190 150 150 C 180 110 230 150 205 90 C 190 60 260 140 250 110 C 240 85 290 90 275 40" '
            'fill="none" stroke="#ffd56a" stroke-width="5" stroke-dasharray="3 12" stroke-linecap="round"/>' + stops + '</svg>')
    body = f"""
<style>
.pn2 {{ position: absolute; top: 210px; width: 760px; height: 520px; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }}
.pn2 .nm {{ font-size: 62px; font-weight: 800; margin-top: 26px; text-align: center; line-height: 1.2; }}
.pn2 small {{ font-size: 36px; color: #ffe1a0; margin-top: 12px; font-weight: 700; }}
#vs {{ position: absolute; left: 890px; top: 440px; width: 140px; text-align: center; font-size: 32px; z-index: 5; font-weight: 800; color: #ffd56a; opacity: 0; }}
#ftx {{ position: absolute; left: 0; right: 0; top: 770px; text-align: center; font-size: 50px; font-weight: 800; opacity: 0; }}
</style>
{title(p, 60, 60, "white")[0]}
<div class="pn2 box" id="pL" style="left:130px">{tent}<div class="nm gold">{e(p["left"][0])}</div><small>{e(p["left"][1])}</small></div>
<div class="pn2 box" id="pR" style="left:1030px">{foot}<div class="nm gold">{e(p["right"][0])}</div><small>{e(p["right"][1])}</small></div>
<div id="vs">அல்லது</div><div id="ftx" class="gold">{e(p.get("foot", ""))}</div>"""
    on = {"borderColor": "#ff4a2a", "boxShadow": "0 0 44px rgba(255,80,40,.85)", "scale": 1.03, "opacity": 1, "duration": .5}
    off = {"borderColor": "#d9a227", "boxShadow": "0 0 24px rgba(255,190,60,.35)", "scale": .97, "opacity": .55, "duration": .5}
    both = {"borderColor": "#ffcf5a", "boxShadow": "0 0 40px rgba(255,200,80,.9)", "scale": 1.0, "opacity": 1, "duration": .6}
    js = [title(p, 60, 60, "white")[1], fro("#pL", {"opacity": 0, "y": 50}, {"opacity": .85, "y": 0, "duration": .7}, .5),
          fro("#pR", {"opacity": 0, "y": 50}, {"opacity": .85, "y": 0, "duration": .7}, .8), fro("#vs", {"opacity": 0}, {"opacity": 1, "duration": .5}, 1.0)]
    for t, w in p["events"]:
        if w == "L":
            js += [tw("#pL", on, t), tw("#pR", off, t)]
        elif w == "R":
            js += [tw("#pR", on, t), tw("#pL", off, t)]
        elif w == "B":
            js += [tw("#pL", both, t), tw("#pR", both, t)]
    if p.get("foot"):
        js.append(appear("#ftx", p["foot_at"], .6, 20))
    return body, "\n".join(js)


# ================================================================ V1: counter 48 with a flame
def t_flamecount(p, S, dur):
    """One flame, a big number counting 0..n with ease-out (lands on t1), unit word, a question line. p: n, t0, t1, unit, sub, sub_at"""
    n, t0, t1 = p["n"], p["t0"], p["t1"]
    ts = {0: 0.0}
    for k in range(1, n + 1):
        ts[k] = t0 + (t1 - t0) * (1 - (1 - k / n) ** (1 / 3))
    nums = "".join(f'<b id="n{k}">{k}</b>' for k in range(n + 1))
    js = [fro("#flm", {"opacity": 0, "scale": .3}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "back.out(1.7)"}, .1), flicker("#flm", .7, dur - .1),
          st("#n0", {"opacity": 1}, 0)]
    for k in range(1, n + 1):
        js.append(st(f"#n{k - 1}", {"opacity": 0}, ts[k]))
        js.append(st(f"#n{k}", {"opacity": 1}, ts[k]))
    js += [fro("#numw", {"scale": 1}, {"scale": 1.14, "duration": .2, "yoyo": True, "repeat": 1}, t1),
           fro("#unit", {"opacity": 0, "y": 24}, {"opacity": 1, "y": 0, "duration": .5}, t1 + .05),
           appear("#sub", p["sub_at"], .6, 20)]
    body = f"""
<style>
{FLAME_CSS}
#flm {{ left: 920px; top: 90px; width: 80px; height: 180px; opacity: 0; }}
#numw {{ position: absolute; left: 0; right: 0; top: 280px; height: 340px; }}
#numw b {{ position: absolute; left: 0; right: 0; text-align: center; font-size: 330px; line-height: 340px; font-weight: 800; color: #ff3b2f; -webkit-text-stroke: 6px #fff2c0;
           text-shadow: 0 0 40px rgba(255,80,30,.9); opacity: 0; }}
#unit {{ top: 620px; font-size: 100px; font-weight: 800; opacity: 0; }}
#sub {{ top: 760px; font-size: 62px; font-weight: 700; opacity: 0; }}
</style>
<div class="fl" id="flm"></div><div id="numw">{nums}</div>
<div id="unit" class="c gold">{e(p["unit"])}</div><div id="sub" class="c white">{e(p["sub"])}</div>"""
    return body, "\n".join(js)


# ================================================================ V1: split card
def t_splitcard(p, S, dur):
    """Dark card split by a thin gold line; left half = record, right half = tradition with a small flame (right only). p: left (word, sub, at), right (word, sub, at)"""
    body = f"""
<style>
{FLAME_CSS}
#sp {{ position: absolute; left: 260px; top: 200px; width: 1400px; height: 520px; border-radius: 26px; background: rgba(30,12,0,.82); border: 4px solid #d9a227; box-shadow: 0 0 30px rgba(255,190,60,.35); opacity: 0; }}
#ln {{ position: absolute; left: 958px; top: 215px; width: 4px; height: 490px; background: linear-gradient(180deg, rgba(255,213,106,0), #ffd56a, rgba(255,213,106,0)); transform-origin: 50% 50%; }}
.hf {{ position: absolute; top: 200px; width: 700px; height: 520px; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }}
.hf .w {{ font-size: 108px; white-space: nowrap; font-weight: 800; }} .hf small {{ font-size: 44px; font-weight: 700; color: #ffe1a0; margin-top: 14px; }}
#fl1 {{ left: 1560px; top: 250px; width: 36px; height: 80px; }}
</style>
<div id="sp"></div><div id="ln"></div>
<div class="hf" id="hl" style="left:260px"><div class="w gold">{e(p["left"][0])}</div><small>{e(p["left"][1])}</small></div>
<div class="hf" id="hr" style="left:960px"><div class="w gold">{e(p["right"][0])}</div><small>{e(p["right"][1])}</small></div>
<div class="fl" id="fl1" style="left:1275px;top:240px"></div>"""
    js = [fro("#sp", {"opacity": 0, "scale": .94}, {"opacity": 1, "scale": 1, "duration": .6, "ease": "power2.out"}, .05),
          fro("#ln", {"scaleY": 0}, {"scaleY": 1, "duration": .6, "ease": "power2.out"}, .2),
          fro("#hl", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0, "duration": .5}, p["left"][2]),
          fro("#hr", {"opacity": 0, "x": 30}, {"opacity": 1, "x": 0, "duration": .5}, p["right"][2]),
          fro("#fl1", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1, "duration": .5}, p["right"][2] + .3), flicker("#fl1", p["right"][2] + .8, dur - .05)]
    return body, "\n".join(js)


# ================================================================ V1: timeline (to scale)
def t_timeline3(p, S, dur):
    """Horizontal gold timeline drawn to scale; first node filled and pulsing, others empty rings. p: nodes [{year, label, at, filled, up}]"""
    nodes = p["nodes"]
    y0, y1 = nodes[0]["year"], nodes[-1]["year"]
    xa, xb, ly = 420, 1500, 470
    h, js = "", []
    for i, nd in enumerate(nodes):
        x = xa + (nd["year"] - y0) / (y1 - y0) * (xb - xa)
        up = nd.get("up", i % 2 == 0)
        ty = ly - 190 if up else ly + 60
        fill = "background:radial-gradient(circle at 35% 30%,#fff6c8,#ffd040 60%,#d99a1e);" if nd.get("filled") else "background:#1c0d03;"
        h += (f'<div class="nd" id="nd{i}" style="left:{x - 24:.0f}px;top:{ly - 24}px;{fill}"></div>'
              f'<div class="ny gold" id="ny{i}" style="left:{x - 160:.0f}px;top:{ty}px">{nd["year"]}<small>{e(nd["label"])}</small></div>')
        js.append(fro(f"#nd{i}", {"opacity": 0, "scale": .2}, {"opacity": 1, "scale": 1, "duration": .4, "ease": "back.out(2)"}, nd["at"]))
        js.append(appear(f"#ny{i}", nd["at"] + .1, .45, 16))
        if nd.get("filled"):
            js.append(tw(f"#nd{i}", {"scale": 1.45, "boxShadow": "0 0 50px rgba(255,120,40,1)", "duration": .35, "yoyo": True, "repeat": 3}, nd["at"] + .4))
    body = f"""
<style>
#axis {{ position: absolute; left: {xa - 60}px; top: {ly - 3}px; width: {xb - xa + 120}px; height: 6px; background: linear-gradient(90deg, #8a5a0c, #ffd56a, #8a5a0c); border-radius: 3px; transform-origin: left center; }}
.nd {{ position: absolute; width: 48px; height: 48px; border-radius: 50%; border: 5px solid #ffd56a; opacity: 0; box-shadow: 0 0 20px rgba(255,200,80,.6); }}
.ny {{ position: absolute; width: 320px; text-align: center; font-size: 76px; font-weight: 800; line-height: 1.05; opacity: 0; }}
.ny small {{ display: block; font-size: 34px; color: #fff3d0; margin-top: 6px; font-weight: 700; }}
</style>
<div id="axis"></div>{h}"""
    js.insert(0, fro("#axis", {"scaleX": 0}, {"scaleX": 1, "duration": .8, "ease": "power2.out"}, .05))
    return body, "\n".join(js)


# ================================================================ V1: three bars from a baseline
def t_bars3(p, S, dur):
    """Three gold bars rising from one zero baseline (honest scale). p: title, unit, bars [{v, label, at}], px_per, foot, foot_at"""
    bars, k = p["bars"], p.get("px_per", 8)
    base, cw, gap = 770, 230, 110
    x0 = (1920 - (3 * cw + 2 * gap)) // 2
    h, js = "", []
    for i, b in enumerate(bars):
        x = x0 + i * (cw + gap)
        hh = b["v"] * k
        h += (f'<div class="br" id="br{i}" style="left:{x}px;top:{base - hh}px;width:{cw}px;height:{hh}px"></div>'
              f'<div class="bl gold" id="bl{i}" style="left:{x - 100}px;width:{cw + 200}px;top:{base - hh - 92}px">{e(b["label"])}</div>'
              f'<div class="bu" id="bu{i}" style="left:{x - 40}px;width:{cw + 80}px;top:{base + 14}px">{e(p["unit"])}</div>')
        js.append(fro(f"#br{i}", {"opacity": 1, "scaleY": 0}, {"opacity": 1, "scaleY": 1, "duration": 1.0, "ease": "power3.out"}, b["at"]))
        js.append(fro(f"#bl{i}", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .5}, b["at"] + .6))
        js.append(fro(f"#bu{i}", {"opacity": 0}, {"opacity": 1, "duration": .5}, b["at"] + .3))
    if p.get("foot"):
        js.append(appear("#ftx", p["foot_at"], .6, 16))
    ttl, tjs = title(p, 40, 60, "white")
    body = f"""
<style>
.br {{ position: absolute; border-radius: 10px 10px 0 0; transform-origin: 50% 100%; background: linear-gradient(180deg, #ffe48a, #d49a1c 55%, #8a5a0c); box-shadow: 0 0 26px rgba(255,200,80,.45); opacity: 0; }}
.bl {{ position: absolute; text-align: center; white-space: nowrap; font-size: 68px; font-weight: 800; opacity: 0; }}
.bu {{ position: absolute; text-align: center; font-size: 40px; font-weight: 700; color: #ffe1a0; opacity: 0; }}
#base {{ position: absolute; left: {x0 - 80}px; width: {3 * cw + 2 * gap + 160}px; top: {base}px; height: 5px; background: #ffd56a; border-radius: 3px; }}
#ftx {{ position: absolute; left: 0; right: 0; top: 800px; text-align: center; font-size: 46px; font-weight: 800; opacity: 0; }}
</style>
{ttl}<div id="base"></div>{h}<div id="ftx" class="gold">{e(p.get("foot", ""))}</div>"""
    return body, "\n".join([tjs] + js)


# ================================================================ V1: evidence ladder
def t_ladder(p, S, dur):
    """Gold ladder with three rungs; rung boxes appear/light on their own times. A box may be 'solid' or 'dashed' (unprovable tradition).
    p: rungs [{t, sub, dashed, at (None=hidden), slow (reveal seconds), subs [(text, at)]}], hold: list of rung indexes shown already at 0"""
    rungs = p["rungs"]
    ys = [715, 495, 275]
    h, js = "", []
    h += ('<svg width="1920" height="1080" style="position:absolute;left:0;top:0"><g stroke="#d9a227" stroke-width="12" stroke-linecap="round">'
          '<line x1="370" y1="190" x2="370" y2="830"/><line x1="640" y1="190" x2="640" y2="830"/></g>')
    for i, y in enumerate(ys):
        dash = ' stroke-dasharray="16 14"' if rungs[i].get("dashed") else ""
        h += f'<line id="rg{i}" x1="370" y1="{y}" x2="640" y2="{y}" stroke="#7a5a1a" stroke-width="12" stroke-linecap="round"{dash}/>'
    h += "</svg>"
    for i, y in enumerate(ys):
        r = rungs[i]
        dash = "border-style:dashed;" if r.get("dashed") else ""
        subs = "".join(f'<div class="rs" id="rs{i}_{j}">{e(s[0])}</div>' for j, s in enumerate(r.get("subs", [])))
        h += (f'<div class="rn gold" id="rn{i}" style="top:{y - 36}px">{i + 1}</div>'
              f'<div class="rb box" id="rb{i}" style="top:{y - 118}px;{dash}"><div class="rt" id="rt{i}">{e(r["t"])}</div>{subs}</div>')
        if r.get("at") is None:
            continue
        lit = {"stroke": "#ffd56a", "duration": .5}
        js.append(fro(f"#rb{i}", {"opacity": 0, "x": 60}, {"opacity": 1, "x": 0, "duration": .6, "ease": "power2.out"}, r["at"]))
        js.append(tw(f"#rg{i}", lit, r["at"]))
        js.append(tw(f"#rn{i}", {"opacity": 1, "duration": .4}, r["at"]))
        js.append(tw(f"#rb{i}", {"borderColor": "#ff4a2a", "boxShadow": "0 0 44px rgba(255,80,40,.85)", "duration": .5}, r["at"] + .3))
        if r.get("slow"):
            js.append(fro(f"#rt{i}", {"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0% 0 0)", "duration": r["slow"], "ease": "none"}, r["at"] + .3))
        for j, s in enumerate(r.get("subs", [])):
            js.append(fro(f"#rs{i}_{j}", {"opacity": 0, "y": 14}, {"opacity": 1, "y": 0, "duration": .5}, s[1]))
        if r.get("dim_at") is not None:
            js.append(tw(f"#rb{i}", {"borderColor": "#d9a227", "boxShadow": "0 0 24px rgba(255,190,60,.35)", "opacity": .6, "duration": .6}, r["dim_at"]))
    body = f"""
<style>
.rb {{ position: absolute; left: 760px; width: 1020px; height: 196px; padding: 12px 34px; opacity: 0; display: flex; flex-direction: column; justify-content: center; }}
.rt {{ font-size: 40px; font-weight: 800; line-height: 1.2; }}
.rs {{ font-size: 30px; font-weight: 700; color: #ffe1a0; margin-top: 6px; opacity: 0; line-height: 1.2; }}
.rn {{ position: absolute; left: 250px; width: 90px; text-align: center; font-size: 76px; font-weight: 800; opacity: .35; }}
</style>
{h}"""
    return body, "\n".join(js)


# ================================================================ V1: seven pins on a schematic temple plan
def t_plan7(p, S, dur):
    """Schematic top-view temple plan (thin gold lines, not to scale) with seven numbered pins dropping in; the seventh is the brightest.
    p: pins [{n, name, x, y, side, at}], chip"""
    pl = ('<svg width="1920" height="1080" style="position:absolute;left:0;top:0;opacity:0" id="plan"><g fill="none" stroke="#ffd56a" stroke-width="3" stroke-linejoin="round">'
          '<rect x="500" y="150" width="920" height="640" rx="4" stroke-width="5"/><rect x="590" y="235" width="740" height="470" rx="4" opacity=".75"/>'
          '<rect x="860" y="360" width="200" height="220" opacity=".95" stroke-width="4"/><rect x="900" y="400" width="120" height="140" opacity=".8"/>'
          '<rect x="640" y="270" width="150" height="110" opacity=".8" stroke-dasharray="6 6"/><rect x="1180" y="262" width="110" height="80" opacity=".7"/>'
          '<path d="M 1420 410 L 1460 395 L 1460 505 L 1420 490 Z"/><path d="M 905 790 L 890 830 L 1015 830 L 1000 790 Z"/>'
          '<path d="M 905 150 L 890 112 L 1015 112 L 1000 150 Z"/><path d="M 500 410 L 460 395 L 460 505 L 500 490 Z" opacity=".7"/>'
          '</g></svg>')
    h, js = "", []
    for i, q in enumerate(p["pins"]):
        side = q.get("side", "r")
        lab = (f'<div class="pl" id="pl{i}" style="top:{q["y"] - 24}px;' + (f'left:{q["x"] + 36}px' if side == "r" else f'left:{q["x"] - 36 - 440}px;text-align:right') + f'">{e(q["name"])}</div>')
        if side == "c":
            lab = f'<div class="pl" id="pl{i}" style="top:{q["y"] + 40}px;left:{q["x"] - 220}px;width:440px;text-align:center">{e(q["name"])}</div>'
        cls = "pin big" if q["n"] == 7 else "pin"
        h += f'<div class="{cls}" id="pin{i}" style="left:{q["x"]}px;top:{q["y"]}px"><i>{q["n"]}</i></div>' + lab
        js.append(fro(f"#pin{i}", {"opacity": 0, "y": -90, "scale": .6}, {"opacity": 1, "y": 0, "scale": 1, "duration": .55, "ease": "bounce.out"}, q["at"]))
        js.append(fro(f"#pl{i}", {"opacity": 0}, {"opacity": 1, "duration": .5}, q["at"] + .25))
        if q["n"] == 7:
            js.append(tw(f"#pin{i}", {"scale": 1.3, "duration": .5, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, q["at"] + .7))
    js = [fro("#plan", {"opacity": 0}, {"opacity": 1, "duration": .9}, .05), fro("#chip", {"opacity": 0}, {"opacity": .9, "duration": .5}, .6)] + js
    chip = CHIP.format(e(p.get("chip", "கோயில் அமைப்பு – தோராயத் திட்டம்")))
    body = f"""
<style>
.pin {{ position: absolute; width: 0; height: 0; z-index: 6; opacity: 0; }}
.pin i {{ position: absolute; left: -24px; top: -24px; width: 48px; height: 48px; border-radius: 50%; font-style: normal; text-align: center; line-height: 46px; font-size: 30px;
          font-weight: 800; color: #3a1c00; background: radial-gradient(circle at 35% 30%, #fff6c8, #ffd040 60%, #d99a1e); border: 3px solid #fff0c0; box-shadow: 0 0 22px rgba(255,200,70,.85); }}
.pin.big i {{ left: -34px; top: -34px; width: 68px; height: 68px; line-height: 64px; font-size: 42px; background: radial-gradient(circle at 35% 30%, #ffffff, #ffe36a 55%, #ff9a20);
              box-shadow: 0 0 60px rgba(255,220,100,1), 0 0 120px rgba(255,160,40,.8); }}
.pl {{ position: absolute; width: 440px; font-size: 36px; font-weight: 800; color: #fff3d0; text-shadow: 0 3px 10px #000, 0 0 3px #000; line-height: 1.15; opacity: 0; z-index: 6; }}
</style>
{pl}{h}{chip}"""
    return body, "\n".join(js)


# ================================================================ V1: three doors opening onto three dates
def t_doors3(p, S, dur):
    """Three tall gold-outlined doors; each leaf swings open on its own time to reveal a date. p: doors [{date1, date2, label, at}], title"""
    h, js = "", []
    w, gp = 330, 110
    x0 = (1920 - (3 * w + 2 * gp)) // 2
    for i, d in enumerate(p["doors"]):
        x = x0 + i * (w + gp)
        h += (f'<div class="dr" id="dr{i}" style="left:{x}px"><div class="gl" id="gl{i}"><div class="d1 gold">{e(d["date1"])}</div><div class="d2 gold">{e(d["date2"])}</div></div>'
              f'<div class="lf" id="lfl{i}" style="left:0"></div><div class="lf" id="lfr{i}" style="right:0"></div></div>'
              f'<div class="dl" id="dl{i}" style="left:{x - 30}px;width:{w + 60}px">{e(d["label"])}</div>')
        js.append(fro(f"#dr{i}", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0, "duration": .6, "ease": "power2.out"}, p.get("show_at", .3) + i * .15))
        js.append(tw(f"#lfl{i}", {"scaleX": 0, "duration": 1.0, "ease": "power2.inOut"}, d["at"]))
        js.append(tw(f"#lfr{i}", {"scaleX": 0, "duration": 1.0, "ease": "power2.inOut"}, d["at"]))
        js.append(fro(f"#gl{i}", {"opacity": 0}, {"opacity": 1, "duration": .8}, d["at"] + .1))
        js.append(appear(f"#dl{i}", d["at"] + .5, .6, 16))
        js.append(tw(f"#dr{i}", {"boxShadow": "0 0 50px rgba(255,200,80,.9)", "duration": .6}, d["at"] + .2))
    ttl, tjs = title(p, 50, 60, "white")
    body = f"""
<style>
.dr {{ position: absolute; top: 170px; width: {w}px; height: 520px; border: 6px solid #d9a227; border-radius: {w // 2}px {w // 2}px 8px 8px; background: #140800; overflow: hidden;
       box-shadow: 0 0 24px rgba(255,190,60,.35); opacity: 0; }}
.gl {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 55%, rgba(255,190,80,.55), rgba(40,18,0,.9) 75%); display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }}
.d1 {{ font-size: 44px; white-space: nowrap; font-weight: 800; line-height: 1.1; }} .d2 {{ font-size: 96px; font-weight: 800; line-height: 1.1; }}
.lf {{ position: absolute; top: 0; width: 50%; height: 100%; background: repeating-linear-gradient(90deg, #5a3510 0, #5a3510 22px, #46280a 22px, #46280a 26px); border: 3px solid #d9a227; box-sizing: border-box; }}
#lfl0, #lfl1, #lfl2 {{ transform-origin: left center; }} #lfr0, #lfr1, #lfr2 {{ transform-origin: right center; }}
.dl {{ position: absolute; top: 720px; text-align: center; font-size: 44px; font-weight: 800; color: #fff3d0; opacity: 0; line-height: 1.2; }}
</style>
{ttl}{h}"""
    return body, "\n".join([tjs] + js)


# ================================================================ V1: four questions, each turns to its answer
def t_fourq(p, S, dur):
    """Four gold question marks; each flips to a short Tamil answer label; the last stays dashed. p: items [{q, a, q_at, a_at, dashed}]"""
    it = p["items"]
    w, gp = 400, 36
    x0 = (1920 - (4 * w + 3 * gp)) // 2
    h, js = "", []
    for i, d in enumerate(it):
        x = x0 + i * (w + gp)
        dash = "border-style:dashed;" if d.get("dashed") else ""
        h += (f'<div class="qc box" id="qc{i}" style="left:{x}px;{dash}"><div class="qq gold" id="qq{i}">?</div><div class="qs" id="qs{i}">{e(d["q"])}</div>'
              f'<div class="qa" id="qa{i}">{e(d["a"])}</div></div>')
        js.append(fro(f"#qc{i}", {"opacity": 0, "y": 40, "scale": .85}, {"opacity": 1, "y": 0, "scale": 1, "duration": .45, "ease": "back.out(1.6)"}, d["q_at"]))
        js.append(tw(f"#qq{i}, #qs{i}", {"opacity": 0, "scale": .6, "duration": .3}, d["a_at"]))
        js.append(fro(f"#qa{i}", {"opacity": 0, "scale": .7}, {"opacity": 1, "scale": 1, "duration": .45, "ease": "back.out(1.7)"}, d["a_at"] + .2))
        js.append(tw(f"#qc{i}", {"borderColor": "#ff4a2a", "boxShadow": "0 0 44px rgba(255,80,40,.85)", "duration": .4}, d["a_at"] + .2))
    ttl, tjs = title(p, 80, 62, "white")
    body = f"""
<style>
.qc {{ position: absolute; top: 250px; width: {w}px; height: 440px; opacity: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
.qq {{ font-size: 210px; font-weight: 800; line-height: 1; position: absolute; top: 60px; }}
.qs {{ position: absolute; bottom: 60px; font-size: 40px; font-weight: 700; color: #ffe1a0; text-align: center; padding: 0 16px; line-height: 1.2; }}
.qa {{ position: absolute; font-size: 54px; font-weight: 800; text-align: center; padding: 0 16px; line-height: 1.2; color: #fff6e0; opacity: 0; }}
</style>
{ttl}{h}"""
    return body, "\n".join([tjs] + js)


ASC_TEMPLATES = {"asc_amap": t_amap, "asc_icons5": t_icons5, "asc_letters6": t_letters6, "asc_crossing": t_crossing, "asc_twocards": t_twocards,
                 "asc_pairs": t_pairs, "asc_stairs365": t_stairs365, "asc_board": t_board, "asc_bars6": t_bars6, "asc_tworead": t_tworead,
                 "asc_flamecount": t_flamecount, "asc_splitcard": t_splitcard, "asc_timeline3": t_timeline3, "asc_bars3": t_bars3,
                 "asc_ladder": t_ladder, "asc_plan7": t_plan7, "asc_doors3": t_doors3, "asc_fourq": t_fourq}
