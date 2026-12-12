"""HyperFrames insert: cinematic "suspect lineup" fly-through for Cosmic History Ep.1.

Shot list (camera = one #world layer moved/scaled by GSAP; galaxy layers parallax behind):
  0.0-2.0   empty galaxy, slow drift
  2.0-3.4   Earth arrives from deep space (whoosh -> boom + shockwave)
  3.4-7.0   push in to an Earth close-up, rotating
  7.0-9.0   travel to K2-18b (whoosh -> impact), 9.0-12.0 hold close
  12.0-14.0 travel to Neptune (whoosh -> impact), 14.0-16.5 hold close
  16.5-20.0 zoom out from Neptune to the full lineup in the galaxy (swell)
  21.0-24.0 travel back to Earth (whoosh -> final boom), hold, fade out

Rendered silent by the generic HyperFrames CLI (engine reused, no Tamil-channel content),
then graded (letterbox, vignette, grain, teal/amber balance) and muxed with a sound
design track synthesised here in numpy.

    .venv\\Scripts\\python tools\\cosmic_hf_planets.py write
    .venv\\Scripts\\python tools\\cosmic_hf_planets.py render
"""
import glob
import os
import random
import shutil
import subprocess
import sys
import wave

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HF_ENGINE = "D:/Claude Project/HyperFrames Test/chola-test"  # generic engine install, reused (not Tamil content)
FLOW_DIR = "D:/Claude Project/Remotion/zoomout-fx/public/flow"
EP_DIR = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep01-the-997-problem"
OUT_BASE = f"{EP_DIR}/hyperframes/planets_galaxy"
MP4_OUT = f"{EP_DIR}/hf"
NODE = (glob.glob(os.path.expanduser("~/tools/node-v*-win-x64/node.exe")) or ["node"])[0]
FFMPEG_DIR = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
FFMPEG = f"{FFMPEG_DIR}/ffmpeg.exe"
W, H = 1920, 1080
DUR = 27.0
SR = 48000
BW, BH = 3000, 1800  # oversized galaxy layers so parallax never shows an edge

# name -> world x, world y, display radius, seconds per spin, glow colour
PLANETS = {
    "earth":   (0,    0,   180, 10, "79,195,247"),
    "k218b":   (1450, -90, 340, 14, "29,233,182"),
    "neptune": (3050, 70,  445, 18, "120,150,255"),
}

# camera keyframes: (time, world x at screen centre, world y, zoom, ease into this key)
CAM = [
    (0.0,  0,    0,   1.05, None),
    (3.4,  0,    0,   1.00, "sine.inOut"),
    (7.0,  0,    0,   1.75, "power2.inOut"),     # Earth close-up
    (8.0,  725,  -45, 0.95, "power2.in"),        # travel: pull back mid-flight
    (9.0,  1450, -90, 1.00, "power3.out"),       # arrive K2-18b
    (12.0, 1450, -90, 1.12, "sine.inOut"),
    (13.0, 2250, -10, 0.70, "power2.in"),
    (14.0, 3050, 70,  0.78, "power3.out"),       # arrive Neptune
    (16.5, 3050, 70,  0.86, "sine.inOut"),
    (20.0, 1525, 0,   0.43, "power2.inOut"),     # wide: whole lineup in the galaxy
    (21.0, 1525, 0,   0.42, "none"),
    (24.0, 0,    0,   1.55, "power3.inOut"),     # back home to Earth
    (27.0, 0,    0,   1.68, "sine.out"),
]
EARTH_IN = (2.0, 3.4)
ARRIVALS = [(3.4, "earth"), (9.0, "k218b"), (14.0, "neptune"), (24.0, "earth")]


def world_xform(px, py, z):
    return W / 2 - px * z, H / 2 - py * z


def build_html():
    rnd = random.Random(20261014)

    def stars(n, rmax, op):
        return "".join(
            f'<circle cx="{rnd.randint(0, BW)}" cy="{rnd.randint(0, BH)}" r="{rnd.choice([0.8, 1, 1, 1.4, 2, rmax])}" '
            f'fill="{rnd.choice(["#cfe6ff", "#cfe6ff", "#fff1d6", "#b9d4ff"])}" opacity="{rnd.uniform(*op):.2f}"/>'
            for _ in range(n)
        )

    # dense star dust scattered along the (rotated) Milky Way band
    ang = np.radians(-16)
    band_stars = []
    for _ in range(1600):
        u = rnd.uniform(-BW * 0.6, BW * 0.6)
        v = rnd.gauss(0, 85)
        x = BW / 2 + u * np.cos(ang) - v * np.sin(ang)
        y = BH / 2 + u * np.sin(ang) + v * np.cos(ang)
        band_stars.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([0.7, 0.9, 1.2])}" '
                          f'fill="#e8ecff" opacity="{rnd.uniform(.2, .7):.2f}"/>')

    galaxy = f"""
<svg width="{BW}" height="{BH}" viewBox="0 0 {BW} {BH}">
  <defs>
    <linearGradient id="band" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#4fc3f7" stop-opacity="0"/>
      <stop offset="40%" stop-color="#7e9cff" stop-opacity=".22"/>
      <stop offset="50%" stop-color="#d9c6ff" stop-opacity=".34"/>
      <stop offset="62%" stop-color="#ffcf8a" stop-opacity=".22"/>
      <stop offset="100%" stop-color="#ffb74d" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="core"><stop offset="0%" stop-color="#fff3dc" stop-opacity=".7"/>
      <stop offset="35%" stop-color="#ffd59a" stop-opacity=".25"/><stop offset="100%" stop-color="#ffd59a" stop-opacity="0"/></radialGradient>
    <radialGradient id="neb1"><stop offset="0%" stop-color="#1de9b6" stop-opacity=".16"/><stop offset="100%" stop-color="#1de9b6" stop-opacity="0"/></radialGradient>
    <radialGradient id="neb2"><stop offset="0%" stop-color="#ef5350" stop-opacity=".10"/><stop offset="100%" stop-color="#ef5350" stop-opacity="0"/></radialGradient>
    <filter id="soft"><feGaussianBlur stdDeviation="28"/></filter>
    <linearGradient id="dust" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#02060c" stop-opacity="0"/><stop offset="50%" stop-color="#02060c" stop-opacity=".55"/>
      <stop offset="100%" stop-color="#02060c" stop-opacity="0"/></linearGradient>
  </defs>
  <ellipse cx="600" cy="400" rx="700" ry="420" fill="url(#neb1)"/>
  <ellipse cx="2450" cy="1400" rx="650" ry="380" fill="url(#neb2)"/>
  <g transform="rotate(-16 {BW / 2} {BH / 2})">
    <ellipse cx="{BW / 2}" cy="{BH / 2}" rx="{BW * 0.7}" ry="230" fill="url(#band)" filter="url(#soft)"/>
    <ellipse cx="{BW / 2}" cy="{BH / 2}" rx="{BW * 0.5}" ry="110" fill="url(#band)" filter="url(#soft)"/>
    <ellipse cx="{BW / 2}" cy="{BH / 2 + 10}" rx="{BW * 0.45}" ry="22" fill="url(#dust)" filter="url(#soft)"/>
  </g>
  <ellipse cx="{BW / 2}" cy="{BH / 2}" rx="420" ry="230" fill="url(#core)" filter="url(#soft)"/>
  {stars(500, 2.4, (0.2, 0.8))}
  {"".join(band_stars)}
</svg>"""
    near = f'<svg width="{BW}" height="{BH}" viewBox="0 0 {BW} {BH}">{stars(140, 3.2, (0.4, 0.95))}</svg>'

    planet_divs, js = [], []
    for name, (px, py, r, spin, glow) in PLANETS.items():
        d = r * 2
        planet_divs.append(f"""
  <div class="pl" id="p_{name}" style="left:{px - r}px;top:{py - r}px;width:{d}px;height:{d}px;">
    <div class="halo" style="background:radial-gradient(circle, rgba({glow},.38) 0%, rgba({glow},.12) 45%, rgba({glow},0) 70%);"></div>
    <div class="ring" id="ring_{name}" style="border-color:rgba({glow},.9);"></div>
    <div class="disc"><div class="spin" id="spin_{name}" style="background-image:url('{name}.png');"></div><div class="shade"></div></div>
  </div>""")
        js.append(f'tl.to("#spin_{name}", {{rotation: {360 * DUR / spin:.1f}, duration: {DUR}, ease: "none"}}, 0);')

    # Earth enters from deep space; the others are revealed as the camera travels to them
    e0, e1 = EARTH_IN
    js += [
        f'tl.fromTo("#p_earth", {{scale: 0.03, opacity: 0, filter: "blur(18px)"}}, '
        f'{{scale: 1, opacity: 1, filter: "blur(0px)", duration: {e1 - e0}, ease: "expo.out"}}, {e0});',
        'tl.fromTo("#p_k218b", {opacity: 0, scale: 0.9}, {opacity: 1, scale: 1, duration: 1.4, ease: "power2.out"}, 7.6);',
        'tl.fromTo("#p_neptune", {opacity: 0, scale: 0.9}, {opacity: 1, scale: 1, duration: 1.4, ease: "power2.out"}, 12.6);',
        f'tl.fromTo("#flash", {{opacity: 0}}, {{opacity: .55, duration: .12, ease: "power1.in"}}, {e1 - 0.1});',
        f'tl.to("#flash", {{opacity: 0, duration: 1.1, ease: "power2.out"}}, {e1 + 0.02});',
    ]
    for t, name in ARRIVALS:
        js.append(f'tl.fromTo("#ring_{name}", {{scale: 1, opacity: .9}}, {{scale: 2.4, opacity: 0, duration: 1.6, ease: "power2.out"{", immediateRender: false" if t > ARRIVALS[0][0] else ""}}}, {t - 0.05});')

    # camera on #world, slower parallax on the two galaxy layers
    def layer_vals(px, py, z):
        x, y = world_xform(px, py, z)
        return (
            f"x: {x:.1f}, y: {y:.1f}, scale: {z}",
            f"x: {-px * 0.06:.1f}, y: {-py * 0.06:.1f}, scale: {1 + (z - 1) * 0.08:.3f}",
            f"x: {-px * 0.25:.1f}, y: {-py * 0.25:.1f}, scale: {1 + (z - 1) * 0.3:.3f}",
        )

    _, px0, py0, z0, _ = CAM[0]
    for sel, v in zip(["#world", "#far", "#near"], layer_vals(px0, py0, z0)):
        js.append(f'tl.set("{sel}", {{{v}}}, 0);')
    prev = CAM[0][0]
    for t, px, py, z, ease in CAM[1:]:
        for sel, v in zip(["#world", "#far", "#near"], layer_vals(px, py, z)):
            js.append(f'tl.to("{sel}", {{{v}, duration: {t - prev}, ease: "{ease}"}}, {prev});')
        prev = t
    js.append('tl.fromTo("#fade", {opacity: 1}, {opacity: 0, duration: 1.6, ease: "sine.out"}, 0);')
    js.append(f'tl.to("#fade", {{opacity: 1, duration: 1.2, ease: "sine.in"}}, {DUR - 1.2});')

    doc = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
html, body {{ margin: 0; background: #000; }}
#root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden;
         background: radial-gradient(ellipse at 50% 50%, #0b1d30 0%, #071322 55%, #02060c 100%); }}
.layer {{ position: absolute; left: {(W - BW) // 2}px; top: {(H - BH) // 2}px; width: {BW}px; height: {BH}px; transform-origin: 50% 50%; }}
#world {{ position: absolute; left: 0; top: 0; width: 1px; height: 1px; transform-origin: 0 0; }}
.pl {{ position: absolute; }}
.halo {{ position: absolute; inset: -45%; border-radius: 50%; }}
.ring {{ position: absolute; inset: -4px; border-radius: 50%; border: 6px solid; opacity: 0; }}
.disc {{ position: absolute; inset: 0; border-radius: 50%; overflow: hidden; }}
.spin {{ position: absolute; inset: -1px; background-size: cover; }}
.shade {{ position: absolute; inset: 0; border-radius: 50%;
          background: radial-gradient(circle at 34% 30%, rgba(255,255,255,.10) 0%, rgba(0,0,0,0) 40%, rgba(0,0,0,.42) 100%); }}
#flash {{ position: absolute; inset: 0; opacity: 0;
          background: radial-gradient(circle at 50% 50%, rgba(220,245,255,.9) 0%, rgba(120,200,255,.25) 30%, rgba(0,0,0,0) 65%); }}
#fade {{ position: absolute; inset: 0; background: #000; }}
</style></head>
<body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
  <div class="layer" id="far">{galaxy}</div>
  <div class="layer" id="near">{near}</div>
  <div id="world">{"".join(planet_divs)}
  </div>
  <div id="flash"></div>
  <div id="fade"></div>
</div>
<script src="gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {DUR});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script>
</body></html>
"""
    os.makedirs(OUT_BASE, exist_ok=True)
    for name, (_, _, r, _, _) in PLANETS.items():
        # pre-scale each crop to its largest on-screen size so close-ups stay crisp
        im = Image.open(f"{FLOW_DIR}/{name}.png").convert("RGB")
        im.resize((r * 4, r * 4), Image.LANCZOS).save(f"{OUT_BASE}/{name}.png")
    shutil.copy(f"{HF_ENGINE}/node_modules/gsap/dist/gsap.min.js", f"{OUT_BASE}/gsap.min.js")
    open(f"{OUT_BASE}/index.html", "w", encoding="utf-8").write(doc)
    print("wrote", f"{OUT_BASE}/index.html")


# ---------------- sound design ----------------
def _lp(x, cutoff):
    """one-pole low-pass via FFT-free recursion; cutoff may be an array (a sweep)"""
    a = np.exp(-2 * np.pi * np.broadcast_to(np.asarray(cutoff, float), x.shape) / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def _reverb(x, secs=3.2, mix=0.35, seed=1):
    rng = np.random.default_rng(seed)
    n = int(secs * SR)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir /= np.sqrt((ir ** 2).sum())
    m = len(x) + n
    wet = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]
    wet *= np.abs(x).max() / (np.abs(wet).max() + 1e-9)
    return x * (1 - mix) + wet * mix


def sound_design(path):
    n = int(DUR * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)
    L = np.zeros(n)
    R = np.zeros(n)

    def put(sig, start, pan=0.0, gain=1.0):
        i = int(start * SR)
        sig = sig[: max(0, n - i)]
        L[i:i + len(sig)] += sig * gain * (1 - max(0.0, pan))
        R[i:i + len(sig)] += sig * gain * (1 + min(0.0, pan))

    # ambient drone: low fifths + slowly breathing filtered air, swelling under the wide shot
    env = np.clip(t / 3, 0, 1) * np.clip((DUR - t) / 2, 0, 1)
    swell = 1 + 0.6 * np.exp(-((t - 19.5) / 2.5) ** 2)
    drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(55, .5, 0), (82.4, .32, 1), (110, .22, 2), (164.8, .08, 3)])
    drone *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)
    air = _lp(rng.standard_normal(n), 600 + 300 * np.sin(2 * np.pi * 0.07 * t)) * 3
    pad = (drone * 0.22 + air * 0.25) * env * swell
    L += pad
    R += np.roll(pad, 900)

    def whoosh(length, up=True, seed=0):
        m = int(length * SR)
        x = np.random.default_rng(seed).standard_normal(m)
        k = np.linspace(0, 1, m)
        cut = 250 + 5000 * (k ** 2 if up else np.sin(np.pi * k) ** 2)
        e = k ** 2.5 if up else np.sin(np.pi * k) ** 2
        y = _lp(_lp(x, cut), cut) * e
        return y / (np.abs(y).max() + 1e-9) * 0.7

    def boom(big=True):
        m = int((3.5 if big else 2.2) * SR)
        k = np.arange(m) / SR
        f = 34 + (70 if big else 45) * np.exp(-k * 6)
        sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * (1.6 if big else 2.6))
        hit = _lp(np.random.default_rng(3).standard_normal(m), 1800) * np.exp(-k * 18)
        hit /= np.abs(hit).max() + 1e-9
        return sub * (1.0 if big else 0.65) + hit * (0.45 if big else 0.25)

    def shimmer(seed=0):
        m = int(4 * SR)
        k = np.arange(m) / SR
        r = np.random.default_rng(seed)
        s = sum(np.sin(2 * np.pi * f * k + r.uniform(0, 6)) * np.exp(-k * r.uniform(0.9, 1.6))
                for f in [880, 1318.5, 1760, 2637, 3520])
        return s * 0.05 * np.clip(k / 0.05, 0, 1)

    # Earth arrival: rising whoosh into a big boom + shimmer
    e0, e1 = EARTH_IN
    put(whoosh(e1 - e0 + 0.3, up=True, seed=11), e0 - 0.3, gain=0.9)
    put(boom(True), e1)
    put(shimmer(1), e1, pan=-0.2)
    # travels: pass-by whoosh panned in the direction of motion, then a softer impact
    for start, end, seed in [(7.0, 9.0, 21), (12.0, 14.0, 22)]:
        w = whoosh(end - start, up=False, seed=seed)
        put(w * np.linspace(1, 0.3, len(w)), start, pan=-0.6, gain=0.8)
        put(w * np.linspace(0.3, 1, len(w)), start, pan=0.6, gain=0.8)
        put(boom(False), end, gain=0.85)
        put(shimmer(seed), end, pan=0.3, gain=0.7)
    # zoom out: long airy rise
    put(whoosh(3.5, up=True, seed=31), 16.5, gain=0.45)
    # return to Earth: reverse pass-by, final big boom + shimmer
    w = whoosh(3.0, up=False, seed=41)
    put(w * np.linspace(1, 0.3, len(w)), 21.0, pan=0.6, gain=0.8)
    put(w * np.linspace(0.3, 1, len(w)), 21.0, pan=-0.6, gain=0.8)
    put(boom(True), 24.0)
    put(shimmer(5), 24.0, pan=-0.2)

    L, R = _reverb(L, seed=1), _reverb(R, seed=2)
    peak = max(np.abs(L).max(), np.abs(R).max())
    st = (np.stack([L, R], 1) / peak * 0.89 * 32767).astype(np.int16)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(st.tobytes())
    print("sound:", path)


def render():
    env = dict(os.environ, PATH=os.path.dirname(NODE) + os.pathsep + FFMPEG_DIR + os.pathsep + os.environ["PATH"])
    cli = f"{HF_ENGINE}/node_modules/hyperframes/bin/hyperframes.mjs"
    os.makedirs(MP4_OUT, exist_ok=True)
    raw = f"{MP4_OUT}/planets_galaxy_raw.mp4"
    wav = f"{MP4_OUT}/planets_galaxy_sfx.wav"
    out = f"{MP4_OUT}/planets_galaxy.mp4"
    lint = subprocess.run([NODE, cli, "lint"], cwd=OUT_BASE, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(lint.stdout[-600:])
    if "0 error" not in lint.stdout:
        raise SystemExit("lint failed")
    r = subprocess.run([NODE, cli, "render", "--output", raw, "--fps", "30", "--quality", "high", "--workers", "2"],
                       cwd=OUT_BASE, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.exists(raw):
        print(r.stdout[-2000:], r.stderr[-2000:])
        raise SystemExit("render failed")
    if not os.path.exists(wav):
        sound_design(wav)
    bar = 138  # 2.39:1 letterbox
    vf = (
        "eq=contrast=1.07:saturation=1.12:gamma=0.97,"
        "colorbalance=rs=-0.03:bs=0.05:rh=0.05:gh=0.01:bh=-0.03,"
        "vignette=angle=PI/4.2,"
        "noise=alls=6:allf=t+u,"
        f"drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,"
        f"drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill"
    )
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", raw, "-i", wav, "-vf", vf,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    print("rendered:", out)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "write"
    if cmd == "write":
        build_html()
    elif cmd == "render":
        render()
    elif cmd == "sound":
        sound_design(f"{MP4_OUT}/planets_galaxy_sfx.wav")
    else:
        print("usage: cosmic_hf_planets.py [write|render|sound]")
