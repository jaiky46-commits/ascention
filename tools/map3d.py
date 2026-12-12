# -*- coding: utf-8 -*-
r"""3D terrain map shots for Ascension videos (AWS Terrain Tiles + Blender Workbench + ffmpeg/libass labels).

    .venv\Scripts\python tools\map3d.py thiruvannamalai-part1 M2            # one shot -> <project>\maps\M2.mp4
    .venv\Scripts\python tools\map3d.py thiruvannamalai-part1 M2 --test     # 1 s, low-res preview PNG only

Terrain data: AWS Terrain Tiles (terrarium; SRTM, GEBCO and others). Every shot carries the chip 'முப்பரிமாண நிலப்படம் – தோராயம்'.
Never run next to a voice or render job (memory)."""
import glob, io, json, math, os, shutil, subprocess, sys, urllib.request
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = r"D:\Claude Project\Ascension"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
FONT = os.path.join(ROOT, "fonts", "NotoSansTamil-Bold.ttf")
TILES = os.path.join(A, "_maptiles")
os.makedirs(TILES, exist_ok=True)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
CHIP = "முப்பரிமாண நிலப்படம் – தோராயம்"


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def get_tile(z, x, y):
    f = os.path.join(TILES, f"{z}_{x}_{y}.png")
    if not os.path.exists(f):
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
        req = urllib.request.Request(url, headers={"User-Agent": "ascension-map3d/1.0"})
        data = urllib.request.urlopen(req, timeout=60).read()
        open(f, "wb").write(data)
    im = cv2.imdecode(np.frombuffer(open(f, "rb").read(), np.uint8), cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32)
    return im[:, :, 0] * 256 + im[:, :, 1] + im[:, :, 2] / 256 - 32768


def height_grid(lat0, lon0, half_km, n):
    """n x n heights (m) over a square of +-half_km around (lat0, lon0); row 0 = SOUTH, column 0 = WEST (x east, y north)."""
    mpp0 = 156543.03392 * math.cos(math.radians(lat0))
    z = int(min(13, max(4, math.ceil(math.log2(mpp0 / (2 * half_km * 1000 / 900))))))
    mpp = mpp0 / 2 ** z
    # sample points -> fractional tile coordinates
    lats = lat0 + np.linspace(-half_km, half_km, n) / 110.57
    lons = lon0 + np.linspace(-half_km, half_km, n) / (111.32 * math.cos(math.radians(lat0)))
    tx = (lons + 180) / 360 * 2 ** z
    ty = (1 - np.log(np.tan(np.radians(lats)) + 1 / np.cos(np.radians(lats))) / math.pi) / 2 * 2 ** z
    x0, x1, y0, y1 = int(tx.min()), int(tx.max()), int(ty.min()), int(ty.max())
    big = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            big[(yy - y0) * 256:(yy - y0 + 1) * 256, (xx - x0) * 256:(xx - x0 + 1) * 256] = get_tile(z, xx, yy)
    px, py = (tx - x0) * 256, (ty - y0) * 256
    MX, MY = np.meshgrid(px.astype(np.float32), py.astype(np.float32))
    H = cv2.remap(big, MX, MY, cv2.INTER_LINEAR)
    print(f"terrain z{z}, {mpp:.0f} m/px, {len(range(x0, x1 + 1)) * len(range(y0, y1 + 1))} tiles, h {H.min():.0f}..{H.max():.0f} m", flush=True)
    return H


STOPS = [(0.0, (0.15, 0.20, 0.09)), (0.14, (0.29, 0.29, 0.13)), (0.40, (0.55, 0.42, 0.17)), (0.75, (0.84, 0.66, 0.29)), (1.0, (0.96, 0.87, 0.60))]


def palette(t):
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,), np.float32)
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        m = (t >= a) & (t <= b)
        u = ((t - a) / (b - a))[m][:, None]
        out[m] = np.array(ca) * (1 - u) + np.array(cb) * u
    return out


def colours(H, half_km, exag, gamma=0.6):
    n = H.shape[0]
    land = H > 0
    hmax = max(50.0, float(np.percentile(H[land], 99.7))) if land.any() else 100.0
    lo = float(np.percentile(H[land], 3)) if (land.any() and half_km < 30) else 0.0
    gamma = 1.0 if half_km < 30 else gamma
    t = (np.clip(H - lo, 0, None) / max(1.0, hmax - lo)) ** gamma
    rgb = palette(t)
    # sea: shallow -> deep
    d = np.clip(-H / 200.0, 0, 1)[:, :, None]
    sea = np.array([0.10, 0.42, 0.45]) * (1 - d) + np.array([0.04, 0.17, 0.22]) * d
    rgb = np.where(land[:, :, None], rgb, sea)
    # hillshade, sun from the north-west, low
    cell = 2 * half_km * 1000 / (n - 1)
    Hh = np.where(land, H, 0) * exag
    gy, gx = np.gradient(Hh, cell)          # gy: d/dnorth (row 0 = south)
    az, alt = math.radians(315), math.radians(32)
    nx, ny, nz = -gx, -gy, np.ones_like(gx)
    L = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    sx, sy, sz = -math.sin(az) * math.cos(alt) * -1, math.cos(az) * math.cos(alt), math.sin(alt)
    # sun azimuth measured clockwise from north: direction TOWARD sun = (sin az, cos az)
    sx, sy = math.sin(az) * math.cos(alt), math.cos(az) * math.cos(alt)
    shade = np.clip((nx * sx + ny * sy + nz * sz) / L, 0, 1)
    shade = (shade - 0.45) / 0.55
    mult = 0.55 + 0.75 * np.clip(shade, -0.4, 1.0)
    rgb = np.where(land[:, :, None], rgb * mult[:, :, None], rgb)
    # soft darkening toward the map edge (vignette on the ground)
    xs = np.linspace(-1, 1, n)
    r = np.sqrt(xs[None, :] ** 2 + xs[:, None] ** 2)
    rgb = rgb * (1 - 0.97 * np.clip((r - 0.50) / 0.55, 0, 1) ** 1.5)[:, :, None]
    return np.clip(rgb, 0, 1).astype(np.float32)


def loc(lat, lon, lat0, lon0):
    return ((lon - lon0) * 111.32 * math.cos(math.radians(lat0)), (lat - lat0) * 110.57)


def ellipse(cx, cy, a, b, m=140, rot=0.0):
    out = []
    for k in range(m + 1):
        th = 2 * math.pi * k / m
        x, y = a * math.cos(th), b * math.sin(th)
        out.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return out


GOLD, FIRE, IVORY = "#ffd56a", "#ff6a2a", "#fff1c0"


def hexrgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def spec(name, H, lat0, lon0, half):
    """Returns the Blender spec (km, local x east / y north) for one shot."""
    n = H.shape[0]
    ex = 2.4 if half < 30 else 7.0
    gz = lambda x, y: max(0.0, float(H[min(n - 1, max(0, int(round((y + half) / (2 * half) * (n - 1))))), min(n - 1, max(0, int(round((x + half) / (2 * half) * (n - 1)))))])) / 1000 * ex
    TEMPLE = loc(12.2316, 79.0677, lat0, lon0)
    if name in ("M2", "M4"):
        # summit = highest point within 3 km of the hill centre
        c = n // 2; r = int(3 / (2 * half) * (n - 1))
        sub = H[c - r:c + r, c - r:c + r]
        j, i = np.unravel_index(np.argmax(sub), sub.shape)
        sx = (c - r + i) / (n - 1) * 2 * half - half; sy = (c - r + j) / (n - 1) * 2 * half - half
        sh = float(sub.max())
        print(f"summit {sh:.0f} m at local ({sx:.2f},{sy:.2f}) km", flush=True)
        sg = gz(sx, sy)
    if name == "M2":
        return dict(secs=7.0, exag=ex, half_km=half, w=1920, h=1080, lens=30,
                    cam=[dict(t=0, pos=[-8, -17, 12], look=[0, 0.3, 0.4]), dict(t=5.2, pos=[-3.2, -6.4, 4.6], look=[-0.3, 0.3, 0.5]), dict(t=7.0, pos=[-2.9, -6.0, 4.4], look=[-0.3, 0.3, 0.5])],
                    pins=[dict(x=TEMPLE[0], y=TEMPLE[1], h=0.55, r=0.035, color=GOLD, t=3.3), dict(x=sx, y=sy, h=0.6, r=0.04, color=FIRE, t=3.9, ball="#ffe9a0")],
                    labels=[dict(text="கோயில்", x=TEMPLE[0], y=TEMPLE[1], up=0.78, t=4.2), dict(text="அண்ணாமலை – 814 மீ" if abs(sh - 814) < 80 else f"அண்ணாமலை – {int(round(sh))} மீ", x=sx, y=sy, up=0.0, t=4.7, dpx=330, dpy=20)])
    if name == "M4":
        cx, cy = sx, sy - 0.2
        ring = ellipse(cx, cy, 2.7, 2.0, 160, rot=0.15)
        pins = []
        for k in range(8):
            th = 2 * math.pi * k / 8 + 0.15
            pins.append(dict(x=cx + 2.7 * math.cos(th) * math.cos(0.15) - 2.0 * math.sin(th) * math.sin(0.15), y=cy + 2.7 * math.cos(th) * math.sin(0.15) + 2.0 * math.sin(th) * math.cos(0.15),
                             h=0.32, r=0.03, color=IVORY, t=4.2 + 0.28 * k, ball="#ffffff"))
        pins.append(dict(x=sx, y=sy, h=0.6, r=0.04, color=FIRE, t=0.3, ball="#ffe9a0"))
        return dict(secs=8.0, exag=ex, half_km=half, w=1920, h=1080, lens=30,
                    cam=[dict(t=0, pos=[-2.9, -6.0, 4.4], look=[-0.3, 0.3, 0.5]), dict(t=4.5, pos=[-1.0, -8.2, 9.0], look=[-0.3, 0.0, 0.3]), dict(t=8.0, pos=[-0.5, -7.8, 8.6], look=[-0.3, 0.0, 0.3])],
                    pins=pins, strips=[dict(pts=ring, w=0.07, color=GOLD, t0=1.4, t1=4.0, lift=0.04)],
                    labels=[dict(text="சுமார் 14 கிமீ – தோராயம்", x=cx + 2.7, y=cy + 0.2, up=0.0, t=4.6)])
    if name == "M1":
        T = loc(12.2316, 79.0677, lat0, lon0)
        return dict(secs=8.0, exag=ex, half_km=half, w=1920, h=1080, lens=28, sea_level=0,
                    cam=[dict(t=0, pos=[40, -1180, 1000], look=[0, 0, 0]), dict(t=5.6, pos=[T[0] - 30, T[1] - 470, 400], look=[T[0], T[1] - 10, 5]), dict(t=8.0, pos=[T[0] - 25, T[1] - 440, 380], look=[T[0], T[1] - 10, 5])],
                    pins=[dict(x=T[0], y=T[1], h=48, r=2.4, color=FIRE, t=4.0, ball="#ffe9a0")],
                    labels=[dict(text="திருவண்ணாமலை", x=T[0], y=T[1], up=70, t=4.7), dict(text="தமிழ்நாடு", x=-15, y=-5, up=0, t=1.8, style="region")])
    if name == "M3":
        P = {"kanchi": ("காஞ்சிபுரம் – நிலம்", 12.8473, 79.6995), "tvk": ("திருவானைக்கா – நீர்", 10.8537, 78.7040), "tvm": ("திருவண்ணாமலை – நெருப்பு", 12.2316, 79.0677),
             "kal": ("காளஹஸ்தி – காற்று", 13.7499, 79.6983), "chi": ("சிதம்பரம் – ஆகாயம்", 11.3993, 79.6930)}
        pos = {k: loc(v[1], v[2], lat0, lon0) for k, v in P.items()}
        order = ["kanchi", "tvk", "tvm", "kal", "chi"]      # spoken order: earth, water, fire, air, space
        pins, labels, t = [], [], 1.5
        for k in order:
            hot = k == "tvm"
            pins.append(dict(x=pos[k][0], y=pos[k][1], h=60 if hot else 40, r=4.6 if hot else 3.4, color=FIRE if hot else GOLD, t=t, ball="#ffe9a0"))
            labels.append(dict(text=P[k][0], x=pos[k][0], y=pos[k][1], up=(75 if hot else 52), t=t + 0.5, style="hot" if hot else "pin",
                               dpx={"tvm": -430, "kanchi": 150}.get(k, 0), dpy={"tvm": 70, "kanchi": -10}.get(k, 0)))
            t += 0.75
        link = [pos[k] for k in ["kal", "kanchi", "tvm", "tvk", "chi"]]
        pts = []
        for (x0_, y0_), (x1_, y1_) in zip(link, link[1:]):
            for u in np.linspace(0, 1, 18, endpoint=False):
                pts.append((x0_ + (x1_ - x0_) * u, y0_ + (y1_ - y0_) * u))
        pts.append(link[-1])
        return dict(secs=9.0, exag=ex, half_km=half, w=1920, h=1080, lens=30,
                    cam=[dict(t=0, pos=[-40, -640, 520], look=[0, 0, 0]), dict(t=9.0, pos=[10, -520, 470], look=[0, 5, 0])],
                    pins=pins, strips=[dict(pts=pts, w=3.2, color=GOLD, t0=2.2, t1=6.0, lift=2.0)], labels=labels)
    raise SystemExit("unknown shot " + name)


AREA = {"M1": (11.0, 78.9, 560), "M2": (12.2386, 79.0670, 9.5), "M3": (12.3, 79.2, 320), "M4": (12.2386, 79.0670, 9.5)}


def ass_labels(labels, secs, path):
    hdr = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Pin,Noto Sans Tamil,44,&H00FFFFFF,&H00FFFFFF,&HD00C0A0A,&HD00C0A0A,-1,0,0,0,100,100,0,0,3,12,0,2,10,10,10,1",
           "Style: Hot,Noto Sans Tamil,50,&H00FFFFFF,&H00FFFFFF,&HD01C1AA0,&HD01C1AA0,-1,0,0,0,100,100,0,0,3,14,0,2,10,10,10,1",
           "Style: Region,Noto Sans Tamil,64,&H0090D8FF,&H0090D8FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,2,10,10,10,1",
           "Style: Chip,Noto Sans Tamil,32,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,7,40,40,36,1"]
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]

    def tt(t):
        h, r = divmod(t, 3600); m, s = divmod(r, 60)
        return f"{int(h)}:{int(m):02d}:{s:05.2f}"
    for lb in labels:
        x = min(1780, max(140, lb["px"] + lb.get("dpx", 0))); y = min(980, max(70, lb["py"] + lb.get("dpy", 0)))
        ev.append(f"Dialogue: 1,{tt(lb['t'])},{tt(secs)},{lb['style'].capitalize() if lb['style'] in ('pin','hot','region') else 'Pin'},,0,0,0,,{{\\an2\\pos({x:.0f},{y - 10:.0f})\\fad(450,0)}}{lb['text']}")
    ev.append(f"Dialogue: 2,{tt(0)},{tt(secs)},Chip,,0,0,0,,{CHIP}")
    open(path, "w", encoding="utf-8-sig").write("\n".join(hdr + ev) + "\n")


def build(proj, name, test=False):
    lat0, lon0, half = AREA[name]
    out = os.path.join(A, proj, "maps"); work = os.path.join(out, "_" + name)
    shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    H = height_grid(lat0, lon0, half, 360)
    sp = spec(name, H, lat0, lon0, half)
    if test:
        sp["w"], sp["h"] = 960, 540
    rgb = colours(H, half, sp["exag"])
    np.savez(os.path.join(work, "terrain.npz"), h=H, rgb=rgb)
    json.dump(sp, open(os.path.join(work, "spec.json"), "w", encoding="utf8"), ensure_ascii=False)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.join(ROOT, "tools", "map3d_blender.py"), "--",
                        os.path.join(work, "terrain.npz"), os.path.join(work, "spec.json"), os.path.join(work, "frames")], capture_output=True, text=True)
    if "MAP3D_DONE" not in r.stdout:
        print(r.stdout[-2500:], r.stderr[-1500:])
        raise SystemExit("blender failed")
    pngs = sorted(glob.glob(os.path.join(work, "frames", "f_*.png")))
    print(name, len(pngs), "frames", flush=True)
    if test:
        shutil.copy(pngs[-1], os.path.join(out, f"{name}_test.png"))
        return
    labels = json.load(open(os.path.join(work, "frames", "labels.json"), encoding="utf8"))
    os.makedirs(os.path.join(work, "fonts"), exist_ok=True)
    shutil.copy(FONT, os.path.join(work, "fonts", "NotoSansTamil-Bold.ttf"))
    ass_labels(labels, sp["secs"], os.path.join(work, "lab.ass"))
    sec = sp["secs"]
    vf = ("format=gbrp,split[a][b];[b]curves=all='0/0 0.72/0 1/1',gblur=sigma=16[g];[a][g]blend=all_mode=screen:all_opacity=0.85,"
          "vignette=PI/5,eq=contrast=1.04:saturation=1.08,"
          f"ass=lab.ass:fontsdir=fonts,format=yuv420p")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", os.path.join("frames", "f_%04d.png"), "-filter_complex", vf,
                        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-r", "30", os.path.join(out, f"{name}.mp4")], cwd=work, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    print("MAP", os.path.join(out, f"{name}.mp4"), flush=True)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], test=("--test" in sys.argv))
