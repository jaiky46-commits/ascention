"""Templates for the Kakabhushundi video (slug kakabhushundi-crow-sage). Same contract as tools/hf_inserts.py templates:
f(p, S, dur) -> (body_html, js). Every time in p is already seconds on the clip clock (resolved from timing_ledger.json
word timings by hf_inserts.kb_resolve). All content stays above y=860 (burned captions)."""
import html, math, random

W, H = 1920, 1080


def e(t):
    return html.escape(t, quote=False)


def _tag(p):
    return f'<div class="tag" id="tg">{e(p["tag"])}</div>' if p.get("tag") else ""


def _tag_js(p):
    return 'tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.6, ease:"sine.out"}, .6);' if p.get("tag") else ""


ICONS = {
    "book": '<svg viewBox="0 0 120 120" width="150" height="150"><path d="M12 28 Q40 18 60 30 Q80 18 108 28 V96 Q80 86 60 98 Q40 86 12 96 Z" fill="none" stroke="#ffd56a" stroke-width="6" stroke-linejoin="round"/><path d="M60 30 V98" stroke="#ffd56a" stroke-width="5"/><path d="M24 48 H48 M24 62 H48 M72 48 H96 M72 62 H96" stroke="#ffd56a" stroke-width="4" stroke-linecap="round"/></svg>',
    "yoga": '<svg viewBox="0 0 120 120" width="150" height="150"><circle cx="60" cy="30" r="14" fill="none" stroke="#ffd56a" stroke-width="6"/><path d="M60 46 V74 M30 96 Q60 70 90 96 M36 66 Q60 84 84 66" fill="none" stroke="#ffd56a" stroke-width="6" stroke-linecap="round"/><circle cx="60" cy="60" r="52" fill="none" stroke="#2fd0c4" stroke-width="3" stroke-dasharray="4 8"/></svg>',
    "leaf": '<svg viewBox="0 0 120 120" width="150" height="150"><rect x="8" y="38" width="104" height="44" rx="8" fill="none" stroke="#ffd56a" stroke-width="6"/><path d="M22 52 H98 M22 62 H98 M22 72 H80" stroke="#ffd56a" stroke-width="4" stroke-linecap="round"/><circle cx="20" cy="60" r="4" fill="#2fd0c4"/><path d="M60 38 V20" stroke="#ffd56a" stroke-width="4"/></svg>',
}


def t_kb_questions(p, S, dur):
    """Question card with three source icons converging on the crow."""
    cards = p["cards"]            # [(label, icon, at)]
    xs = [130, 730, 1330]
    h = []
    for i, (lab, ic, at) in enumerate(cards):
        h.append(f'<div class="cd box" id="cd{i}" style="left:{xs[i]}px"><div class="ic">{ICONS[ic]}</div><div class="lb gold">{e(lab)}</div></div>')
    lines = "".join(f'<div class="ln" id="ln{i}" style="left:{xs[i] + 229}px"></div>' for i in range(3))
    body = f"""
<style>
#title {{ top: 70px; font-size: 100px; font-weight: 800; opacity: 0; }}
.cd {{ position: absolute; top: 250px; width: 460px; height: 340px; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }}
.ic {{ height: 160px; filter: drop-shadow(0 0 14px rgba(255,200,80,.6)); }}
.lb {{ font-size: 50px; font-weight: 800; margin-top: 14px; text-align: center; line-height: 1.2; }}
.ln {{ position: absolute; top: 592px; width: 3px; height: 130px; background: linear-gradient(180deg, rgba(255,214,120,.9), rgba(255,214,120,.2)); transform-origin: top; opacity: 0; }}
#crow {{ position: absolute; left: 610px; top: 730px; width: 700px; height: 110px; border-radius: 55px; display: flex; align-items: center; justify-content: center;
         font-size: 60px; font-weight: 800; opacity: 0; }}
</style>
<div id="title" class="c gold">{e(p['title'])}</div>
{''.join(h)}{lines}
<div id="crow" class="box">{e(p['crow'])}</div>"""
    js = [f'tl.fromTo("#title", {{opacity:0, y:-30, scale:.96}}, {{opacity:1, y:0, scale:1, duration:.9, ease:"power2.out"}}, .3);']
    for i, (_, _, at) in enumerate(cards):
        js.append(f'tl.fromTo("#cd{i}", {{opacity:0, y:50, scale:.92}}, {{opacity:1, y:0, scale:1, duration:.8, ease:"power2.out"}}, {at:.2f});')
        js.append(f'tl.to("#cd{i}", {{borderColor:"#ffcf5a", boxShadow:"0 0 44px rgba(255,200,80,.85)", duration:.6, ease:"sine.inOut"}}, {at + .5:.2f});')
    t = p["crow_at"]
    js.append(f'tl.fromTo("#crow", {{opacity:0, scale:.85}}, {{opacity:1, scale:1, duration:.8, ease:"power2.out"}}, {t:.2f});')
    for i in range(3):
        ang = [-9.5, 0, 9.5][i]
        js.append(f'tl.fromTo("#ln{i}", {{opacity:0, scaleY:0, rotation:{ang}}}, {{opacity:1, scaleY:1, rotation:{ang}, duration:.9, ease:"power2.out"}}, {t + .2 + i * .15:.2f});')
    return body, "\n".join(js)


def t_kb_chain(p, S, dur):
    """A row of story steps linked by arrows; each step lights on its spoken word and the previous one dims."""
    nodes = p["nodes"]            # [(title, detail, at)]
    n = len(nodes)
    gap = 80 if n <= 4 else 64
    bw = (1800 - (n - 1) * gap) // n
    x0 = (W - (n * bw + (n - 1) * gap)) // 2
    fs = p.get("fs", 56 if n <= 4 else 44)
    h = []
    for i, (a, b, _) in enumerate(nodes):
        left = x0 + i * (bw + gap)
        h.append(f'<div class="nd box" id="n{i}" style="left:{left}px;width:{bw}px"><div class="no">{i + 1}</div>'
                 f'<div class="t1 gold">{e(a)}</div>' + (f'<div class="t2">{e(b)}</div>' if b else '') + '</div>')
        if i:
            h.append(f'<div class="ar" id="a{i}" style="left:{left - gap + 8}px;width:{gap - 16}px"><i></i></div>')
    body = f"""
<style>
#title {{ top: 90px; font-size: 84px; font-weight: 800; opacity: 0; }}
.nd {{ position: absolute; top: 310px; height: 360px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; opacity: 0; padding: 0 14px; box-sizing: border-box; }}
.no {{ position: absolute; top: -30px; left: 50%; margin-left: -28px; width: 56px; height: 56px; line-height: 56px; border-radius: 50%; background: #d9a227; color: #1c0d03; font-size: 34px; font-weight: 800; }}
.t1 {{ font-size: {fs}px; font-weight: 800; line-height: 1.25; }}
.t2 {{ font-size: {int(fs * .8)}px; font-weight: 700; color: #fff3d0; margin-top: 16px; line-height: 1.3; }}
.ar {{ position: absolute; top: 478px; height: 8px; opacity: 0; transform-origin: left center; }}
.ar i {{ display: block; width: 100%; height: 6px; background: #ffd56a; border-radius: 3px; box-shadow: 0 0 12px rgba(255,200,80,.8); }}
.ar i::after {{ content: ""; position: absolute; right: -4px; top: -11px; border-left: 22px solid #ffd56a; border-top: 14px solid transparent; border-bottom: 14px solid transparent; }}
#sub {{ top: 760px; font-size: 50px; font-weight: 700; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
{''.join(h)}
<div id="sub" class="c gold">{e(p.get('sub', ''))}</div>
{_tag(p)}"""
    js = ['tl.fromTo("#title", {opacity:0, y:-24}, {opacity:1, y:0, duration:.7, ease:"power2.out"}, .2);', _tag_js(p)]
    for i, (_, _, at) in enumerate(nodes):
        js.append(f'tl.fromTo("#n{i}", {{opacity:0, y:50, scale:.94}}, {{opacity:1, y:0, scale:1, duration:.7, ease:"power2.out"}}, {at:.2f});')
        js.append(f'tl.to("#n{i}", {{borderColor:"#ff4a2a", boxShadow:"0 0 44px rgba(255,80,40,.85)", duration:.5, ease:"sine.inOut"}}, {at + .4:.2f});')
        if i:
            js.append(f'tl.fromTo("#a{i}", {{opacity:1, scaleX:0}}, {{opacity:1, scaleX:1, duration:.5, ease:"power2.out"}}, {at - .35:.2f});')
            js.append(f'tl.to("#n{i - 1}", {{borderColor:"#d9a227", boxShadow:"0 0 24px rgba(255,190,60,.35)", opacity:.62, duration:.6, ease:"sine.inOut"}}, {at + .4:.2f});')
    if p.get("sub"):
        js.append(f'tl.fromTo("#sub", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.7, ease:"power2.out"}}, {p["sub_at"]:.2f});')
    js.append(f'tl.to(".nd", {{opacity:1, borderColor:"#ffcf5a", boxShadow:"0 0 40px rgba(255,200,80,.9)", duration:.8, ease:"sine.inOut"}}, {dur - 1.6:.2f});')
    return body, "\n".join(js)


def t_kb_paths(p, S, dur):
    """Two paths up a hill that meet at one summit."""
    sx, sy = 960, 330
    body = f"""
<style>
#title {{ top: 40px; font-size: 70px; font-weight: 800; opacity: 0; }}
svg#hill {{ position: absolute; left: 0; top: 0; }}
.pl {{ position: absolute; width: 640px; text-align: center; font-size: 50px; font-weight: 800; line-height: 1.25; opacity: 0; }}
#sumt {{ position: absolute; left: 760px; width: 400px; top: 175px; text-align: center; font-size: 72px; font-weight: 800; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
<svg id="hill" width="1920" height="1080" viewBox="0 0 1920 1080">
  <defs><radialGradient id="sgr"><stop offset="0" stop-color="#fff6c8" stop-opacity="1"/><stop offset="1" stop-color="#ffb030" stop-opacity="0"/></radialGradient></defs>
  <path d="M 120 760 L 960 330 L 1800 760" fill="none" stroke="rgba(47,208,196,.18)" stroke-width="2" stroke-dasharray="6 10"/>
  <path id="pa" d="M 330 690 C 360 480 640 430 {sx} {sy + 30}" fill="none" stroke="#2fd0c4" stroke-width="16" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
  <path id="pb" d="M 1590 690 C 1560 480 1280 430 {sx} {sy + 30}" fill="none" stroke="#ffd56a" stroke-width="16" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
  <circle id="sg" cx="{sx}" cy="{sy + 10}" r="120" fill="url(#sgr)" opacity="0"/>
  <circle id="sd" cx="{sx}" cy="{sy + 10}" r="26" fill="#fff6c8" opacity="0"/>
  <circle id="da" cx="330" cy="690" r="16" fill="#2fd0c4" opacity="0"/>
  <circle id="db" cx="1590" cy="690" r="16" fill="#ffd56a" opacity="0"/>
</svg>
<div class="pl" id="la" style="left:10px;top:715px;color:#7fe8dc;text-shadow:0 4px 14px #000">{e(p['left'][0])}<br>{e(p['left'][1])}</div>
<div class="pl" id="lb" style="left:1270px;top:715px;color:#ffd56a;text-shadow:0 4px 14px #000">{e(p['right'][0])}<br>{e(p['right'][1])}</div>
<div id="sumt" class="gold">{e(p['summit'])}</div>
{_tag(p)}"""
    a, b, s = p["left_at"], p["right_at"], p["summit_at"]
    js = ['tl.fromTo("#title", {opacity:0, y:-24}, {opacity:1, y:0, duration:.7, ease:"power2.out"}, .2);', _tag_js(p),
          f'tl.fromTo("#da", {{opacity:0, scale:.2, svgOrigin:"330 690"}}, {{opacity:1, scale:1, duration:.4}}, {a:.2f});',
          f'tl.fromTo("#la", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.7, ease:"power2.out"}}, {a:.2f});',
          f'tl.to("#pa", {{strokeDashoffset:0, duration:{max(2.5, s - a - .2):.2f}, ease:"sine.inOut"}}, {a + .3:.2f});',
          f'tl.fromTo("#db", {{opacity:0, scale:.2, svgOrigin:"1590 690"}}, {{opacity:1, scale:1, duration:.4}}, {b:.2f});',
          f'tl.fromTo("#lb", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.7, ease:"power2.out"}}, {b:.2f});',
          f'tl.to("#pb", {{strokeDashoffset:0, duration:{max(2.5, s - b - .2):.2f}, ease:"sine.inOut"}}, {b + .3:.2f});',
          f'tl.fromTo("#sd", {{opacity:0, scale:.2, svgOrigin:"{sx} {sy + 10}"}}, {{opacity:1, scale:1, duration:.8, ease:"back.out(1.7)"}}, {s:.2f});',
          f'tl.fromTo("#sg", {{opacity:0, scale:.4, svgOrigin:"{sx} {sy + 10}"}}, {{opacity:1, scale:1.3, duration:1.6, ease:"sine.out"}}, {s:.2f});',
          f'tl.fromTo("#sumt", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.8, ease:"power2.out"}}, {s + .3:.2f});']
    return body, "\n".join(js)


def t_kb_cosmos(p, S, dur):
    """Abstract: a glowing aperture opens and we fall into it - concentric rings and countless small worlds. No face."""
    rnd = random.Random(11)
    stars = []
    for i in range(150):
        r = (rnd.random() ** .6) * 760
        a = rnd.random() * 6.2832
        x, y = 960 + r * math.cos(a), 430 + r * math.sin(a) * .8
        sz = rnd.choice([3, 4, 5, 7, 10])
        col = rnd.choice(["#fff6c8", "#ffd56a", "#7fe8dc", "#ff9a5a", "#ffffff"])
        stars.append(f'<i class="st" id="s{i}" style="left:{x:.0f}px;top:{y:.0f}px;width:{sz}px;height:{sz}px;background:{col};box-shadow:0 0 {sz * 3}px {col}"></i>')
    rings = "".join(f'<b class="rg" id="r{i}"></b>' for i in range(8))
    t0 = p["open_at"]
    body = f"""
<style>
#cos {{ position: absolute; inset: 0; clip-path: ellipse(0px 0px at 960px 430px); background: radial-gradient(ellipse at 50% 40%, #0d4a55 0%, #05222a 50%, #010a0d 100%); }}
#grp {{ position: absolute; inset: 0; transform-origin: 960px 430px; }}
.st {{ position: absolute; border-radius: 50%; opacity: 0; }}
.rg {{ position: absolute; left: 960px; top: 430px; width: 400px; height: 330px; margin: -165px 0 0 -200px; border-radius: 50%; border: 5px solid rgba(255,214,120,.8);
       box-shadow: 0 0 30px rgba(255,190,60,.55), inset 0 0 30px rgba(47,208,196,.45); opacity: 0; }}
#rim {{ position: absolute; left: 960px; top: 430px; width: 0; height: 0; border-radius: 50%; border: 8px solid #ffd56a; transform: translate(-50%,-50%);
        box-shadow: 0 0 60px rgba(255,200,80,.95), inset 0 0 50px rgba(255,200,80,.6); opacity: 0; }}
#band {{ position: absolute; left: 0; right: 0; top: 560px; height: 300px; background: linear-gradient(180deg, rgba(0,0,0,0), rgba(0,0,0,.6) 40%, rgba(0,0,0,.6) 80%, rgba(0,0,0,0)); opacity: 0; }}
#big {{ top: 580px; font-size: 104px; font-weight: 800; opacity: 0; }}
.sm {{ position: absolute; top: 740px; width: 760px; text-align: center; font-size: 46px; font-weight: 800; opacity: 0; }}
</style>
<div id="cos"><div id="grp">{rings}{''.join(stars)}</div></div>
<div id="rim"></div>
<div id="band"></div>
<div id="big" class="c gold">{e(p['big'])}</div>
<div class="sm white" id="m1" style="left:120px">{e(p['small'][0])}</div>
<div class="sm white" id="m2" style="left:1040px">{e(p['small'][1])}</div>
{_tag(p)}"""
    js = [_tag_js(p),
          f'tl.set("#rim", {{opacity:1}}, {t0:.2f});',
          f'tl.fromTo("#cos", {{clipPath:"ellipse(0px 0px at 960px 430px)"}}, {{clipPath:"ellipse(150px 84px at 960px 430px)", duration:1.2, ease:"power2.out"}}, {t0:.2f});',
          f'tl.fromTo("#rim", {{width:0, height:0}}, {{width:300, height:168, duration:1.2, ease:"power2.out"}}, {t0:.2f});',
          f'tl.to("#cos", {{clipPath:"ellipse(1500px 1000px at 960px 430px)", duration:{p["fall"]:.2f}, ease:"power2.in"}}, {t0 + 1.4:.2f});',
          f'tl.to("#rim", {{width:3000, height:1680, opacity:0, duration:{p["fall"]:.2f}, ease:"power2.in"}}, {t0 + 1.4:.2f});',
          f'tl.fromTo("#grp", {{scale:.55, rotation:0}}, {{scale:1.9, rotation:14, duration:{dur - t0:.2f}, ease:"power1.inOut"}}, {t0:.2f});']
    for i in range(8):
        js.append(f'for (let k=0;k<4;k++) {{ const t = {t0 + .6 + i * .45:.2f} + k*3.7;'
                  f' tl.fromTo("#r{i}", {{scale:.15, opacity:0}}, {{scale:4.2, duration:3.6, ease:"power1.in"}}, t);'
                  f' tl.to("#r{i}", {{opacity:.85, duration:1.2, ease:"sine.out"}}, t);'
                  f' tl.to("#r{i}", {{opacity:0, duration:1.6, ease:"sine.in"}}, t + 2.0); }}')
    js.append(f'for (let i=0;i<150;i++) tl.fromTo("#s"+i, {{opacity:0, scale:.2}}, {{opacity:.55 + (i%5)*.1, scale:1, duration:.9, ease:"sine.out"}}, {t0 + 1.0:.2f} + (i%30)*.07 + {p["fall"] * .25:.2f});')
    js += [f'tl.fromTo("#band", {{opacity:0}}, {{opacity:1, duration:.8}}, {p["big_at"] - .2:.2f});',
           f'tl.fromTo("#big", {{opacity:0, y:24, scale:.94}}, {{opacity:1, y:0, scale:1, duration:.9, ease:"power2.out"}}, {p["big_at"]:.2f});',
           f'tl.fromTo("#m1", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.7, ease:"power2.out"}}, {p["small_at"][0]:.2f});',
           f'tl.fromTo("#m2", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.7, ease:"power2.out"}}, {p["small_at"][1]:.2f});']
    return body, "\n".join(js)


def t_kb_breath(p, S, dur):
    """Breath -> mind -> desire -> fear -> death. Each step fades and shrinks as the next one calms. Ends on the final word."""
    steps = p["steps"]            # [(label, at)]
    n = len(steps)
    gap = 70
    d = 250
    x0 = (W - (n * d + (n - 1) * gap)) // 2
    h = []
    for i, (lab, _) in enumerate(steps):
        left = x0 + i * (d + gap)
        h.append(f'<div class="cr" id="c{i}" style="left:{left}px"><span>{e(lab)}</span></div>')
        if i:
            h.append(f'<div class="ar" id="a{i}" style="left:{left - gap + 6}px;width:{gap - 12}px"><i></i></div>')
    body = f"""
<style>
#title {{ top: 90px; font-size: 80px; font-weight: 800; opacity: 0; }}
.cr {{ position: absolute; top: 300px; width: {d}px; height: {d}px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
       border: 6px solid #d9a227; background: radial-gradient(circle, rgba(60,150,150,.55), rgba(10,40,48,.9)); box-shadow: 0 0 30px rgba(255,190,60,.4); opacity: 0; }}
.cr span {{ font-size: 56px; font-weight: 800; color: #fff3d0; }}
.ar {{ position: absolute; top: 420px; height: 8px; opacity: 0; transform-origin: left center; }}
.ar i {{ display: block; width: 100%; height: 6px; background: #ffd56a; border-radius: 3px; }}
.ar i::after {{ content: ""; position: absolute; right: -4px; top: -9px; border-left: 20px solid #ffd56a; border-top: 12px solid transparent; border-bottom: 12px solid transparent; }}
#halo {{ position: absolute; left: 560px; top: 520px; width: 800px; height: 400px; border-radius: 50%; background: radial-gradient(circle, rgba(255,200,80,.5), rgba(255,200,80,0) 70%); opacity: 0; }}
#jm {{ top: 590px; font-size: 150px; font-weight: 800; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
{''.join(h)}
<div id="halo"></div>
<div id="jm" class="c gold">{e(p['final'])}</div>
{_tag(p)}"""
    js = ['tl.fromTo("#title", {opacity:0, y:-24}, {opacity:1, y:0, duration:.7, ease:"power2.out"}, .2);', _tag_js(p)]
    for i, (_, at) in enumerate(steps):
        js.append(f'tl.fromTo("#c{i}", {{opacity:0, scale:.7}}, {{opacity:1, scale:1, duration:.7, ease:"back.out(1.6)"}}, {at:.2f});')
        if i:
            js.append(f'tl.fromTo("#a{i}", {{opacity:1, scaleX:0}}, {{opacity:1, scaleX:1, duration:.5, ease:"power2.out"}}, {at - .4:.2f});')
            js.append(f'tl.to("#c{i - 1}", {{opacity:.28, scale:.86, borderColor:"#2fd0c4", boxShadow:"0 0 0 rgba(0,0,0,0)", duration:1.2, ease:"sine.inOut"}}, {at:.2f});')
            js.append(f'tl.to("#a{i}", {{opacity:.25, duration:1.0, ease:"sine.inOut"}}, {at + .6:.2f});')
    t = p["final_at"]
    js += [f'tl.to("#c{n - 1}", {{opacity:.22, scale:.84, borderColor:"#2fd0c4", duration:1.2, ease:"sine.inOut"}}, {t - .4:.2f});',
           f'tl.fromTo("#halo", {{opacity:0, scale:.6}}, {{opacity:1, scale:1.2, duration:2.0, ease:"sine.out"}}, {t:.2f});',
           f'tl.fromTo("#jm", {{opacity:0, scale:.7}}, {{opacity:1, scale:1, duration:1.0, ease:"back.out(1.5)"}}, {t:.2f});']
    return body, "\n".join(js)


TN = [(120, 30), (300, 0), (360, 70), (450, 150), (470, 260), (430, 370), (350, 470), (280, 570), (240, 640), (200, 560), (120, 470),
      (60, 380), (10, 290), (30, 200), (90, 130)]
TN_DOTS = [(170, 100), (240, 60), (300, 110), (350, 170), (240, 140), (180, 200), (300, 230), (380, 250), (250, 300),
           (150, 290), (330, 340), (260, 400), (180, 380), (240, 470), (300, 420), (210, 540), (110, 220)]


def t_kb_places(p, S, dur):
    """Stylised outline (not a map) with named pins and a counter of 'more than seventeen'."""
    ox, oy = 150, 190
    poly = " ".join(f"{ox + x},{oy + y}" for x, y in TN)
    pins = p["pins"]              # [(name, x, y, at)]
    rows_y = [230, 340, 450, 560]
    pin_h, lead, lab = [], [], []
    for i, pn_ in enumerate(pins):
        nm, x, y, at = pn_[:4]
        row = pn_[4] if len(pn_) > 4 else i
        px, py = ox + x, oy + y
        pin_h.append(f'<circle class="pin" id="p{i}" cx="{px}" cy="{py}" r="13" fill="#ff4a2a" stroke="#fff6c8" stroke-width="3" opacity="0"/>')
        ry = rows_y[row] + 40
        lead.append(f'<path class="lead" id="ld{i}" d="M {px + 10} {py} L 760 {ry}" fill="none" stroke="rgba(255,214,120,.65)" stroke-width="3" opacity="0"/>')
        lab.append(f'<div class="pn box" id="pn{i}" style="top:{rows_y[row]}px">{e(nm)}</div>')
    dots = "".join(f'<circle class="dt" id="dt{i}" cx="{ox + x}" cy="{oy + y}" r="7" fill="#2fd0c4" opacity="0"/>' for i, (x, y) in enumerate(TN_DOTS))
    n = p["n"]
    nums = "".join(f'<b id="k{i - 1}">{i}</b>' for i in range(1, n + 1))
    body = f"""
<style>
#title {{ top: 50px; font-size: 76px; font-weight: 800; opacity: 0; }}
svg#tn {{ position: absolute; left: 0; top: 0; }}
.pn {{ position: absolute; left: 760px; width: 470px; height: 80px; line-height: 80px; text-align: center; font-size: 42px; font-weight: 800; opacity: 0; }}
#num {{ position: absolute; left: 1290px; width: 560px; top: 210px; height: 260px; text-align: center; }}
#num b {{ position: absolute; left: 0; right: 0; font-size: 230px; line-height: 260px; font-weight: 800; color: #ff3b2f; -webkit-text-stroke: 3px #fff2c0;
          text-shadow: 0 0 34px rgba(255,80,30,.9); opacity: 0; }}
#unit {{ position: absolute; left: 1290px; width: 560px; top: 480px; text-align: center; font-size: 60px; font-weight: 800; opacity: 0; }}
#more {{ position: absolute; left: 1230px; width: 680px; top: 575px; text-align: center; white-space: nowrap; font-size: 46px; font-weight: 800; opacity: 0; }}
#src {{ position: absolute; left: 1360px; width: 420px; top: 680px; height: 80px; line-height: 80px; text-align: center; font-size: 46px; font-weight: 800; opacity: 0; }}
#note {{ position: absolute; left: 150px; top: 830px; font-size: 28px; color: #ffe6a8; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
<svg id="tn" width="1920" height="1080" viewBox="0 0 1920 1080">
  <polygon id="poly" points="{poly}" fill="rgba(47,208,196,.12)" stroke="#ffd56a" stroke-width="5" stroke-linejoin="round" opacity="0"/>
  {dots}{''.join(lead)}{''.join(pin_h)}
</svg>
{''.join(lab)}
<div id="num">{nums}</div>
<div id="unit" class="gold">{e(p['unit'])}</div>
<div id="more" class="white">{e(p['more'])}</div>
<div id="src" class="box">{e(p['src'])}</div>
<div id="note">{e(p.get('note', 'வரைபடம் அல்ல — விளக்கப் படம்'))}</div>"""
    js = ['tl.fromTo("#title", {opacity:0, y:-24}, {opacity:1, y:0, duration:.7, ease:"power2.out"}, .2);',
          'tl.fromTo("#poly", {opacity:0}, {opacity:1, duration:1.0, ease:"sine.out"}, .3);',
          'tl.fromTo("#note", {opacity:0}, {opacity:.75, duration:.8}, .8);']
    for i, at in enumerate(q[3] for q in pins):
        js.append(f'tl.fromTo("#p{i}", {{opacity:0, scale:.1, transformOrigin:"center"}}, {{opacity:1, scale:1, duration:.5, ease:"back.out(2.2)"}}, {at:.2f});')
        js.append(f'tl.fromTo("#ld{i}", {{opacity:0}}, {{opacity:1, duration:.5, ease:"sine.out"}}, {at + .15:.2f});')
        js.append(f'tl.fromTo("#pn{i}", {{opacity:0, x:50}}, {{opacity:1, x:0, duration:.6, ease:"power2.out"}}, {at + .15:.2f});')
    t, span = p["count_at"], p.get("span", 2.2)
    nd = len(TN_DOTS)
    js.append(f'for (let i=0;i<{nd};i++) tl.fromTo("#dt"+i, {{opacity:0, scale:.1, transformOrigin:"center"}}, {{opacity:.9, scale:1, duration:.4, ease:"back.out(2)"}}, {t:.2f} + {span}*i/{nd});')
    js.append(f"""for (let i=0;i<{n};i++) {{
  const t = {t:.2f} + {span}*i/{n};
  tl.set("#k"+i, {{opacity:1}}, t); if (i<{n - 1}) tl.set("#k"+i, {{opacity:0}}, {t:.2f} + {span}*(i+1)/{n});
}}""")
    js += [f'tl.fromTo("#num", {{scale:1}}, {{scale:1.1, duration:.2, yoyo:true, repeat:1, ease:"sine.inOut"}}, {t + span:.2f});',
           f'tl.fromTo("#unit", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6, ease:"power2.out"}}, {t + .3:.2f});',
           f'tl.fromTo("#more", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6, ease:"power2.out"}}, {t + span + .3:.2f});',
           f'tl.fromTo("#src", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6, ease:"power2.out"}}, {t + span + .9:.2f});']
    return body, "\n".join(js)


def t_kb_tradition(p, S, dur):
    """Two columns: textual evidence vs devotional tradition, and the honest note."""
    cols = p["cols"]              # [(heading, [(line, at)])]
    h = []
    for c, (hd, items) in enumerate(cols):
        its = "".join(f'<div class="it" id="i{c}_{j}"><u></u><span>{e(t)}</span></div>' for j, (t, _) in enumerate(items))
        h.append(f'<div class="col box" id="col{c}" style="left:{110 + c * 870}px"><div class="hd gold">{e(hd)}</div>{its}</div>')
    body = f"""
<style>
#title {{ top: 60px; font-size: 70px; font-weight: 800; opacity: 0; }}
.col {{ position: absolute; top: 200px; width: 830px; height: 400px; opacity: 0; box-sizing: border-box; padding: 26px 40px; }}
.hd {{ font-size: 70px; font-weight: 800; text-align: center; margin-bottom: 26px; }}
.it {{ display: flex; align-items: center; font-size: 46px; font-weight: 700; color: #fff3d0; margin: 16px 0; opacity: 0; }}
.it u {{ width: 18px; height: 18px; border-radius: 50%; background: #ffd56a; box-shadow: 0 0 12px #ffd56a; margin-right: 24px; flex: none; }}
#note {{ position: absolute; left: 160px; right: 160px; top: 660px; height: 120px; line-height: 120px; text-align: center; font-size: 62px; font-weight: 800; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
{''.join(h)}
<div id="note" class="box hot">{e(p['note'])}</div>"""
    js = ['tl.fromTo("#title", {opacity:0, y:-24}, {opacity:1, y:0, duration:.7, ease:"power2.out"}, .2);']
    for c, (_, items) in enumerate(cols):
        t0 = p["cols_at"][c] if "cols_at" in p else max(.4, min(a for _, a in items) - .5)
        js.append(f'tl.fromTo("#col{c}", {{opacity:0, y:50}}, {{opacity:1, y:0, duration:.7, ease:"power2.out"}}, {t0:.2f});')
        for j, (_, at) in enumerate(items):
            js.append(f'tl.fromTo("#i{c}_{j}", {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:.6, ease:"power2.out"}}, {at:.2f});')
    t = p["note_at"]
    js += [f'tl.fromTo("#note", {{opacity:0, scale:.94}}, {{opacity:1, scale:1, duration:.8, ease:"power2.out"}}, {t:.2f});']
    return body, "\n".join(js)


def t_kb_lessons(p, S, dur):
    """Three lessons, each appearing in turn; earlier ones settle back."""
    L = p["lessons"]              # [(word, title, sub, at)]
    h = []
    for i, (w, t, s, _) in enumerate(L):
        h.append(f'<div class="ls box" id="l{i}" style="top:{150 + i * 235}px"><div class="nb">{e(w)}</div>'
                 f'<div class="tx"><div class="t1 gold">{e(t)}</div><div class="t2">{e(s)}</div></div></div>')
    body = f"""
<style>
.ls {{ position: absolute; left: 170px; right: 170px; height: 200px; display: flex; align-items: center; opacity: 0; box-sizing: border-box; padding: 0 44px; }}
.nb {{ width: 270px; font-size: 46px; font-weight: 800; color: #7fe8dc; text-align: center; flex: none; }}
.tx {{ flex: 1; padding-left: 40px; border-left: 4px solid rgba(255,214,120,.6); }}
.t1 {{ font-size: 80px; font-weight: 800; line-height: 1.15; }}
.t2 {{ font-size: 44px; font-weight: 700; color: #fff3d0; margin-top: 6px; }}
</style>
{''.join(h)}
{_tag(p)}"""
    js = [_tag_js(p)]
    for i, (_, _, _, at) in enumerate(L):
        js.append(f'tl.fromTo("#l{i}", {{opacity:0, x:-90}}, {{opacity:1, x:0, duration:.8, ease:"power2.out"}}, {at:.2f});')
        js.append(f'tl.to("#l{i}", {{borderColor:"#ff4a2a", boxShadow:"0 0 44px rgba(255,80,40,.85)", duration:.6, ease:"sine.inOut"}}, {at + .5:.2f});')
        if i:
            js.append(f'tl.to("#l{i - 1}", {{borderColor:"#d9a227", boxShadow:"0 0 24px rgba(255,190,60,.35)", opacity:.6, duration:.7, ease:"sine.inOut"}}, {at + .5:.2f});')
    js.append(f'tl.to(".ls", {{opacity:1, borderColor:"#ffcf5a", boxShadow:"0 0 40px rgba(255,200,80,.9)", duration:.9, ease:"sine.inOut"}}, {dur - 1.8:.2f});')
    return body, "\n".join(js)


def t_kb_closing(p, S, dur):
    """The closing line over a slow golden glow."""
    L = p["lines"]                # [(text, at)]
    h = "".join(f'<div class="cl c gold" id="x{i}" style="top:{300 + i * 150}px">{e(t)}</div>' for i, (t, _) in enumerate(L))
    body = f"""
<style>
#sun {{ position: absolute; left: 360px; top: 40px; width: 1200px; height: 800px; border-radius: 50%;
        background: radial-gradient(circle, rgba(255,205,90,.6) 0%, rgba(255,160,40,.25) 40%, rgba(255,160,40,0) 70%); opacity: 0; }}
#sun2 {{ position: absolute; left: 610px; top: 190px; width: 700px; height: 500px; border-radius: 50%;
        background: radial-gradient(circle, rgba(255,240,190,.55), rgba(255,240,190,0) 70%); opacity: 0; }}
.cl {{ font-size: 112px; font-weight: 800; opacity: 0; filter: drop-shadow(0 0 26px rgba(255,190,60,.7)); }}
#fadeo {{ position: absolute; inset: 0; background: #000; opacity: 0; }}
</style>
<div id="sun"></div><div id="sun2"></div>
{h}
<div id="fadeo"></div>"""
    js = [f'tl.fromTo("#sun", {{opacity:0, scale:.75}}, {{opacity:1, scale:1.25, duration:{dur:.2f}, ease:"sine.inOut"}}, 0);',
          f'tl.fromTo("#sun2", {{opacity:0, scale:.8}}, {{opacity:1, scale:1.3, duration:{dur:.2f}, ease:"sine.inOut"}}, .5);']
    for i, (_, at) in enumerate(L):
        js.append(f'tl.fromTo("#x{i}", {{opacity:0, y:26, scale:.96}}, {{opacity:1, y:0, scale:1, duration:1.1, ease:"power2.out"}}, {at:.2f});')
    js.append(f'tl.to("#fadeo", {{opacity:1, duration:.7, ease:"sine.in"}}, {dur - .7:.2f});')
    return body, "\n".join(js)


KB_TEMPLATES = {"kb_questions": t_kb_questions, "kb_chain": t_kb_chain, "kb_paths": t_kb_paths, "kb_cosmos": t_kb_cosmos,
                "kb_breath": t_kb_breath, "kb_places": t_kb_places, "kb_tradition": t_kb_tradition,
                "kb_lessons": t_kb_lessons, "kb_closing": t_kb_closing}
