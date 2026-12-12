"""HyperFrames animated inserts: short motion-graphics clips that replace a
cue's still photo. Each insert is timed to that cue's own TTS sentence
offsets, so reveals land on the spoken word.

    python tools/hf_inserts.py write  <slug>    # write the HTML projects
    python tools/hf_inserts.py render <slug>    # render them to output/<slug>/hf/<name>.mp4

The episode module (tools/nayanmar_eps/epNN.py) declares
    HF = {"<Tamil line start>": ("<name>", "<template>", {params}), ...}
Rendering needs Node (portable, ~/tools/node-*) and the HyperFrames install in
HF_ENGINE. Content stays above y=860 so the burned captions stay clear.
"""
import glob, html, importlib, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HF_ENGINE = "D:/Claude Project/HyperFrames Test/chola-test"
# Remotion inserts: HF entries whose template is "remotion:<CompositionId>" are React compositions in REMOTION_DIR/src/Fx.tsx,
# rendered with the same headless Chrome HyperFrames downloaded.
REMOTION_DIR = "D:/Claude Project/Remotion/ayyappan-fx"
CHROME = (glob.glob(os.path.expanduser("~/.cache/hyperframes/chrome/chrome-headless-shell/*/chrome-headless-shell-win64/chrome-headless-shell.exe")) or [""])[0]
NODE = (glob.glob(os.path.expanduser("~/tools/node-v*-win-x64/node.exe")) or ["node"])[0]
FFMPEG_DIR = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
W, H = 1920, 1080
KB_SLUG = "kakabhushundi-crow-sage"   # Kakabhushundi video: timed from voice/timing_ledger.json, output under output/Ascention/<slug>

CSS = """
@font-face { font-family: "Baloo"; src: url("BalooThambi2-Variable.ttf"); font-weight: 400 800; }
@font-face { font-family: "NotoTa"; src: url("NotoSansTamil-Bold.ttf"); font-weight: 700; }
html, body { margin: 0; background: #000; }
#root { position: relative; width: 1920px; height: 1080px; overflow: hidden; font-family: "Baloo", "NotoTa", sans-serif;
        background: radial-gradient(ellipse at 50% 40%, #4a2a0c 0%, #1c0d03 55%, #060200 100%); }
#bg { position: absolute; inset: -3%; width: 106%; height: 106%; object-fit: cover; filter: blur(3px) brightness(.42) saturate(1.1); }
#glow { position: absolute; left: 560px; top: 120px; width: 800px; height: 600px; border-radius: 50%;
        background: radial-gradient(circle, rgba(255,170,60,.22), rgba(255,170,60,0) 70%); }
.gold { background: linear-gradient(180deg, #fff6c8 0%, #ffd56a 35%, #d99a1e 70%, #8a5a0c 100%);
        -webkit-background-clip: text; background-clip: text; color: transparent;
        filter: drop-shadow(0 6px 10px rgba(0,0,0,.85)); }
.white { color: #fff6e0; text-shadow: 0 4px 14px #000; }
.c { position: absolute; left: 0; right: 0; text-align: center; }
.tag { position: absolute; right: 70px; top: 60px; font-size: 34px; color: #ffe6a8; padding: 8px 22px; border-radius: 30px;
       border: 2px solid rgba(255,214,120,.7); background: rgba(40,18,0,.6); }
.box { border-radius: 22px; background: rgba(30,12,0,.80); border: 4px solid #d9a227;
       box-shadow: 0 0 24px rgba(255,190,60,.35); color: #fff3d0; }
.hot { border-color: #ff4a2a !important; box-shadow: 0 0 44px rgba(255,80,40,.85) !important; }
"""


def theme_css(slug):
    """Ascension: warm gold-brown. Pinnani: dark teal with amber, matching its teal-and-amber Flow look."""
    if slug == KB_SLUG:
        return CSS.replace("#4a2a0c 0%, #1c0d03 55%, #060200 100%", "#0f3a40 0%, #061b20 55%, #020809 100%")
    if slug.startswith("pinnani-"):
        return CSS.replace("#4a2a0c 0%, #1c0d03 55%, #060200 100%", "#123a44 0%, #071a20 55%, #020709 100%")
    return CSS


def e(t):
    return html.escape(t, quote=False)


# ---------------------------------------------------------------- templates
# Each returns (body_html, js) where js adds tweens to `tl`. `S` = sentence offsets.

def t_count(p, S, dur):
    """Big number counting up to p['n'] with a dot grid filling, title above."""
    n, at = p["n"], p.get("at", S[-1])
    cols = p.get("cols", 9)
    dots = "".join(f'<i id="d{i}"></i>' for i in range(n))
    nums = "".join(f'<b id="k{i}">{i + 1}</b>' for i in range(n))
    body = f"""
<style>
#title {{ top: 150px; font-size: 110px; font-weight: 800; opacity: 0; }}
#grid {{ position: absolute; left: {(W - cols * 58) // 2}px; top: 330px; width: {cols * 58}px; display: flex; flex-wrap: wrap; }}
#grid i {{ width: 38px; height: 38px; margin: 10px; border-radius: 50%; background: #ffd56a; opacity: 0;
           box-shadow: 0 0 14px rgba(255,200,80,.8); }}
#num {{ position: absolute; right: 230px; top: 380px; width: 330px; height: 300px; }}
#num b {{ position: absolute; inset: 0; text-align: center; font-size: 260px; line-height: 300px; font-weight: 800; color: #ff3b2f;
          -webkit-text-stroke: 5px #fff2c0; text-shadow: 0 0 34px rgba(255,80,30,.9); opacity: 0; }}
#sub {{ top: 770px; font-size: 62px; font-weight: 700; opacity: 0; }}
</style>
<div id="title" class="c gold">{e(p['title'])}</div>
<div id="grid">{dots}</div><div id="num">{nums}</div>
<div id="sub" class="c white">{e(p.get('sub', ''))}</div>"""
    js = f"""
tl.fromTo("#title", {{opacity:0, y:-30}}, {{opacity:1, y:0, duration:.7}}, {p.get('title_at', 1.0)});
const n={n}, at={at}, span={p.get('span', 1.8)};
for (let i=0;i<n;i++) {{
  const t = at + span*i/n;
  tl.fromTo("#d"+i, {{opacity:0, scale:.2}}, {{opacity:1, scale:1, duration:.18}}, t);
  tl.set("#k"+i, {{opacity:1}}, t);
  if (i<n-1) tl.set("#k"+i, {{opacity:0}}, at + span*(i+1)/n);
}}
tl.fromTo("#num", {{scale:1}}, {{scale:1.25, duration:.15, yoyo:true, repeat:1}}, at+span);
tl.fromTo("#sub", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:.6}}, at+span+.3);"""
    return body, js


def t_chips(p, S, dur):
    """Words appear as chips, groups timed to sentences; all glow at the end."""
    groups = p["groups"]          # [(sentence_index, [words])]
    chips, js = [], []
    k = 0
    for si, words in groups:
        t0 = S[si] + 0.4
        step = p["step"] if "step" in p else (min(0.85, (S[si + 1] - t0 - 0.3) / max(1, len(words))) if si + 1 < len(S) else 0.8)
        for j, w in enumerate(words):
            chips.append(f'<span class="chip box" id="c{k}">{e(w)}</span>')
            js.append(f'tl.fromTo("#c{k}", {{opacity:0, scale:.6}}, {{opacity:1, scale:1, duration:.35, ease:"back.out(2)"}}, {t0 + j * step:.2f});')
            k += 1
    end = p["final_s"] if "final_s" in p else S[p.get("final", len(S) - 1)]
    body = f"""
<style>
#title {{ top: 120px; font-size: 92px; font-weight: 800; opacity: 0; }}
#chips {{ position: absolute; left: 150px; right: 150px; top: 260px; display: flex; flex-wrap: wrap; justify-content: center; }}
.chip {{ font-size: 58px; font-weight: 700; padding: 18px 40px; margin: 18px; opacity: 0; display: inline-block; }}
#sub {{ top: 790px; font-size: 60px; font-weight: 700; opacity: 0; }}
</style>
<div id="title" class="c gold">{e(p['title'])}</div>
<div id="chips">{''.join(chips)}</div>
<div id="sub" class="c gold">{e(p.get('sub', ''))}</div>"""
    js.append('tl.fromTo("#title", {opacity:0, y:-30}, {opacity:1, y:0, duration:.6}, .1);')
    js.append(f'tl.to(".chip", {{borderColor:"#ffcf5a", boxShadow:"0 0 40px rgba(255,200,80,.9)", duration:.6}}, {end:.2f});')
    js.append(f'tl.fromTo("#sub", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:.6}}, {end + 0.3:.2f});')
    return body, "\n".join(js)


def t_highlight(p, S, dur):
    """A grid of n dots; a few light up and their names appear beside them."""
    n, hot, names = p["n"], p["hot"], p["names"]
    cols = p.get("cols", 9)
    hot2 = p.get("hot2", [])               # optional second group, own colour (Pinnani Ep7: 27 amber + 2 teal)
    c1, c2 = p.get("hot_color", "#ff4a2a"), p.get("hot2_color", "#2fd0c4")
    ncol = p.get("name_colors", [])        # optional border colour per name box
    dots = "".join(f'<i id="d{i}" class="{"h" if i in hot else ("h2" if i in hot2 else "")}"></i>' for i in range(n))
    rows = "".join(f'<div class="nm box" id="m{j}"' + (f' style="border-color:{ncol[j]}"' if j < len(ncol) and ncol[j] else "") +
                   f'>{e(t)}</div>' for j, t in enumerate(names))
    body = f"""
<style>
#title {{ top: 110px; font-size: 92px; font-weight: 800; opacity: 0; }}
#grid {{ position: absolute; left: 150px; top: {p.get("grid_top", 290)}px; width: {cols * 58}px; display: flex; flex-wrap: wrap; }}
#grid i {{ width: 38px; height: 38px; margin: 10px; border-radius: 50%; background: #c99a3a; opacity: 0; }}
#names {{ position: absolute; left: 900px; top: 300px; width: 900px; }}
.nm {{ font-size: {p.get("name_size", 60)}px; font-weight: 700; padding: 22px 40px; margin-bottom: 34px; opacity: 0; }}
</style>
<div id="title" class="c gold">{e(p['title'])}</div>
<div id="grid">{dots}</div><div id="names">{rows}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    t_names = S[p.get("names_sentence", 1)]
    js = [
        'tl.fromTo("#title", {opacity:0, y:-30}, {opacity:1, y:0, duration:.6}, .1);',
        f'for (let i=0;i<{n};i++) tl.fromTo("#d"+i, {{opacity:0}}, {{opacity:1, duration:.15}}, .3 + 1.2*i/{n});',
        f'tl.to("#grid i:not(.h)", {{opacity:.18, duration:.5}}, {S[p["dim_at"]] if "dim_at" in p else S[0] + 2.2:.2f});',
        f'tl.to("#grid i.h", {{backgroundColor:"{c1}", boxShadow:"0 0 26px {c1}", scale:1.35, duration:.5}}, {S[p["dim_at"]] if "dim_at" in p else S[0] + 2.2:.2f});',
    ]
    if hot2:
        t2 = S[p["hot2_at"]] if "hot2_at" in p else (S[p["dim_at"]] if "dim_at" in p else S[0] + 2.2)
        js.append(f'tl.to("#grid i.h2", {{opacity:1, backgroundColor:"{c2}", boxShadow:"0 0 26px {c2}", scale:1.5, duration:.5}}, {t2 + p.get("hot2_delay", 0):.2f});')
    for j in range(len(names)):
        tj = S[p["names_at"][j]] + 0.2 if "names_at" in p else t_names + 0.2 + j * 1.5
        js.append(f'tl.fromTo("#m{j}", {{opacity:0, x:80}}, {{opacity:1, x:0, duration:.5}}, {tj:.2f});')
    if p.get("tag"):
        js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .6);')
    if "focus" in p:
        js.append(f'tl.to("#m{p["focus"]}", {{scale:1.08, borderColor:"#ff4a2a", boxShadow:"0 0 44px rgba(255,80,40,.85)", duration:.5}}, {S[-1]:.2f});')
    return body, "\n".join(js)


def t_equation(p, S, dur):
    """Rows 'part = meaning' revealed per sentence, then the parts merge into one word.
    Optional knobs (added for Pinnani Ep7): a row may carry a 4th element = extra delay in seconds; keep=True leaves the rows on screen
    (no merge, 'word' not needed); pt_size / mn_size / row_gap / rows_top / title_size for 5 compact rows above y=860."""
    rows = p["rows"]                      # [(sentence_index, part, meaning[, delay_s])]
    r_html = "".join(f'<div class="row" id="r{j}"><span class="pt gold">{e(r[1])}</span><span class="eq">=</span>'
                     f'<span class="mn box">{e(r[2])}</span></div>' for j, r in enumerate(rows))
    pt, mn, gap = p.get("pt_size", 96), p.get("mn_size", 64), p.get("row_gap", 40)
    body = f"""
<style>
#title {{ top: {p.get("title_top", 110)}px; font-size: {p.get("title_size", 80)}px; font-weight: 800; opacity: 0; }}
#rows {{ position: absolute; left: 0; right: 0; top: {p.get("rows_top", 270)}px; }}
.row {{ display: flex; justify-content: center; align-items: center; margin-bottom: {gap}px; opacity: 0; }}
.pt {{ font-size: {pt}px; font-weight: 800; width: 380px; text-align: right; }}
.eq {{ font-size: {int(pt * 0.83)}px; color: #ffd56a; margin: 0 40px; }}
.mn {{ font-size: {mn}px; font-weight: 700; padding: 14px 44px; min-width: 300px; text-align: center; }}
#word {{ top: 340px; font-size: 170px; font-weight: 800; opacity: 0; }}
#sub {{ top: 600px; font-size: 56px; font-weight: 700; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p['title'])}</div>
<div id="rows">{r_html}</div>
<div id="word" class="c gold">{e(p.get('word', ''))}</div>
<div id="sub" class="c white">{e(p.get('sub', ''))}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    js = ['tl.fromTo("#title", {opacity:0, y:-30}, {opacity:1, y:0, duration:.6}, .1);']
    for j, r in enumerate(rows):
        js.append(f'tl.fromTo("#r{j}", {{opacity:0, x:-60}}, {{opacity:1, x:0, duration:.5}}, {S[r[0]] + 0.1 + (r[3] if len(r) > 3 else 0):.2f});')
    if p.get("keep"):
        if p.get("tag"):
            js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .5);')
        return body, "\n".join(js)
    tm = S[p.get("merge", len(S) - 1)]
    js += [f'tl.to("#rows", {{opacity:0, scale:.85, duration:.5}}, {tm:.2f});',
           f'tl.to("#title", {{opacity:0, duration:.4}}, {tm:.2f});',
           f'tl.fromTo("#word", {{opacity:0, scale:.6}}, {{opacity:1, scale:1, duration:.7, ease:"back.out(1.7)"}}, {tm + 0.4:.2f});',
           f'tl.fromTo("#sub", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:.6}}, {tm + 1.0:.2f});']
    if p.get("tag"):
        js.append(f'tl.fromTo("#tg", {{opacity:0}}, {{opacity:1, duration:.5}}, {tm + 1.0:.2f});')
    return body, "\n".join(js)


def t_stack(p, S, dur):
    """One long bar built from stacked segments (a split of a whole): each segment grows in on its sentence and gets a
    value + name label underneath (labels alternate between two rows so narrow neighbours never collide). Added for Pinnani Ep7.
    p: title, total_label, segs [(name, value, sentence_index, delay_s[, colour])], prefix, indian, approx, tag, foot (text, sentence, delay_s)."""
    segs = p["segs"]
    total = p.get("total") or sum(sg[1] for sg in segs)
    x0, bw, by, bh = 210, 1500, 270, 140
    pal = ["#2fb5c4", "#7fe0d0", "#b98a2a", "#ffd56a", "#ff6a3a"]
    h, cx, acc = [], [], 0
    for k, sg in enumerate(segs):
        w = int(round(bw * sg[1] / total))
        left = x0 + int(round(bw * acc / total))
        acc += sg[1]
        col = sg[4] if len(sg) > 4 else pal[k % len(pal)]
        ctr = left + w // 2
        row_top = 450 if k % 2 == 0 else 600
        val = f'{"~" if p.get("approx") else ""}{p.get("prefix", "")}{_indian(int(sg[1])) if p.get("indian") else sg[1]}'
        h.append(f'<div class="sg" id="s{k}" style="left:{left}px;width:{w - 4}px;background:{col}"></div>'
                 f'<div class="cn" id="n{k}" style="left:{ctr - 1}px;top:{by + bh}px;height:{row_top - by - bh}px"></div>'
                 f'<div class="lbl" id="l{k}" style="left:{ctr - 230}px;top:{row_top}px"><div class="vv gold">{e(val)}</div>'
                 f'<div class="nn white">{e(sg[0])}</div></div>')
    body = f"""
<style>
#title {{ top: 80px; font-size: {p.get("title_size", 70)}px; font-weight: 800; opacity: 0; }}
#tot {{ top: 185px; font-size: 54px; font-weight: 800; opacity: 0; }}
#frame {{ position: absolute; left: {x0 - 4}px; top: {by - 4}px; width: {bw + 8}px; height: {bh + 8}px; border-radius: 16px;
          border: 4px solid rgba(255,214,120,.55); opacity: 0; }}
.sg {{ position: absolute; top: {by}px; height: {bh}px; border-radius: 10px; transform-origin: left center; opacity: 0;
       box-shadow: 0 0 22px rgba(255,214,120,.35); }}
.cn {{ position: absolute; width: 3px; background: rgba(255,246,224,.7); transform-origin: top center; opacity: 0; }}
.lbl {{ position: absolute; width: 460px; text-align: center; opacity: 0; }}
.vv {{ font-size: 58px; font-weight: 800; line-height: 76px; }}
.nn {{ font-size: 38px; font-weight: 700; line-height: 50px; }}
#foot {{ top: 765px; font-size: 46px; font-weight: 800; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
<div id="tot" class="c gold">{e(p.get('total_label', ''))}</div>
<div id="frame"></div>
{''.join(h)}
<div id="foot" class="c gold">{e(p['foot'][0]) if p.get('foot') else ''}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    js = ['tl.fromTo("#title", {opacity:0, y:-30}, {opacity:1, y:0, duration:.6}, .1);',
          'tl.fromTo("#tot", {opacity:0, y:-20}, {opacity:1, y:0, duration:.6}, .4);',
          'tl.fromTo("#frame", {opacity:0}, {opacity:1, duration:.6}, .4);']
    if p.get("tag"):
        js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .6);')
    for k, sg in enumerate(segs):
        t = S[sg[2]] + (sg[3] if len(sg) > 3 else 0)
        js += [f'tl.fromTo("#s{k}", {{opacity:1, scaleX:0}}, {{opacity:1, scaleX:1, duration:1.0, ease:"power2.out"}}, {t:.2f});',
               f'tl.fromTo("#n{k}", {{opacity:1, scaleY:0}}, {{opacity:1, scaleY:1, duration:.5}}, {t + 0.5:.2f});',
               f'tl.fromTo("#l{k}", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6, ease:"power2.out"}}, {t + 0.7:.2f});']
    if p.get("foot"):
        f = p["foot"]
        js.append(f'tl.fromTo("#foot", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6}}, {S[f[1]] + (f[2] if len(f) > 2 else 0):.2f});')
    return body, "\n".join(js)


def t_tiles(p, S, dur):
    """A row of tiles; chosen tiles light up with a caption, optional lamp flame at the end."""
    tiles = p["tiles"]                    # [label]
    lit = p["lit"]                        # [(tile_index, sentence_index, caption)]
    t_html = "".join(f'<div class="tl box" id="t{j}"><div class="lb">{e(t)}</div><div class="cp" id="p{j}"></div></div>'
                     for j, t in enumerate(tiles))
    caps = {j: c for j, _, c in lit}
    for j, c in caps.items():
        t_html = t_html.replace(f'<div class="cp" id="p{j}"></div>', f'<div class="cp" id="p{j}">{e(c)}</div>')
    body = f"""
<style>
#title {{ top: 110px; font-size: {p.get("title_size", 92)}px; font-weight: 800; opacity: 0; }}
#tiles {{ position: absolute; left: 0; right: 0; top: {p.get("tiles_top", 300)}px; display: flex; justify-content: center; }}
.tl {{ width: {p.get("tw", 320)}px; height: {p.get("th", 260)}px; margin: 0 14px; display: flex; flex-direction: column; align-items: center;
       justify-content: center; opacity: 0; text-align: center;{" border-radius: 150px 150px 14px 14px;" if p.get("door") else ""} }}
.lb {{ font-size: {p.get("lb_size", 54)}px; font-weight: 800; }}
.cp {{ font-size: 34px; margin-top: 18px; color: #ffe1a0; opacity: 0; }}
#lamp {{ position: absolute; left: 910px; top: 600px; width: 100px; height: 200px; opacity: 0; }}
#flame {{ position: absolute; left: 30px; top: 0; width: 40px; height: 90px; border-radius: 50% 50% 50% 50% / 70% 70% 30% 30%;
          background: radial-gradient(ellipse at 50% 75%, #fff8d0 0%, #ffd040 35%, #ff7a10 70%, rgba(255,80,0,0) 100%);
          transform-origin: 50% 100%; filter: drop-shadow(0 0 22px rgba(255,170,40,.95)); }}
#base {{ position: absolute; left: 5px; top: 92px; width: 90px; height: 34px; border-radius: 0 0 50px 50px; background: #b07a1c; }}
#lt {{ top: 820px; font-size: 44px; opacity: 0; }}
</style>
<div id="title" class="c gold">{e(p['title'])}</div>
<div id="tiles">{t_html}</div>
{"".join(f'<div class="c white ft" id="ft{k}" style="top:{p.get("foot_top", 650)}px;font-size:50px;font-weight:800;opacity:0;{"color:" + p["foot_color"] + ";" if p.get("foot_color") else ""}">{e(f[0])}</div>' for k, f in enumerate(p.get("foots", [])))}
<div id="lamp"><div id="flame"></div><div id="base"></div></div>
<div id="lt" class="c white">{e(p.get('lamp_caption', ''))}</div>"""
    tb = S[p["tiles_at"]] + 0.2 if "tiles_at" in p else 0.5     # tiles_at: sentence on which the tiles appear
    js = [f'tl.fromTo("#title", {{opacity:0, y:-30}}, {{opacity:1, y:0, duration:.6}}, {max(0.1, tb - 0.4):.2f});']
    if p.get("tag"):
        body += f'<div class="tag" id="tg">{e(p["tag"])}</div>'
        js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .5);')
    for j in range(len(tiles)):
        js.append(f'tl.fromTo("#t{j}", {{opacity:0, y:40}}, {{opacity:1, y:0, duration:.4}}, {tb + j * p.get("tile_gap", 0.25):.2f});')
    for k, f in enumerate(p.get("foots", [])):                   # foots: [(text, sentence_index[, delay_s])]
        js.append(f'tl.fromTo("#ft{k}", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6}}, {S[f[1]] + (f[2] if len(f) > 2 else 0.1):.2f});')
        if k:
            js.append(f'tl.to("#ft{k - 1}", {{opacity:0, duration:.4}}, {S[f[1]] + (f[2] if len(f) > 2 else 0.1) - 0.1:.2f});')
    for j, si, _ in lit:
        t = S[si] + p.get("lit_delay", 1.6)
        js.append(f'tl.to("#t{j}", {{borderColor:"#ff4a2a", boxShadow:"0 0 44px rgba(255,80,40,.85)", scale:1.04, duration:.5}}, {t:.2f});')
        js.append(f'tl.fromTo("#p{j}", {{opacity:0}}, {{opacity:1, duration:.5}}, {t + 0.2:.2f});')
    if p.get("lamp_sentence") is not None:
        t = S[p["lamp_sentence"]]
        js.append(f'tl.to("#tiles", {{y:-60, scale:.85, duration:.6}}, {t:.2f});')
        js.append(f'tl.fromTo("#lamp", {{opacity:0}}, {{opacity:1, duration:.6}}, {t + 0.3:.2f});')
        js.append(f'tl.fromTo("#lt", {{opacity:0}}, {{opacity:1, duration:.6}}, {t + 0.8:.2f});')
        js.append(f"""for (let k=0;k<Math.floor(({dur:.2f}-{t:.2f})/0.35);k++)
  tl.to("#flame", {{rotation: (k%2? -6: 7), scaleY: (k%3? 1.08: .94), scaleX: (k%2? .94: 1.05), duration:.33, ease:"sine.inOut"}}, {t:.2f}+k*.35);""")
    return body, "\n".join(js)


def t_counter(p, S, dur):
    """'Day 1..n' counter with n lamps lighting, then a big line and an equation line."""
    n = p["n"]
    lamps = "".join(f'<i id="l{i}"></i>' for i in range(n))
    nums = "".join(f'<b id="k{i}">{e(p["unit"])} {i + 1}</b>' for i in range(n))
    a, b, c = S[0], S[p.get("big_sentence", 1)], S[p.get("eq_sentence", 2)]
    body = f"""
<style>
#cnt {{ position: absolute; left: 0; right: 0; top: 150px; height: 170px; }}
#cnt b {{ position: absolute; left: 0; right: 0; text-align: center; font-size: 130px; font-weight: 800; color: #fff3d0;
          text-shadow: 0 0 30px rgba(255,160,40,.8); opacity: 0; }}
#lamps {{ position: absolute; left: 0; right: 0; top: 390px; display: flex; justify-content: center; }}
#lamps i {{ width: 60px; height: 90px; margin: 0 34px; border-radius: 50% 50% 50% 50% / 70% 70% 30% 30%; opacity: .15;
            background: radial-gradient(ellipse at 50% 75%, #fff8d0 0%, #ffd040 35%, #ff7a10 70%, rgba(255,80,0,0) 100%); }}
#big {{ top: 540px; font-size: 120px; font-weight: 800; opacity: 0; }}
#eq {{ top: 720px; font-size: 64px; font-weight: 700; opacity: 0; }}
</style>
<div id="cnt">{nums}</div><div id="lamps">{lamps}</div>
<div id="big" class="c gold">{e(p['big'])}</div>
<div id="eq" class="c white">{e(p['eq'])}</div>"""
    span = max(1.5, b - a - 0.6)
    js = [f"""for (let i=0;i<{n};i++) {{
  const t = {a + 0.3:.2f} + {span:.2f}*i/{n};
  tl.set("#k"+i, {{opacity:1}}, t); if (i<{n - 1}) tl.set("#k"+i, {{opacity:0}}, {a + 0.3:.2f} + {span:.2f}*(i+1)/{n});
  tl.to("#l"+i, {{opacity:1, filter:"drop-shadow(0 0 18px rgba(255,170,40,1))", duration:.3}}, t);
}}""",
          f'tl.fromTo("#big", {{opacity:0, scale:.7}}, {{opacity:1, scale:1, duration:.6, ease:"back.out(1.7)"}}, {b:.2f});',
          f'tl.fromTo("#eq", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:.6}}, {c + 0.2:.2f});']
    return body, "\n".join(js)


def t_echo(p, S, dur):
    """An intro line, then a phrase that repeats and stacks like echoing days, then the resulting name."""
    reps = p.get("reps", 6)
    lines = "".join(f'<div class="ec white" id="e{i}" style="top:{250 + i * 78}px">{e(p["phrase"])}</div>' for i in range(reps))
    body = f"""
<style>
#intro {{ top: 120px; font-size: 64px; font-weight: 700; opacity: 0; }}
.ec {{ position: absolute; left: 0; right: 0; text-align: center; font-size: {p.get("phrase_size", 66)}px; font-weight: 700; opacity: 0; }}
#name {{ top: 380px; font-size: {p.get("name_size", 150)}px; font-weight: 800; opacity: 0; }}
#nsub {{ top: 600px; font-size: 52px; opacity: 0; }}
</style>
<div id="intro" class="c white">{e(p['intro'])}</div>
{lines}
<div id="name" class="c gold">{e(p['name'])}</div>
<div id="nsub" class="c white">{e(p.get('name_sub', ''))}</div>"""
    t0, tn = p["phrase_at"], p["name_at"]
    step = (tn - 0.6 - t0) / reps
    js = ['tl.fromTo("#intro", {opacity:0, y:-20}, {opacity:1, y:0, duration:.6}, .2);']
    for i in range(reps):
        js.append(f'tl.fromTo("#e{i}", {{opacity:0, x:-40}}, {{opacity:{max(0.25, 1 - i * 0.14):.2f}, x:0, duration:.4}}, {t0 + i * step:.2f});')
    js += [f'tl.to(".ec, #intro", {{opacity:0, duration:.5}}, {tn - 0.3:.2f});',
           f'tl.fromTo("#name", {{opacity:0, scale:.6}}, {{opacity:1, scale:1, duration:.7, ease:"back.out(1.7)"}}, {tn:.2f});',
           f'tl.fromTo("#nsub", {{opacity:0}}, {{opacity:1, duration:.6}}, {tn + 0.6:.2f});']
    return body, "\n".join(js)


def t_columns(p, S, dur):
    """Side-by-side columns (name over a line), one per sentence. Knobs added for Kumbakonam: col_w, col_h, cols_top, nm_size, ln_size,
    foot_size, foot_color, tag (chip top right)."""
    cols = p["cols"]                      # [(name, line)]
    c_html = "".join(f'<div class="col box" id="k{j}"><div class="nm gold">{e(a)}</div><div class="ln">{e(b)}</div></div>'
                     for j, (a, b) in enumerate(cols))
    body = f"""
<style>
#title {{ top: 120px; font-size: {p.get("title_size", 84)}px; font-weight: 800; opacity: 0; }}
#cols {{ position: absolute; left: 0; right: 0; top: {p.get("cols_top", 300)}px; display: flex; justify-content: center; }}
.col {{ width: {p.get("col_w", 520)}px; height: {p.get("col_h", 420)}px; margin: 0 22px; display: flex; flex-direction: column; align-items: center;
        justify-content: center; text-align: center; opacity: 0; }}
.nm {{ font-size: {p.get("nm_size", 66)}px; font-weight: 800; margin-bottom: 30px; }}
.ln {{ font-size: {p.get("ln_size", 54)}px; font-weight: 700; color: #fff3d0; line-height: 1.3; padding: 0 30px; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
<div id="cols">{c_html}</div>
<div id="foot" class="c" style="top:{p.get("foot_top", 770)}px;font-size:{p.get("foot_size", 56)}px;font-weight:800;opacity:0;color:{p.get("foot_color", "#ffd56a")}">{e(p["foot"][0]) if p.get("foot") else ""}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    T = p["col_s"] if "col_s" in p else ([S[k] for k in p["col_at"]] if "col_at" in p else S)
    js = ['tl.fromTo("#title", {opacity:0}, {opacity:1, duration:.5}, .1);']
    if p.get("tag"):
        js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .5);')
    for j in range(len(cols)):
        js.append(f'tl.fromTo("#k{j}", {{opacity:0, y:60}}, {{opacity:1, y:0, duration:.55, ease:"power2.out"}}, {T[j] + 0.1:.2f});')
        js.append(f'tl.to("#k{j}", {{borderColor:"#ff4a2a", boxShadow:"0 0 44px rgba(255,80,40,.85)", duration:.4}}, {T[j] + 0.4:.2f});')
        if j:
            js.append(f'tl.to("#k{j - 1}", {{borderColor:"#d9a227", boxShadow:"0 0 24px rgba(255,190,60,.35)", duration:.4}}, {T[j] + 0.4:.2f});')
    if p.get("foot"):                                             # foot: (text, sentence_index[, delay_s])
        f = p["foot"]
        js.append(f'tl.fromTo("#foot", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6}}, {S[f[1]] + (f[2] if len(f) > 2 else 0.2):.2f});')
    js.append(f'tl.to(".col", {{borderColor:"#ffcf5a", boxShadow:"0 0 40px rgba(255,200,80,.9)", duration:.5}}, {dur - 1.2:.2f});')
    return body, "\n".join(js)



def _indian(n):
    """12000 -> 12,000 (Indian grouping for 5+ digits)."""
    t = str(n)
    if len(t) <= 3:
        return t
    head, tail = t[:-3], t[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def t_bignum(p, S, dur):
    """A huge number counting up (ease-out), label under it; optional first number shown then struck out."""
    n, steps = p["n"], p.get("steps", 36)
    at = S[p["at"]] + p.get("delay", 0.4) if isinstance(p.get("at"), int) else p.get("at_s", 1.0)
    span = p.get("span", 2.0)
    vals = sorted({round(n * (1 - (1 - k / steps) ** 3)) for k in range(1, steps + 1)})
    fmt = str if p.get("plain") else _indian   # plain=True for years (no 1,971 grouping)
    if p.get("dec"):                           # dec=2: n=234 counts up as 2.34 (decimal percentages)
        fmt = lambda v, d=p["dec"]: f"{v / 10 ** d:.{d}f}"
    nums = "".join(f'<b id="k{i}">{fmt(v)}</b>' for i, v in enumerate(vals))
    first = p.get("first")
    body = f"""
<style>
#title {{ top: 120px; font-size: 76px; font-weight: 800; opacity: 0; }}
#num {{ position: absolute; left: 0; right: 0; top: 270px; height: 330px; }}
#num b {{ position: absolute; left: 0; right: 0; text-align: center; font-size: 300px; line-height: 330px; font-weight: 800; color: #ff3b2f;
          -webkit-text-stroke: 6px #fff2c0; text-shadow: 0 0 40px rgba(255,80,30,.9); opacity: 0; }}
#first {{ position: absolute; left: 0; right: 0; top: 270px; text-align: center; font-size: 300px; line-height: 330px; font-weight: 800;
          color: #fff3d0; opacity: 0; }}
#strike {{ position: absolute; left: 610px; width: 700px; top: 430px; height: 18px; background: #ff3b2f; transform-origin: left center; opacity: 0; }}
#label {{ top: 640px; font-size: 86px; font-weight: 800; opacity: 0; }}
#sub, #sub2 {{ top: 770px; font-size: 54px; font-weight: 700; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
{f'<div id="first">{e(first)}</div><div id="strike"></div>' if first else ''}
<div id="num">{nums}</div>
<div id="label" class="c gold">{e(p['label'])}</div>
<div id="sub" class="c white">{e(p.get('sub', ''))}</div>
<div id="sub2" class="c gold">{e(p.get('sub2', ''))}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    js = ['tl.fromTo("#title", {opacity:0, y:-30}, {opacity:1, y:0, duration:.6}, .2);']
    if first:
        fa = S[p.get("first_at", 0)] + 0.3
        js += [f'tl.fromTo("#first", {{opacity:0, scale:.8}}, {{opacity:1, scale:1, duration:.5}}, {fa:.2f});',
               f'tl.fromTo("#strike", {{opacity:1, scaleX:0}}, {{opacity:1, scaleX:1, duration:.4}}, {at - 0.9:.2f});',
               f'tl.to("#first, #strike", {{opacity:0, duration:.4}}, {at - 0.3:.2f});']
    js.append(f"""for (let i=0;i<{len(vals)};i++) {{
  const t = {at:.2f} + {span:.2f}*i/{len(vals)};
  tl.set("#k"+i, {{opacity:1}}, t); if (i<{len(vals) - 1}) tl.set("#k"+i, {{opacity:0}}, {at:.2f} + {span:.2f}*(i+1)/{len(vals)});
}}""")
    js += [f'tl.fromTo("#num", {{scale:1}}, {{scale:1.12, duration:.18, yoyo:true, repeat:1}}, {at + span:.2f});',
           f'tl.fromTo("#label", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:.6}}, {at + span + 0.2:.2f});',
           f'tl.fromTo("#sub", {{opacity:0}}, {{opacity:1, duration:.6}}, {p["sub_s"] if "sub_s" in p else (S[p["sub_at"]] if "sub_at" in p else at + span + 0.8):.2f});']
    if p.get("sub2"):                          # second line replaces the first at sub2_at (sentence) / sub2_s (seconds on the clip clock)
        t2 = p["sub2_s"] if "sub2_s" in p else S[p["sub2_at"]]
        js += [f'tl.to("#sub", {{opacity:0, duration:.4}}, {t2:.2f});',
               f'tl.fromTo("#sub2", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6}}, {t2 + 0.2:.2f});']
    if p.get("tag"):
        js.append(f'tl.fromTo("#tg", {{opacity:0}}, {{opacity:1, duration:.5}}, {at:.2f});')
    return body, "\n".join(js)


def t_river(p, S, dur):
    """Schematic (not a map): a river flowing in from the left, splitting into two branches around an island and joining again."""
    phase = p.get("phase", 1)
    lab = p["labels"]   # {"split": .., "north": .., "south": .., "island": ..}
    body = f"""
<style>
#title {{ top: 70px; font-size: 76px; font-weight: 800; opacity: 0; }}
#reveal {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; overflow: hidden; }}
#rv {{ position: absolute; left: 0; top: 0; }}
.lbl {{ position: absolute; font-size: 54px; font-weight: 800; opacity: 0; }}
#island {{ opacity: 0; transform-origin: 1100px 540px; }}
#isl {{ position: absolute; left: 0; right: 0; top: 505px; text-align: center; font-size: 66px; font-weight: 800; opacity: 0; }}
#note {{ position: absolute; right: 60px; bottom: 210px; font-size: 30px; color: #ffe6a8; opacity: .75; }}
</style>
<div id="title" class="c gold">{e(p.get('title', ''))}</div>
<div id="reveal"><svg id="rv" width="1920" height="1080" viewBox="0 0 1920 1080">
  <defs><linearGradient id="w" x1="0" x2="1"><stop offset="0" stop-color="#2a8fd0"/><stop offset="1" stop-color="#7fd3ff"/></linearGradient></defs>
  <path d="M -20 560 C 250 560 400 545 560 540" stroke="url(#w)" stroke-width="46" fill="none" stroke-linecap="round"/>
  <path d="M 560 540 C 760 520 820 330 1100 330 C 1380 330 1460 520 1660 540 C 1760 548 1850 552 1960 552" stroke="url(#w)" stroke-width="30" fill="none" stroke-linecap="round"/>
  <path d="M 560 540 C 760 560 820 750 1100 750 C 1380 750 1460 560 1660 540" stroke="url(#w)" stroke-width="30" fill="none" stroke-linecap="round"/>
  <g id="island"><path d="M 600 540 C 780 520 830 360 1100 360 C 1370 360 1430 520 1620 540 C 1430 560 1370 720 1100 720 C 830 720 780 560 600 540 Z"
     fill="#2f7a3a" stroke="#ffd56a" stroke-width="5"/></g>
</svg></div>
<div class="lbl gold" id="ls" style="left:300px;top:610px">{e(lab['split'])}</div>
<div class="lbl white" id="ln" style="left:960px;top:240px">{e(lab['north'])}</div>
<div class="lbl white" id="lso" style="left:990px;top:780px">{e(lab['south'])}</div>
<div id="isl" class="gold">{e(lab['island'])}</div>
<div id="note">{e(p.get('note', 'வரைபடம் அல்ல — விளக்கப் படம்'))}</div>"""
    js = ['tl.fromTo("#title", {opacity:0, y:-30}, {opacity:1, y:0, duration:.6}, .1);']
    if phase == 1:
        js += [f'tl.fromTo("#reveal", {{width:0}}, {{width:600, duration:2.0, ease:"none"}}, .3);',
               f'tl.fromTo("#ls", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.5}}, 1.8);',
               f'tl.to("#reveal", {{width:1920, duration:{max(2.0, S[2] - 2.6):.2f}, ease:"none"}}, 2.4);',
               f'tl.fromTo("#lso", {{opacity:0}}, {{opacity:1, duration:.5}}, {S[1] + 0.3:.2f});',
               f'tl.fromTo("#ln", {{opacity:0}}, {{opacity:1, duration:.5}}, {S[2] + 0.3:.2f});']
    else:
        js += ['tl.set("#ls, #ln, #lso", {opacity:1}, 0);',
               f'tl.fromTo("#island", {{opacity:0, scale:.6}}, {{opacity:1, scale:1, duration:1.0, ease:"back.out(1.4)"}}, {S[1] - 0.6:.2f});',
               f'tl.fromTo("#isl", {{opacity:0, scale:.6}}, {{opacity:1, scale:1, duration:.7, ease:"back.out(1.7)"}}, {S[1] + 0.8:.2f});']
    return body, "\n".join(js)


def t_walls(p, S, dur):
    """Seven concentric walls drawn from outside in, then gopuram markers on them."""
    n = p.get("n", 7)
    rects, marks = [], []
    for i in range(n):
        w, h = 1180 - i * 150, 640 - i * 80
        x, y = (1920 - w) // 2, 240 + i * 40
        rects.append(f'<div class="wall" id="w{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>')
    G = p.get("gopurams", 21)
    ox, oy, ow, oh = (1920 - 1180) // 2, 240, 1180, 640
    per = 2 * (ow + oh)
    for k in range(G):
        d = per * (k + 0.5) / G
        if d < ow:
            mx, my = ox + d, oy
        elif d < ow + oh:
            mx, my = ox + ow, oy + d - ow
        elif d < 2 * ow + oh:
            mx, my = ox + ow - (d - ow - oh), oy + oh
        else:
            mx, my = ox, oy + oh - (d - 2 * ow - oh)
        marks.append(f'<i class="gp" id="g{k}" style="left:{mx - 14:.0f}px;top:{my - 30:.0f}px"></i>')
    k = G
    body = f"""
<style>
.wall {{ position: absolute; border: 6px solid #ffd56a; border-radius: 6px; box-shadow: 0 0 18px rgba(255,200,80,.6); opacity: 0; }}
.gp {{ position: absolute; width: 0; height: 0; border-left: 14px solid transparent; border-right: 14px solid transparent;
       border-bottom: 34px solid #ff6a2a; filter: drop-shadow(0 0 8px rgba(255,90,40,.9)); opacity: 0; }}
#c1 {{ top: 60px; font-size: 70px; font-weight: 800; opacity: 0; }}
#sub {{ top: 920px; font-size: 48px; opacity: 0; }}
</style>
{''.join(rects)}{''.join(marks)}
<div id="c1" class="c gold"></div>
<div id="t0" class="c gold" style="top:60px;font-size:70px;font-weight:800;opacity:0">{e(p['labels'][0])}</div>
<div id="t1" class="c gold" style="top:60px;font-size:70px;font-weight:800;opacity:0">{e(p['labels'][1])}</div>
<div id="t2" class="c gold" style="top:60px;font-size:70px;font-weight:800;opacity:0">{e(p['labels'][2])}</div>
<div id="sub" class="c white">{e(p.get('sub', ''))}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    js = [f'for (let i=0;i<{n};i++) tl.fromTo("#w"+i, {{opacity:0, scale:1.15}}, {{opacity:1, scale:1, duration:.35}}, {S[0] + 0.2:.2f} + i*0.28);',
          f'tl.fromTo("#t0", {{opacity:0}}, {{opacity:1, duration:.4}}, {S[0]:.2f});',
          f'tl.to("#t0", {{opacity:0, duration:.3}}, {S[1] - 0.2:.2f});',
          f'tl.fromTo("#t1", {{opacity:0}}, {{opacity:1, duration:.4}}, {S[1]:.2f});',
          f'tl.to(".wall", {{backgroundColor:"rgba(255,213,106,.07)", duration:.6}}, {S[1]:.2f});',
          f'tl.to("#t1", {{opacity:0, duration:.3}}, {S[2] - 0.2:.2f});',
          f'tl.fromTo("#t2", {{opacity:0}}, {{opacity:1, duration:.4}}, {S[2]:.2f});',
          f'for (let i=0;i<{k};i++) tl.fromTo("#g"+i, {{opacity:0, scale:.2}}, {{opacity:1, scale:1, duration:.2}}, {S[2] + 0.2:.2f} + i*0.08);',
          f'tl.fromTo("#sub", {{opacity:0}}, {{opacity:1, duration:.6}}, {S[3] if len(S) > 3 else S[-1]:.2f});']
    if p.get("tag"):
        js.append(f'tl.fromTo("#tg", {{opacity:0}}, {{opacity:1, duration:.5}}, {S[3] if len(S) > 3 else S[-1]:.2f});')
    return body, "\n".join(js)


def t_tiers(p, S, dur):
    """A gopuram silhouette rising tier by tier with a counter, plus a height ruler."""
    n = p.get("n", 13)
    tiers, base_w, top_w, H0, y0 = [], 620, 150, 46, 900
    for i in range(n):
        w = base_w - (base_w - top_w) * i / (n - 1)
        x = 760 - w / 2
        y = y0 - (i + 1) * H0
        tiers.append(f'<div class="tr" id="r{i}" style="left:{x:.0f}px;top:{y}px;width:{w:.0f}px;height:{H0 - 4}px"></div>')
    nums = "".join(f'<b id="k{i}">{i + 1}</b>' for i in range(n))
    top_y = y0 - n * H0
    body = f"""
<style>
.tr {{ position: absolute; background: linear-gradient(180deg, #ffd56a, #b9781a); border-radius: 4px; opacity: 0;
       box-shadow: 0 0 14px rgba(255,190,60,.5); }}
#kal {{ position: absolute; left: 744px; top: {top_y - 70}px; width: 32px; height: 64px; border-radius: 50% 50% 8px 8px; background: #ffe58a; opacity: 0; }}
#ruler {{ position: absolute; left: 1150px; top: {top_y - 70}px; width: 10px; height: {y0 - top_y + 70}px; background: #fff3d0; transform-origin: center bottom; opacity: 0; }}
#feet {{ position: absolute; left: 1200px; top: {top_y + 120}px; font-size: 120px; font-weight: 800; opacity: 0; }}
#cnt {{ position: absolute; left: 1200px; top: {top_y + 300}px; width: 600px; height: 140px; }}
#cnt b {{ position: absolute; left: 0; font-size: 96px; font-weight: 800; color: #fff3d0; opacity: 0; }}
#cntl {{ position: absolute; left: 1330px; top: {top_y + 325}px; font-size: 60px; font-weight: 700; opacity: 0; }}
#title {{ top: 40px; font-size: 76px; font-weight: 800; opacity: 0; }}
#sub {{ position: absolute; left: 1200px; top: {top_y + 480}px; width: 660px; font-size: 44px; line-height: 1.3; opacity: 0; }}
</style>
<div id="title" class="c gold">{e(p.get('title', ''))}</div>
{''.join(tiers)}<div id="kal"></div><div id="ruler"></div>
<div id="feet" class="gold">{e(p['height'])}</div>
<div id="cnt">{nums}</div><div id="cntl" class="white">{e(p.get('unit', 'நிலைகள்'))}</div>
<div id="sub" class="white">{e(p.get('sub', ''))}</div>"""
    t_rise = S[p.get("tiers_at", 2)]
    js = ['tl.fromTo("#title", {opacity:0, y:-30}, {opacity:1, y:0, duration:.6}, .1);',
          f'for (let i=0;i<{n};i++) tl.fromTo("#r"+i, {{opacity:0, y:20}}, {{opacity:.35, y:0, duration:.25}}, .4 + i*0.12);',
          f'tl.fromTo("#kal", {{opacity:0}}, {{opacity:.35, duration:.3}}, {0.4 + n * 0.12:.2f});',
          f'tl.fromTo("#ruler", {{opacity:0, scaleY:0}}, {{opacity:1, scaleY:1, duration:1.2}}, {S[1]:.2f});',
          f'tl.fromTo("#feet", {{opacity:0, x:40}}, {{opacity:1, x:0, duration:.6}}, {S[1] + 0.6:.2f});',
          f"""for (let i=0;i<{n};i++) {{
  const t = {t_rise:.2f} + 0.16*i;
  tl.to("#r"+i, {{opacity:1, duration:.15}}, t);
  tl.set("#k"+i, {{opacity:1}}, t); if (i<{n - 1}) tl.set("#k"+i, {{opacity:0}}, t + 0.16);
}}""",
          f'tl.to("#kal", {{opacity:1, duration:.2}}, {t_rise + 0.16 * n:.2f});',
          f'tl.fromTo("#cntl", {{opacity:0}}, {{opacity:1, duration:.4}}, {t_rise:.2f});',
          f'tl.fromTo("#sub", {{opacity:0}}, {{opacity:1, duration:.6}}, {S[3] if len(S) > 3 else S[-1]:.2f});']
    return body, "\n".join(js)


def t_bars(p, S, dur):
    """Two (or more) horizontal bars growing to their values, one per sentence.
    Optional knobs (added for Pinnani Ep7): row_top/row_h/label_size/vsize/bar_h/bar_w for 3-4 rows above y=860;
    prefix ('ரூ. ') and indian=True format the value; a row may carry a 4th element = extra delay in seconds;
    tag chip; callouts [[text, sentence, delay_s, top_px, size_px, 'gold'|'white']].
    Added for Kumbakonam: a row's 5th element is the value text printed instead of the number (a range such as '≈ 6–7 கி.மீ')."""
    rows = p["rows"]          # [(label, value, sentence_index[, delay_s[, value_text]])]
    mx = max(r[1] for r in rows)
    top0, step = p.get("row_top", 330), p.get("row_h", 230)
    ls, vs, bh = p.get("label_size", 56), p.get("vsize", 76), p.get("bar_h", 70)
    bw = p.get("bar_w", 760)

    def vtxt(v):
        t = _indian(int(v)) if p.get("indian") and float(v).is_integer() else str(v)
        return f'{p.get("prefix", "")}{t} {p.get("unit", "")}'.rstrip()
    r_html = "".join(f'<div class="rw" id="row{j}" style="top:{top0 + j * step}px"><div class="lb white">{e(r[0])}</div>'
                     f'<div class="bar" id="b{j}" style="width:{max(6, int(bw * r[1] / mx))}px"></div><div class="vl gold" id="v{j}">{e(r[4]) if len(r) > 4 and r[4] else e(vtxt(r[1]))}</div></div>'
                     for j, r in enumerate(rows))
    co = p.get("callouts", [])
    c_html = "".join(f'<div class="co c {c[5] if len(c) > 5 else "gold"}" id="co{k}" style="top:{c[3]}px;font-size:{c[4]}px">{e(c[0])}</div>'
                     for k, c in enumerate(co))
    body = f"""
<style>
#title {{ top: {p.get("title_top", 120)}px; font-size: {p.get("title_size", 80)}px; font-weight: 800; opacity: 0; }}
.rw {{ position: absolute; left: 120px; right: 120px; height: {step - 30}px; opacity: 0; white-space: nowrap; }}
.lb {{ font-size: {ls}px; font-weight: 700; margin-bottom: {18 if ls > 50 else 6}px; }}
.bar {{ height: {bh}px; border-radius: 12px; background: linear-gradient(90deg, #d9a227, #ffd56a); transform-origin: left center;
        box-shadow: 0 0 22px rgba(255,190,60,.6); display: inline-block; vertical-align: middle; }}
#b{len(rows) - 1} {{ background: linear-gradient(90deg, #c4261a, #ff6a3a); box-shadow: 0 0 30px rgba(255,80,40,.8); }}
.vl {{ display: inline-block; vertical-align: middle; margin-left: 30px; font-size: {vs}px; font-weight: 800; opacity: 0; }}
.co {{ font-weight: 800; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
{r_html}{c_html}
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    js = ['tl.fromTo("#title", {opacity:0}, {opacity:1, duration:.5}, .1);']
    if p.get("tag"):
        js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .5);')
    for j, r in enumerate(rows):
        v, si = r[1], r[2]
        t = S[si] + 0.2 + (r[3] if len(r) > 3 else 0)
        js += [f'tl.fromTo("#row{j}", {{opacity:0}}, {{opacity:1, duration:.3}}, {t:.2f});',
               f'tl.fromTo("#b{j}", {{scaleX:0}}, {{scaleX:1, duration:{1.0 + 1.6 * v / mx:.2f}, ease:"power2.out"}}, {t + 0.2:.2f});',
               f'tl.fromTo("#v{j}", {{opacity:0}}, {{opacity:1, duration:.4}}, {t + 1.0 + 1.6 * v / mx:.2f});']
    for k, c in enumerate(co):
        js.append(f'tl.fromTo("#co{k}", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:.6, ease:"power2.out"}}, {S[c[1]] + c[2]:.2f});')
    return body, "\n".join(js)


def t_layered(p, S, dur):
    """2.5D opening scene from ONE still split into depth planes (tools/hf_opening.py derives them):
    base (sky, moves least) / subj (midground) / fg (foreground, moves most), plus a cut-out of the glowing wheel that
    spins, a sun glow that dims, a golden halo + rim that grow, drifting mist, sparks, an anamorphic flare, an optional
    hook line and the honesty chip. Every coordinate in p is in output pixels (1920x1080); beat times `at` are seconds
    on this clip's clock (resolved from the TTS word timings by hf_opening.py). Without p['layers'] it falls back to
    the cue's bg.jpg as a single plane, so it also works as a plain HF insert."""
    L = p.get("layers") or {"base": "bg.jpg"}
    fx, fy = p.get("focus", (W / 2, H / 2))
    mo = p.get("motion", {})
    sun, wh, mist, sp = p.get("sun"), p.get("wheel"), p.get("mist"), p.get("sparks") or {}
    beats = p.get("beats", [])
    css = [f".d {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; transform-origin: {fx:.0f}px {fy:.0f}px; }}",
           f".d img.pl {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; }}",
           ".scr { mix-blend-mode: screen; } .mul { mix-blend-mode: multiply; }",
           ".spr { position: absolute; }",
           "#vig { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%); }",
           "#wash { position: absolute; inset: 0; opacity: 0; }",
           "#fade { position: absolute; inset: 0; background: #000; }",
           "#chip { position: absolute; left: 44px; top: 36px; font-family: 'NotoTa', 'Baloo', sans-serif; font-size: 23px; font-weight: 700;"
           " color: #ffe9b8; padding: 7px 18px; border-radius: 22px; border: 1.5px solid rgba(255,214,120,.65); background: rgba(20,9,0,.55); opacity: 0; }",
           ]
    d0, d1, d2, top = [f'<img class="pl" src="{L["base"]}">'], [], [], []
    f0, f1 = [], []   # screen-blended effect planes riding with depth 0 / depth 1
    if sun:
        sr = sun["r"]
        f0.append(f'<div id="sunglow" class="spr" style="left:{sun["x"] - 4 * sr:.0f}px; top:{sun["y"] - 4 * sr:.0f}px; width:{8 * sr:.0f}px; height:{8 * sr:.0f}px">'
                  f'<img id="sunglowI" src="fx_glow.png" style="width:100%; height:100%"></div>')
        d0.append(f'<div id="sundark" class="spr mul" style="left:{sun["x"] - 3 * sr:.0f}px; top:{sun["y"] - 3 * sr:.0f}px; width:{6 * sr:.0f}px; height:{6 * sr:.0f}px;'
                  f' border-radius:50%; background: radial-gradient(circle, rgba(120,116,124,1) 0%, rgba(150,146,154,.8) 26%, rgba(255,255,255,0) 50%); opacity:0"></div>')
    d0.append('<div id="dusk" class="spr mul" style="inset:0; background: linear-gradient(180deg, #5c6a8a 0%, #9aa3b8 60%, #ffffff 100%); opacity:0"></div>')
    if L.get("subj"):
        d1.append(f'<img class="pl" src="{L["subj"]}">')
    if wh:
        wx, wy, wr = wh["x"], wh["y"], wh["r"]
        css.append(f"#wheelA, #wheelI {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; transform-origin: {wx:.0f}px {wy:.0f}px; }}")
        if L.get("wheel"):
            d1.append(f'<div id="wheelI"><div id="wheelA"><img class="pl" src="{L["wheel"]}"></div></div>')
        hs, rs, ms = 6 * wr, 7 * wr, wr / 0.45
        fw = min(2600, 16 * wr)
        f1.append(f'<div id="riseW" class="spr" style="left:0; top:0; width:{W}px; height:{H}px">'
                  f'<div id="haloW" class="spr" style="left:{wx - hs / 2:.0f}px; top:{wy - hs / 2:.0f}px; width:{hs:.0f}px; height:{hs:.0f}px">'
                  f'<img id="haloI" src="fx_glow.png" style="width:100%; height:100%"></div>'
                  f'<img id="rays" class="spr" src="fx_rays.png" style="left:{wx - rs / 2:.0f}px; top:{wy - rs / 2:.0f}px; width:{rs:.0f}px; height:{rs:.0f}px">'
                  f'<img id="rim" class="spr" src="fx_rim.png" style="left:{wx - ms / 2:.0f}px; top:{wy - ms / 2:.0f}px; width:{ms:.0f}px; height:{ms:.0f}px">'
                  f'<img id="flare" class="spr" src="fx_flare.png" style="left:{wx - fw / 2:.0f}px; top:{wy - 60:.0f}px; width:{fw:.0f}px; height:120px"></div>')
    nb, na = sp.get("burst", 0), sp.get("ambient", 0)
    for i in range(na + nb):
        f1.append(f'<img id="k{i}" class="spr" src="fx_spark.png" style="left:-13px; top:-13px; width:26px; height:26px; opacity:0">')
    if L.get("fg"):
        d2.append(f'<img class="pl" src="{L["fg"]}">')
    mist_html = ""
    if mist:
        my, mh = mist["y"], mist.get("h", 360)
        mist_html = (f'<div id="mist" class="d d1 scr" style="opacity:{mist.get("opacity", .4)}">'
                     f'<img id="mistA" class="spr" src="fx_mist.png" style="left:-300px; top:{my - mh / 2:.0f}px; width:2600px; height:{mh:.0f}px">'
                     f'<img id="mistB" class="spr" src="fx_mist.png" style="left:-500px; top:{my - mh * .35:.0f}px; width:2900px; height:{mh * .8:.0f}px; transform: scaleX(-1); opacity:.7"></div>')
    hook = p.get("hook")
    if hook:
        css.append(f"#hook {{ top: {hook.get('y', 720)}px; font-size: {hook.get('size', 92)}px; font-weight: 800; opacity: 0; line-height: 1.25; white-space: nowrap; }}")
        css.append(f"#hookbg {{ position: absolute; left: 0; right: 0; top: {hook.get('y', 720) - 40}px; height: {hook.get('size', 92) * 1.25 + 80:.0f}px;"
                   " background: linear-gradient(180deg, rgba(0,0,0,0), rgba(0,0,0,.45) 35%, rgba(0,0,0,.45) 65%, rgba(0,0,0,0)); opacity: 0; }")
        top.append(f'<div id="hookbg"></div><div id="hook" class="c gold">{e(hook["text"])}</div>')
    if p.get("chip"):
        top.append(f'<div id="chip">{e(p["chip"])}</div>')
    wash_col = p.get("wash", "rgba(255,200,110,.9)")
    wpos = f"{wh['x'] / W * 100:.0f}% {wh['y'] / H * 100:.0f}%" if wh else "50% 45%"
    body = (f"<style>{chr(10).join(css)}</style>\n"
            f'<div class="d d0">{"".join(d0)}</div>\n'
            f'<div class="d d0 scr">{"".join(f0)}</div>\n'
            f'<div class="d d1">{"".join(d1)}</div>\n'
            f'<div class="d d1 scr">{"".join(f1)}</div>\n'
            f'{mist_html}\n'
            f'<div class="d d2">{"".join(d2)}</div>\n'
            f'<div id="wash" class="scr" style="background: radial-gradient(ellipse at {wpos}, {wash_col} 0%, rgba(0,0,0,0) 60%)"></div>\n'
            f'<div id="vig"></div>\n{"".join(top)}\n<div id="fade"></div>')

    ease = "sine.inOut"
    js = ["function rnd(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);"
          "t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}",
          f"const R=rnd({p.get('seed', 7)}), D={dur};"]
    for k, dflt in (("d0", (1.02, 1.055, -10, -4)), ("d1", (1.03, 1.09, -26, -8)), ("d2", (1.05, 1.15, -55, -6))):
        s0, s1, x1, y1 = mo.get(k, dflt)
        js.append(f'tl.fromTo(".{k}", {{scale:{s0}, x:0, y:0}}, {{scale:{s1}, x:{x1}, y:{y1}, duration:D, ease:"{ease}"}}, 0);')
    if mist:
        js.append('tl.fromTo("#mistA", {x:0}, {x:-240, duration:D, ease:"sine.inOut"}, 0);')
        js.append('tl.fromTo("#mistB", {x:-120}, {x:110, duration:D, ease:"sine.inOut"}, 0);')
    if sun:
        js.append('tl.fromTo("#sunglow", {scale:.96}, {scale:1.04, duration:D/3, yoyo:true, repeat:2, ease:"sine.inOut"}, 0);')
        js.append(f'tl.set("#sunglowI", {{opacity:{sun.get("glow", .85)}}}, 0);')
    if wh:
        spin = wh.get("spin", 12)
        js.append(f'tl.fromTo("#wheelA", {{rotation:0}}, {{rotation:{spin} * D, duration:D, ease:"power1.in"}}, 0);')
        js.append(f'tl.fromTo("#rim", {{rotation:0, opacity:{p.get("rim", .4) * .35:.3f}}}, {{rotation:{spin} * D, duration:D, ease:"power1.in"}}, 0);')
        js.append('tl.fromTo("#rays", {rotation:0, opacity:.18, scale:.9}, {rotation:-6 * D, duration:D, ease:"none"}, 0);')
        js.append(f'tl.set("#haloI", {{opacity:{wh.get("halo", .55)}, scale:.85}}, 0);')
        js.append('tl.fromTo("#haloW", {scale:.95}, {scale:1.06, duration:D/4, yoyo:true, repeat:3, ease:"sine.inOut"}, 0);')
        js.append('tl.set("#flare", {opacity:0, scaleX:.5}, 0);')
    if wh and na:
        wx, wy, wr = wh["x"], wh["y"], wh["r"]
        up = 1 if sp.get("dir", "up") == "up" else 0
        js.append(f"""for (let i=0;i<{na};i++) {{
  let t = R()*2.0;
  while (t < D-1.0) {{
    const life = 2.4 + R()*2.2, a = R()*Math.PI*2, r0 = {wr}*(.5+R()*.7);
    const x0 = {wx} + Math.cos(a)*r0, y0 = {wy} + Math.sin(a)*r0*.6;
    const dx = (R()-.5)*260, dy = {up} ? -(120 + R()*320) : (R()-.5)*300;
    tl.fromTo("#k"+i, {{x:x0, y:y0, scale:.4+R()*.8}}, {{x:x0+dx, y:y0+dy, duration:life, ease:"power1.out"}}, t);
    tl.fromTo("#k"+i, {{opacity:0}}, {{opacity:.5+R()*.5, duration:.5, ease:"sine.out"}}, t);
    tl.to("#k"+i, {{opacity:0, duration:Math.min(1.2, life-.5), ease:"sine.in"}}, t+life-Math.min(1.2, life-.5));
    t += life + .2 + R()*1.4;
  }}
}}""")
    for b in beats:
        t, do = round(float(b["at"]), 3), b["do"]
        if do == "sun_flare" and sun:
            js.append(f'tl.to("#sunglowI", {{opacity:1, scale:1.35, duration:.9, ease:"sine.out"}}, {t});')
            js.append(f'tl.to("#sunglowI", {{scale:1.0, opacity:{sun.get("glow", .85)}, duration:1.6, ease:"sine.inOut"}}, {t + .9});')
        elif do == "sun_dim" and sun:
            js.append(f'tl.to("#sunglowI", {{opacity:.06, scale:.7, duration:3.0, ease:"power2.inOut"}}, {t});')
            js.append(f'tl.to("#sundark", {{opacity:{sun.get("dark", .6)}, duration:3.0, ease:"power2.inOut"}}, {t});')
            js.append(f'tl.to("#dusk", {{opacity:{p.get("dusk", .3)}, duration:3.4, ease:"power2.inOut"}}, {t});')
        elif do == "wheel_grow" and wh:
            js.append(f'tl.to("#haloI", {{opacity:{p.get("halo_max", 1)}, scale:1.7, duration:3.2, ease:"power2.inOut"}}, {t});')
            js.append(f'tl.to("#wheelI", {{scale:1.1, duration:3.2, ease:"power2.inOut"}}, {t});')
            js.append(f'tl.to("#rim", {{opacity:{p.get("rim", .4)}, scale:1.1, duration:3.2, ease:"power2.inOut"}}, {t});')
            js.append(f'tl.to("#rays", {{opacity:.6, scale:1.35, duration:3.2, ease:"power2.inOut"}}, {t});')
            js.append(f'tl.to("#wash", {{opacity:{p.get("wash_max", .3)}, duration:3.2, ease:"power2.inOut"}}, {t});')
        elif do in ("flare", "burst", "rise") and wh:
            if do == "rise":
                js.append(f'tl.fromTo("#riseW", {{y:{b.get("from", 220)}}}, {{y:0, duration:2.6, ease:"power3.out"}}, {t});')
                t = t + .4
            js.append(f'tl.fromTo("#flare", {{opacity:0, scaleX:.5}}, {{opacity:.9, scaleX:1.25, duration:.7, ease:"power2.out"}}, {t});')
            js.append(f'tl.to("#flare", {{opacity:0, scaleX:1.5, duration:1.6, ease:"sine.inOut"}}, {t + .7});')
            js.append(f'tl.to("#wash", {{opacity:{p.get("wash_max", .3) + .15}, duration:.6, ease:"sine.out"}}, {t});')
            js.append(f'tl.to("#wash", {{opacity:{p.get("wash_max", .3) * .6:.2f}, duration:2.0, ease:"sine.inOut"}}, {t + .6});')
            if do in ("burst", "rise") and nb:
                wx, wy, wr = wh["x"], wh["y"], wh["r"]
                up = 1 if do == "rise" else 0
                js.append(f"""for (let j=0;j<{nb};j++) {{
  const i = {na}+j, a = {up} ? (-Math.PI/2 + (R()-.5)*1.6) : R()*Math.PI*2, v = 220 + R()*420, t0 = {t} + R()*.35;
  const x0 = {wx} + Math.cos(a)*{wr}*.6, y0 = {wy} + Math.sin(a)*{wr}*.6;
  tl.fromTo("#k"+i, {{x:x0, y:y0, scale:.5+R()*.9}}, {{x:x0+Math.cos(a)*v, y:y0+Math.sin(a)*v + {80 if up else 40}, duration:1.8+R()*.8, ease:"power2.out"}}, t0);
  tl.fromTo("#k"+i, {{opacity:0}}, {{opacity:1, duration:.15, ease:"sine.out"}}, t0);
  tl.to("#k"+i, {{opacity:0, duration:1.2, ease:"sine.in"}}, t0+.9);
}}""")
        elif do == "swell" and wh:
            js.append(f'tl.to("#haloI", {{opacity:{p.get("halo_max", 1)}, scale:1.4, duration:1.6, ease:"sine.out"}}, {t});')
            js.append(f'tl.to("#haloI", {{opacity:.8, scale:1.2, duration:2.2, ease:"sine.inOut"}}, {t + 1.6});')
            js.append(f'tl.to("#wash", {{opacity:{p.get("wash_max", .3)}, duration:1.6, ease:"sine.out"}}, {t});')
        elif do == "hook" and hook:
            js.append(f'tl.fromTo("#hookbg", {{opacity:0}}, {{opacity:1, duration:1.0, ease:"sine.out"}}, {t});')
            js.append(f'tl.fromTo("#hook", {{opacity:0, y:26, scale:.96}}, {{opacity:1, y:0, scale:1, duration:1.1, ease:"power2.out"}}, {t});')
    if p.get("chip"):
        js.append('tl.fromTo("#chip", {opacity:0}, {opacity:.92, duration:.8, ease:"sine.out"}, .5);')
    fi, fo = p.get("fade_in", .35), p.get("fade_out", .3)
    js.append(f'tl.set("#fade", {{opacity:{1 if fi else 0}}}, 0);')
    if fi:
        js.append(f'tl.to("#fade", {{opacity:0, duration:{fi}, ease:"sine.out"}}, 0);')
    if fo:
        js.append(f'tl.to("#fade", {{opacity:1, duration:{fo}, ease:"sine.in"}}, {dur - fo:.3f});')
    return body, "\n".join(js)


# ---------------------------------------------------------------- Kumbakonam map + temple zoom (added 2026-11-03)
# Schematic map of Kumbakonam, the Kaveri and the five Divya Desams. Distances are the research file's "about" figures
# (km from Kumbakonam); bearings are SCHEMATIC, only roughly right. Every map carries a "schematic, distances approximate" chip.
import math as _m

MAP_C, MAP_KM = (900, 430), 26.7           # Kumbakonam centre in px, px per km
TEMPLE_PINS = {   # key: (km, bearing deg clockwise from north, Tamil name, distance text, label side)
    "sarangapani": (1.5, 200, "சாரங்கபாணி", "≈ 1.5 கி.மீ", "L"),
    "oppiliappan": (6.5, 100, "ஒப்பிலியப்பன் கோயில்", "≈ 6–7 கி.மீ", "R"),
    "nachiyar":    (9.5, 130, "நாச்சியார் கோயில்", "≈ 9–10 கி.மீ", "R"),
    "thirucherai": (14.5, 152, "திருச்சேறை", "≈ 14–15 கி.மீ", "R"),
    "aadhanur":    (9.0, 282, "ஆதனூர்", "≈ 8–10 கி.மீ", "L"),
}
MAP_NOTE = "திட்ட வரைபடம் · தூரங்கள் தோராயம்"


def _pin_xy(key):
    km, b, *_ = TEMPLE_PINS[key]
    return (MAP_C[0] + km * MAP_KM * _m.sin(_m.radians(b)), MAP_C[1] - km * MAP_KM * _m.cos(_m.radians(b)))


def _map_layer(active=None, pins=("sarangapani", "oppiliappan", "nachiyar", "thirucherai", "aadhanur"), rings=True):
    """Map art shared by the opening map and the zoom sequences: field patches, Kaveri + a branch, km rings, Kumbakonam, pins."""
    cx, cy = MAP_C
    rnd = [(0.07, 0.21), (0.31, 0.64), (0.55, 0.12), (0.78, 0.55), (0.12, 0.62), (0.9, 0.2), (0.45, 0.45), (0.66, 0.28),
           (0.2, 0.4), (0.83, 0.78), (0.38, 0.8), (0.58, 0.7), (0.05, 0.85), (0.72, 0.9)]
    fields = "".join(f'<i class="fd" style="left:{int(a * 1920)}px;top:{int(b * 760)}px;width:{150 + (k * 37) % 120}px;height:{90 + (k * 53) % 80}px;'
                     f'transform:rotate({(k * 29) % 40 - 20}deg)"></i>' for k, (a, b) in enumerate(rnd))
    ring_svg = ""
    if rings:
        for k in (5, 10, 15):
            r = k * MAP_KM
            ring_svg += (f'<circle class="rg" cx="{cx}" cy="{cy}" r="{r:.0f}" fill="none" stroke="rgba(255,226,160,.38)" stroke-width="2" stroke-dasharray="3 12"/>'
                         + ("" if k == 5 else '') + f'<text class="rt" x="{cx + r * _m.sin(_m.radians(62)):.0f}" y="{cy - r * _m.cos(_m.radians(62)):.0f}">{k if k > 5 else ""}{" கி.மீ" if k > 5 else ""}</text>')
    svg = f"""<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0">
  <defs><linearGradient id="kv" x1="0" x2="1"><stop offset="0" stop-color="#1f7fb8"/><stop offset="1" stop-color="#7fd3ff"/></linearGradient></defs>
  {ring_svg}
  <path id="kvb" pathLength="1" d="M 480 270 C 700 380 1000 410 1300 520 S 1700 640 1960 660" fill="none" stroke="#3aa0d0" stroke-width="10" stroke-linecap="round" opacity=".55"/>
  <path id="kvr" pathLength="1" d="M -40 250 C 300 205 520 320 900 335 C 1250 345 1500 260 1960 330" fill="none" stroke="url(#kv)" stroke-width="26" stroke-linecap="round"/>
  <text x="1380" y="262" class="rt" style="font-size:34px;fill:#bfe8ff">காவிரி</text>
</svg>"""
    out = [f'<div class="mapbg"></div>{fields}{svg}',
           f'<div class="pn" id="kmb" style="left:{cx}px;top:{cy}px"><b></b><i></i></div>',
           f'<div class="lbl2" id="lkmb" style="left:{cx - 200}px;top:{cy - 78}px;width:400px;text-align:center;font-size:40px">கும்பகோணம்</div>']
    for key in pins:
        x, y = _pin_xy(key)
        km, b, nm, dtxt, side = TEMPLE_PINS[key]
        hot = " hot2" if key == active else ""
        out.append(f'<div class="pn pin{hot}" id="pn_{key}" style="left:{x:.0f}px;top:{y:.0f}px"><i></i></div>')
        if side == "R":
            pos = f"left:{x + 26:.0f}px;top:{y - 30:.0f}px;text-align:left"
        else:
            pos = f"left:{x - 26 - 460:.0f}px;top:{y - 30:.0f}px;width:460px;text-align:right"
        out.append(f'<div class="lbl2" id="lb_{key}" style="{pos}">{e(nm)}<small>{e(dtxt)}</small></div>')
    return "".join(out)


MAP_CSS = """
.mapbg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 42%, #3a3417 0%, #1f1a0b 60%, #0c0905 100%); }
.fd { position: absolute; border-radius: 18px; background: rgba(110,150,60,.20); border: 1px solid rgba(180,210,100,.12); }
.rt { font-family: "NotoTa","Baloo",sans-serif; font-size: 26px; font-weight: 700; fill: rgba(255,226,160,.75); }
.pn { position: absolute; width: 0; height: 0; }
.pn i { position: absolute; left: -15px; top: -15px; width: 30px; height: 30px; border-radius: 50%; background: #ff5a2a;
        border: 4px solid #fff0c0; box-shadow: 0 0 26px rgba(255,120,50,.95); }
.pn.hot2 i { background: #ffd040; box-shadow: 0 0 40px rgba(255,210,80,1); width: 38px; height: 38px; left: -19px; top: -19px; }
#kmb i { background: #fff6dc; border-color: #d9a227; box-shadow: 0 0 30px rgba(255,230,160,.9); }
#kmb b { position: absolute; left: -46px; top: -46px; width: 92px; height: 92px; border-radius: 50%; border: 3px solid rgba(255,230,160,.7); }
.pn, .lbl2 { z-index: 5; }
.lbl2 { position: absolute; white-space: nowrap; font-size: 36px; font-weight: 800; color: #fff3d0; text-shadow: 0 3px 10px #000, 0 0 3px #000; line-height: 1.15; }
.lbl2 small { display: block; font-size: 28px; font-weight: 700; color: #ffd56a; }
#chip2 { position: absolute; left: 60px; top: 812px; font-family: "NotoTa","Baloo",sans-serif; font-size: 26px; font-weight: 700; color: #ffe9b8;
         padding: 7px 18px; border-radius: 22px; border: 1.5px solid rgba(255,214,120,.65); background: rgba(20,9,0,.6); opacity: 0; }
"""


def t_map(p, S, dur):
    """Opening map: the Kaveri draws, km rings appear, Kumbakonam lights up, then the five pins drop in on their sentences.
    p: title, pins [(key, sentence_index, delay_s)], river_at (s), faint (sentence_index: 'only five of 108' footer), fly {key, at} (camera dives into one pin),
    sub (bottom line, sentence index in sub_at). Schematic bearings, 'about' distances; chip says so.
    Added for Kumbakonam: focus (pin key drawn gold), dim [keys] + dim_at (s), route {from,to,at} (curved arrow, not a road)."""
    pins = [k for k, *_ in p["pins"]]
    act = (p.get("fly") or {}).get("key") or p.get("focus")
    route = p.get("route")        # route card (cue 99): {"from": key, "to": key, "at": seconds}: a curved arrow between two pins; schematic, not a road
    rsvg = ""
    if route:
        (x1, y1), (x2, y2) = _pin_xy(route["from"]), _pin_xy(route["to"])
        mx_, my_ = (x1 + x2) / 2, (y1 + y2) / 2
        dx_, dy_ = x2 - x1, y2 - y1
        L_ = max(1.0, _m.hypot(dx_, dy_))
        cx_, cy_ = mx_ + dy_ / L_ * 170, my_ - dx_ / L_ * 170
        ang = _m.degrees(_m.atan2(y2 - cy_, x2 - cx_))
        ex, ey = x2 - (x2 - cx_) / max(1.0, _m.hypot(x2 - cx_, y2 - cy_)) * 34, y2 - (y2 - cy_) / max(1.0, _m.hypot(x2 - cx_, y2 - cy_)) * 34
        rsvg = (f'<svg id="routesvg" width="1920" height="1080" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0">'
                f'<path id="rtp" pathLength="1" d="M {x1:.0f} {y1:.0f} Q {cx_:.0f} {cy_:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="#ffd040" stroke-width="9" '
                f'stroke-linecap="round" style="filter:drop-shadow(0 0 12px rgba(255,200,60,.9))"/>'
                f'<polygon id="rth" points="0,-20 44,0 0,20" fill="#ffd040" transform="translate({ex:.0f} {ey:.0f}) rotate({ang:.1f})" opacity="0"/></svg>')
    body = f"""<style>{MAP_CSS}
#mapw {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
#title {{ top: 40px; font-size: 64px; font-weight: 800; opacity: 0; }}
#foot {{ top: {p.get('foot_top', 790)}px; font-size: 52px; font-weight: 800; opacity: 0; }}
</style>
<div id="mapw">{_map_layer(act, tuple(pins))}{rsvg}</div>
<div id="title" class="c gold">{e(p['title'])}</div>
<div id="foot" class="c white">{e(p.get('foot', ''))}</div>
<div id="chip2">{e(p.get("note", MAP_NOTE))}</div>"""
    js = ['tl.fromTo("#mapw", {scale:1}, {scale:1.04, duration:%s, ease:"sine.inOut"}, 0);' % ((p.get("fly") or {}).get("at", dur)),
          'tl.set(".pn, .lbl2", {opacity:0}, 0);',
          'tl.fromTo("#title", {opacity:0, y:-24}, {opacity:1, y:0, duration:.7, ease:"power2.out"}, .2);',
          'tl.fromTo("#chip2", {opacity:0}, {opacity:.9, duration:.6}, .5);',
          'tl.fromTo("#kvr", {strokeDasharray:"1 1", strokeDashoffset:1}, {strokeDashoffset:0, duration:%.2f, ease:"power1.inOut"}, %.2f);' % (p.get("river_dur", 2.4), p.get("river_at", 0.3)),
          'tl.fromTo("#kvb", {strokeDasharray:"1 1", strokeDashoffset:1}, {strokeDashoffset:0, duration:2.6, ease:"power1.inOut"}, %.2f);' % p.get("branch_at", 1.2),
          'tl.fromTo(".rg", {opacity:0}, {opacity:1, duration:.8, stagger:.35, ease:"sine.out"}, 0.9);',
          'tl.fromTo(".rt", {opacity:0}, {opacity:1, duration:.6, stagger:.2}, 1.3);',
          'tl.fromTo("#kmb", {opacity:0, scale:.3}, {opacity:1, scale:1, duration:.7, ease:"back.out(2)"}, 0.8);',
          'tl.fromTo("#lkmb", {opacity:0}, {opacity:1, duration:.6}, 1.1);',
          'tl.fromTo("#kmb b", {scale:1, opacity:.9}, {scale:2.2, opacity:0, duration:1.6, repeat:%d, ease:"sine.out"}, 1.2);' % max(1, int(dur / 1.6) - 1)]
    for key, si, dl in p["pins"]:
        t = S[si] + dl
        js.append(f'tl.fromTo("#pn_{key}", {{opacity:0, y:-70, scale:.4}}, {{opacity:1, y:0, scale:1, duration:.7, ease:"bounce.out"}}, {t:.2f});')
        js.append(f'tl.fromTo("#lb_{key}", {{opacity:0, x:-14}}, {{opacity:1, x:0, duration:.6, ease:"power2.out"}}, {t + 0.35:.2f});')
    if p.get("foot"):
        js.append(f'tl.fromTo("#foot", {{opacity:0, y:22}}, {{opacity:1, y:0, duration:.7, ease:"power2.out"}}, {S[p.get("foot_at", len(S) - 1)] + 0.2:.2f});')
    for k in p.get("dim", []):        # visited temples fade back (route card)
        js.append(f'tl.to("#pn_{k}, #lb_{k}", {{opacity:.35, duration:.6}}, {p.get("dim_at", 1.5):.2f});')
    if route:
        js.append(f'tl.fromTo("#rtp", {{strokeDasharray:"1 1", strokeDashoffset:1}}, {{strokeDashoffset:0, duration:2.0, ease:"power2.inOut"}}, {route["at"]:.2f});')
        js.append(f'tl.fromTo("#rth", {{opacity:0}}, {{opacity:1, duration:.3}}, {route["at"] + 1.9:.2f});')
        js.append(f'tl.fromTo("#pn_{route["to"]}", {{scale:1}}, {{scale:1.7, duration:.5, yoyo:true, repeat:5, ease:"sine.inOut"}}, {route["at"] + 1.9:.2f});')
    if p.get("fly"):
        k, at = p["fly"]["key"], p["fly"]["at"]
        x, y = _pin_xy(k)
        js.append(f'gsap.set("#mapw", {{transformOrigin:"{x:.0f}px {y:.0f}px"}});')
        js.append(f'tl.to("#mapw", {{scale:7, duration:2.2, ease:"power3.in"}}, {at:.2f});')
        js.append(f'tl.to("#title, #foot, #chip2", {{opacity:0, duration:.5}}, {at:.2f});')
        js.append(f'tl.to("#root", {{opacity:0, duration:.5}}, {dur - .5:.2f});')
    return body, "\n".join(js)


# --- HF-ZOOM: map pin -> temple exterior -> through the gateway -> inner sanctum (generic silhouette). One template, five temples.
ZOOM_CSS = """
.stage { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; overflow: hidden; }
#sSan { background: radial-gradient(ellipse at 50% 48%, #5a2c08 0%, #1a0a02 55%, #040100 100%); transform-origin: 960px 520px; }
#sIn  { background: #0b0502; transform-origin: 960px 560px; }
#sExt { transform-origin: 960px 705px; background: linear-gradient(180deg, #1d1633 0%, #5b3a5e 30%, #c76d3a 62%, #f2b25c 78%, #3a2410 78.3%, #1b0f06 100%); }
#sMap { transform-origin: __PX__px __PY__px; }
.sky-photo { position: absolute; inset: 0; width: 1920px; height: 1080px; object-fit: cover; opacity: .55; mix-blend-mode: overlay; filter: sepia(.6) saturate(1.2) brightness(.8); }
.sun { position: absolute; left: 760px; top: 420px; width: 400px; height: 400px; border-radius: 50%; background: radial-gradient(circle, rgba(255,226,150,.85), rgba(255,170,60,0) 68%); }
.wall { position: absolute; top: 722px; height: 100px; background: linear-gradient(180deg, #b87a44, #6e3f1c); border-top: 6px solid #e8b565; }
.wall:before { content:""; position:absolute; left:0; right:0; top:-26px; height:20px; background: repeating-linear-gradient(90deg, #c98b4f 0 26px, transparent 26px 52px); }
.base { position: absolute; left: 680px; top: 600px; width: 560px; height: 222px; background: linear-gradient(180deg, #c98a4a, #6a3b18); border-top: 8px solid #f0c070;
        background-image: repeating-linear-gradient(90deg, rgba(0,0,0,.22) 0 8px, transparent 8px 40px), linear-gradient(180deg, #c98a4a, #6a3b18); }
.tier { position: absolute; background: repeating-linear-gradient(90deg, rgba(0,0,0,.26) 0 6px, transparent 6px 30px), linear-gradient(180deg, #d99a58, #8a4e22);
        border-top: 5px solid #f0c070; border-bottom: 3px solid rgba(60,25,5,.8); box-shadow: 0 0 14px rgba(255,190,80,.25); }
.kal { position: absolute; width: 22px; height: 40px; border-radius: 50% 50% 4px 4px; background: linear-gradient(180deg, #fff0a0, #d9a227); }
.door { position: absolute; left: 885px; top: 612px; width: 150px; height: 210px; border-radius: 75px 75px 0 0; border: 7px solid #f0c070;
        background: radial-gradient(ellipse at 50% 60%, #ffd98a 0%, #c0561a 38%, #2a0d03 100%); box-shadow: 0 0 60px rgba(255,170,60,.9); }
.dlamp { position: absolute; width: 30px; height: 44px; border-radius: 50% 50% 50% 50% / 70% 70% 30% 30%; background: radial-gradient(ellipse at 50% 75%, #fff8d0, #ffd040 40%, #ff7a10 75%, rgba(255,80,0,0));
        filter: drop-shadow(0 0 16px rgba(255,170,40,.95)); }
.arch { position: absolute; border-radius: 50% 50% 0 0 / 34% 34% 0 0; box-sizing: border-box; border: 10px solid #8a5a22; }
.hall { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 52%, rgba(255,160,50,.45), rgba(0,0,0,0) 55%); }
.floor { position: absolute; left: 0; right: 0; top: 700px; bottom: 0; background: linear-gradient(180deg, rgba(90,45,10,.0), rgba(255,160,60,.18)); }
.glowc { position: absolute; left: 560px; top: 160px; width: 800px; height: 800px; border-radius: 50%; background: radial-gradient(circle, rgba(255,190,80,.9), rgba(255,140,40,.35) 40%, rgba(255,120,30,0) 70%); }
.frame { position: absolute; left: 560px; top: 90px; width: 800px; height: 760px; border-radius: 400px 400px 0 0; box-sizing: border-box; border: 26px solid #6b3f17;
         box-shadow: inset 0 0 90px rgba(0,0,0,.85), 0 0 60px rgba(255,170,60,.3); }
#dei { position: absolute; filter: drop-shadow(0 0 3px rgba(255,214,120,.95)) drop-shadow(0 0 22px rgba(255,170,60,.8)); opacity: 0; }
.fl { position: absolute; width: 44px; height: 96px; border-radius: 50% 50% 50% 50% / 70% 70% 30% 30%;
      background: radial-gradient(ellipse at 50% 75%, #fff8d0 0%, #ffd040 35%, #ff7a10 70%, rgba(255,80,0,0) 100%); filter: drop-shadow(0 0 26px rgba(255,170,40,1)); transform-origin: 50% 100%; }
.stem { position: absolute; width: 16px; background: linear-gradient(90deg, #7a4a12, #d9a227, #7a4a12); border-radius: 4px; }
#hud div { position: absolute; left: 0; right: 0; text-align: center; opacity: 0; }
#nm { top: 34px; font-size: 76px; font-weight: 800; }
#pl { top: 130px; font-size: 42px; font-weight: 700; }
#dist { top: 50px; font-size: 54px; font-weight: 800; }
#al { top: 722px; font-size: 46px; font-weight: 700; }
#dd { top: 790px; }
#dd span { display: inline-block; font-size: 44px; font-weight: 800; padding: 6px 40px; border-radius: 34px; border: 3px solid #ffd56a; background: rgba(40,18,0,.72);
           color: #ffe9b0; box-shadow: 0 0 34px rgba(255,200,80,.6); }
"""


def _silhouette(pose):
    if pose == "reclining":
        # Vishnu reclining on the coils of the serpent Adisesha: head to the left in front of the five-hooded canopy, right hand propping the head,
        # Lakshmi seated small at the feet. A generic outline, not any identifiable idol. Separate fills (coils darkest, body lighter, crown
        # gold-brown) and a warm rim keep the parts readable; the outer glow comes from the drop-shadow on #dei.
        rim = 'stroke="rgba(255,206,120,.75)" stroke-width="2.4" stroke-linejoin="round"'
        hoods = "".join(f'<path d="M{cx - 21} 176 Q{cx - 29} {top + 30} {cx} {top} Q{cx + 29} {top + 30} {cx + 21} 176 Z"/>'
                        for cx, top in ((88, 112), (216, 112), (118, 82), (186, 82), (152, 64)))
        return ('<svg id="deis" width="660" height="278" viewBox="0 0 760 320">'
                f'<g fill="#140803" {rim}>'
                '<ellipse cx="205" cy="274" rx="165" ry="34"/><ellipse cx="420" cy="276" rx="150" ry="32"/><ellipse cx="620" cy="278" rx="130" ry="30"/>'
                '<path d="M104 276 Q98 214 116 170 L194 170 Q208 214 202 276 Z"/>'
                f'{hoods}'
                '</g>'
                '<g fill="rgba(255,206,120,.0)" stroke="rgba(255,206,120,.4)" stroke-width="2"><path d="M262 250 Q300 232 340 250"/><path d="M470 252 Q510 234 550 252"/>'
                '<path d="M650 254 Q690 236 730 254"/></g>'
                f'<g fill="#5c3412" {rim}>'
                '<path d="M178 198 Q250 180 380 188 Q470 192 520 190 Q572 162 628 182 Q656 192 664 212 L664 236 Q620 242 520 240 Q360 240 240 236 Q196 232 178 220 Z"/>'
                '<path d="M654 208 Q684 200 706 206 L708 234 Q684 242 656 238 Z"/>'
                '</g>'
                f'<g fill="#6a3c16" {rim}>'
                '<path d="M698 270 Q696 206 724 190 Q752 206 750 270 Z"/><circle cx="724" cy="170" r="14"/>'
                '<path d="M715 160 L724 138 L733 160 Z" fill="#6b3d12"/>'
                '</g>'
                '<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
                '<path d="M214 208 L242 160 L176 168" stroke="rgba(255,206,120,.75)" stroke-width="29"/>'
                '<path d="M214 208 L242 160 L176 168" stroke="#5c3412" stroke-width="25"/></g>'
                f'<g fill="#6a3c16" {rim}><circle cx="150" cy="198" r="29"/><rect x="141" y="222" width="18" height="14"/></g>'
                f'<path d="M124 176 L130 142 L141 152 L150 112 L159 152 L170 142 L176 176 Z" fill="#a8641c" {rim}/>'
                '</svg>'), 660, 278
    return ('<svg id="deis" width="306" height="561" viewBox="0 0 300 640"><g fill="#060201">'
            '<path d="M118 80 L128 44 L150 6 L172 44 L182 80 Z"/><ellipse cx="150" cy="106" rx="30" ry="36"/><rect x="140" y="136" width="20" height="18"/>'
            '<path d="M92 156 Q150 136 208 156 L200 300 Q150 314 100 300 Z"/>'
            '<path d="M94 158 Q58 224 62 304 L84 308 Q92 232 110 180 Z"/>'
            '<path d="M206 158 Q250 196 240 250 L218 244 Q224 204 196 180 Z"/><ellipse cx="237" cy="232" rx="14" ry="24"/>'
            '<path d="M100 296 L200 296 L226 566 L74 566 Z"/><ellipse cx="150" cy="590" rx="116" ry="26"/><rect x="60" y="590" width="180" height="40" rx="8"/>'
            '</g></svg>'), 306, 561


def t_zoom(p, S, dur):
    """One reusable sequence, one instance per temple: schematic map -> camera dives into the temple's pin -> stylised gopuram
    exterior (optional real Commons photo as a toned base layer, p['photo']) -> dive through the gateway -> arched hall -> slow
    push to the sanctum glow, ending on a generic deity silhouette. Illustration only (chip says so); never a made-up photo of the real temple.
    p: key (TEMPLE_PINS), nm (Tamil temple name), place (Tamil place / Divya Desam name), alvar (Alvar line), tag ('திவ்ய தேசம்'),
       pose ('standing'|'reclining'), photo (optional file name in the project folder), tiers (gopuram tiers), T (override phase times)."""
    key = p["key"]
    px, py = _pin_xy(key)
    tiers = p.get("tiers", 7)
    T = {"fly": 1.6, "extin": 3.3, "dive": 4.5, "corr": 6.0, "san": 8.0, "end": dur - 0.45}
    ca = p.get("cue_at")   # [start of cue 1..4 on this clip's clock]: the four cues of a zoom sequence = map pin / exterior / walk-in / sanctum
    if ca:
        ex_ = ca[1] - 0.3
        dv_ = ca[2] - 0.3
        T = {"fly": max(0.9, ex_ - 1.7), "extin": ex_, "dive": dv_, "corr": dv_ + 1.5, "san": ca[3] - 0.3, "end": dur - 0.45}
    elif dur < 11:   # shorter windows (8.5-10.9 s): compress the five phase times, the sanctum hold stays ~2.5 s
        kk = max(0.6, (dur - 3.0) / 8.0)
        T = {a: (b * kk if a != "end" else b) for a, b in T.items()}
    T.update(p.get("T", {}))
    css = ZOOM_CSS.replace("__PX__", f"{px:.0f}").replace("__PY__", f"{py:.0f}")
    # gopuram tiers (above the 600px roofline of the gateway block)
    th, tr = [], []
    tph = min(54, 440 // max(1, tiers))      # tier pitch: 7 tiers = 54 px; 11 tiers (Sarangapani) squeeze to 40 px so the finial stays on screen
    for i in range(tiers):
        w = 520 - (520 - 190) * i / max(1, tiers - 1)
        y = 600 - (i + 1) * tph
        tr.append(f'<div class="tier" style="left:{960 - w / 2:.0f}px;top:{y}px;width:{w:.0f}px;height:{tph - 4}px"></div>')
    top_y = 600 - tiers * tph
    kal = "".join(f'<div class="kal" style="left:{960 - 11 + dx}px;top:{top_y - 40 + dy}px"></div>' for dx, dy in ((-34, 12), (0, 0), (34, 12)))
    photo = f'<img class="sky-photo" src="{p["photo"]}">' if p.get("photo") else ""
    ext = (f'<div id="sExt" class="stage">{photo}<div class="sun"></div>'
           f'<div class="wall" style="left:90px;width:590px"></div><div class="wall" style="left:1240px;width:590px"></div>'
           f'{"".join(tr)}{kal}<div class="base"></div><div class="door"></div>'
           f'<div class="dlamp" id="dl1" style="left:828px;top:690px"></div><div class="dlamp" id="dl2" style="left:1062px;top:690px"></div></div>')
    # corridor: nested arches, lamp glows, bright sanctum light at the far end
    arches = []
    for k in range(7):
        w, h = 1700 * 0.58 ** k, 1080 * 0.62 ** k
        shade = max(8, 60 - k * 7)
        arches.append(f'<div class="arch" style="left:{960 - w / 2:.0f}px;top:{620 - h:.0f}px;width:{w:.0f}px;height:{h + 600:.0f}px;'
                      f'background:rgb({shade + 12},{shade // 2 + 4},{shade // 4})"></div>')
        if k in (1, 2, 3, 4):
            for sx in (-1, 1):
                arches.append(f'<div class="dlamp" style="left:{960 + sx * w * 0.42 - 15:.0f}px;top:{540 - h * 0.1:.0f}px;transform:scale({1.6 * 0.7 ** k + .3:.2f})"></div>')
    inn = f'<div id="sIn" class="stage"><div id="grp" style="position:absolute;inset:0;transform-origin:960px 560px">{"".join(arches)}<div class="hall"></div></div><div class="floor"></div></div>'
    sil, sw, sh = _silhouette(p.get("pose", "standing"))
    sx_, sy_ = (960 - sw / 2, 490 - sh / 2)
    lamps = ""
    for xx in (470, 1420):
        lamps += (f'<div class="stem" style="left:{xx + 14}px;top:690px;height:150px"></div><div class="fl" style="left:{xx}px;top:600px"></div>')
    san = (f'<div id="sSan" class="stage"><div class="glowc" id="gl"></div><div class="frame"></div>'
           f'<div id="dei" style="left:{sx_:.0f}px;top:{sy_:.0f}px">{sil}</div>{lamps}</div>')
    mp = f'<div id="sMap" class="stage">{_map_layer(key)}<div id="chip2" style="opacity:.9">{e(MAP_NOTE)}</div></div>'
    hud = (f'<div id="hud"><div id="nm" class="gold">{e(p["nm"])}</div><div id="pl" class="white">{e(p["place"])}</div>'
           f'<div id="dist" class="gold">{e("கும்பகோணத்திலிருந்து " + TEMPLE_PINS[key][3] + " (தோராயம்)")}</div>'
           f'<div id="al" class="white">{e(p["alvar"])}</div><div id="dd"><span>{e(p.get("tag", "திவ்ய தேசம்"))}</span></div></div>')
    chip = f'<div id="chip3" style="position:absolute;left:60px;top:812px;font-size:26px;font-weight:700;color:#ffe9b8;padding:7px 18px;border-radius:22px;border:1.5px solid rgba(255,214,120,.65);background:rgba(20,9,0,.6);opacity:0">{e(p.get("chip", "விளக்கப் படம் · உண்மைக் காட்சி அல்ல"))}</div>'
    body = f"<style>{css}{MAP_CSS}</style>\n{san}{inn}{ext}{mp}{hud}{chip}\n<div id='fade' style='position:absolute;inset:0;background:#000'></div>"
    t_ = T
    js = [
        # map: pin drops, line to Kumbakonam, camera dives into the pin
        'tl.set("#sMap .pn, #sMap .lbl2", {opacity:1}, 0);',
        f'tl.set("#sMap .pn:not(#pn_{key}):not(#kmb), #sMap .lbl2:not(#lb_{key}):not(#lkmb)", {{opacity:.4}}, 0);',
        f'tl.fromTo("#pn_{key}", {{y:-70, scale:.4, opacity:0}}, {{y:0, scale:1, opacity:1, duration:.7, ease:"bounce.out"}}, .35);',
        'tl.fromTo("#kvr", {strokeDasharray:"1 1", strokeDashoffset:1}, {strokeDashoffset:0, duration:1.2, ease:"power1.inOut"}, 0);',
        f'tl.fromTo("#dist", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6, ease:"power2.out"}}, .6);',
        f'tl.to("#dist", {{opacity:0, duration:.4}}, {t_["fly"] + .5:.2f});',
        f'tl.fromTo("#sMap", {{scale:1}}, {{scale:8, duration:{t_["extin"] - t_["fly"] + .3:.2f}, ease:"power3.in"}}, {t_["fly"]:.2f});',
        f'tl.to("#sMap", {{opacity:0, duration:.7, ease:"sine.in"}}, {t_["extin"] - .5:.2f});',
        # exterior: grows from small under the map, name appears, slow push, then the dive into the doorway
        f'tl.fromTo("#sExt", {{scale:.45}}, {{scale:1, duration:{t_["extin"] - t_["fly"] + .6:.2f}, ease:"power2.out"}}, {t_["fly"]:.2f});',
        f'tl.fromTo("#sExt", {{filter:"brightness(.6)"}}, {{filter:"brightness(1)", duration:1.4, ease:"sine.out", immediateRender:false}}, {t_["fly"] + .6:.2f});',
        f'tl.fromTo("#nm", {{opacity:0, y:-24}}, {{opacity:1, y:0, duration:.8, ease:"power2.out"}}, {t_["extin"]:.2f});',
        f'tl.fromTo("#pl", {{opacity:0}}, {{opacity:1, duration:.8}}, {t_["extin"] + .4:.2f});',
        f'tl.to("#sExt", {{scale:1.08, duration:{t_["dive"] - t_["extin"] - .6:.2f}, ease:"sine.inOut"}}, {t_["extin"] + .6:.2f});',
        f'tl.to("#sExt", {{scale:9, duration:{t_["corr"] - t_["dive"] + 1.0:.2f}, ease:"power3.in"}}, {t_["dive"]:.2f});',
        f'tl.to("#sExt", {{opacity:0, duration:.7, ease:"sine.in"}}, {t_["corr"] + .1:.2f});',
        'tl.fromTo(".dlamp", {scale:1}, {scale:1.12, duration:.4, yoyo:true, repeat:%d, ease:"sine.inOut"}, 0);' % int(dur / 0.4),
        # hall: nested arches approached
        f'tl.fromTo("#grp", {{scale:.5}}, {{scale:1, duration:{t_["corr"] - t_["dive"]:.2f}, ease:"power2.out"}}, {t_["dive"]:.2f});',
        f'tl.to("#grp", {{scale:3.4, duration:{t_["san"] - t_["corr"] + 1.0:.2f}, ease:"power2.inOut"}}, {t_["corr"]:.2f});',
        f'tl.to("#sIn", {{opacity:0, duration:.9, ease:"sine.in"}}, {t_["san"]:.2f});',
        # sanctum: settles, slow zoom, silhouette emerges from the glow
        f'tl.fromTo("#sSan", {{scale:.55}}, {{scale:1, duration:{t_["san"] - t_["dive"] + .6:.2f}, ease:"power2.out"}}, {t_["dive"]:.2f});',
        f'tl.to("#sSan", {{scale:1.22, duration:{t_["end"] - t_["san"]:.2f}, ease:"sine.out"}}, {t_["san"] + .6:.2f});',
        f'tl.fromTo("#gl", {{opacity:.5, scale:.85}}, {{opacity:1, scale:1.1, duration:{t_["end"] - t_["san"]:.2f}, ease:"sine.inOut"}}, {t_["san"]:.2f});',
        f'tl.fromTo("#dei", {{opacity:0, scale:.94}}, {{opacity:1, scale:1, duration:1.6, ease:"sine.inOut"}}, {t_["san"] + .8:.2f});',
        'tl.fromTo(".fl", {scaleY:.94, rotation:-3}, {scaleY:1.08, rotation:3, duration:.33, yoyo:true, repeat:%d, ease:"sine.inOut"}, 0);' % int(dur / 0.33),
        f'tl.fromTo("#al", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.8, ease:"power2.out"}}, {t_["san"] + 1.0:.2f});',
        f'tl.fromTo("#dd", {{opacity:0, scale:.8}}, {{opacity:1, scale:1, duration:.8, ease:"back.out(1.6)"}}, {t_["san"] + 1.8:.2f});',
        f'tl.to("#pl", {{opacity:0, duration:.5}}, {t_["san"]:.2f});',
        f'tl.fromTo("#chip3", {{opacity:0}}, {{opacity:.9, duration:.6}}, {t_["extin"] + .8:.2f});',
        'tl.set("#fade", {opacity:1}, 0); tl.to("#fade", {opacity:0, duration:.35, ease:"sine.out"}, 0);',
        f'tl.to("#fade", {{opacity:1, duration:.4, ease:"sine.in"}}, {dur - .4:.2f});',
    ]
    return body, "\n".join(js)


# ---------------------------------------------------------------- Kumbakonam cards: clue / verse / timeline / ask (added 2026-11-03)
# In these four templates every time value is SECONDS on the clip clock. hf_build_all.py resolves {"s": sentence_index, "d": delay}
# anchors in the entries to seconds from the voice ledger; a plain number in params is also seconds.

_GLYPH_ATTR = 'fill="none" stroke="#ffd56a" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"'
CLUE_GLYPHS = {
    "leaf": ('<path pathLength="1" d="M18 112 Q100 6 182 112 Q100 178 18 112 Z"/><path pathLength="1" d="M26 112 L176 110"/>'
             '<path pathLength="1" d="M34 36 L166 176" stroke="#ff4a2a"/>'),
    "wave": ('<path pathLength="1" d="M8 96 q23 -30 46 0 t46 0 t46 0 t46 0"/><path pathLength="1" d="M8 132 q23 -30 46 0 t46 0 t46 0 t46 0"/>'
             '<path pathLength="1" d="M8 168 q23 -30 46 0 t46 0 t46 0 t46 0"/><path pathLength="1" d="M72 70 L100 16 L128 70 Z"/>'),
    "measure": ('<path pathLength="1" d="M52 78 L148 78 L136 176 L64 176 Z"/><path pathLength="1" d="M52 78 Q100 58 148 78"/>'
                '<path pathLength="1" d="M58 120 L142 120"/>'
                '<g class="gq" fill="#ffd56a" stroke="none"><circle cx="84" cy="44" r="5"/><circle cx="102" cy="30" r="5"/><circle cx="120" cy="44" r="5"/>'
                '<circle cx="96" cy="56" r="5"/><circle cx="112" cy="58" r="5"/></g>'),
    "voice": ('<path pathLength="1" d="M70 66 Q104 100 70 134"/><path pathLength="1" d="M98 44 Q150 100 98 156"/><path pathLength="1" d="M126 22 Q196 100 126 178"/>'
              '<text class="gq" x="20" y="124" font-size="84" fill="#ffd56a" stroke="none" style="font-weight:800">?</text>'),
    "q": '<text class="gq" x="100" y="152" text-anchor="middle" font-size="190" fill="#ffd56a" stroke="none" style="font-weight:800">?</text>',
}


def t_clue(p, S, dur):
    """A question card: gold numeral (or '?') scales in, the question writes on word by word, a line glyph draws behind it, and a row of
    four pips along the top shows which of the four promised questions this is (earlier ones dim-filled).
    p: num (1-4 or '?'), label ('கேள்வி'), text, glyph (leaf|wave|measure|voice|q), done [earlier nums], text_at / num_at (s), sub, tag.
    mode 'board' (the cue that announces all four): p['text'] = title, p['tiles_at'] = 4 times, p['tile_caps'] = 4 captions;
    the fourth tile stays sealed ('?')."""
    if p.get("mode") == "board":
        ta = p["tiles_at"]
        tiles = "".join(
            f'<div class="bt box{" sealed" if j == 3 else ""}" id="bt{j}"><b>{"?" if j == 3 else j + 1}</b>'
            f'<span>{e(p["tile_caps"][j])}</span></div>' for j in range(4))
        body = f"""
<style>
#title {{ top: 120px; font-size: 62px; font-weight: 800; opacity: 0; }}
#bts {{ position: absolute; left: 0; right: 0; top: 330px; display: flex; justify-content: center; }}
.bt {{ width: 380px; height: 330px; margin: 0 20px; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }}
.bt b {{ font-size: 170px; line-height: 1.0; font-weight: 800; color: #ffd56a; text-shadow: 0 0 26px rgba(255,190,60,.6); }}
.bt span {{ font-size: 40px; font-weight: 700; margin-top: 14px; color: #ffe1a0; text-align: center; padding: 0 14px; }}
.bt.sealed {{ border-color: #7a5a1a; background: rgba(12,5,0,.9); }}
.bt.sealed b {{ color: #ff6a3a; text-shadow: 0 0 30px rgba(255,80,40,.8); }}
#foot {{ top: 740px; font-size: 54px; font-weight: 800; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p['text'])}</div>
<div id="bts">{tiles}</div>
<div id="foot" class="c gold">{e(p.get('sub', ''))}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
        js = ['tl.fromTo("#title", {opacity:0, y:-30}, {opacity:1, y:0, duration:.7}, .2);']
        for j in range(4):
            js.append(f'tl.fromTo("#bt{j}", {{opacity:0, y:50, scale:.9}}, {{opacity:1, y:0, scale:1, duration:.6, ease:"back.out(1.5)"}}, {ta[j]:.2f});')
        js.append(f'tl.to("#bt3", {{borderColor:"#ff4a2a", boxShadow:"0 0 44px rgba(255,80,40,.85)", duration:.6, yoyo:true, repeat:{max(1, int(dur / 1.2))}, ease:"sine.inOut"}}, {ta[3] + .5:.2f});')
        js.append(f'tl.fromTo("#foot", {{opacity:0, y:22}}, {{opacity:1, y:0, duration:.7}}, {p.get("sub_at", ta[3] + 0.8):.2f});')
        if p.get("tag"):
            js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .6);')
        return body, "\n".join(js)
    num, done = p["num"], p.get("done", [])
    pips = "".join(f'<i class="pp {"cur" if k == num else ("dn" if k in done else "")}">{k}</i>' for k in range(1, 5)) if p.get("pips", True) else ""
    qtop = p.get("q_top", 280)
    words = p["text"].split()
    w_html = "".join(f'<span class="wd" id="w{j}">{e(w)}</span> ' for j, w in enumerate(words))
    body = f"""
<style>
#pips {{ position: absolute; left: 0; right: 0; top: 58px; display: flex; justify-content: center; opacity: 0; }}
.pp {{ width: 76px; height: 76px; margin: 0 16px; border-radius: 50%; border: 4px solid rgba(255,214,120,.45); color: rgba(255,226,160,.55);
       font-style: normal; font-size: 44px; font-weight: 800; text-align: center; line-height: 68px; }}
.pp.dn {{ background: rgba(217,162,39,.35); color: #fff3d0; border-color: #b98a1a; }}
.pp.cur {{ background: #ffd56a; color: #3a1c04; border-color: #fff2c0; box-shadow: 0 0 34px rgba(255,200,80,.9); }}
#cl {{ position: absolute; left: 130px; width: 520px; top: 190px; text-align: center; font-size: 56px; font-weight: 800; opacity: 0; }}
#cnum {{ position: absolute; left: 130px; width: 520px; top: 245px; text-align: center; font-size: 380px; line-height: 400px; font-weight: 800; opacity: 0;
         background: linear-gradient(180deg, #fff6c8 0%, #ffd56a 35%, #d99a1e 70%, #8a5a0c 100%); -webkit-background-clip: text; background-clip: text;
         color: transparent; filter: drop-shadow(0 8px 14px rgba(0,0,0,.85)); }}
#qt {{ position: absolute; left: 720px; width: 1080px; top: {qtop}px; font-size: {p.get("size", 78)}px; font-weight: 800; line-height: 1.32; color: #fff6e0;
       text-shadow: 0 4px 14px #000; }}
.wd {{ display: inline-block; opacity: 0; }}
#gl {{ position: absolute; left: 190px; top: 610px; width: 240px; height: 240px; opacity: .55; }}
#sub {{ top: 790px; font-size: 46px; font-weight: 700; opacity: 0; }}
</style>
<div id="pips">{pips}</div>
<div id="cl" class="gold">{e(p.get('label', 'கேள்வி'))}</div>
<div id="cnum">{e(str(num))}</div>
<svg id="gl" viewBox="0 0 200 200" {_GLYPH_ATTR}>{CLUE_GLYPHS.get(p.get("glyph", "q"), CLUE_GLYPHS["q"])}</svg>
<div id="qt">{w_html}</div>
<div id="sub" class="c white">{e(p.get('sub', ''))}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    na, ta_ = p.get("num_at", 0.3), p.get("text_at", 1.2)
    step = max(0.12, min(0.26, (dur - ta_ - 2.2) / max(1, len(words))))
    js = ['tl.fromTo("#pips", {opacity:0, y:-20}, {opacity:1, y:0, duration:.5}, .2);',
          f'tl.fromTo("#cl", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:.5}}, {na:.2f});',
          f'tl.fromTo("#cnum", {{opacity:0, scale:.4}}, {{opacity:1, scale:1, duration:.7, ease:"back.out(1.8)"}}, {na:.2f});',
          f'tl.to("#cnum", {{scale:1.05, duration:1.0, yoyo:true, repeat:{max(1, int(dur / 2.0))}, ease:"sine.inOut"}}, {na + .9:.2f});',
          f'for (let j=0;j<{len(words)};j++) tl.fromTo("#w"+j, {{opacity:0, y:18}}, {{opacity:1, y:0, duration:.35, ease:"power2.out"}}, {ta_:.2f} + j*{step:.3f});',
          f'tl.fromTo("#gl path", {{strokeDasharray:"1 1", strokeDashoffset:1}}, {{strokeDashoffset:0, duration:1.6, stagger:.3, ease:"power1.inOut"}}, {max(0.2, ta_ - 0.4):.2f});',
          f'tl.fromTo("#gl .gq", {{opacity:0}}, {{opacity:1, duration:.7}}, {ta_ + 0.8:.2f});',
          f'tl.fromTo("#sub", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.6}}, {p.get("sub_at", ta_ + step * len(words) + .4):.2f});']
    if p.get("glyph") in ("q", "voice"):
        js.append(f'tl.fromTo("#gl", {{scale:1}}, {{scale:1.08, duration:1.1, yoyo:true, repeat:{max(1, int(dur / 2.2))}, ease:"sine.inOut"}}, {ta_ + 1.5:.2f});')
    if p.get("tag"):
        js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .6);')
    return body, "\n".join(js)


def t_verse(p, S, dur):
    """A palm-leaf manuscript card: the line(s) write on left to right, a Tamil gloss fades in beneath, and an Alvar / source chip.
    Also used as a plain 'remember this' / title note (put any quotation marks in the text yourself). The verse wording is a PLACEHOLDER until
    checked against the Divya Prabandham; the on-screen caption says the verse is given by tradition and never prints a verse number.
    p: lines [(small label, text, t[, label time])], gloss (text, t), chip (str, t), foot (text, t), caption (top-right tag), size (line font px), top."""
    ln = p["lines"]
    l_html = "".join(f'<div class="vl" id="vl{j}"><small id="vs{j}">{e(a)}</small><b id="vt{j}">{e(b)}</b></div>' for j, (a, b, *_) in enumerate(ln))
    g, c, f = p.get("gloss"), p.get("chip"), p.get("foot")
    body = f"""
<style>
#vcol {{ position: absolute; left: 210px; width: 1500px; top: {p.get("top", 150)}px; display: flex; flex-direction: column; align-items: center; }}
#leaf {{ position: relative; width: 1500px; box-sizing: border-box; padding: 40px 130px; border-radius: 26px; opacity: 0;
         background: repeating-linear-gradient(180deg, rgba(90,60,10,0) 0 11px, rgba(90,60,10,.15) 11px 12px),
                     linear-gradient(90deg, #c4a652, #e3cb86 18%, #d6b865 60%, #b99848);
         border: 3px solid #8a6a2a; box-shadow: 0 12px 44px rgba(0,0,0,.75), inset 0 0 44px rgba(110,70,10,.45); }}
#leaf:before, #leaf:after {{ content: ""; position: absolute; top: 50%; width: 30px; height: 30px; margin-top: -15px; border-radius: 50%;
         background: #1c0d03; box-shadow: inset 0 0 8px #000; }}
#leaf:before {{ left: 46px; }} #leaf:after {{ right: 46px; }}
.vl {{ text-align: center; color: #3a2008; margin: 8px 0; }}
.vl small {{ display: block; font-size: 34px; font-weight: 700; color: #6b4a14; opacity: 0; }}
.vl b {{ display: block; font-size: {p.get("size", 84)}px; font-weight: 800; line-height: 1.22; clip-path: inset(0 100% 0 0); }}
#vg {{ margin-top: 30px; font-size: 54px; font-weight: 700; color: #fff3d0; text-shadow: 0 4px 14px #000; text-align: center; opacity: 0; }}
#vc {{ margin-top: 26px; font-size: 42px; font-weight: 800; padding: 8px 40px; border-radius: 34px; border: 3px solid #ffd56a;
       background: rgba(40,18,0,.75); color: #ffe9b0; box-shadow: 0 0 30px rgba(255,200,80,.5); opacity: 0; }}
#vf {{ margin-top: 26px; font-size: 48px; font-weight: 800; text-align: center; opacity: 0; }}
</style>
<div id="vcol"><div id="leaf">{l_html}</div>
<div id="vg">{e(g[0]) if g else ''}</div>{'<div id="vc">' + e(c[0]) + '</div>' if c else ''}<div id="vf" class="gold">{e(f[0]) if f else ''}</div></div>
{'<div class="tag" id="tg">' + e(p['caption']) + '</div>' if p.get('caption') else ''}"""
    js = ['tl.fromTo("#leaf", {opacity:0, y:30, scale:.97}, {opacity:1, y:0, scale:1, duration:.8, ease:"power2.out"}, .15);']
    for j, (_, txt, t, *lt) in enumerate(ln):
        w = min(2.6, 1.1 + 0.05 * len(txt))
        js.append(f'tl.fromTo("#vs{j}", {{opacity:0}}, {{opacity:1, duration:.4}}, {(lt[0] if lt else max(0.3, t - 0.2)):.2f});')
        js.append(f'tl.fromTo("#vt{j}", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 0% 0 0)", duration:{w:.2f}, ease:"power2.inOut"}}, {t:.2f});')
    if g:
        js.append(f'tl.fromTo("#vg", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.7}}, {g[1]:.2f});')
    if c:
        js.append(f'tl.fromTo("#vc", {{opacity:0, scale:.8}}, {{opacity:1, scale:1, duration:.6, ease:"back.out(1.6)"}}, {c[1]:.2f});')
    if f:
        js.append(f'tl.fromTo("#vf", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.7}}, {f[1]:.2f});')
    if p.get("caption"):
        js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .5);')
    js.append(f'tl.to("#leaf", {{scale:1.02, duration:{max(1.0, dur - 1.0):.2f}, ease:"sine.inOut"}}, .9);')
    return body, "\n".join(js)


def t_timeline(p, S, dur):
    """A horizontal line that draws left to right; each node lights on its time and shows a box (alternating above and below the line).
    Meant for a life sequence given as TRADITION (carries the chip) or a short chain of evidence.
    p: title, nodes [(main, sub, t[, border colour])], foot (text, t), tag, line_y."""
    nodes = p["nodes"]
    n = len(nodes)
    x0, x1, ly = 230, 1690, p.get("line_y", 520)
    xs = [960] if n == 1 else [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    bw = 560
    h, js = [], ['tl.fromTo("#title", {opacity:0, y:-24}, {opacity:1, y:0, duration:.6}, .1);',
                 'tl.fromTo("#base", {opacity:0}, {opacity:1, duration:.6}, .2);']
    js.append('tl.set("#prog", {scaleX:0.001}, 0);')
    if p.get("tag"):
        js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .5);')
    for i, nd in enumerate(nodes):
        main, sub, t = nd[0], nd[1], float(nd[2])
        col = nd[3] if len(nd) > 3 else "#d9a227"
        left = min(max(xs[i] - bw / 2, 40), 1920 - 40 - bw)
        up = (i % 2 == 0)
        pos = f"bottom:{1080 - (ly - 70)}px" if up else f"top:{ly + 70}px"
        cn = f"top:{ly - 70}px" if up else f"top:{ly + 20}px"
        h.append(f'<div class="cn" id="cn{i}" style="left:{xs[i] - 1.5:.0f}px;{cn};transform-origin:{"bottom" if up else "top"} center"></div>'
                 f'<div class="dt" id="dt{i}" style="left:{xs[i] - 21:.0f}px;top:{ly - 21}px"></div>'
                 f'<div class="nb box" id="nb{i}" style="left:{left:.0f}px;{pos};width:{bw}px;border-color:{col}"><div class="mn gold">{e(main)}</div>'
                 f'<div class="sb">{e(sub)}</div></div>')
        frac = (xs[i] - x0) / (x1 - x0) if n > 1 else 1
        js += [f'tl.to("#prog", {{scaleX:{max(0.02, frac):.3f}, duration:.9, ease:"power2.inOut"}}, {max(0.2, t - 0.5):.2f});',
               f'tl.to("#dt{i}", {{backgroundColor:"#ffd56a", boxShadow:"0 0 30px rgba(255,200,80,.95)", scale:1.25, duration:.4}}, {t:.2f});',
               f'tl.fromTo("#cn{i}", {{opacity:1, scaleY:0}}, {{opacity:1, scaleY:1, duration:.4}}, {t:.2f});',
               f'tl.fromTo("#nb{i}", {{opacity:0, y:{22 if not up else -22}}}, {{opacity:1, y:0, duration:.6, ease:"power2.out"}}, {t + 0.25:.2f});']
    f = p.get("foot")
    body = f"""
<style>
#title {{ top: 118px; font-size: 56px; font-weight: 800; opacity: 0; }}
#base {{ position: absolute; left: {x0}px; width: {x1 - x0}px; top: {ly - 4}px; height: 8px; border-radius: 4px; background: rgba(255,214,120,.25); opacity: 0; }}
#prog {{ position: absolute; left: {x0}px; width: {x1 - x0}px; top: {ly - 4}px; height: 8px; border-radius: 4px; background: #ffd56a;
         box-shadow: 0 0 18px rgba(255,200,80,.8); transform-origin: left center; }}
.dt {{ position: absolute; width: 42px; height: 42px; border-radius: 50%; background: #2a1406; border: 5px solid #ffd56a; box-sizing: border-box; }}
.cn {{ position: absolute; width: 3px; height: 50px; background: rgba(255,230,170,.7); opacity: 0; }}
.nb {{ position: absolute; padding: 14px 22px; text-align: center; opacity: 0; box-sizing: border-box; }}
.mn {{ font-size: 44px; font-weight: 800; line-height: 1.25; }}
.sb {{ font-size: 33px; font-weight: 700; color: #fff3d0; line-height: 1.3; margin-top: 4px; }}
#foot {{ top: {p.get("foot_top", 800)}px; font-size: 46px; font-weight: 800; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
<div id="base"></div><div id="prog"></div>
{''.join(h)}
<div id="foot" class="c gold">{e(f[0]) if f else ''}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    if f:
        js.append(f'tl.fromTo("#foot", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.7}}, {f[1]:.2f});')
    return body, "\n".join(js)


def t_ask(p, S, dur):
    """A comment-question card: a cream speech bubble whose lines fade in as they are spoken, optional answer chips, a pulsing call to
    action, and a pulsing icon ('comment' or, for a follow card, 'lamp').
    p: lines [(text, t)], chips [(text, t)], cta (text, t), icon ('comment'|'lamp'), size (bubble font px), tag."""
    lines, chips, cta = p["lines"], p.get("chips", []), p.get("cta")
    l_html = "".join(f'<div class="al" id="al{j}">{e(t)}</div>' for j, (t, _) in enumerate(lines))
    c_html = "".join(f'<span class="chip box" id="ch{j}">{e(t)}</span>' for j, (t, _) in enumerate(chips))
    if p.get("icon", "comment") == "lamp":
        icon = '<div id="ico"><div id="flame2"></div><div id="base2"></div></div>'
    else:
        icon = ('<svg id="ico" viewBox="0 0 120 110"><path d="M12 14 H108 Q114 14 114 20 V68 Q114 74 108 74 H56 L30 98 V74 H12 Q6 74 6 68 V20 Q6 14 12 14 Z" '
                'fill="#ffd56a" stroke="#fff2c0" stroke-width="4"/><circle class="dd" cx="34" cy="44" r="7" fill="#3a1c04"/><circle class="dd" cx="60" cy="44" r="7" fill="#3a1c04"/>'
                '<circle class="dd" cx="86" cy="44" r="7" fill="#3a1c04"/></svg>')
    body = f"""
<style>
#ico {{ position: absolute; left: 80px; top: 60px; width: 130px; height: 120px; opacity: 0; filter: drop-shadow(0 0 20px rgba(255,200,80,.8)); }}
#flame2 {{ position: absolute; left: 44px; top: 0; width: 42px; height: 82px; border-radius: 50% 50% 50% 50% / 70% 70% 30% 30%; transform-origin: 50% 100%;
           background: radial-gradient(ellipse at 50% 75%, #fff8d0 0%, #ffd040 35%, #ff7a10 70%, rgba(255,80,0,0) 100%); }}
#base2 {{ position: absolute; left: 20px; top: 84px; width: 90px; height: 32px; border-radius: 0 0 50px 50px; background: #b07a1c; }}
#acol {{ position: absolute; left: 260px; width: 1400px; top: 120px; display: flex; flex-direction: column; align-items: center; }}
#bub {{ position: relative; width: 1400px; box-sizing: border-box; padding: 44px 70px; border-radius: 48px; background: #fff3d0; color: #3a1c04;
        text-align: center; opacity: 0; box-shadow: 0 14px 50px rgba(0,0,0,.7), 0 0 40px rgba(255,200,80,.35); }}
#bub:after {{ content: ""; position: absolute; left: 140px; bottom: -44px; border-left: 30px solid transparent; border-right: 50px solid transparent; border-top: 46px solid #fff3d0; }}
.al {{ font-size: {p.get("size", 66)}px; font-weight: 800; line-height: 1.32; opacity: 0; }}
#chs {{ display: flex; flex-wrap: wrap; justify-content: center; margin-top: 56px; }}
.chip {{ font-size: 50px; font-weight: 800; padding: 12px 36px; margin: 10px 12px; opacity: 0; }}
#cta {{ margin-top: 34px; font-size: 62px; font-weight: 800; opacity: 0; }}
</style>
{icon}
<div id="acol"><div id="bub">{l_html}</div><div id="chs">{c_html}</div><div id="cta" class="gold">{e(cta[0]) if cta else ''}</div></div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    js = ['tl.fromTo("#bub", {opacity:0, scale:.88, y:30}, {opacity:1, scale:1, y:0, duration:.7, ease:"back.out(1.5)"}, .2);',
          'tl.fromTo("#ico", {opacity:0, scale:.5}, {opacity:1, scale:1, duration:.6, ease:"back.out(2)"}, .4);']
    for j, (_, t) in enumerate(lines):
        js.append(f'tl.fromTo("#al{j}", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:.5, ease:"power2.out"}}, {t:.2f});')
    for j, (_, t) in enumerate(chips):
        js.append(f'tl.fromTo("#ch{j}", {{opacity:0, scale:.6}}, {{opacity:1, scale:1, duration:.4, ease:"back.out(2)"}}, {t:.2f});')
    if chips:
        js.append(f'tl.to(".chip", {{borderColor:"#ffcf5a", boxShadow:"0 0 36px rgba(255,200,80,.9)", duration:.5}}, {chips[-1][1] + 0.8:.2f});')
    if cta:
        js.append(f'tl.fromTo("#cta", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:.7}}, {cta[1]:.2f});')
        js.append(f'tl.to("#cta", {{scale:1.06, duration:.7, yoyo:true, repeat:{max(1, int(max(1.0, dur - cta[1]) / 0.7))}, ease:"sine.inOut"}}, {cta[1] + .8:.2f});')
    if p.get("icon") == "lamp":
        js.append(f'tl.fromTo("#flame2", {{rotation:-5, scaleY:.94}}, {{rotation:5, scaleY:1.08, duration:.33, yoyo:true, repeat:{int(dur / 0.33)}, ease:"sine.inOut"}}, 0);')
    else:
        js.append(f'tl.fromTo(".dd", {{scale:.5, transformOrigin:"center"}}, {{scale:1.15, duration:.4, stagger:.18, yoyo:true, repeat:{max(1, int(dur / 1.0))}, ease:"sine.inOut"}}, .8);')
    if p.get("tag"):
        js.append('tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .6);')
    return body, "\n".join(js)


def t_route(p, S, dur):
    """Relief map panel (left) + numbered temple list (right). Pins drop at their time, the route line draws to each; `at` None = already lit.
    p: photo (relief jpg 1100x780 made for `box`), box [lat0, lat1, lon0, lon1], pins [{label, lat, lon, at, side(r|l|t|b), hot}], title, tag, note.
    The line joins the pins in the ORDER OF THE VIDEO - it is a story order, not a historical route (say so in `note`)."""
    PW, PH = 1100, 780
    lat0, lat1, lon0, lon1 = p["box"]
    pins = p["pins"]
    n = len(pins)
    xy = [((q["lon"] - lon0) / (lon1 - lon0) * PW, (lat1 - q["lat"]) / (lat1 - lat0) * PH) for q in pins]
    ih = min(96, 520 // max(1, n))
    nd = min(58, ih - 8)
    seg, pin_h, lab_h, li_h, js = [], [], [], [], []
    for i, q in enumerate(pins):
        x, y = xy[i]
        at = q.get("at")
        hot = q.get("hot", False)
        col = "#ff6a2a" if hot else "#ffd56a"
        pin_h.append(f'<div class="pn" id="pn{i}" style="left:{x - 14:.0f}px;top:{y - 14:.0f}px"><div class="pr" id="pr{i}" style="border-color:{col}"></div>'
                     f'<div class="pd" id="pd{i}" style="background:{col}"></div></div>')
        sd = q.get("side", "r")
        pos = {"r": f"left:{x + 24:.0f}px;top:{y - 24:.0f}px", "l": f"right:{PW - x + 24:.0f}px;top:{y - 24:.0f}px",
               "t": f"left:{x - 150:.0f}px;width:300px;text-align:center;top:{y - 68:.0f}px", "b": f"left:{x - 150:.0f}px;width:300px;text-align:center;top:{y + 22:.0f}px"}[sd]
        lab_h.append(f'<div class="lb" id="lb{i}" style="{pos}{";display:none" if q.get("nolabel") else ""}">{e(q["label"])}</div>')
        li_h.append(f'<div class="li" id="li{i}" style="top:{250 + i * ih}px;height:{ih - 8}px"><span class="nn" id="nn{i}" style="width:{nd}px;height:{nd}px;line-height:{nd - 6}px;font-size:{round(nd * 0.58)}px">{i + 1}</span><span class="nm">{e(q["label"])}</span></div>')
        if i:
            x0, y0 = xy[i - 1]
            mx, my = (x0 + x) / 2, (y0 + y) / 2
            dx, dy = x - x0, y - y0
            cx, cy = mx - dy * 0.12, my + dx * 0.12
            seg.append(f'<path class="sg" id="sg{i}" pathLength="1" d="M{x0:.1f} {y0:.1f} Q{cx:.1f} {cy:.1f} {x:.1f} {y:.1f}"/>')
        if at is None:
            js.append(f'tl.set("#pn{i},#lb{i}", {{opacity:1}}, 0); tl.set("#li{i}", {{opacity:.8}}, 0); tl.set("#pd{i}", {{scale:.8}}, 0);')
            js.append(f'tl.set("#nn{i}", {{backgroundColor:"#ffd56a", color:"#2a1406"}}, 0);')
            if i:
                js.append(f'tl.set("#sg{i}", {{strokeDashoffset:0, opacity:.55}}, 0);')
        else:
            a = float(at)
            if i:
                js.append(f'tl.fromTo("#sg{i}", {{strokeDashoffset:1, opacity:1}}, {{strokeDashoffset:0, duration:.9, ease:"power2.inOut"}}, {max(0.1, a - 0.8):.2f});')
            js += [f'tl.fromTo("#pn{i}", {{opacity:0, y:-60, scale:.3}}, {{opacity:1, y:0, scale:1, duration:.55, ease:"bounce.out"}}, {a:.2f});',
                   f'tl.fromTo("#pr{i}", {{scale:.4, opacity:.95}}, {{scale:3.2, opacity:0, duration:1.1, ease:"power2.out"}}, {a + 0.4:.2f});',
                   f'tl.fromTo("#lb{i}", {{opacity:0, y:8}}, {{opacity:1, y:0, duration:.5}}, {a + 0.3:.2f});',
                   f'tl.fromTo("#li{i}", {{opacity:.22, x:30}}, {{opacity:1, x:0, duration:.55, ease:"power2.out"}}, {a + 0.1:.2f});',
                   f'tl.to("#nn{i}", {{backgroundColor:"{"#ff6a2a" if hot else "#ffd56a"}", color:"#2a1406", duration:.4}}, {a + 0.1:.2f});']
            if i + 1 < n and pins[i + 1].get("at") is not None:
                js.append(f'tl.to("#li{i}", {{opacity:.8, duration:.5}}, {float(pins[i + 1]["at"]) - 0.4:.2f});')
    note = p.get("note")
    body = f"""
<style>
#panel {{ position: absolute; left: 70px; top: 80px; width: {PW}px; height: {PH}px; border-radius: 26px; overflow: hidden; border: 4px solid #d9a227;
          box-shadow: 0 0 40px rgba(255,190,60,.35); background: #061b20; opacity: 0; }}
#mp {{ position: absolute; left: 0; top: 0; width: {PW}px; height: {PH}px; }}
#vg {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%); }}
#rt {{ position: absolute; left: 0; top: 0; width: {PW}px; height: {PH}px; }}
.sg {{ fill: none; stroke: #ffd56a; stroke-width: 4; stroke-linecap: round; stroke-dasharray: 1; stroke-dashoffset: 1; filter: drop-shadow(0 0 6px rgba(255,200,80,.9)); }}
.pn {{ position: absolute; width: 28px; height: 28px; opacity: 0; }}
.pd {{ position: absolute; inset: 3px; border-radius: 50%; border: 3px solid #fff2c0; box-shadow: 0 0 18px rgba(255,200,80,.95); }}
.pr {{ position: absolute; inset: 0; border-radius: 50%; border: 4px solid; opacity: 0; }}
.lb {{ position: absolute; font-size: 31px; font-weight: 800; color: #fff6e0; padding: 4px 16px; border-radius: 16px; background: rgba(8,22,26,.78);
       white-space: nowrap; opacity: 0; }}
#hd {{ position: absolute; left: 1230px; width: 640px; top: 150px; font-size: 48px; font-weight: 800; opacity: 0; white-space: nowrap; }}
.li {{ position: absolute; left: 1230px; width: 620px; display: flex; align-items: center; opacity: .22; }}
.nn {{ width: 58px; height: 58px; border-radius: 50%; border: 4px solid #ffd56a; color: #ffd56a; font-size: 34px; font-weight: 800; text-align: center; line-height: 52px;
       box-sizing: border-box; margin-right: 22px; flex: none; }}
.nm {{ font-size: {min(40, ih - 10)}px; white-space: nowrap; font-weight: 800; color: #fff6e0; text-shadow: 0 3px 10px #000; }}
#nt {{ position: absolute; left: 1230px; width: 620px; top: 790px; font-size: 28px; font-weight: 700; color: #ffe6a8; line-height: 1.3; opacity: 0; }}
</style>
<div id="panel"><img id="mp" src="photo.jpg"><div id="vg"></div><svg id="rt" viewBox="0 0 {PW} {PH}">{''.join(seg)}</svg>{''.join(pin_h)}{''.join(lab_h)}</div>
<div id="hd" class="gold">{e(p.get('title', ''))}</div>
{''.join(li_h)}
<div id="nt">{e(note) if note else ''}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    js = ['tl.fromTo("#panel", {opacity:0, scale:.96}, {opacity:1, scale:1, duration:.7, ease:"power2.out"}, 0);',
          f'tl.fromTo("#mp", {{scale:1.07}}, {{scale:1, duration:{dur:.2f}, ease:"sine.out"}}, 0);',
          'tl.fromTo("#hd", {opacity:0, y:-20}, {opacity:1, y:0, duration:.6}, .2);',
          'tl.fromTo("#nt", {opacity:0}, {opacity:1, duration:.7}, .9);',
          'tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .5);'] + js
    return body, "\n".join(js)


def t_cards(p, S, dur):
    """Two panels side by side (tradition vs record, or two claims). Lines light on their times; a line may carry a flag:
    'unv' = small 'உறுதி இல்லை' pill, 'bad' = red border (the claim has no record).
    p: title, k/n (progress dots), left/right {head, col, lines [(text, t[, flag])]}, foot (text, t), tag."""
    def panel(side, d):
        col = d.get("col", "#ffb347")
        rows = []
        for j, ln in enumerate(d["lines"]):
            fl = ln[2] if len(ln) > 2 else ""
            pill = '<span class="up">உறுதி இல்லை</span>' if fl == "unv" else ""
            rows.append(f'<div class="rw {fl}" id="{side}{j}"><span class="bl" style="background:{col}"></span><span class="rt">{e(ln[0])}{pill}</span></div>')
        return (f'<div class="pa" id="pa_{side}" style="left:{100 if side == "L" else 1000}px;border-color:{col}">'
                f'<div class="ph" style="background:{col}">{e(d["head"])}</div><div class="pb">{"".join(rows)}</div></div>')
    L, R = p["left"], p["right"]
    k, n = p.get("k"), p.get("n", 5)
    dots = "".join(f'<i class="{"on" if k and i < k else ""}"></i>' for i in range(n)) if k else ""
    foot = p.get("foot")
    body = f"""
<style>
#title {{ top: 70px; font-size: 80px; font-weight: 800; opacity: 0; }}
#dots {{ position: absolute; left: 0; right: 0; top: 190px; text-align: center; opacity: 0; }}
#dots i {{ display: inline-block; width: 22px; height: 22px; border-radius: 50%; margin: 0 9px; border: 3px solid #ffd56a; box-sizing: border-box; }}
#dots i.on {{ background: #ffd56a; box-shadow: 0 0 14px rgba(255,200,80,.9); }}
.pa {{ position: absolute; top: 250px; width: 820px; min-height: 480px; box-sizing: border-box; border: 4px solid; border-radius: 26px; background: rgba(24,10,0,.84);
       box-shadow: 0 0 30px rgba(0,0,0,.6); opacity: 0; overflow: hidden; }}
.ph {{ font-size: 50px; font-weight: 800; color: #2a1406; text-align: center; padding: 8px 0 10px; }}
.pb {{ padding: 20px 30px 24px; }}
.rw {{ display: flex; align-items: flex-start; margin: 0 0 16px; padding: 10px 14px; border-radius: 16px; border: 3px solid transparent; opacity: 0; }}
.bl {{ width: 16px; height: 16px; border-radius: 50%; margin: 20px 18px 0 0; flex: none; }}
.rt {{ font-size: 38px; font-weight: 700; color: #fff3d0; line-height: 1.32; }}
.up {{ display: inline-block; margin-left: 12px; font-size: 26px; padding: 2px 14px; border-radius: 18px; border: 3px dashed #c9bfa8; color: #e6dcc4; vertical-align: middle; }}
.rw.bad {{ border-color: #ff4a2a; box-shadow: 0 0 22px rgba(255,80,40,.6); }}
#foot {{ top: {p.get("foot_top", 790)}px; font-size: 46px; font-weight: 800; opacity: 0; }}
</style>
<div id="title" class="c white">{e(p.get('title', ''))}</div>
<div id="dots">{dots}</div>
{panel("L", L)}{panel("R", R)}
<div id="foot" class="c gold">{e(foot[0]) if foot else ''}</div>
{'<div class="tag" id="tg">' + e(p['tag']) + '</div>' if p.get('tag') else ''}"""
    js = ['tl.fromTo("#title", {opacity:0, y:-26}, {opacity:1, y:0, duration:.6}, .1);',
          'tl.fromTo("#dots", {opacity:0}, {opacity:1, duration:.6}, .4);',
          'tl.fromTo("#pa_L", {opacity:0, x:-40}, {opacity:1, x:0, duration:.7, ease:"power2.out"}, .3);',
          'tl.fromTo("#pa_R", {opacity:0, x:40}, {opacity:1, x:0, duration:.7, ease:"power2.out"}, .45);',
          'tl.fromTo("#tg", {opacity:0}, {opacity:1, duration:.5}, .6);']
    for side, d in (("L", L), ("R", R)):
        for j, ln in enumerate(d["lines"]):
            js.append(f'tl.fromTo("#{side}{j}", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:.55, ease:"power2.out"}}, {float(ln[1]):.2f});')
    if foot:
        js.append(f'tl.fromTo("#foot", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.7}}, {float(foot[1]):.2f});')
    return body, "\n".join(js)


# ---------------------------------------------------------------- vertical (9:16) overlay templates
# Added 2026-11-09 for the Thanjavur 'built on sand' Short. Canvas 1080x1920, rendered TRANSPARENT (stage(..., size=VSIZE,
# transparent=True) + render_dir(..., fmt="mov")) and laid over the Blender shots. Text blocks stay above y~880 (Shorts
# captions + the player rail sit lower); only thin pointer lines go further down. Tamil is shaped by Chrome, never Pillow.
VSIZE = (1080, 1920)


def _outline(col, w, blur=0):
    """Text outline from 16 text-shadows (works on Tamil in Chrome; -webkit-text-stroke thins the glyph bowls)."""
    import math as _m
    return ", ".join(f"{w * _m.cos(a * _m.pi / 8):.1f}px {w * _m.sin(a * _m.pi / 8):.1f}px {blur}px {col}" for a in range(16))


def _vals(a, b, steps, ease="out"):
    """Integer steps from a to b for a stacked-number counter (seek-safe: each value is its own element)."""
    out = []
    for k in range(steps + 1):
        u = k / steps
        f = 1 - (1 - u) ** 3 if ease == "out" else (0.5 - 0.5 * __import__("math").cos(__import__("math").pi * u))
        v = round(a + (b - a) * f)
        if not out or v != out[-1]:
            out.append(v)
    return out


def t_vhook(p, S, dur):
    """9:16 hook title: line 1 drops in, line 2 slams with a shake, '?!' pulses, then everything clears at `out`."""
    at1, at2 = p.get("at1", 0.08), p.get("at2", 0.42)
    out = p.get("out", dur - 0.35)
    l2 = e(p["l2"])
    if l2.endswith("?!"):
        l2 = l2[:-2] + '<span id="q">?!</span>'
    body = f"""
<style>
#vig {{ position: absolute; left: -15%; right: -15%; top: {p.get("vig_top", 170)}px; height: 760px; opacity: 0;
        background: radial-gradient(ellipse at 50% 50%, rgba(12,5,0,.70) 0%, rgba(12,5,0,.42) 42%, rgba(12,5,0,0) 72%); }}
#l1 {{ top: {p.get("y1", 300)}px; font-size: {p.get("s1", 150)}px; line-height: 1.3; font-weight: 800; white-space: nowrap; color: #fff6e0; opacity: 0;
       text-shadow: {_outline("#3a1600", 7)}, 0 12px 26px rgba(0,0,0,.9); }}
#l2 {{ top: {p.get("y2", 500)}px; font-size: {p.get("s2", 170)}px; line-height: 1.3; font-weight: 800; white-space: nowrap; color: #ff6a1a; opacity: 0;
       text-shadow: {_outline("#fff6e6", 10)}, 0 14px 30px rgba(0,0,0,.9); }}
#q {{ display: inline-block; color: #ffd23a; }}
</style>
<div id="vig"></div>
<div id="l1" class="c">{e(p["l1"])}</div>
<div id="l2" class="c">{l2}</div>"""
    js = f"""
tl.fromTo("#vig", {{opacity:0}}, {{opacity:1, duration:.25, ease:"power1.out"}}, 0);
tl.fromTo("#l1", {{opacity:0, scale:1.7, y:-40}}, {{opacity:1, scale:1, y:0, duration:.38, ease:"back.out(2)"}}, {at1});
tl.fromTo("#l2", {{opacity:0, scale:2.4}}, {{opacity:1, scale:1, duration:.32, ease:"power4.out"}}, {at2});
tl.fromTo("#l2", {{x:-12}}, {{x:12, duration:.045, yoyo:true, repeat:5, ease:"sine.inOut"}}, {at2 + 0.3:.2f});
tl.to("#l2", {{x:0, duration:.06}}, {at2 + 0.58:.2f});
tl.fromTo("#q", {{scale:1}}, {{scale:1.22, duration:.28, yoyo:true, repeat:3, ease:"sine.inOut"}}, {at2 + 0.65:.2f});
tl.to("#l1, #l2", {{opacity:0, scale:1.08, duration:.3, ease:"power2.in"}}, {out:.2f});
tl.to("#vig", {{opacity:0, duration:.3}}, {out + 0.05:.2f});"""
    return body, js


def t_vruler(p, S, dur):
    """9:16 height counter: a ruler grows up the left edge, a marker climbs it while the number counts 0 -> n (ease-out,
    lands exactly on n at at+span), unit + sub label beside it."""
    n, at, span = p["n"], p.get("at", 1.0), p.get("span", 2.6)
    x, yt, yb = p.get("x", 120), p.get("y_top", 220), p.get("y_bot", 840)
    vals = _vals(0, n, p.get("steps", 40))
    nums = "".join(f'<b id="k{i}">{v}</b>' for i, v in enumerate(vals))
    ticks = "".join(f'<i style="top:{yt + (yb - yt) * k / 12:.0f}px;width:{34 if k % 3 == 0 else 18}px"></i>' for k in range(13))
    out = p.get("out", dur - 0.45)
    body = f"""
<style>
#rul {{ position: absolute; left: {x - 3}px; top: {yt}px; width: 6px; height: {yb - yt}px; background: linear-gradient(#ffe7a0, #d99a1e);
        box-shadow: 0 0 14px rgba(255,190,60,.8); transform-origin: 50% 100%; }}
#ticks i {{ position: absolute; left: {x}px; height: 4px; background: #ffd56a; opacity: 0; box-shadow: 0 0 8px rgba(255,190,60,.7); }}
#gnd {{ position: absolute; left: {x - 40}px; top: {yb}px; width: 80px; height: 6px; background: #ffd56a; opacity: 0; }}
#mk {{ position: absolute; left: {x - 34}px; top: {yb - 3}px; width: 68px; height: 6px; background: #ff6a1a; border-radius: 3px;
       box-shadow: 0 0 22px rgba(255,110,30,1); opacity: 0; }}
#numbox {{ position: absolute; left: {x + 60}px; top: {yt - 70}px; width: 900px; height: 260px; opacity: 0; }}
#num {{ position: absolute; left: 0; top: 0; width: 470px; height: 260px; }}
#num b {{ position: absolute; right: 0; top: 0; font-size: 210px; line-height: 260px; font-weight: 800; color: #ff6a1a; opacity: 0;
          text-shadow: {_outline("#fff6e6", 7)}, 0 0 34px rgba(255,90,20,.8); }}
#unit {{ position: absolute; left: 490px; top: 64px; font-size: 104px; line-height: 160px; font-weight: 800; color: #fff6e0;
         text-shadow: {_outline("#3a1600", 5)}, 0 8px 18px #000; }}
#vsub {{ position: absolute; left: {x + 70}px; top: {yt + 200}px; font-size: 56px; line-height: 1.35; font-weight: 700; color: #ffe6a8; opacity: 0;
         text-shadow: {_outline("#2a1000", 4)}, 0 6px 14px #000; }}
</style>
<div id="rul"></div><div id="ticks">{ticks}</div><div id="gnd"></div><div id="mk"></div>
<div id="numbox"><div id="num">{nums}</div><div id="unit">{e(p.get("unit", ""))}</div></div>
<div id="vsub">{e(p.get("sub", ""))}</div>"""
    js = [f'tl.fromTo("#gnd", {{opacity:0, scaleX:0}}, {{opacity:1, scaleX:1, duration:.4, ease:"power2.out"}}, .2);',
          f'tl.fromTo("#rul", {{scaleY:0}}, {{scaleY:1, duration:.9, ease:"power2.inOut"}}, .3);',
          f'tl.to("#ticks i", {{opacity:1, duration:.25, stagger:.05}}, .5);',
          f'tl.fromTo("#mk", {{opacity:0}}, {{opacity:1, duration:.3}}, {at - 0.3:.2f});',
          f'tl.fromTo("#numbox", {{opacity:0, x:-30}}, {{opacity:1, x:0, duration:.45, ease:"power2.out"}}, {at - 0.35:.2f});',
          f'tl.to("#mk", {{y:{yt - yb}, duration:{span}, ease:"power2.out"}}, {at});',
          f"""for (let i=0;i<{len(vals)};i++) {{
  const t = {at} + {span}*i/{len(vals) - 1};
  tl.set("#k"+i, {{opacity:1}}, t); if (i<{len(vals) - 1}) tl.set("#k"+i, {{opacity:0}}, {at} + {span}*(i+1)/{len(vals) - 1});
}}""",
          f'tl.fromTo("#num", {{scale:1}}, {{scale:1.14, duration:.18, yoyo:true, repeat:1, ease:"sine.inOut", transformOrigin:"100% 50%"}}, {at + span:.2f});',
          f'tl.fromTo("#vsub", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:.55, ease:"power2.out"}}, {at + span + 0.25:.2f});',
          f'tl.to("#rul, #ticks i, #gnd, #mk, #numbox, #vsub", {{opacity:0, duration:.4, ease:"power1.in"}}, {out:.2f});']
    return body, "\n".join(js)


def t_vyear(p, S, dur):
    """9:16 year ticker: shows the start year with a label, then ticks to the end year (smooth in-out) while a timeline bar
    fills; the label swaps to `label2` on arrival. frm == to gives a static year card (year + label, no ticking)."""
    a, b, at, span = p["frm"], p["to"], p.get("at", 1.2), p.get("span", 4.2)
    static = a == b
    vals = [a] if static else _vals(a, b, p.get("steps", 70), ease="inout")
    nums = "".join(f'<b id="k{i}">{v}</b>' for i, v in enumerate(vals))
    out = p.get("out", dur - 0.45)
    yt = p.get("y", 190)
    bar = "" if static else (f'<div id="bar"><div id="fill"></div></div>'
                             f'<div class="end" style="left:150px">{a}</div><div class="end" style="right:150px">{b}</div>')
    body = f"""
<style>
#pre {{ top: {yt}px; font-size: 64px; font-weight: 800; color: #ffe6a8; opacity: 0; text-shadow: {_outline("#2a1000", 4)}, 0 6px 14px #000; }}
#yr {{ position: absolute; left: 0; right: 0; top: {yt + 70}px; height: 230px; }}
#yr b {{ position: absolute; left: 0; right: 0; text-align: center; font-size: 200px; line-height: 230px; font-weight: 800; color: #fff3d0;
         opacity: 0; font-variant-numeric: tabular-nums; text-shadow: {_outline("#5a2600", 7)}, 0 0 36px rgba(255,150,40,.8); }}
#bar {{ position: absolute; left: 150px; width: 780px; top: {yt + 330}px; height: 12px; border-radius: 6px; background: rgba(40,18,0,.65);
        border: 2px solid rgba(255,214,120,.7); opacity: 0; }}
#fill {{ position: absolute; left: 0; top: 0; bottom: 0; width: 100%; border-radius: 6px; background: linear-gradient(90deg, #d99a1e, #ffd56a);
         transform-origin: 0 50%; box-shadow: 0 0 14px rgba(255,190,60,.9); }}
.end {{ position: absolute; top: {yt + 352}px; font-size: 44px; font-weight: 700; color: #ffe6a8; opacity: 0; text-shadow: 0 4px 10px #000; }}
#la, #lb {{ top: {yt + (330 if static else 420)}px; font-size: 62px; font-weight: 800; opacity: 0; text-shadow: {_outline("#2a1000", 4)}, 0 6px 14px #000; }}
#la {{ color: #fff6e0; }} #lb {{ color: #ffd56a; }}
</style>
<div id="pre" class="c">{e(p.get("prefix", ""))}</div>
<div id="yr">{nums}</div>
{bar}
<div id="la" class="c">{e(p.get("label", ""))}</div>
<div id="lb" class="c">{e(p.get("label2", ""))}</div>"""
    js = [f'tl.fromTo("#pre", {{opacity:0, y:-20}}, {{opacity:1, y:0, duration:.45}}, {p.get("pre_at", 0.15):.2f});',
          f'tl.fromTo("#k0", {{opacity:0, scale:.75}}, {{opacity:1, scale:1, duration:.5, ease:"back.out(1.8)"}}, {p.get("year_at", 0.25):.2f});',
          f'tl.fromTo("#la", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.5}}, {p.get("label_at", 0.5):.2f});']
    if static:
        js.append(f'tl.to("#pre, #yr, #la", {{opacity:0, duration:.4}}, {out:.2f});')
        return body, "\n".join(js)
    js += [f'tl.fromTo("#bar, .end", {{opacity:0}}, {{opacity:1, duration:.45}}, {at - 0.45:.2f});',
           f'tl.fromTo("#fill", {{scaleX:0}}, {{scaleX:1, duration:{span}, ease:"sine.inOut"}}, {at});',
           f"""for (let i=1;i<{len(vals)};i++) {{
  const t = {at} + {span}*i/{len(vals) - 1};
  tl.set("#k"+(i-1), {{opacity:0}}, t); tl.set("#k"+i, {{opacity:1}}, t);
}}""",
           f'tl.to("#la", {{opacity:0, duration:.35}}, {at + span - 0.2:.2f});',
           f'tl.fromTo("#yr", {{scale:1}}, {{scale:1.12, duration:.2, yoyo:true, repeat:1, ease:"sine.inOut"}}, {at + span:.2f});',
           f'tl.fromTo("#lb", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.55, ease:"power2.out"}}, {at + span + 0.15:.2f});',
           f'tl.to("#pre, #yr, #bar, .end, #lb", {{opacity:0, duration:.4}}, {out:.2f});']
    return body, "\n".join(js)


def t_vcallout(p, S, dur):
    """9:16 label box with a leader line drawn to a point in the shot (pulsing ring at the point); optional title at the top
    and a second, smaller tag. Coordinates are frame pixels measured on the rendered shot."""
    at, out = p.get("at", 0.4), p.get("out", dur - 0.4)
    bx, by, bw = p["box"][0], p["box"][1], p.get("box_w", 620)
    px, py = p["point"]
    lx, ly = p.get("line_from", (bx + bw / 2, by + p.get("box_h", 170)))
    title = p.get("title")
    body = f"""
<style>
#tt {{ top: {p.get("title_y", 170)}px; font-size: {p.get("title_size", 96)}px; line-height: 1.3; font-weight: 800; color: #ffd56a; opacity: 0;
       text-shadow: {_outline("#3a1600", 6)}, 0 10px 22px #000; }}
#cb {{ position: absolute; left: {bx}px; top: {by}px; width: {bw}px; padding: 18px 0 22px; text-align: center; opacity: 0; }}
#cb .t {{ font-size: {p.get("size", 80)}px; line-height: 1.25; font-weight: 800; white-space: nowrap; }}
#cb .s {{ font-size: 40px; line-height: 1.3; font-weight: 700; color: #ffe6a8; margin-top: 4px; }}
#ld {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: visible; }}
#ring {{ position: absolute; left: {px - 34}px; top: {py - 34}px; width: 68px; height: 68px; border-radius: 50%; border: 5px solid #ffd56a;
         box-shadow: 0 0 22px rgba(255,190,60,.95); opacity: 0; }}
#dot {{ position: absolute; left: {px - 9}px; top: {py - 9}px; width: 18px; height: 18px; border-radius: 50%; background: #ffd56a; opacity: 0; }}
</style>
{f'<div id="tt" class="c">{e(title)}</div>' if title else ''}
<svg id="ld" viewBox="0 0 1080 1920"><path id="ln" pathLength="1" d="M{lx:.0f} {ly:.0f} L{px:.0f} {py:.0f}" fill="none" stroke="#ffd56a"
  stroke-width="5" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 6px rgba(255,190,60,.9))"/></svg>
<div id="cb" class="box"><div class="t gold">{e(p["text"])}</div>{f'<div class="s">{e(p["sub"])}</div>' if p.get("sub") else ''}</div>
<div id="ring"></div><div id="dot"></div>"""
    js = []
    if title:
        js += [f'tl.fromTo("#tt", {{opacity:0, y:-24}}, {{opacity:1, y:0, duration:.5, ease:"power2.out"}}, {p.get("title_at", at):.2f});']
    js += [f'tl.fromTo("#cb", {{opacity:0, scale:.75}}, {{opacity:1, scale:1, duration:.45, ease:"back.out(1.8)"}}, {at:.2f});',
           f'tl.to("#ln", {{strokeDashoffset:0, duration:.55, ease:"power2.inOut"}}, {at + 0.3:.2f});',
           f'tl.fromTo("#dot", {{opacity:0, scale:0}}, {{opacity:1, scale:1, duration:.25}}, {at + 0.8:.2f});',
           f'tl.fromTo("#ring", {{opacity:1, scale:.4}}, {{opacity:0, scale:1.8, duration:1.1, repeat:{max(0, int((out - at - 0.9) / 1.1) - 1)}, ease:"power1.out"}}, {at + 0.85:.2f});',
           f'tl.to("#cb, #ln, #dot, #tt", {{opacity:0, duration:.35}}, {out:.2f});']
    return body, "\n".join(js)


def t_vbadge(p, S, dur):
    """9:16 stamp badge: double ring with ticks slams in slightly rotated, big line + small line inside, slow ring spin."""
    at, out = p.get("at", 0.3), p.get("out", dur - 0.45)
    cx, cy, r = p.get("cx", 540), p.get("cy", 500), p.get("r", 280)
    ticks = "".join(f'<line x1="{r * 0.86:.0f}" y1="0" x2="{r * 0.93:.0f}" y2="0" transform="rotate({k * 6})"/>' for k in range(60))
    body = f"""
<style>
#bdg {{ position: absolute; left: {cx - r}px; top: {cy - r}px; width: {2 * r}px; height: {2 * r}px; opacity: 0; }}
#bdg .disc {{ position: absolute; inset: 0; border-radius: 50%; background: radial-gradient(circle, rgba(60,24,0,.88) 0%, rgba(25,9,0,.86) 70%);
              border: 8px solid #ffd56a; box-shadow: 0 0 50px rgba(255,170,50,.8), inset 0 0 40px rgba(255,170,50,.35); }}
#spin {{ position: absolute; inset: 0; }}
#bdg .big {{ position: absolute; left: 0; right: 0; top: {r * 0.42:.0f}px; text-align: center; font-size: {p.get("big_size", 170)}px; line-height: 1;
             font-weight: 800; color: #ff6a1a; text-shadow: {_outline("#fff6e6", 6)}, 0 0 30px rgba(255,90,20,.7); }}
#bdg .sm {{ position: absolute; left: 0; right: 0; top: {r * 1.12:.0f}px; text-align: center; font-size: {p.get("small_size", 80)}px; line-height: 1.3;
            font-weight: 800; color: #fff3d0; text-shadow: {_outline("#3a1600", 4)}; }}
#bsub {{ top: {cy + r + 40}px; font-size: 66px; font-weight: 800; color: #ffd56a; opacity: 0; text-shadow: {_outline("#3a1600", 5)}, 0 8px 18px #000; }}
</style>
<div id="bdg"><div class="disc"></div>
<svg id="spin" viewBox="{-r} {-r} {2 * r} {2 * r}"><g stroke="#ffd56a" stroke-width="4" stroke-linecap="round">{ticks}</g></svg>
<div class="big">{e(p["big"])}</div><div class="sm">{e(p.get("small", ""))}</div></div>
<div id="bsub" class="c">{e(p.get("sub", ""))}</div>"""
    js = [f'tl.fromTo("#bdg", {{opacity:0, scale:2.2, rotation:-24}}, {{opacity:1, scale:1, rotation:-6, duration:.42, ease:"power4.out"}}, {at});',
          f'tl.fromTo("#bdg", {{x:-10}}, {{x:10, duration:.045, yoyo:true, repeat:5}}, {at + 0.4:.2f});',
          f'tl.to("#bdg", {{x:0, duration:.06}}, {at + 0.68:.2f});',
          f'tl.fromTo("#spin", {{rotation:0}}, {{rotation:40, duration:{max(1.0, out - at):.2f}, ease:"none"}}, {at});',
          f'tl.fromTo("#bsub", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.5, ease:"power2.out"}}, {p.get("sub_at", at + 0.9):.2f});',
          f'tl.to("#bdg, #bsub", {{opacity:0, scale:1.06, duration:.4, ease:"power1.in"}}, {out:.2f});']
    return body, "\n".join(js)


def t_vchip(p, S, dur):
    """Small honesty chip ('மாதிரி · stylised model'), static after a short fade; loop it over a whole shot."""
    body = f"""
<style>
#chip {{ position: absolute; {f'right: {p["right"]}px' if "right" in p else f'left: {p.get("x", 40)}px'}; top: {p.get("y", 96)}px; font-size: {p.get("size", 36)}px; font-weight: 700;
         color: #ffe6a8; padding: 8px 24px 10px; border-radius: 30px; border: 2px solid rgba(255,214,120,.75); background: rgba(30,12,0,.62); }}
</style>
<div id="chip">{e(p["text"])}</div>"""
    return body, 'tl.set("#chip", {opacity:1}, 0);'


# Added 2026-11-09 for the Thiruvannamalai '8 lingams' Short (9:16, transparent). Same rules as above: Tamil shaped by Chrome,
# text above y~860, every move eased, counters land exactly on their number.
def _hpos(p, pad=None):
    """CSS left/width for a HUD block: p['left'] + p['width'] if given, else centred between plate_x margins."""
    if "left" in p:
        return f"left: {p['left']}px; width: {p['width']}px;"
    m = p.get("plate_x", 140) if pad is None else 0
    return f"left: {m}px; right: {m}px;"


def t_vcount(p, S, dur):
    """9:16 number counter on a dark plate: counts frm -> n (ease-out, lands on n at at+span), unit beside, sub below.
    `steps_at` = [t1, t2, ...] switches to a step counter (value frm+1+i appears at steps_at[i], with a pop each step)."""
    a, n, at, span = p.get("frm", 0), p["n"], p.get("at", 0.6), p.get("span", 2.0)
    steps = p.get("steps_at")
    vals = list(range(a, n + 1)) if steps else _vals(a, n, p.get("steps", 30))
    times = ([max(0.0, steps[0] - 0.5)] + list(steps)) if steps else [at + span * i / max(1, len(vals) - 1) for i in range(len(vals))]
    size, y, out = p.get("size", 170), p.get("y", 110), p.get("out", dur - 0.45)
    nw = int(len(str(max(vals))) * 0.62 * size) + 10
    nums = "".join(f'<b id="k{i}">{v}</b>' for i, v in enumerate(vals))
    body = f"""
<style>
#plate {{ position: absolute; {_hpos(p)} top: {y - 14}px; height: {int(size * 1.25) + (70 if p.get("sub") else 10)}px;
         border-radius: 28px; background: rgba(22,9,0,.62); border: 3px solid rgba(255,214,120,.55); opacity: 0; }}
#row {{ position: absolute; {_hpos(p, 0)} top: {y}px; height: {int(size * 1.25)}px; text-align: center; opacity: 0; }}
#nb {{ position: relative; display: inline-block; vertical-align: top; width: {nw}px; height: {int(size * 1.25)}px; }}
#nb b {{ position: absolute; right: 0; top: 0; font-size: {size}px; line-height: {int(size * 1.25)}px; font-weight: 800; color: {p.get("color", "#ffd23a")};
         opacity: 0; font-variant-numeric: tabular-nums; text-shadow: {_outline("#3a1600", 7)}, 0 0 30px rgba(255,150,30,.8); }}
#un {{ display: inline-block; vertical-align: top; margin-left: 22px; font-size: {int(size * 0.5)}px; line-height: {int(size * 1.25)}px; font-weight: 800;
       color: #fff6e0; text-shadow: {_outline("#3a1600", 5)}, 0 8px 18px #000; }}
#sb {{ {_hpos(p, 0)} text-align: center; top: {y + int(size * 1.2)}px; font-size: {p.get("sub_size", 46)}px; line-height: 1.3; font-weight: 700; color: #ffe6a8; opacity: 0;
       text-shadow: {_outline("#2a1000", 4)}, 0 6px 14px #000; }}
</style>
<div id="plate"></div>
<div id="row"><div id="nb">{nums}</div><div id="un">{e(p.get("unit", ""))}</div></div>
<div id="sb" style="position:absolute">{e(p.get("sub", ""))}</div>"""
    js = [f'tl.fromTo("#plate", {{opacity:0, scaleX:.85}}, {{opacity:1, scaleX:1, duration:.4, ease:"power2.out"}}, {max(0, times[0] - 0.35):.2f});',
          f'tl.fromTo("#row", {{opacity:0, y:-20}}, {{opacity:1, y:0, duration:.4, ease:"power2.out"}}, {max(0, times[0] - 0.3):.2f});']
    for i, t in enumerate(times):
        js.append(f'tl.set("#k{i}", {{opacity:1}}, {t:.3f});')
        if i + 1 < len(times):
            js.append(f'tl.set("#k{i}", {{opacity:0}}, {times[i + 1]:.3f});')
        if steps and i:
            js.append(f'tl.fromTo("#k{i}", {{scale:1.35}}, {{scale:1, duration:.35, ease:"back.out(2)", transformOrigin:"100% 50%"}}, {t:.3f});')
    if not steps:
        js.append(f'tl.fromTo("#nb", {{scale:1}}, {{scale:1.14, duration:.18, yoyo:true, repeat:1, ease:"sine.inOut", transformOrigin:"100% 50%"}}, {times[-1]:.2f});')
    js += [f'tl.fromTo("#sb", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:.5, ease:"power2.out"}}, {p.get("sub_at", times[-1] + 0.2):.2f});',
           f'tl.to("#plate, #row, #sb", {{opacity:0, duration:.4, ease:"power1.in"}}, {out:.2f});']
    return body, "\n".join(js)


def t_vdirs(p, S, dur):
    """9:16 map labels: for each item a yellow neon box flashes on the map point (mx, my) and a chip pops at (x, y),
    both at `at`. Chips stay until `out`; boxes shrink away after `hold`. items: [{text, sub?, x, y, mx, my, at, big?}]."""
    out, hold, bs = p.get("out", dur - 0.4), p.get("hold", 0.9), p.get("box", 112)
    chips, boxes, js = [], [], []
    for i, it in enumerate(p["items"]):
        big = it.get("big", False)
        sub = f'<span class="ds">{e(it["sub"])}</span>' if it.get("sub") else ""
        if it.get("text"): chips.append(f'<div id="d{i}" class="dc{" big" if big else ""}" style="left:{it["x"]:.0f}px;top:{it["y"]:.0f}px">{e(it["text"])}{sub}</div>')
        boxes.append(f'<div id="x{i}" class="nb" style="left:{it["mx"] - bs / 2:.0f}px;top:{it["my"] - bs / 2:.0f}px"></div>')
        t = it["at"]
        js += [f'tl.fromTo("#x{i}", {{opacity:0, scale:1.8}}, {{opacity:1, scale:1, duration:.3, ease:"power3.out"}}, {t - 0.05:.2f});',
               f'tl.to("#x{i}", {{opacity:0, scale:.7, duration:.35, ease:"power1.in"}}, {t + hold:.2f});',
               ] + ([f'tl.fromTo("#d{i}", {{opacity:0, scale:.4}}, {{opacity:1, scale:1, duration:.42, ease:"back.out(2.2)"}}, {t + 0.08:.2f});'] if it.get("text") else [])
    body = f"""
<style>
.dc {{ position: absolute; white-space: nowrap; padding: 6px 20px 9px; border-radius: 18px; text-align: center;
       font-size: {p.get("size", 38)}px; line-height: 1.2; font-weight: 800; color: #fff3d0; background: rgba(25,10,0,.78); border: 3px solid #d9a227;
       box-shadow: 0 0 16px rgba(255,190,60,.45); opacity: 0; }}
.dc.big {{ font-size: {p.get("big_size", 44)}px; color: #ffd23a; border-color: #ffd23a; }}
.ds {{ display: block; font-size: {p.get("sub_size", 26)}px; line-height: 1.2; font-weight: 700; color: #ffe6a8; }}
.nb {{ position: absolute; width: {bs}px; height: {bs}px; border-radius: 14px; border: 6px solid #ffe23a; opacity: 0;
       box-shadow: 0 0 22px rgba(255,226,58,.95), inset 0 0 16px rgba(255,226,58,.6); }}
</style>
{"".join(boxes)}
{"".join(chips)}"""
    if chips:
        js.insert(0, 'tl.set(".dc", {xPercent:-50, yPercent:-50}, 0);')
    if chips: js.append(f'tl.to(".dc", {{opacity:0, duration:.4, ease:"power1.in"}}, {out:.2f});')
    return body, "\n".join(js)


def t_varrow(p, S, dur):
    """9:16 circular arrow (clockwise by default) drawn round (cx, cy), arrowhead fades in at the end, label beside it,
    then a slow continuous turn. Use for 'clockwise only' / loop direction."""
    import math as _m
    cx, cy, r = p.get("cx", 540), p.get("cy", 170), p.get("r", 70)
    a0, sweep, cw = p.get("a0", -120), p.get("sweep", 290), p.get("clockwise", True)
    at, draw, out = p.get("at", 0.3), p.get("draw", 0.9), p.get("out", dur - 0.4)
    sgn = 1 if cw else -1                                     # screen y points down: +angle = clockwise
    a1 = a0 + sgn * sweep
    pt = lambda a: (cx + r * _m.cos(_m.radians(a)), cy + r * _m.sin(_m.radians(a)))
    x0, y0 = pt(a0); x1, y1 = pt(a1)
    tx, ty = -_m.sin(_m.radians(a1)) * sgn, _m.cos(_m.radians(a1)) * sgn         # tangent at the end
    nx, ny = -ty, tx
    hl, hw = p.get("head", 34), p.get("head", 34) * 0.7
    head = f"{x1 + tx * hl:.1f},{y1 + ty * hl:.1f} {x1 + nx * hw:.1f},{y1 + ny * hw:.1f} {x1 - nx * hw:.1f},{y1 - ny * hw:.1f}"
    large = 1 if sweep > 180 else 0
    body = f"""
<style>
#arw {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: visible; }}
#alb {{ position: absolute; left: {p.get("lx", cx + r + 40)}px; top: {p.get("ly", cy - 46)}px; font-size: {p.get("size", 64)}px; line-height: 1.3;
        font-weight: 800; color: #ffd23a; opacity: 0; white-space: nowrap; text-shadow: {_outline("#3a1600", 6)}, 0 8px 18px #000; }}
#asb {{ position: absolute; left: {p.get("lx", cx + r + 40)}px; top: {p.get("ly", cy - 46) + int(p.get("size", 64) * 1.25)}px; font-size: 40px;
        font-weight: 700; color: #ffe6a8; opacity: 0; white-space: nowrap; text-shadow: {_outline("#2a1000", 4)}, 0 6px 14px #000; }}
</style>
<svg id="arw" viewBox="0 0 1080 1920"><g id="ag" style="transform-origin:{cx}px {cy}px">
<circle cx="{cx}" cy="{cy}" r="{r + 26}" fill="{"rgba(22,9,0,.55)" if p.get("disc", True) else "none"}" stroke="{"rgba(255,214,120,.5)" if p.get("disc", True) else "none"}" stroke-width="3" id="adisc" opacity="0"/>
<path id="arc" pathLength="1" d="M{x0:.1f} {y0:.1f} A{r} {r} 0 {large} {1 if cw else 0} {x1:.1f} {y1:.1f}" fill="none" stroke="#ffe23a" stroke-width="12"
  stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 8px rgba(255,226,58,.9))"/>
<polygon id="ahd" points="{head}" fill="#ffe23a" opacity="0" style="filter:drop-shadow(0 0 8px rgba(255,226,58,.9))"/></g></svg>
<div id="alb">{e(p.get("text", ""))}</div><div id="asb">{e(p.get("sub", ""))}</div>"""
    js = [f'tl.fromTo("#adisc", {{opacity:0}}, {{opacity:1, duration:.3}}, {at - 0.15:.2f});',
          f'tl.to("#arc", {{strokeDashoffset:0, duration:{draw}, ease:"power2.inOut"}}, {at:.2f});',
          f'tl.fromTo("#ahd", {{opacity:0}}, {{opacity:1, duration:.2}}, {at + draw - 0.12:.2f});',
          f'tl.fromTo("#ag", {{rotation:0}}, {{rotation:{sgn * p.get("spin", 60)}, duration:{max(0.5, out - at - draw):.2f}, ease:"sine.inOut"}}, {at + draw:.2f});',
          f'tl.fromTo("#alb", {{opacity:0, x:-24}}, {{opacity:1, x:0, duration:.45, ease:"power2.out"}}, {at + 0.3:.2f});',
          f'tl.fromTo("#asb", {{opacity:0, y:14}}, {{opacity:1, y:0, duration:.45, ease:"power2.out"}}, {p.get("sub_at", at + draw + 0.2):.2f});',
          f'tl.to("#arw, #alb, #asb", {{opacity:0, duration:.4, ease:"power1.in"}}, {out:.2f});']
    return body, "\n".join(js)


def t_vtrack(p, S, dur):
    """9:16 yellow neon box that follows a moving object linearly from p0 (at t0) to p1 (at t1), label above it.
    Positions come from Blender's camera projection of the object, so the box stays on it."""
    (x0, y0), (x1, y1) = p.get("p0", (0, 0)), p.get("p1", (0, 0))
    t0, t1, w, h = p.get("t0", 0.0), p.get("t1", dur), p.get("w", 170), p.get("h", 170)
    at, out = p.get("at", 0.3), p.get("out", dur - 0.4)
    def xy(t):                        # position at time t (clamped linear)
        u = min(1.0, max(0.0, (t - t0) / max(0.01, t1 - t0)))
        return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    if p.get("path"):
        xy = lambda t: min(p["path"], key=lambda q: abs(q[0] - t))[1:3]
    sx, sy = xy(at)
    ex, ey = xy(out + 0.4)
    body = f"""
<style>
#tk {{ position: absolute; left: {sx - w / 2:.0f}px; top: {sy - h / 2:.0f}px; width: {w}px; height: {h}px; opacity: 0; }}
#tk .bx {{ position: absolute; inset: 0; border-radius: 16px; border: 6px solid #ffe23a;
           box-shadow: 0 0 24px rgba(255,226,58,.95), inset 0 0 18px rgba(255,226,58,.55); }}
#tk .lb {{ position: absolute; left: 50%; bottom: {h + 18}px; transform: translateX(-50%); white-space: nowrap; padding: 6px 22px 10px;
           border-radius: 18px; background: rgba(25,10,0,.8); border: 3px solid #ffe23a; font-size: {p.get("size", 54)}px; line-height: 1.2;
           font-weight: 800; color: #ffe23a; }}
#tk .sl {{ display: block; font-size: 30px; font-weight: 700; color: #fff3d0; }}
</style>
<div id="tk"><div class="bx"></div>{f'<div class="lb">{e(p["text"])}' + (f'<span class="sl">{e(p["sub"])}</span>' if p.get("sub") else "") + "</div>" if p.get("text") else ""}</div>"""
    js = [f'tl.fromTo("#tk", {{opacity:0, scale:1.6}}, {{opacity:1, scale:1, duration:.35, ease:"power3.out"}}, {at:.2f});']
    if p.get("path"):              # [[t, x, y], ...] (clip clock): piecewise-linear follow
        pts = [q for q in p["path"] if at <= q[0] <= out + 0.4]
        prev_t = at
        for q in pts:
            js.append(f'tl.to("#tk", {{x:{q[1] - sx:.1f}, y:{q[2] - sy:.1f}, duration:{max(0.01, q[0] - prev_t):.3f}, ease:"none"}}, {prev_t:.3f});')
            prev_t = q[0]
    else:
        js.append(f'tl.fromTo("#tk", {{x:0, y:0}}, {{x:{ex - sx:.1f}, y:{ey - sy:.1f}, duration:{out + 0.4 - at:.2f}, ease:"none"}}, {at:.2f});')
    js += [
          f'tl.to("#tk", {{opacity:0, duration:.4, ease:"power1.in"}}, {out:.2f});']
    return body, "\n".join(js)


def t_vqs(p, S, dur):
    """9:16 teaser stack: a title, then question lines pop in one by one (`times`), then a CTA line; dark panel behind."""
    qs, times = p["qs"], p.get("times") or [0.7 + 1.1 * i for i in range(len(p["qs"]))]
    y, gap, out = p.get("y", 190), p.get("gap", 120), p.get("out", dur - 0.4)
    rows = "".join(f'<div id="q{i}" class="qq c" style="top:{y + 120 + i * gap}px">{e(q)}</div>' for i, q in enumerate(qs))
    cta_y = y + 120 + len(qs) * gap + 20
    body = f"""
<style>
#qp {{ position: absolute; left: 60px; right: 60px; top: {y - 30}px; height: {cta_y - y + 130}px; border-radius: 34px; opacity: 0;
       background: rgba(18,7,0,.74); border: 4px solid rgba(255,214,120,.6); box-shadow: 0 0 40px rgba(0,0,0,.6); }}
#qt {{ top: {y}px; font-size: {p.get("title_size", 70)}px; line-height: 1.3; font-weight: 800; color: #ffd23a; opacity: 0;
       text-shadow: {_outline("#3a1600", 5)}; }}
.qq {{ font-size: {p.get("size", 60)}px; line-height: 1.3; font-weight: 800; color: #fff3d0; opacity: 0; text-shadow: {_outline("#2a1000", 4)}; }}
#qc {{ top: {cta_y}px; font-size: {p.get("cta_size", 54)}px; line-height: 1.3; font-weight: 800; color: #1c0a00; opacity: 0;
       left: 50%; right: auto; padding: 8px 34px 12px; border-radius: 40px; background: #ffd23a; white-space: nowrap; }}
</style>
<div id="qp"></div><div id="qt" class="c">{e(p.get("title", ""))}</div>{rows}<div id="qc" class="c">{e(p.get("cta", ""))}</div>"""
    js = [f'tl.fromTo("#qp", {{opacity:0, scale:.94}}, {{opacity:1, scale:1, duration:.4, ease:"power2.out"}}, .05);',
          'tl.set("#qc", {xPercent:-50}, 0);',
          f'tl.fromTo("#qt", {{opacity:0, y:-20}}, {{opacity:1, y:0, duration:.45, ease:"power2.out"}}, .25);']
    for i, t in enumerate(times):
        js.append(f'tl.fromTo("#q{i}", {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:.45, ease:"back.out(1.6)"}}, {t:.2f});')
    if p.get("cta"):
        js.append(f'tl.fromTo("#qc", {{opacity:0, scale:.6}}, {{opacity:1, scale:1, duration:.45, ease:"back.out(2)"}}, {p.get("cta_at", times[-1] + 1.0):.2f});')
    js.append(f'tl.to("#qp, #qt, .qq, #qc", {{opacity:0, duration:.4, ease:"power1.in"}}, {out:.2f});')
    return body, "\n".join(js)


TEMPLATES_V = {"vhook": t_vhook, "vruler": t_vruler, "vyear": t_vyear, "vcallout": t_vcallout, "vbadge": t_vbadge, "vchip": t_vchip,
               "vcount": t_vcount, "vdirs": t_vdirs, "varrow": t_varrow, "vtrack": t_vtrack, "vqs": t_vqs}


TEMPLATES = {"count": t_count, "chips": t_chips, "highlight": t_highlight, "equation": t_equation,
             "tiles": t_tiles, "counter": t_counter, "echo": t_echo, "columns": t_columns,
             "bignum": t_bignum, "river": t_river, "walls": t_walls, "tiers": t_tiers, "bars": t_bars,
             "layered": t_layered, "stack": t_stack, "map": t_map, "zoom": t_zoom,
             "clue": t_clue, "verse": t_verse, "timeline": t_timeline, "ask": t_ask,
             "route": t_route, "cards": t_cards}
TEMPLATES.update(TEMPLATES_V)

try:   # Kakabhushundi templates live in tools/kb_eps/templates.py
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    from kb_eps.templates import KB_TEMPLATES
    TEMPLATES.update(KB_TEMPLATES)
except ImportError:
    pass

try:   # Palani Part 1 templates live in tools/palani_eps/templates.py (standalone builder: tools/palani_hf.py)
    from palani_eps.templates import PALANI_TEMPLATES
    TEMPLATES.update(PALANI_TEMPLATES)
except ImportError:
    pass

try:   # Ascension Viral-200k plan (Arupadai + Meenakshi) templates live in tools/ascension_eps/templates.py (builder: tools/ascension_hf.py)
    from ascension_eps.templates import ASC_TEMPLATES
    TEMPLATES.update(ASC_TEMPLATES)
except ImportError:
    pass


# ---------------------------------------------------------------- plumbing

def cue_timing(slug, cue=None):
    """(tts duration, [sentence offsets]) for a cue, taken from the TTS take whose text matches the cue's text
    (a cue id can have several takes when a script was edited and restored; the newest file is not always the right one).
    Without `cue`: {cue id: (duration, offsets)} from the newest take, for quick looks."""
    if cue is not None and cue.get("audio_file"):  # pre-recorded narration (Pinnani): timings travel with the cue
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  cue["audio_file"]], capture_output=True, text=True,
                                 env=dict(os.environ, PATH=FFMPEG_DIR + os.pathsep + os.environ["PATH"])).stdout)
        return d, [x["offset_s"] for x in cue["sentences"]]
    idx = json.load(open(f"{ROOT}/work/{slug}/tts_index.json", encoding="utf-8"))
    norm = lambda t: re.sub(r"\s+", "", t)
    takes = {}
    for v in idx.values():
        p = os.path.join(ROOT, v["path"].replace("\\", "/"))
        cid = os.path.basename(p).split(".")[0]
        mt = os.path.getmtime(p) if os.path.exists(p) else 0
        takes.setdefault(cid, []).append((mt, v["meta"]))
    if cue is None:
        return {k: (max(v, key=lambda x: x[0])[1]["duration_s"], [s["offset_s"] for s in max(v, key=lambda x: x[0])[1]["sentences"]])
                for k, v in takes.items()}
    want = norm(cue["text"])
    match = [m for _, m in takes[cue["id"]] if norm("".join(x["text"] for x in m["sentences"])) == want]
    m = match[0] if match else max(takes[cue["id"]], key=lambda x: x[0])[1]
    return m["duration_s"], [x["offset_s"] for x in m["sentences"]]


def episode(slug):
    if slug.startswith("pinnani-"):
        # Pinnani keeps its inserts as JSON in the episode folder (brief["ep_dir"], from tools/pinnani_brief.py)
        from types import SimpleNamespace
        ep_dir = json.load(open(f"{ROOT}/briefs/{slug}.json", encoding="utf-8"))["ep_dir"]
        hf = json.load(open(os.path.join(ep_dir, "hf_inserts.json"), encoding="utf-8"))
        return SimpleNamespace(HF={k: tuple(v) for k, v in hf.items() if not k.startswith("_")})
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    if slug == KB_SLUG:
        return importlib.import_module("kb_eps.ep01")
    if slug == "sarangapani-pathala-srinivasan":
        return importlib.import_module("pathala_eps.ep01")
    for pre, pkg in (("nayanmar-", "nayanmar_eps"), ("perumal-", "perumal_eps"), ("ayyappan-", "ayyappan_eps")):
        if slug.startswith(pre):
            return importlib.import_module(f"{pkg}.ep{int(slug.split('-')[1]):02d}")
    raise SystemExit(f"no episode module for {slug}")


def span_timing(slug, brief, cue, n):
    """Timing for an insert that spans n consecutive cues starting at `cue` (params {"cues_span": n}): one merged clock,
    sentence offsets of every cue shifted by the cues before it (cue length + its pause). Returns (d, S, last pause)."""
    cues = brief["cues"]
    i = next(k for k, c in enumerate(cues) if c["id"] == cue["id"])
    tot, S = 0.0, []
    for k in range(n):
        c = cues[i + k]
        d, s = cue_timing(slug, c)
        S += [tot + x for x in s]
        tot += d + (c.get("pause_after", 0.25) if k < n - 1 else 0.0)
    return tot, S, cues[i + n - 1].get("pause_after", 0.25)


def out_root(slug):
    return f"{ROOT}/output/Ascention/{slug}" if slug == KB_SLUG else f"{ROOT}/output/{slug}"


def kb_ledger(slug):
    d = json.load(open(f"{out_root(slug)}/voice/timing_ledger.json", encoding="utf-8"))
    return {c["id"]: c for c in d["cues"]}


def kb_span(L, cues):
    """(t0, duration, [cue start offsets]) for params['cues'] = (first id, last id)."""
    a, b = L[cues[0]], L[cues[1]]
    ids = sorted(k for k in L if cues[0] <= k <= cues[1])
    return a["start_s"], round(b["end_s"] - a["start_s"], 2), [L[k]["start_s"] - a["start_s"] for k in ids]


def kb_resolve(obj, L, t0):
    """Replace anchors {"w": [cue, word_prefix, nth, off]} / {"e": [cue, back]} by seconds on the clip clock (recursive)."""
    if isinstance(obj, dict):
        if set(obj) == {"w"}:
            cue, word, nth, off = obj["w"]
            hits = [w for w in L[cue]["word_timings"] if w["text"].startswith(word)]
            assert len(hits) > nth, (cue, word, nth)
            return round(hits[nth]["offset_s"] - t0 + off, 3)
        if set(obj) == {"e"}:
            cue, back = obj["e"]
            return round(L[cue]["end_s"] - t0 - back, 3)
        return {k: kb_resolve(v, L, t0) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [kb_resolve(v, L, t0) for v in obj]
    return obj


def inserts(slug):
    """[(name, template, params, cue)] for every HF entry that matches a cue in the brief."""
    m = episode(slug)
    if slug == KB_SLUG:
        L = kb_ledger(slug)
        out = []
        for key, (name, tpl, params) in m.HF.items():
            t0, d, S = kb_span(L, params["cues"])
            q = kb_resolve({k: v for k, v in params.items() if k != "cues"}, L, t0)
            q["cues"], q["_t0"], q["_dur"], q["_S"] = params["cues"], t0, d, S
            out.append((name, tpl, q, {"id": key}))
        return out
    brief = json.load(open(f"{ROOT}/briefs/{slug}.json", encoding="utf-8"))
    out = []
    for key, (name, tpl, params) in m.HF.items():
        cue = next((c for c in brief["cues"] if c["text"].startswith(key)), None)
        assert cue, (slug, key)
        out.append((name, tpl, params, cue))
    return out


def write(slug):
    base = f"{out_root(slug)}/hyperframes"
    gsap = f"{HF_ENGINE}/node_modules/gsap/dist/gsap.min.js"
    for name, tpl, params, cue in inserts(slug):
        if slug == KB_SLUG:
            d, S, pa = params["_dur"], params["_S"], 0.0
        elif params.get("cues_span", 1) > 1:
            d, S, pa = span_timing(slug, json.load(open(f"{ROOT}/briefs/{slug}.json", encoding="utf-8")), cue, params["cues_span"])
        else:
            d, S = cue_timing(slug, cue)
            pa = cue.get("pause_after", 0.25)
        dur = d if slug == KB_SLUG else round(d + pa + 0.3, 1)
        pdir = f"{base}/{name}"
        os.makedirs(pdir, exist_ok=True)
        if tpl.startswith("remotion:"):
            v = cue.get("visual") or {}
            src = v.get("photo") or (v.get("src") if v.get("kind") != "clip" else "") or v.get("bg") or ""
            pub = f"{REMOTION_DIR}/public"
            os.makedirs(pub, exist_ok=True)
            for f in ("BalooThambi2-Variable.ttf", "NotoSansTamil-Bold.ttf"):
                shutil.copy(f"{ROOT}/fonts/{f}", pub)
            bgname = ""
            if src and os.path.exists(os.path.join(ROOT, src)):
                bgname = f"{slug}_{name}.jpg"
                shutil.copy(os.path.join(ROOT, src), f"{pub}/{bgname}")
            json.dump({"dur": dur, "S": S, "bg": bgname, **params}, open(f"{pdir}/props.json", "w", encoding="utf-8"), ensure_ascii=False)
            print(f"{name:14s} {tpl:22s} {cue['id']}  {dur:5.1f}s  {'photo bg' if bgname else 'plain bg'}")
            continue
        for f in ("BalooThambi2-Variable.ttf", "NotoSansTamil-Bold.ttf"):
            shutil.copy(f"{ROOT}/fonts/{f}", pdir)
        shutil.copy(gsap, pdir)
        v = cue.get("visual") or {}
        src = v.get("photo") or (v.get("src") if v.get("kind") != "clip" else "") or v.get("bg") or ""
        bg = ""
        if src and (f"output/{slug}/flow/" in src.replace("\\", "/") or slug.startswith("pinnani-")) and os.path.exists(os.path.join(ROOT, src)):
            shutil.copy(os.path.join(ROOT, src), f"{pdir}/bg.jpg")
            bg = '<img id="bg" src="bg.jpg">'
        elif os.path.exists(f"{pdir}/bg.jpg"):
            os.remove(f"{pdir}/bg.jpg")
        body, js = TEMPLATES[tpl](params, S, dur)
        doc = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{theme_css(slug)}</style></head>
<body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{dur}" data-width="{W}" data-height="{H}">
{bg}<div id="glow"></div>
{body}
</div>
<script src="gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
{"tl.fromTo('#bg', {scale:1.0}, {scale:1.08, duration:" + str(dur) + ", ease:'none'}, 0);" if bg else ""}
tl.fromTo("#glow", {{opacity:.6, scale:.9}}, {{opacity:1, scale:1.1, duration:{dur / 2:.2f}, yoyo:true, repeat:1, ease:"sine.inOut"}}, 0);
{js}
tl.set({{}}, {{}}, {dur});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script>
</body></html>
"""
        open(f"{pdir}/index.html", "w", encoding="utf-8").write(doc)
        print(f"{name:14s} {tpl:10s} {cue['id']}  {dur:5.1f}s  {'photo bg' if bg else 'plain bg'}")


def render(slug, only=None):
    env = dict(os.environ, PATH=os.path.dirname(NODE) + os.pathsep + FFMPEG_DIR + os.pathsep + os.environ["PATH"])
    cli = f"{HF_ENGINE}/node_modules/hyperframes/bin/hyperframes.mjs"
    os.makedirs(f"{out_root(slug)}/hf", exist_ok=True)
    for name, tpl, _, _ in inserts(slug):
        if only and name not in only:
            continue
        pdir = f"{out_root(slug)}/hyperframes/{name}"
        out = f"{out_root(slug)}/hf/{name}.mp4"
        if tpl.startswith("remotion:"):
            cli_r = f"{REMOTION_DIR}/node_modules/@remotion/cli/remotion-cli.js"
            # Remotion's bundled ffmpeg crashes on this PC (exit 3236495362), so Remotion writes JPEG frames and our ffmpeg encodes them.
            seq = os.path.join(os.environ.get("TEMP", "/tmp"), f"rm_seq_{slug}_{name}")
            shutil.rmtree(seq, ignore_errors=True)
            cmd = [NODE, cli_r, "render", "src/index.ts", tpl.split(":", 1)[1], seq, "--sequence", "--image-format=jpeg",
                   "--jpeg-quality=92", f"--props={pdir}/props.json", "--concurrency=2", "--log=error"]
            if CHROME:
                cmd.append(f"--browser-executable={CHROME}")
            r = subprocess.run(cmd, cwd=REMOTION_DIR, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
            frames = sorted(f for f in os.listdir(seq) if f.endswith(".jpeg")) if os.path.isdir(seq) else []
            if r.returncode or not frames:
                print(r.stdout[-2000:], r.stderr[-2000:])
                raise SystemExit(f"remotion render failed: {name}")
            digits = len(frames[0].split("-")[-1].split(".")[0])
            enc = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", os.path.join(seq, f"element-%0{digits}d.jpeg"),
                                  "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30", out],
                                 env=env, capture_output=True, text=True)
            shutil.rmtree(seq, ignore_errors=True)
            if enc.returncode or not os.path.exists(out):
                print(enc.stderr[-1500:])
                raise SystemExit(f"remotion encode failed: {name}")
            print("rendered (remotion):", out)
            continue
        lint = subprocess.run([NODE, cli, "lint"], cwd=pdir, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if "0 error" not in lint.stdout:
            print(lint.stdout[-1500:])
            raise SystemExit(f"lint failed: {name}")
        r = subprocess.run([NODE, cli, "render", "--output", out, "--fps", "30", "--quality", "high", "--workers", os.environ.get("HF_WORKERS", "2")],
                           cwd=pdir, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode or not os.path.exists(out):
            print(r.stdout[-1500:], r.stderr[-1500:])
            raise SystemExit(f"render failed: {name}")
        print("rendered:", out)


def _env():
    return dict(os.environ, PATH=os.path.dirname(NODE) + os.pathsep + FFMPEG_DIR + os.pathsep + os.environ["PATH"])


def _cli():
    return f"{HF_ENGINE}/node_modules/hyperframes/bin/hyperframes.mjs"


def stage(pdir, tpl, params, dur, S=None, size=None, transparent=False):
    """Write ONE standalone HyperFrames project (index.html + fonts + gsap) into pdir; no brief, no TTS. Returns pdir.
    size=(w, h) for other canvases (VSIZE = 9:16); transparent=True drops the background/glow (render with fmt="mov")."""
    w, h = size or (W, H)
    os.makedirs(pdir, exist_ok=True)
    for f in ("BalooThambi2-Variable.ttf", "NotoSansTamil-Bold.ttf"):
        shutil.copy(f"{ROOT}/fonts/{f}", pdir)
    shutil.copy(f"{HF_ENGINE}/node_modules/gsap/dist/gsap.min.js", pdir)
    if params.get("photo"):
        shutil.copy(params["photo"], os.path.join(pdir, "photo.jpg"))
        params = dict(params, photo="photo.jpg")
    body, js = TEMPLATES[tpl](params, S or [0.0, dur / 2], dur)
    extra = f"#root {{ width: {w}px; height: {h}px; }}" if (w, h) != (W, H) else ""
    if transparent:
        extra += "html, body, #root { background: transparent !important; }"
    doc = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{theme_css("")}{extra}</style></head>
<body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{dur}" data-width="{w}" data-height="{h}">
{"" if transparent else '<div id="glow"></div>'}
{body}
</div>
<script src="gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
tl.set({{}}, {{}}, {dur});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script>
</body></html>
"""
    open(os.path.join(pdir, "index.html"), "w", encoding="utf-8").write(doc)
    return pdir


def lint_dir(pdir):
    """hyperframes lint on one project; returns (ok, text)."""
    r = subprocess.run([NODE, _cli(), "lint"], cwd=pdir, env=_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return ("0 error" in r.stdout), r.stdout


def render_dir(pdir, out, workers=None, fmt="mp4", fps=30):
    """fmt="mov" = ProRes 4444 with alpha (transparent overlays)."""
    r = subprocess.run([NODE, _cli(), "render", "--output", out, "--fps", str(fps), "--quality", "high", "--workers", str(workers or os.environ.get("HF_WORKERS", "1"))]
                       + (["--format", fmt] if fmt != "mp4" else []),
                       cwd=pdir, env=_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.exists(out):
        print(r.stdout[-1500:], r.stderr[-1500:])
        raise SystemExit(f"render failed: {pdir}")
    return out


def snapshot_dir(pdir, at, outdir):
    """ONE still PNG per time in `at` (seconds): hyperframes snapshot, no video encode. Returns the PNG paths written."""
    os.makedirs(outdir, exist_ok=True)
    for f in glob.glob(os.path.join(outdir, "*.png")):
        os.remove(f)
    r = subprocess.run([NODE, _cli(), "snapshot", "--at", ",".join(f"{t:.2f}" for t in at), "--no-end", "--describe", "false", "-o", outdir],
                       cwd=pdir, env=_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    pngs = sorted(glob.glob(os.path.join(outdir, "*.png")))
    if r.returncode or not pngs:
        print(r.stdout[-1200:], r.stderr[-1200:])
        raise SystemExit(f"snapshot failed: {pdir}")
    return pngs


def proto(outdir, name, tpl, params, dur, S=None):
    """Standalone build + render of ONE insert with no episode brief or TTS (prototypes, previews). Project goes to
    <outdir>/_src/<name>, the mp4 to <outdir>/<name>.mp4.   python tools/hf_inserts.py proto <outdir> <name> <tpl> <params.json> <dur>"""
    pdir = stage(os.path.join(outdir, "_src", name), tpl, params, dur, S)
    ok, txt = lint_dir(pdir)
    print(txt[-1500:])
    out = os.path.join(outdir, f"{name}.mp4")
    render_dir(pdir, out, os.environ.get("HF_WORKERS", "1"))
    print("rendered:", out)


if __name__ == "__main__":
    if sys.argv[1] == "proto":
        proto(sys.argv[2], sys.argv[3], sys.argv[4], json.load(open(sys.argv[5], encoding="utf-8")), float(sys.argv[6]))
        raise SystemExit
    cmd, slug = sys.argv[1], sys.argv[2]
    if cmd == "write":
        write(slug)
    elif cmd == "render":
        render(slug, sys.argv[3:] or None)
