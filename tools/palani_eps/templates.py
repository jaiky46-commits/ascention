"""Palani Part 1 HyperFrames templates (palani_*). Registered into hf_inserts.TEMPLATES the same way as kb_eps.
Every time is in SECONDS on the clip clock (params), so the same HF entry works standalone (tools/palani_hf.py) or inside a
brief with cues_span. Content stays above y=860. Teal #2fd0c4 = tradition/secondary accent, gold = main."""
import html
import random

TEAL = "#2fd0c4"


def e(t):
    return html.escape(t, quote=False)


def _vals(n, steps=24):
    return sorted({round(n * (1 - (1 - k / steps) ** 3)) for k in range(1, steps + 1)})


def _cnt(pid, n, at, span, steps=24):
    """Stacked <b> numbers (no onUpdate), counting up with ease-out. Returns (html, js)."""
    vals = _vals(n, steps)
    h = "".join(f'<b class="{pid}" id="{pid}{i}">{v}</b>' for i, v in enumerate(vals))
    js = (f'for (let i=0;i<{len(vals)};i++) {{ const t={at:.2f}+{span:.2f}*i/{len(vals)}; tl.set("#{pid}"+i,{{opacity:1}},t);'
          f' if (i<{len(vals) - 1}) tl.set("#{pid}"+i,{{opacity:0}},{at:.2f}+{span:.2f}*(i+1)/{len(vals)}); }}')
    return h, js


def _tag(p, js, at=0.5):
    if p.get("tag"):
        js.append(f'tl.fromTo("#tg", {{opacity:0}}, {{opacity:1, duration:.5}}, {at});')
        return f'<div class="tag" id="tg">{e(p["tag"])}</div>'
    return ""


# 1 ---------------------------------------------------------------- nine poisons = one medicine?!
def t_palani_hook(p, S, dur):
    js = []
    tg = _tag(p, js)
    xs = [330 + i * 157 for i in range(9)]
    drops = "".join(f'<i class="pd" id="pd{i}" style="left:{xs[i] - 38}px"></i>' for i in range(9))
    body = f"""
<style>
#t1 {{ top: 90px; font-size: 70px; font-weight: 800; opacity: 0; }}
.pd {{ position: absolute; top: 250px; width: 76px; height: 76px; border-radius: 50% 50% 50% 50% / 62% 62% 38% 38%; opacity: 0;
       background: radial-gradient(circle at 40% 35%, #b6ff7a, #3a8a1c 70%); box-shadow: 0 0 22px rgba(120,255,60,.55); }}
#core {{ position: absolute; left: 810px; top: 330px; width: 300px; height: 300px; border-radius: 50%; opacity: 0;
         background: radial-gradient(circle, #fff6c8 0%, #ffd56a 38%, rgba(255,160,40,.55) 62%, rgba(255,120,0,0) 72%); }}
#eqn {{ top: 650px; font-size: 104px; font-weight: 800; opacity: 0; white-space: nowrap; }}
</style>
<div id="t1" class="c white">{e(p.get('title', 'நச்சு எப்படி மருந்தாகும்?'))}</div>
{drops}<div id="core"></div>
<div id="eqn" class="c gold">{e(p['eq'])}</div>
{tg}"""
    js += ['tl.fromTo("#t1", {opacity:0, y:-30}, {opacity:1, y:0, duration:.7}, .2);',
           'for (let i=0;i<9;i++) tl.fromTo("#pd"+i, {opacity:0, y:-60, scale:.4}, {opacity:1, y:0, scale:1, duration:.4, ease:"back.out(2)"}, 0.7+i*0.18);',
           f'const px={[xs[i] - 38 for i in range(9)]}; for (let i=0;i<9;i++) tl.to("#pd"+i, {{x:922-px[i], y:180, scale:.25, duration:1.1, ease:"power3.in"}}, 3.3+i*0.06);',
           'tl.to(".pd", {opacity:0, duration:.2}, 4.7);',
           'tl.fromTo("#core", {opacity:0, scale:.2}, {opacity:1, scale:1, duration:.9, ease:"back.out(1.6)"}, 4.4);',
           'tl.to("#core", {scale:1.12, duration:1.0, yoyo:true, repeat:3, ease:"sine.inOut"}, 5.4);',
           'tl.fromTo("#eqn", {opacity:0, y:30}, {opacity:1, y:0, duration:.8, ease:"power2.out"}, 5.0);']
    return body, "\n".join(js)


# 2 ---------------------------------------------------------------- schematic map: Tamil Nadu -> Dindigul -> Palani hill
def t_palani_map(p, S, dur):
    js = []
    ext = "filter: drop-shadow(0 6px 0 #6b4410) drop-shadow(0 12px 0 #4a2d09) drop-shadow(0 18px 0 #2e1a05) drop-shadow(0 30px 30px rgba(0,0,0,.8));"
    body = f"""
<style>
.ly {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; opacity: 0; }}
.sh {{ {ext} }}
.lb {{ position: absolute; font-weight: 800; opacity: 0; white-space: nowrap; }}
</style>
<div class="ly" id="A"><svg width="1920" height="1080" viewBox="0 0 1920 1080">
  <g class="sh"><polygon points="1010,110 1100,150 1150,240 1170,340 1150,450 1110,540 1060,620 1000,700 960,740 920,690 870,640 820,590 800,520 760,450 740,380 770,300 820,230 880,170"
     fill="#d9a227" stroke="#ffe9a0" stroke-width="6" stroke-linejoin="round"/></g>
  <circle id="dotA" cx="890" cy="470" r="20" fill="#ff4a2a"/>
</svg></div>
<div class="lb gold" id="lA" style="left:1200px;top:300px;font-size:84px">தமிழ்நாடு</div>
<div class="lb white" id="lAd" style="left:380px;top:440px;font-size:58px">திண்டுக்கல்</div>
<div class="ly" id="B"><svg width="1920" height="1080" viewBox="0 0 1920 1080">
  <g class="sh"><polygon points="560,230 760,170 1010,200 1240,260 1330,400 1280,560 1120,660 900,690 700,640 580,520 520,380"
     fill="#e0b13a" stroke="#ffe9a0" stroke-width="6" stroke-linejoin="round"/></g>
  <circle id="dotB" cx="760" cy="470" r="20" fill="#ff4a2a"/>
</svg></div>
<div class="lb gold" id="lB" style="left:0;right:0;text-align:center;top:760px;font-size:80px">திண்டுக்கல் மாவட்டம்</div>
<div class="lb white" id="lBp" style="left:560px;top:540px;font-size:62px">பழனி</div>
<div class="ly" id="C"><svg width="1920" height="1080" viewBox="0 0 1920 1080">
  <g class="sh"><polygon points="360,720 600,420 740,300 860,430 980,560 1130,470 1320,330 1450,470 1620,720"
     fill="#c98f1c" stroke="#ffe9a0" stroke-width="6" stroke-linejoin="round"/></g>
  <polygon points="1320,300 1300,350 1340,350" fill="#fff6c8"/>
  <polygon points="740,270 722,320 758,320" fill="#fff6c8"/>
</svg></div>
<div class="lb gold" id="lC1" style="left:520px;top:200px;font-size:78px">சிவகிரி</div>
<div class="lb" id="lC2" style="left:1180px;top:210px;font-size:78px;color:{TEAL}">சக்திகிரி</div>
<div class="lb white" id="ptn" style="left:0;right:0;top:800px;text-align:center;font-size:56px">பழனி மலை</div>
<div class="tag" id="tg">{e(p.get('tag', 'வரைபடம் அல்ல — விளக்கப் படம்'))}</div>"""
    js += ['tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .3);',
           'tl.fromTo("#A", {opacity:0, y:80, scale:.92}, {opacity:1, y:0, scale:1, duration:1.0, ease:"power2.out"}, .4);',
           'tl.fromTo("#lA", {opacity:0, x:-30}, {opacity:1, x:0, duration:.6}, 1.0);',
           'tl.fromTo("#dotA", {scale:0, transformOrigin:"890px 470px"}, {scale:1, duration:.4, ease:"back.out(3)"}, 1.7);',
           'tl.fromTo("#lAd", {opacity:0}, {opacity:1, duration:.5}, 1.9);',
           'tl.to("#A", {opacity:0, scale:3.2, transformOrigin:"890px 470px", duration:1.1, ease:"power2.in"}, 2.7);',
           'tl.to("#lA, #lAd", {opacity:0, duration:.4}, 2.6);',
           'tl.fromTo("#B", {opacity:0, scale:.55, transformOrigin:"760px 470px"}, {opacity:1, scale:1, duration:1.1, ease:"power2.out"}, 3.3);',
           'tl.fromTo("#lB", {opacity:0, x:30}, {opacity:1, x:0, duration:.6}, 4.0);',
           'tl.fromTo("#dotB", {scale:0, transformOrigin:"760px 470px"}, {scale:1, duration:.4, ease:"back.out(3)"}, 4.3);',
           'tl.fromTo("#lBp", {opacity:0}, {opacity:1, duration:.5}, 4.5);',
           'tl.to("#B", {opacity:0, scale:3.0, transformOrigin:"760px 470px", duration:1.0, ease:"power2.in"}, 5.2);',
           'tl.to("#lB, #lBp", {opacity:0, duration:.4}, 5.1);',
           'tl.fromTo("#C", {opacity:0, y:60, scale:.9}, {opacity:1, y:0, scale:1, duration:1.0, ease:"power2.out"}, 5.8);',
           'tl.fromTo("#lC1", {opacity:0, y:20}, {opacity:1, y:0, duration:.6}, 6.5);',
           'tl.fromTo("#lC2", {opacity:0, y:20}, {opacity:1, y:0, duration:.6}, 7.0);',
           'tl.fromTo("#ptn", {opacity:0}, {opacity:1, duration:.6}, 7.4);']
    return body, "\n".join(js)


# 3 ---------------------------------------------------------------- three Bogar timelines converge on a man with a ?
def t_palani_bogar(p, S, dur):
    js = []
    tg = _tag(p, js)
    cards = p["cards"]    # [(main, sub, who)]
    xs = [360, 960, 1560]
    h, svg = [], []
    for i, (m, s, who) in enumerate(cards):
        h.append(f'<div class="bc box" id="bc{i}" style="left:{xs[i] - 270}px"><div class="who" style="color:{TEAL}">{e(who)}</div>'
                 f'<div class="mn gold">{e(m)}</div><div class="sb">{e(s)}</div></div>')
        svg.append(f'<path id="ln{i}" d="M {xs[i]} 435 C {xs[i]} 540 960 540 960 590" stroke="#ffd56a" stroke-width="5" fill="none" stroke-linecap="round" opacity="0"/>')
    body = f"""
<style>
#title {{ top: 60px; font-size: 50px; font-weight: 800; opacity: 0; }}
.bc {{ position: absolute; top: 150px; width: 540px; height: 280px; box-sizing: border-box; padding: 14px 18px; text-align: center; opacity: 0; }}
.who {{ font-size: 34px; font-weight: 800; }}
.mn {{ font-size: 46px; font-weight: 800; line-height: 1.2; }}
.sb {{ font-size: 34px; font-weight: 700; color: #fff3d0; margin-top: 4px; }}
#man {{ position: absolute; left: 860px; top: 590px; width: 200px; height: 200px; border-radius: 50%; border: 6px solid #ffd56a; box-sizing: border-box;
        background: radial-gradient(circle, #3a2008 0%, #1c0d03 100%); opacity: 0; box-shadow: 0 0 40px rgba(255,200,80,.6); }}
#mq {{ position: absolute; left: 860px; top: 590px; width: 200px; height: 200px; text-align: center; font-size: 150px; line-height: 200px; font-weight: 800;
       color: #ff3b2f; -webkit-text-stroke: 3px #fff2c0; text-shadow: 0 0 30px rgba(255,80,30,.9); opacity: 0; }}
#bn {{ position: absolute; left: 1090px; top: 650px; font-size: 62px; font-weight: 800; opacity: 0; }}
#note {{ position: absolute; left: 0; right: 0; top: 810px; text-align: center; font-size: 44px; font-weight: 700; color: #ffe6a8; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', 'போகர் எப்போது வாழ்ந்தார்?'))}</div>
{''.join(h)}
<svg style="position:absolute;left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">{''.join(svg)}</svg>
<div id="man"></div><div id="mq">?</div><div id="bn" class="gold">{e(p.get('name', 'போகர்'))}</div>
<div id="note">{e(p.get('note', 'மூன்றும் ஒரே மனிதருக்குப் பொருந்தாது'))}</div>
{tg}"""
    t = p.get("times", [0.9, 2.4, 3.9])
    js += ['tl.fromTo("#title", {opacity:0, y:-24}, {opacity:1, y:0, duration:.6}, .1);']
    for i in range(3):
        js += [f'tl.fromTo("#bc{i}", {{opacity:0, y:-40}}, {{opacity:1, y:0, duration:.7, ease:"power2.out"}}, {t[i]});',
               f'tl.fromTo("#ln{i}", {{opacity:1, strokeDasharray:1000, strokeDashoffset:1000}}, {{opacity:1, strokeDashoffset:0, duration:1.1, ease:"power2.inOut"}}, {t[i] + .5:.2f});']
    js += [f'tl.fromTo("#man", {{opacity:0, scale:.3}}, {{opacity:1, scale:1, duration:.7, ease:"back.out(1.8)"}}, {t[2] + 1.2:.2f});',
           f'tl.fromTo("#mq", {{opacity:0, scale:.3}}, {{opacity:1, scale:1, duration:.7, ease:"back.out(1.8)"}}, {t[2] + 1.5:.2f});',
           f'tl.to("#mq", {{scale:1.12, duration:.6, yoyo:true, repeat:3, ease:"sine.inOut"}}, {t[2] + 2.3:.2f});',
           f'tl.fromTo("#bn", {{opacity:0, x:-20}}, {{opacity:1, x:0, duration:.6}}, {t[2] + 1.9:.2f});',
           f'tl.fromTo("#note", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:.7}}, {t[2] + 2.4:.2f});']
    return body, "\n".join(js)


# 4 ---------------------------------------------------------------- nine tiles light one by one
def t_palani_nine(p, S, dur):
    js = []
    tg = _tag(p, js)
    tiles = "".join(f'<div class="nt box" id="nt{i}" style="left:{300 + (i % 3) * 200}px;top:{180 + (i // 3) * 200}px"><b>{i + 1}</b></div>' for i in range(9))
    body = f"""
<style>
.nt {{ position: absolute; width: 170px; height: 170px; display: flex; align-items: center; justify-content: center; opacity: 0; border-color: #6b4d12; }}
.nt b {{ font-size: 100px; font-weight: 800; color: #6b4d12; }}
#rt1 {{ position: absolute; left: 1010px; top: 230px; width: 800px; font-size: 100px; font-weight: 800; opacity: 0; }}
#rt2 {{ position: absolute; left: 1010px; top: 380px; width: 800px; font-size: 56px; font-weight: 700; opacity: 0; line-height: 1.3; }}
#rt3 {{ position: absolute; left: 1010px; top: 470px; width: 880px; font-size: 48px; font-weight: 700; opacity: 0; line-height: 1.3; }}
#rt4 {{ position: absolute; left: 1010px; top: 620px; width: 820px; font-size: 48px; font-weight: 800; opacity: 0; color: #ffd56a; line-height: 1.3; }}
</style>
{tiles}
<div id="rt1" class="gold">{e(p.get('word', 'நவபாஷாணம்'))}</div>
<div id="rt2" class="white">{e(p.get('l1', 'நவ = ஒன்பது'))}</div>
<div id="rt3" class="white">{e(p.get('l2', 'பாஷாணம் = நச்சுக் கனிமம்'))}</div>
<div id="rt4">{e(p.get('l3', 'ஒரு குறிப்பிட்ட அளவில் கலந்தால் மருந்து — சித்த மருத்துவ மரபு'))}</div>
{tg}"""
    js += ['for (let i=0;i<9;i++) tl.fromTo("#nt"+i, {opacity:0, y:30}, {opacity:1, y:0, duration:.35}, 0.2+i*0.07);',
           'for (let i=0;i<9;i++) { tl.to("#nt"+i, {borderColor:"#ffd56a", boxShadow:"0 0 44px rgba(255,200,80,.95)", scale:1.08, duration:.35}, 1.0+i*0.42);'
           ' tl.to("#nt"+i+" b", {color:"#ffd56a", duration:.35}, 1.0+i*0.42);'
           ' tl.to("#nt"+i, {scale:1.0, duration:.3}, 1.4+i*0.42); }',
           'tl.fromTo("#rt1", {opacity:0, x:40}, {opacity:1, x:0, duration:.7}, 1.2);',
           'tl.fromTo("#rt2", {opacity:0, x:40}, {opacity:1, x:0, duration:.6}, 2.8);',
           'tl.fromTo("#rt3", {opacity:0, x:40}, {opacity:1, x:0, duration:.6}, 3.6);',
           'tl.to(".nt", {backgroundColor:"rgba(255,170,40,.28)", duration:.7}, 4.9);',
           'tl.fromTo("#rt4", {opacity:0, y:20}, {opacity:1, y:0, duration:.7}, 5.2);']
    return body, "\n".join(js)


# 5 ---------------------------------------------------------------- kavadi: 48 days, barefoot, lakhs at Thaipusam
def t_palani_kavadi(p, S, dur):
    js = []
    tg = _tag(p, js)
    r = random.Random(7)
    dots = "".join(f'<i class="kd" id="kd{i}" style="left:{r.randint(160, 1700)}px;top:{r.randint(250, 640)}px"></i>' for i in range(240))
    d48 = "".join(f'<i class="dy" id="dy{i}" style="left:{300 + (i % 16) * 82}px;top:{560 + (i // 16) * 70}px"></i>' for i in range(48))
    ch, cj = _cnt("kn", 48, 0.6, 1.8)
    body = f"""
<style>
#a1 {{ position: absolute; left: 0; right: 0; top: 100px; height: 330px; }}
.kn {{ position: absolute; left: 0; right: 0; text-align: center; font-size: 300px; line-height: 330px; font-weight: 800; color: #ff3b2f; opacity: 0;
       -webkit-text-stroke: 6px #fff2c0; text-shadow: 0 0 40px rgba(255,80,30,.9); }}
#a1l {{ top: 430px; font-size: 80px; font-weight: 800; opacity: 0; }}
.dy {{ position: absolute; width: 44px; height: 44px; border-radius: 50%; background: #ffd56a; opacity: 0; box-shadow: 0 0 14px rgba(255,200,80,.8); }}
.cp {{ position: absolute; top: 280px; width: 680px; height: 330px; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; text-align: center; }}
.cp b {{ font-size: 70px; font-weight: 800; }} .cp span {{ font-size: 42px; color: #ffe1a0; margin-top: 18px; }}
.kd {{ position: absolute; width: 22px; height: 22px; border-radius: 50%; background: #ffd56a; opacity: 0; box-shadow: 0 0 10px rgba(255,190,60,.9); }}
#lk1 {{ top: 690px; font-size: 76px; font-weight: 800; opacity: 0; }} #lk2 {{ top: 780px; font-size: 62px; font-weight: 800; opacity: 0; color: #fff6e0; }}
</style>
<div id="a1">{ch}</div><div id="a1l" class="c gold">நாட்கள் விரதம்</div>{d48}
<div class="cp box" id="cpA" style="left:200px"><b class="gold">செருப்பில்லாமல் நடை</b><span>வெறுங்கால்</span></div>
<div class="cp box" id="cpB" style="left:1040px"><b class="gold">தோளில் காவடி</b><span>ஒவ்வொரு காவடியும் ஒரு வேண்டுதல்</span></div>
{dots}
<div id="lk1" class="c gold">தைப்பூசத்தில்</div><div id="lk2" class="c">இலட்சக்கணக்கானோர்</div>
{tg}"""
    js += [cj,
           'tl.fromTo("#a1l", {opacity:0, y:24}, {opacity:1, y:0, duration:.6}, 2.3);',
           'for (let i=0;i<48;i++) tl.fromTo("#dy"+i, {opacity:0, scale:.2}, {opacity:1, scale:1, duration:.15}, 0.6+1.8*i/48);',
           'tl.to("#a1, #a1l, .dy", {opacity:0, duration:.5}, 3.3);',
           'tl.fromTo("#cpA", {opacity:0, x:-60}, {opacity:1, x:0, duration:.7, ease:"power2.out"}, 3.8);',
           'tl.fromTo("#cpB", {opacity:0, x:60}, {opacity:1, x:0, duration:.7, ease:"power2.out"}, 4.6);',
           'tl.to(".cp", {opacity:0, duration:.5}, 5.7);',
           'for (let i=0;i<240;i++) tl.fromTo("#kd"+i, {opacity:0, scale:0}, {opacity:.9, scale:1, duration:.3}, 5.9+1.4*Math.pow(i/240,1.6));',
           'tl.fromTo("#lk1", {opacity:0, y:20}, {opacity:1, y:0, duration:.6}, 6.2);',
           'tl.fromTo("#lk2", {opacity:0, y:20, scale:.9}, {opacity:1, y:0, scale:1, duration:.7}, 6.8);']
    return body, "\n".join(js)


# 6 ---------------------------------------------------------------- ways up + ropeway capacity bars
def t_palani_ways(p, S, dur):
    js = []
    tg = _tag(p, js)
    ways = p["ways"]
    chips = "".join(f'<span class="wy box" id="wy{i}">{e(w)}</span>' for i, w in enumerate(ways))
    rows = p["rows"]   # [(year label, value)]
    mx = max(v for _, v in rows)
    r_html = "".join(f'<div class="rw" id="rw{j}" style="top:{400 + j * 170}px"><div class="yr white">{e(y)}</div>'
                     f'<div class="bar" id="br{j}" style="width:{int(1000 * v / mx)}px"></div><div class="vl gold" id="vl{j}">{v}</div>'
                     f'<div class="un white" id="un{j}">{e(p.get("unit", "பேர் / மணி நேரம்"))}</div></div>' for j, (y, v) in enumerate(rows))
    body = f"""
<style>
#wys {{ position: absolute; left: 0; right: 0; top: 110px; display: flex; justify-content: center; }}
.wy {{ font-size: 42px; font-weight: 800; padding: 12px 28px; margin: 0 10px; white-space: nowrap; opacity: 0; color: #fff3d0; }}
#sub {{ top: 270px; font-size: 56px; font-weight: 800; opacity: 0; }}
.rw {{ position: absolute; left: 90px; right: 60px; height: 130px; opacity: 0; white-space: nowrap; }}
.yr {{ display: inline-block; width: 190px; font-size: 64px; font-weight: 800; vertical-align: middle; }}
.bar {{ display: inline-block; vertical-align: middle; height: 84px; border-radius: 14px; transform-origin: left center;
        background: linear-gradient(90deg, #d9a227, #ffd56a); box-shadow: 0 0 22px rgba(255,190,60,.6); }}
#br1 {{ background: linear-gradient(90deg, #17a89b, #2fd0c4); box-shadow: 0 0 30px rgba(47,208,196,.7); }}
.vl {{ display: inline-block; vertical-align: middle; margin-left: 26px; font-size: 84px; font-weight: 800; opacity: 0; }}
.un {{ display: inline-block; vertical-align: middle; margin-left: 14px; font-size: 40px; font-weight: 700; opacity: 0; }}
</style>
<div id="wys">{chips}</div>
<div id="sub" class="c gold">{e(p.get('sub', 'கயிற்றுக் கார்'))}</div>
{r_html}
{tg}"""
    js += [f'for (let i=0;i<{len(ways)};i++) tl.fromTo("#wy"+i, {{opacity:0, y:-30}}, {{opacity:1, y:0, duration:.5, ease:"back.out(1.6)"}}, 0.3+i*0.45);',
           'tl.fromTo("#sub", {opacity:0, y:20}, {opacity:1, y:0, duration:.6}, 1.9);']
    for j in range(len(rows)):
        t = [2.4, 4.5][j]
        js += [f'tl.fromTo("#rw{j}", {{opacity:0}}, {{opacity:1, duration:.3}}, {t});',
               f'tl.fromTo("#br{j}", {{scaleX:0}}, {{scaleX:1, duration:{1.0 + 1.4 * rows[j][1] / mx:.2f}, ease:"power2.out"}}, {t + .2:.2f});',
               f'tl.fromTo("#vl{j}", {{opacity:0}}, {{opacity:1, duration:.4}}, {t + 1.2 + 1.2 * rows[j][1] / mx:.2f});',
               f'tl.fromTo("#un{j}", {{opacity:0}}, {{opacity:1, duration:.4}}, {t + 1.2 + 1.2 * rows[j][1] / mx:.2f});']
    return body, "\n".join(js)


# 7 ---------------------------------------------------------------- four pujas on a sun clock
def t_palani_sunclock(p, S, dur):
    js = []
    tg = _tag(p, js)
    labs = p["labels"]   # [(name, when)] dawn, noon, evening, night
    pos = ["left:70px;top:420px;width:620px;text-align:right", "left:560px;top:95px;width:800px;text-align:center",
           "left:1230px;top:420px;width:620px;text-align:left", "left:560px;top:735px;width:800px;text-align:center"]
    l_html = "".join(f'<div class="pl" id="pl{i}" style="{pos[i]}"><div class="gold nm">{e(labs[i][0])}</div><div class="white wn">{e(labs[i][1])}</div></div>' for i in range(4))
    body = f"""
<style>
#disc {{ position: absolute; left: 720px; top: 230px; width: 480px; height: 480px; border-radius: 50%; border: 6px solid #ffd56a; box-sizing: border-box; opacity: 0;
         background: linear-gradient(180deg, #ffb347 0%, #c96a1a 48%, #0d1b3a 52%, #050b1c 100%); box-shadow: 0 0 50px rgba(255,190,60,.4); }}
#arm {{ position: absolute; left: 960px; top: 470px; width: 0; height: 0; }}
#sun {{ position: absolute; left: -222px; top: -26px; width: 52px; height: 52px; border-radius: 50%; background: #fff6c8; box-shadow: 0 0 40px 14px rgba(255,220,120,.9); opacity: 0; }}
#hz {{ position: absolute; left: 726px; top: 468px; width: 468px; height: 4px; background: rgba(255,246,200,.5); opacity: 0; }}
#mid {{ position: absolute; left: 720px; top: 420px; width: 480px; text-align: center; font-size: 44px; font-weight: 800; opacity: 0; color: #fff6e0; text-shadow: 0 3px 10px #000; }}
.pl {{ position: absolute; opacity: 0; }} .nm {{ font-size: 56px; font-weight: 800; }} .wn {{ font-size: 44px; font-weight: 700; margin-top: 6px; }}
</style>
<div id="disc"></div><div id="hz"></div><div id="mid">நாளின் நான்கு பூசைகள்</div>
<div id="arm"><div id="sun"></div></div>{l_html}
{tg}"""
    T = p.get("times", [0.9, 2.7, 4.5, 6.3])
    js += ['tl.fromTo("#disc", {opacity:0, scale:.8}, {opacity:1, scale:1, duration:.8, ease:"back.out(1.4)"}, .1);',
           'tl.fromTo("#hz", {opacity:0}, {opacity:1, duration:.5}, .5);',
           'tl.fromTo("#mid", {opacity:0}, {opacity:1, duration:.6}, .5);',
           'tl.fromTo("#sun", {opacity:0, scale:.3}, {opacity:1, scale:1, duration:.6}, .5);']
    for i in range(4):
        js.append(f'tl.fromTo("#pl{i}", {{opacity:0, scale:.85}}, {{opacity:1, scale:1, duration:.6, ease:"back.out(1.5)"}}, {T[i]});')
        if i:
            js.append(f'tl.to("#arm", {{rotation:{90 * i}, duration:{T[i] - T[i - 1] - .1:.2f}, ease:"power1.inOut"}}, {T[i - 1] + .1:.2f});')
    return body, "\n".join(js)


# 8 ---------------------------------------------------------------- panchamirtham: five drops into a bowl, GI stamp 2019
def t_palani_pancha(p, S, dur):
    js = []
    tg = _tag(p, js)
    ing = p["ingredients"]
    xs = [560, 670, 780, 890, 1000]
    chips = "".join(f'<span class="ig box" id="ig{i}" style="left:{xs[i] - 120}px">{e(w)}</span>' for i, w in enumerate(ing))
    body = f"""
<style>
#title {{ top: 60px; font-size: 70px; font-weight: 800; opacity: 0; }}
.ig {{ position: absolute; top: 170px; width: 240px; text-align: center; font-size: 40px; font-weight: 800; padding: 10px 0; opacity: 0; color: #fff3d0; }}
#bowl {{ position: absolute; left: 480px; top: 470px; width: 600px; height: 330px; opacity: 0; }}
#stamp {{ position: absolute; left: 1210px; top: 300px; width: 460px; height: 460px; border-radius: 50%; border: 12px double #ff4a2a; box-sizing: border-box;
          display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; color: #ff6a4a; text-align: center;
          background: rgba(60,10,0,.55); box-shadow: 0 0 40px rgba(255,80,40,.6); }}
#stamp b {{ font-size: 78px; font-weight: 800; line-height: 1.1; }} #stamp span {{ font-size: 110px; font-weight: 800; color: #ffd56a; line-height: 1.1; }}
#stamp i {{ font-style: normal; font-size: 40px; font-weight: 800; }}
</style>
<div id="title" class="c gold">{e(p.get('title', 'பஞ்சாமிர்தம்'))}</div>
{chips}
<svg id="bowl" viewBox="0 0 600 330"><path d="M 20 20 L 580 20 C 580 220 440 320 300 320 C 160 320 20 220 20 20 Z" fill="#7a4a12" stroke="#ffd56a" stroke-width="10" stroke-linejoin="round"/>
  <defs><clipPath id="bc"><path d="M 20 20 L 580 20 C 580 220 440 320 300 320 C 160 320 20 220 20 20 Z"/></clipPath>
  <linearGradient id="lg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0b040"/><stop offset="1" stop-color="#a8621a"/></linearGradient></defs>
  <g clip-path="url(#bc)"><rect id="lq" x="0" y="20" width="600" height="300" fill="url(#lg)"/></g>
  <ellipse cx="300" cy="20" rx="280" ry="22" fill="#3a1c04" stroke="#ffd56a" stroke-width="8"/></svg>
<div id="stamp"><i>புவிசார் குறியீடு</i><span>{e(p.get('year', '2019'))}</span><b>பழனி</b></div>
{tg}"""
    js += ['tl.fromTo("#title", {opacity:0, y:-24}, {opacity:1, y:0, duration:.6}, .1);',
           'tl.fromTo("#bowl", {opacity:0, y:40}, {opacity:1, y:0, duration:.7, ease:"power2.out"}, .3);',
           'tl.fromTo("#lq", {scaleY:0.02, svgOrigin:"300 320"}, {scaleY:0.55, svgOrigin:"300 320", duration:4.0, ease:"none"}, 1.0);']
    for i in range(len(ing)):
        t = 0.9 + i * 0.75
        js += [f'tl.fromTo("#ig{i}", {{opacity:0, y:0}}, {{opacity:1, duration:.3}}, {t:.2f});',
               f'tl.to("#ig{i}", {{y:370, scale:.6, duration:.7, ease:"power2.in"}}, {t + .35:.2f});',
               f'tl.to("#ig{i}", {{opacity:0, duration:.15}}, {t + 1.0:.2f});']
    js += ['tl.fromTo("#stamp", {opacity:0, scale:2.4, rotation:-25}, {opacity:1, scale:1, rotation:-12, duration:.45, ease:"power4.in"}, 5.4);',
           'tl.to("#stamp", {y:-10, duration:.1, yoyo:true, repeat:1}, 5.85);',
           'tl.to("#stamp", {boxShadow:"0 0 70px rgba(255,120,60,.95)", duration:.8, yoyo:true, repeat:1}, 6.1);']
    return body, "\n".join(js)


# 9 ---------------------------------------------------------------- belief vs record split card
def t_palani_split(p, S, dur):
    js = []
    tg = _tag(p, js)
    L, R = p["left"], p["right"]   # (header, [items])
    li = "".join(f'<div class="it" id="li{i}">{e(x)}</div>' for i, x in enumerate(L[1]))
    ri = "".join(f'<div class="it" id="ri{i}">{e(x)}</div>' for i, x in enumerate(R[1]))
    body = f"""
<style>
.pn {{ position: absolute; top: 150px; width: 820px; height: 560px; box-sizing: border-box; padding: 30px; text-align: center; opacity: 0; }}
#pl {{ left: 80px; border-color: {TEAL}; box-shadow: 0 0 30px rgba(47,208,196,.45); }}
#pr {{ left: 1020px; }}
.hd {{ font-size: 100px; font-weight: 800; }}
.it {{ font-size: 46px; font-weight: 700; margin-top: 34px; color: #fff3d0; opacity: 0; }}
#mid {{ position: absolute; left: 957px; top: 120px; width: 6px; height: 620px; background: #ffd56a; transform-origin: top center; opacity: 0; box-shadow: 0 0 20px rgba(255,200,80,.8); }}
#ft {{ top: 760px; font-size: 52px; font-weight: 800; opacity: 0; }}
</style>
<div id="mid"></div>
<div class="pn box" id="pl"><div class="hd" style="color:{TEAL}">{e(L[0])}</div>{li}</div>
<div class="pn box" id="pr"><div class="hd gold">{e(R[0])}</div>{ri}</div>
<div id="ft" class="c white">{e(p.get('foot', 'கதை ஒன்று. பதிவு வேறு.'))}</div>
{tg}"""
    js += ['tl.fromTo("#mid", {opacity:1, scaleY:0}, {opacity:1, scaleY:1, duration:.7, ease:"power2.inOut"}, .1);',
           'tl.fromTo("#pl", {opacity:0, x:-120}, {opacity:1, x:0, duration:.7, ease:"power3.out"}, .5);',
           'tl.fromTo("#pr", {opacity:0, x:120}, {opacity:1, x:0, duration:.7, ease:"power3.out"}, 2.4);']
    for i in range(len(L[1])):
        js.append(f'tl.fromTo("#li{i}", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.5}}, {1.2 + i * .45:.2f});')
    for i in range(len(R[1])):
        js.append(f'tl.fromTo("#ri{i}", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.5}}, {3.1 + i * .45:.2f});')
    js.append('tl.fromTo("#ft", {opacity:0, y:20}, {opacity:1, y:0, duration:.6}, 4.6);')
    return body, "\n".join(js)


# 10 --------------------------------------------------------------- cliffhanger: Jan 2004, 200 kg, five metals, 10 kg gold, ?
def t_palani_cliff(p, S, dur):
    js = []
    tg = _tag(p, js)
    c1, j1 = _cnt("k2", 200, 1.6, 1.4, 20)
    bars = "".join(f'<i class="gb" id="gb{i}" style="left:{45 + (i % 5) * 70}px;top:{150 + (i // 5) * 56}px"></i>' for i in range(10))
    dots = "".join(f'<i class="md" id="md{i}" style="left:{45 + i * 70}px;background:{c}"></i>' for i, c in enumerate(["#c0c0c0", "#b87333", "#ffd56a", "#8aa0b0", "#d9d2c0"]))
    body = f"""
<style>
.cd {{ position: absolute; top: 200px; width: 440px; height: 400px; box-sizing: border-box; opacity: 0; text-align: center; padding-top: 22px; }}
.cd .t {{ font-size: 34px; line-height: 1.2; padding: 0 8px; font-weight: 800; color: #ffe1a0; }}
#c0 {{ left: 40px; }} #c1 {{ left: 500px; }} #c2 {{ left: 960px; }} #c3 {{ left: 1420px; }}
.big {{ font-size: 130px; font-weight: 800; line-height: 1.1; margin-top: 56px; }}
#cn2 {{ position: absolute; left: 0; right: 0; top: 90px; height: 150px; }}
.k2 {{ position: absolute; left: 0; right: 0; text-align: center; font-size: 140px; line-height: 150px; font-weight: 800; color: #ff3b2f; opacity: 0;
       -webkit-text-stroke: 4px #fff2c0; text-shadow: 0 0 30px rgba(255,80,30,.9); }}
.un {{ position: absolute; left: 0; right: 0; top: 250px; text-align: center; font-size: 56px; font-weight: 800; }}
.md {{ position: absolute; top: 190px; width: 56px; height: 56px; border-radius: 50%; opacity: 0; box-shadow: 0 0 16px rgba(255,255,255,.5); }}
.gb {{ position: absolute; width: 62px; height: 40px; border-radius: 6px; background: linear-gradient(180deg, #fff1a8, #d9a227); opacity: 0; box-shadow: 0 0 16px rgba(255,200,60,.9); }}
.sm {{ position: absolute; left: 0; right: 0; top: 290px; text-align: center; font-size: 50px; font-weight: 800; }}
#qq {{ top: 610px; font-size: 250px; line-height: 240px; font-weight: 800; color: #ff3b2f; opacity: 0;
       -webkit-text-stroke: 6px #fff2c0; text-shadow: 0 0 50px rgba(255,80,30,.95); }}
</style>
<div class="cd box" id="c0"><div class="t">ஜனவரி</div><div class="big gold">2004</div></div>
<div class="cd box" id="c1"><div class="t">புதிய சிலையின் எடை</div><div id="cn2">{c1}</div><div class="un gold">கிலோ</div></div>
<div class="cd box" id="c2"><div class="t">ஐந்து உலோகக் கலவை</div>{dots}</div>
<div class="cd box" id="c3"><div class="t">அதில் தங்கம்</div>{bars}<div class="sm gold">10 கிலோ</div></div>
<div id="qq" class="c">?</div>
{tg}"""
    js += [j1,
           'tl.fromTo("#c0", {opacity:0, y:50}, {opacity:1, y:0, duration:.6, ease:"power2.out"}, .3);',
           'tl.fromTo("#c1", {opacity:0, y:50}, {opacity:1, y:0, duration:.6, ease:"power2.out"}, 1.3);',
           'tl.fromTo("#c2", {opacity:0, y:50}, {opacity:1, y:0, duration:.6, ease:"power2.out"}, 3.0);',
           'for (let i=0;i<5;i++) tl.fromTo("#md"+i, {opacity:0, scale:0}, {opacity:1, scale:1, duration:.3, ease:"back.out(2)"}, 3.5+i*0.25);',
           'tl.fromTo("#c3", {opacity:0, y:50}, {opacity:1, y:0, duration:.6, ease:"power2.out"}, 4.5);',
           'for (let i=0;i<10;i++) tl.fromTo("#gb"+i, {opacity:0, y:-30}, {opacity:1, y:0, duration:.25}, 5.0+i*0.12);',
           'tl.to(".cd", {opacity:.35, duration:.6}, 6.5);',
           'tl.fromTo("#qq", {opacity:0, scale:.3}, {opacity:1, scale:1, duration:.8, ease:"back.out(1.8)"}, 6.7);',
           'tl.to("#qq", {scale:1.08, duration:.5, yoyo:true, repeat:1, ease:"sine.inOut"}, 7.5);']
    return body, "\n".join(js)


PALANI_TEMPLATES = {"palani_hook": t_palani_hook, "palani_map": t_palani_map, "palani_bogar": t_palani_bogar, "palani_nine": t_palani_nine,
                    "palani_kavadi": t_palani_kavadi, "palani_ways": t_palani_ways, "palani_sunclock": t_palani_sunclock,
                    "palani_pancha": t_palani_pancha, "palani_split": t_palani_split, "palani_cliff": t_palani_cliff}
