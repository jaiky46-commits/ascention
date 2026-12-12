r"""Layered 2.5D animated OPENING (first minute) for an Ascension long video, on the HyperFrames engine.

Each opening slot = ONE Flow still, split into depth planes (sky / midground subject / foreground) plus a cut-out of
the glowing wheel. The `layered` template in tools/hf_inserts.py moves the planes at different rates (parallax push),
spins the wheel, dims the sun glow, grows a golden halo, drifts mist and throws sparks, with beats landing on the
spoken WORD (from the TTS ledger once the voice exists; from a measured-pace estimate before that).

    .venv\Scripts\python tools\hf_opening.py <cmd> <anim_dir> [--placeholders] [--only s01,s03] [--force]

    placeholders  draw clearly-labelled gradient stand-ins (anim\_placeholders\, NEVER flow\) for motion tests
    layers        derive the depth layers + layout from each scene's image  -> anim\layers\<sid>\ (+ _masks.jpg to check)
    retime        resolve scene lengths + beats from work\<slug>\tts_index.json (the voice must be recorded) -> timing.json
    write         write the HyperFrames projects                           -> anim\hyperframes\<sid>\
    render        lint + render + conform to the exact frame count, no audio -> anim\<sid>_<image>.mp4
    stitch        join the scene clips                                      -> anim\opening.mp4 / opening_preview.mp4
    stills        one PNG per beat for review                                -> anim\stills\ (or preview\stills\)
    all           layers, write, render, stitch, stills

--placeholders routes every input and output to anim\_placeholders\ and anim\preview\, so a placeholder can never end
up as a final clip. Without it the real images must exist at <episode>\flow\<image>, or the command stops.
Never run render while a long video render is going: it checks for ffmpeg / run.py first (override: --force).
"""
import json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import hf_inserts as HF  # noqa: E402

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402
import numpy as np  # noqa: E402

W, H = HF.W, HF.H
LW, LH = 2304, 1296            # layer resolution (1.2x the frame, so the push stays sharp)
FLOW_MARK = ((2752, 1536), (0, 0, 2590, 1457))   # Google Flow size -> crop that removes the sparkle mark (as tirupati_build)


def env():
    return dict(os.environ, PATH=os.path.dirname(HF.NODE) + os.pathsep + HF.FFMPEG_DIR + os.pathsep + os.environ["PATH"])


def run(cmd, **kw):
    r = subprocess.run(cmd, env=env(), capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:])
        raise SystemExit(f"failed: {' '.join(map(str, cmd[:3]))} ...")
    return r


# ---------------------------------------------------------------- config + narration

class Ctx:
    def __init__(self, anim, ph):
        self.anim = os.path.abspath(anim)
        self.ep = os.path.dirname(self.anim)
        self.cfg = json.load(open(os.path.join(self.anim, "scenes.json"), encoding="utf-8"))
        self.ph = ph
        self.work = os.path.join(self.anim, "_placeholders" if ph else "")
        self.out = os.path.join(self.anim, "preview") if ph else self.anim
        self.cues = narration_cues(os.path.join(self.ep, self.cfg.get("narration", "NARRATION.md")))

    def image(self, sc):
        if self.ph:
            return os.path.join(self.anim, "_placeholders", sc["image"].replace(".jpg", "_PLACEHOLDER.jpg"))
        return os.path.join(self.ep, "flow", sc["image"])

    def layer_dir(self, sid):
        return os.path.join(self.anim, "_placeholders" if self.ph else "", "layers", sid)

    def proj_dir(self, sid):
        return os.path.join(self.anim, "_placeholders" if self.ph else "", "hyperframes", sid)

    def clip(self, sc):
        tag = "placeholder" if self.ph else os.path.splitext(sc["image"])[0].replace("_", "")
        return os.path.join(self.out, f"{sc['id']}_{tag}.mp4")

    def scenes(self, only=None):
        return [s for s in self.cfg["scenes"] if not only or s["id"] in only]


def narration_cues(path):
    """{c000: text, ...}: every paragraph after the first '## ' heading, headings skipped (the SLOT_PLAN numbering)."""
    txt = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    body = txt[txt.index("\n## ") + 1:]
    paras = [p.strip() for p in body.split("\n\n") if p.strip() and not p.strip().startswith("#")]
    return {f"c{i:03d}": p for i, p in enumerate(paras)}


norm = lambda t: re.sub(r"[\s\.,!?;:'\"‘’“”()\-…]", "", t)


# ---------------------------------------------------------------- timing

def ledger_takes(ctx):
    path = os.path.join(ROOT, "work", ctx.cfg["slug"], "tts_index.json")
    if not os.path.exists(path):
        return None, path
    idx = json.load(open(path, encoding="utf-8"))
    by_text = {}
    for v in idx.values():
        m = v["meta"]
        f = os.path.join(ROOT, v["path"].replace("\\", "/"))
        key = norm("".join(s["text"] for s in m["sentences"]))
        mt = os.path.getmtime(f) if os.path.exists(f) else 0
        if key not in by_text or mt > by_text[key][0]:
            by_text[key] = (mt, m)
    return {k: v[1] for k, v in by_text.items()}, path


def cue_clock(ctx, cid, takes):
    """(duration incl. pause, [(word, offset)], source) for one cue."""
    text = ctx.cues[cid]
    pause = ctx.cfg.get("pause_override", {}).get(cid, ctx.cfg.get("pause_after", 0.25))
    m = takes.get(norm(text)) if takes else None
    if m:
        words = m.get("words") or []
        if not words:   # sentence-only take: spread words by character share inside each sentence
            for s in m["sentences"]:
                ws = s["text"].split()
                tot = sum(len(w) for w in ws) or 1
                acc = 0
                for w in ws:
                    words.append({"text": w, "offset_s": s["offset_s"] + s["duration_s"] * acc / tot})
                    acc += len(w)
        return m["duration_s"] + pause, [(w["text"], w["offset_s"]) for w in words], "ledger"
    cps = ctx.cfg.get("chars_per_s", 9.8)
    ws = text.split()
    tot = sum(len(norm(w)) for w in ws) or 1
    speak = tot / cps
    lead = 0.10
    out, acc = [], 0
    for w in ws:
        out.append((w, lead + speak * acc / tot))
        acc += len(norm(w))
    return lead + speak + 0.35 + pause, out, "estimate"


def resolve(ctx, require_ledger=False):
    """Scene lengths on the cumulative clock (frame-exact, c000 at t=0) + beat times on each scene's own clock."""
    takes, lpath = ledger_takes(ctx)
    fps = ctx.cfg.get("fps", 30)
    t = 0.0
    out, sources = {}, set()
    for sc in ctx.cfg["scenes"]:
        start = t
        cue_at, words = {}, {}
        for cid in sc["cues"]:
            d, ws, src = cue_clock(ctx, cid, takes)
            sources.add(src)
            if require_ledger and src != "ledger":
                raise SystemExit(f"{cid}: no TTS take in {lpath} whose text matches NARRATION.md - record the voice first")
            cue_at[cid], words[cid] = t - start, ws
            t += d
        f0, f1 = round(start * fps), round(t * fps)
        dur = (f1 - f0) / fps
        if sc.get("dur"):                       # manual override (wins over everything; use only to test)
            dur = float(sc["dur"])
            f1 = f0 + round(dur * fps)
        beats = []
        for b in sc.get("beats", []):
            cid = b.get("cue", sc["cues"][0])
            ws = words[cid]
            wkey = b.get("word", 0)
            if wkey == "end":
                bt = cue_at[cid] + (ws[-1][1] + 0.4 if ws else 0)
            elif isinstance(wkey, int):
                bt = cue_at[cid] + ws[min(wkey, len(ws) - 1)][1]
            else:
                hit = [o for w, o in ws if norm(w).startswith(norm(wkey))]
                if not hit:
                    raise SystemExit(f"{sc['id']}: beat word '{wkey}' not found in {cid}")
                bt = cue_at[cid] + hit[0]
            bt = max(0.0, min(dur - 0.5, bt + b.get("delta", 0)))
            beats.append({**b, "at": round(bt, 3)})
        out[sc["id"]] = {"start_s": round(start, 3), "dur_s": round(dur, 4), "frames": f1 - f0, "start_frame": f0,
                         "cue_start_s": {k: round(v, 3) for k, v in cue_at.items()}, "beats": beats}
        t = start + dur if sc.get("dur") else t
    src = "ledger" if sources == {"ledger"} else "estimate" if sources == {"estimate"} else "mixed"
    return {"source": src, "ledger": lpath, "fps": fps, "total_s": round(t, 3), "scenes": out}


# ---------------------------------------------------------------- placeholders (motion tests only)

def make_placeholders(ctx):
    d = os.path.join(ctx.anim, "_placeholders")
    os.makedirs(d, exist_ok=True)
    font = ImageFont.truetype(os.path.join(ROOT, "fonts", "BalooThambi2-Variable.ttf"), 64)
    small = ImageFont.truetype(os.path.join(ROOT, "fonts", "BalooThambi2-Variable.ttf"), 40)
    Wp, Hp = FLOW_MARK[0]
    yy = np.linspace(0, 1, Hp)[:, None]
    xx = np.linspace(0, 1, Wp)[None, :]
    for sc in ctx.cfg["scenes"]:
        pl = sc.get("placeholder", {})
        top, mid, bot = (np.array(pl.get(k, dflt), float) for k, dflt in
                         (("top", (40, 30, 60)), ("mid", (150, 90, 40)), ("bot", (12, 8, 6))))
        hz = pl.get("horizon", .55)
        a = np.clip(yy / hz, 0, 1)[..., None]
        b = np.clip((yy - hz) / (1 - hz), 0, 1)[..., None]
        img = np.where(yy[..., None] < hz, top * (1 - a) + mid * a, mid * (1 - b) + bot * b) * np.ones((1, Wp, 1))
        for (cx, cy, r, col, k) in pl.get("blobs", []):     # soft light blobs: sun, wheel glow, lamps
            g = np.exp(-(((xx - cx) * Wp) ** 2 + ((yy - cy) * Hp) ** 2) / (2 * (r * Hp) ** 2))[..., None]
            img = img + np.array(col, float) * g * k
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        dr = ImageDraw.Draw(im)
        if pl.get("wheel"):                                  # a toothed disc so spin and growth read in the test
            cx, cy, r = pl["wheel"]
            cx, cy, r = cx * Wp, cy * Hp, r * Hp
            pts = []
            for i in range(96):
                ang = i / 96 * 2 * np.pi
                rr = r * (1.0 if i % 2 else 0.86)
                pts.append((cx + rr * np.cos(ang), cy + rr * np.sin(ang)))
            dr.polygon(pts, fill=(255, 226, 150))
            dr.ellipse([cx - r * .7, cy - r * .7, cx + r * .7, cy + r * .7], fill=(255, 246, 215))
            for i in range(8):
                ang = i / 8 * 2 * np.pi
                dr.line([(cx, cy), (cx + r * .82 * np.cos(ang), cy + r * .82 * np.sin(ang))], fill=(205, 150, 60), width=int(r * .07))
            dr.ellipse([cx - r * .18, cy - r * .18, cx + r * .18, cy + r * .18], fill=(225, 165, 70))
        for (x0, y0, x1, y1) in pl.get("dark", []):          # silhouette shapes for foreground planes
            dr.rectangle([x0 * Wp, y0 * Hp, x1 * Wp, y1 * Hp], fill=(8, 5, 3))
        for (cx, cy, rx, ry) in pl.get("figure", []):        # a dark figure silhouette (Brahma / Surya stand-in)
            dr.ellipse([(cx - rx) * Wp, (cy - ry) * Hp, (cx + rx) * Wp, (cy + ry) * Hp], fill=(60, 30, 18))
            dr.ellipse([(cx - rx * .45) * Wp, (cy - ry * 1.35) * Hp, (cx + rx * .45) * Wp, (cy - ry * .8) * Hp], fill=(70, 36, 20))
        im = im.filter(ImageFilter.GaussianBlur(3))
        dr = ImageDraw.Draw(im)
        label = f"PLACEHOLDER - NOT FINAL ART - stands in for flow\\{sc['image']}"
        bb = dr.textbbox((0, 0), label, font=font)
        dr.rounded_rectangle([(Wp - bb[2]) / 2 - 30, 330, (Wp + bb[2]) / 2 + 30, 330 + bb[3] + 30], 16, fill=(0, 0, 0))
        dr.text(((Wp - bb[2]) / 2, 340), label, font=font, fill=(255, 80, 80))
        dr.text((60, Hp - 520), sc.get("note", ""), font=small, fill=(255, 255, 255))
        out = ctx.image(sc)
        im.save(out, quality=92)
        print("placeholder", out)


# ---------------------------------------------------------------- layers

def smooth(e0, e1, x):
    d = e1 - e0
    t = np.clip((x - e0) / (d if abs(d) > 1e-6 else 1e-6), 0, 1)     # e1 < e0 gives the falling edge
    return t * t * (3 - 2 * t)


def load_cover(path, bias=(0.5, 0.5)):
    im = Image.open(path).convert("RGB")
    if im.size == FLOW_MARK[0]:
        im = im.crop(FLOW_MARK[1])
    w, h = im.size
    s = max(LW / w, LH / h)
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    x = round((im.width - LW) * bias[0])
    y = round((im.height - LH) * bias[1])
    return im.crop((x, y, x + LW, y + LH))


def derive_layers(ctx, sc):
    """base.jpg + subj.png + fg.png + wheel.png (RGBA, LWxLH) and layout.json (frame px). A hand mask at
    anim\\masks\\<sid>_<fg|subj|wheel>.png (white = in the layer, any size) replaces the derived one."""
    src = ctx.image(sc)
    if not os.path.exists(src):
        raise SystemExit(f"missing image {src}")
    od = ctx.layer_dir(sc["id"])
    os.makedirs(od, exist_ok=True)
    im = load_cover(src, tuple(sc.get("bias", (0.5, 0.5))))
    rgb = np.asarray(im).astype(np.float32) / 255
    lum = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    v = np.linspace(0, 1, LH)[:, None] * np.ones((1, LW))
    u = np.ones((LH, 1)) * np.linspace(0, 1, LW)[None, :]
    sp = sc.get("split", {})
    fe = sp.get("feather", .06)
    sky_y, fg_y = sp.get("sky", .40), sp.get("fg", .76)

    # wheel: brightest broad blob (the blazing discus is the brightest thing in every F1-F5 prompt) unless given
    wh = dict(sc.get("wheel") or {})
    if wh:
        # the brightest region inside the search window: pixels above median + 80 % of (peak - median);
        # centre = its centroid, radius = sqrt(area / pi) (a flat clipped highlight would fool a plain argmax)
        sm = np.asarray(im.convert("L").resize((LW // 4, LH // 4)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)
        win = wh.get("search", (0, 0, 1, 1))
        x0, y0 = int(win[0] * sm.shape[1]), int(win[1] * sm.shape[0])
        sub = sm[y0:int(win[3] * sm.shape[0]), x0:int(win[2] * sm.shape[1])]
        med, pk = np.median(sub), sub.max()
        m = sub >= med + .8 * (pk - med)
        ys, xs = np.nonzero(m)
        guess = wh.get("guess")              # [x, y, r] used when the highlight is a flat sheet (clipped sky)
        flat = m.mean() > .35 or pk - med < 12
        if flat and not guess:
            print(f"  {sc['id']}: no distinct bright wheel found - set wheel.guess [x, y, r] or explicit x/y/r")
        det = (guess if flat and guess else
               [(xs.mean() + x0 + .5) / sm.shape[1], (ys.mean() + y0 + .5) / sm.shape[0], np.sqrt(m.sum() / np.pi) * 1.15 / sm.shape[0]])
        for i, k in enumerate("xyr"):
            if wh.get(k, "auto") == "auto":
                wh[k] = round(float(np.clip(det[i], .05, .32) if k == "r" else det[i]), 4)
        wh["source"] = "guess" if flat and guess else "detected"

    def hand(kind):
        p = os.path.join(ctx.anim, "masks", f"{sc['id']}_{kind}.png")
        if os.path.exists(p) and not ctx.ph:
            return np.asarray(Image.open(p).convert("L").resize((LW, LH), Image.LANCZOS)).astype(np.float32) / 255
        return None

    fg = hand("fg")
    if fg is None:
        fg = smooth(fg_y - fe, fg_y + fe, v)
        if sp.get("fg_dark"):        # only the dark silhouettes come forward (steps, rocks, palms)
            fg = fg * smooth(.55, .25, lum)
    mode = sp.get("subject", "band")
    subj = hand("subj")
    if subj is None:
        if mode == "band":
            subj = smooth(sky_y - fe, sky_y + fe, v)
        elif mode == "lum":
            subj = smooth(sp.get("lum_lo", .35), sp.get("lum_hi", .6), lum) * smooth(sky_y - fe * 2, sky_y, v)
        elif mode == "ellipse":
            ex, ey, rx, ry = sp["ellipse"]
            dd = ((u - ex) / rx) ** 2 + ((v - ey) / ry) ** 2
            subj = smooth(1.0 + fe * 6, 1.0 - fe * 6, np.sqrt(dd))
        else:
            subj = np.zeros_like(v)
        subj = np.asarray(Image.fromarray((np.clip(subj, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8))).astype(np.float32) / 255
    wmask = hand("wheel")
    if wmask is None and wh:
        cx, cy, r = wh["x"], wh["y"], wh["r"]
        dist = np.sqrt(((u - cx) * LW) ** 2 + ((v - cy) * LH) ** 2) / (r * LH)
        wmask = smooth(1.03, .88, dist)       # the whole disc turns, so the painted spokes underneath stay hidden (no ghost)
        if sp.get("wheel_mask") == "lum":      # bright pixels only: for a wheel that is not a clean disc in the picture
            wmask = smooth(1.12, .9, dist) * smooth(sp.get("wheel_lum", .5), sp.get("wheel_lum", .5) + .25, lum)

    Image.fromarray((rgb * 255).astype(np.uint8)).save(os.path.join(od, "base.jpg"), quality=93)
    sheet = [im.resize((480, 270))]
    for name, a in (("subj", subj), ("fg", fg), ("wheel", wmask)):
        if a is None:
            continue
        rgba = np.dstack([rgb, np.clip(a, 0, 1)[..., None]])
        Image.fromarray((rgba * 255).astype(np.uint8), "RGBA").save(os.path.join(od, f"{name}.png"), optimize=False, compress_level=3)
        sheet.append(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGB").resize((480, 270)))
    cs = Image.new("RGB", (480 * len(sheet), 300), (20, 20, 20))
    dr = ImageDraw.Draw(cs)
    for i, s in enumerate(sheet):
        cs.paste(s, (480 * i, 30))
        dr.text((480 * i + 8, 6), ["image", "subj", "fg", "wheel"][i] if i < 4 else "", fill=(255, 255, 0))
    if wh:
        dr.ellipse([wh["x"] * 480 - wh["r"] * 270, 30 + wh["y"] * 270 - wh["r"] * 270, wh["x"] * 480 + wh["r"] * 270, 30 + wh["y"] * 270 + wh["r"] * 270], outline=(0, 255, 0), width=2)
    if sc.get("sun"):
        s = sc["sun"]
        dr.ellipse([s["x"] * 480 - s["r"] * 270, 30 + s["y"] * 270 - s["r"] * 270, s["x"] * 480 + s["r"] * 270, 30 + s["y"] * 270 + s["r"] * 270], outline=(0, 200, 255), width=2)
    cs.save(os.path.join(od, "_masks.jpg"), quality=88)
    layout = {"wheel": wh or None, "sun": sc.get("sun"), "layers": {"base": "base.jpg", "subj": "subj.png", "fg": "fg.png",
                                                                  "wheel": "wheel.png" if wmask is not None else None}}
    json.dump(layout, open(os.path.join(od, "layout.json"), "w", encoding="utf-8"), indent=1)
    print(f"layers {sc['id']}: wheel {wh or '-'}  -> {od}")


def make_fx(fxdir):
    """Effect sprites (drawn once; the browser only moves them, so each frame stays cheap)."""
    os.makedirs(fxdir, exist_ok=True)
    rng = np.random.default_rng(11)

    def save(a, rgb, name):
        img = np.dstack([np.ones(a.shape + (3,)) * np.array(rgb, float) / 255, np.clip(a, 0, 1)[..., None]])
        Image.fromarray((img * 255).astype(np.uint8), "RGBA").save(os.path.join(fxdir, name))

    n = 512
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r = np.sqrt(x * x + y * y)
    save(np.exp(-(r / .32) ** 2) * .95 + np.exp(-(r / .07) ** 2) * .05, (255, 222, 150), "fx_glow.png")
    n = 1024
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r, th = np.sqrt(x * x + y * y), np.arctan2(y, x)
    rays = (.5 + .5 * np.cos(th * 18)) ** 6 * .7 + (.5 + .5 * np.cos(th * 7 + 1.3)) ** 10 * .5
    save(rays * np.exp(-(r / .55) ** 2) * smooth(.08, .2, r), (255, 236, 190), "fx_rays.png")
    teeth = .45 + .025 * np.sign(np.cos(th * 48))
    ring = smooth(.035, 0, np.abs(r - teeth + .02)) * .9 + smooth(.012, 0, np.abs(r - .32)) * .6
    save(ring + np.exp(-((r - .43) / .06) ** 2) * .35, (255, 214, 120), "fx_rim.png")
    fy, fx_ = np.mgrid[-1:1:120j, -1:1:2000j]
    save(np.exp(-(fy / .18) ** 2) * np.exp(-(fx_ / .55) ** 2) + np.exp(-(fy / .05) ** 2) * np.exp(-(fx_ / .9) ** 2) * .6, (255, 230, 180), "fx_flare.png")
    n = 32
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    save(np.exp(-((x * x + y * y) / .12)), (255, 225, 140), "fx_spark.png")
    mw, mh = 1300, 180       # mist: low-frequency noise, soft top and bottom, wraps nowhere (it only drifts)
    noise = sum(np.asarray(Image.fromarray((rng.random((mh // s + 2, mw // s + 2)) * 255).astype(np.uint8))
                           .resize((mw, mh), Image.BICUBIC)).astype(np.float32) / 255 * wgt for s, wgt in ((60, .55), (25, .3), (10, .15)))
    vy = np.linspace(-1, 1, mh)[:, None]
    vx = np.linspace(-1, 1, mw)[None, :]
    a = smooth(.35, .75, noise) * np.exp(-(vy / .5) ** 2) * smooth(1.0, .7, np.abs(vx)) * .8
    m = Image.fromarray((np.dstack([np.ones((mh, mw, 3)) * np.array([235, 225, 210]) / 255, a[..., None]]) * 255).astype(np.uint8), "RGBA")
    m.resize((2600, 360), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14)).save(os.path.join(fxdir, "fx_mist.png"))


# ---------------------------------------------------------------- HyperFrames projects

def params(ctx, sc, lay, tm):
    px = lambda d: {**d, "x": d["x"] * W, "y": d["y"] * H, "r": d["r"] * H} if d else None
    wh, sun = px(lay["wheel"]), px(lay.get("sun"))
    foc = sc.get("focus")
    focus = (foc[0] * W, foc[1] * H) if foc else ((wh["x"], wh["y"]) if wh else (W / 2, H / 2))
    mist = sc.get("mist")
    if mist:
        mist = {**mist, "y": mist["y"] * H}
    lay_files = {k: v for k, v in lay["layers"].items() if v}
    p = {k: sc[k] for k in ("motion", "sparks", "rim", "dusk", "wash", "wash_max", "halo_max", "seed", "fade_in", "fade_out") if k in sc}
    p.update(layers=lay_files, focus=focus, wheel=wh, sun=sun, mist=mist, beats=tm["beats"])
    if sc.get("hook"):
        p["hook"] = {"text": sc["hook"], "y": sc.get("hook_y", 730), "size": sc.get("hook_size", 92)}
    if sc.get("chip", True):
        p["chip"] = ctx.cfg.get("chip_text")
    return p


def write(ctx, only=None, require_ledger=False):
    tmg = resolve(ctx, require_ledger)
    os.makedirs(ctx.out, exist_ok=True)
    json.dump(tmg, open(os.path.join(ctx.out, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fxdir = os.path.join(ctx.anim, "_fx")
    if not os.path.exists(os.path.join(fxdir, "fx_mist.png")):
        make_fx(fxdir)
    gsap = f"{HF.HF_ENGINE}/node_modules/gsap/dist/gsap.min.js"
    for sc in ctx.scenes(only):
        sid, tm = sc["id"], tmg["scenes"][sc["id"]]
        ld = ctx.layer_dir(sid)
        lj = os.path.join(ld, "layout.json")
        if not os.path.exists(lj) or os.path.getmtime(ctx.image(sc)) > os.path.getmtime(lj):
            derive_layers(ctx, sc)          # first time, or the still was replaced since the layers were cut
        lay = json.load(open(os.path.join(ld, "layout.json"), encoding="utf-8"))
        pdir = ctx.proj_dir(sid)
        os.makedirs(pdir, exist_ok=True)
        for f in os.listdir(ld):
            if not f.startswith("_") and f != "layout.json":
                shutil.copy(os.path.join(ld, f), pdir)
        for f in os.listdir(fxdir):
            shutil.copy(os.path.join(fxdir, f), pdir)
        for f in ("BalooThambi2-Variable.ttf", "NotoSansTamil-Bold.ttf"):
            shutil.copy(f"{ROOT}/fonts/{f}", pdir)
        shutil.copy(gsap, pdir)
        dur = tm["frames"] / tmg["fps"]
        body, js = HF.TEMPLATES["layered"](params(ctx, sc, lay, tm), [], dur)
        doc = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{HF.theme_css(ctx.cfg['slug'])}</style></head>
<body>
<div id="root" data-composition-id="root" data-start="0" data-duration="{dur:.4f}" data-width="{W}" data-height="{H}">
{body}
</div>
<script src="gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
tl.set({{}}, {{}}, {dur:.4f});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script>
</body></html>
"""
        tmp = os.path.join(pdir, "index.html.new")
        with open(tmp, "w", encoding="utf-8") as f:     # generated file (not source): written whole, then swapped in
            f.write(doc)
        os.replace(tmp, os.path.join(pdir, "index.html"))
        print(f"{sid}  {sc['image']:10s} {tm['frames']:5d} fr  {dur:6.2f}s  timing={tmg['source']}  beats="
              + ", ".join(f"{b['do']}@{b['at']:.2f}" for b in tm["beats"]))
    return tmg


def busy():
    r = subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower()
    hits = [p for p in ("ffmpeg.exe", "blender.exe") if p in r]
    try:   # wmic is gone on current Windows 11; CIM through PowerShell lists the python command lines
        w = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "Get-CimInstance Win32_Process -Filter \"name='python.exe'\" | ForEach-Object { $_.CommandLine }"],
                           capture_output=True, text=True, errors="replace", timeout=60).stdout
    except Exception:
        w = ""
    if re.search(r"run\.py\s+(render|all)|_build\.py", w):
        hits.append("python run.py render / *_build.py")
    return hits


def render(ctx, only=None, force=False):
    hits = busy()
    if hits and not force:
        raise SystemExit(f"a long render looks active ({', '.join(hits)}) - not starting (both are CPU-bound). Re-run when it ends.")
    tmg = json.load(open(os.path.join(ctx.out, "timing.json"), encoding="utf-8"))
    cli = f"{HF.HF_ENGINE}/node_modules/hyperframes/bin/hyperframes.mjs"
    for sc in ctx.scenes(only):
        pdir, n = ctx.proj_dir(sc["id"]), tmg["scenes"][sc["id"]]["frames"]
        lint = run([HF.NODE, cli, "lint"], cwd=pdir)
        if "0 error" not in lint.stdout:
            print(lint.stdout[-1500:])
            raise SystemExit(f"lint failed: {sc['id']}")
        raw = os.path.join(pdir, "_raw.mp4")
        run([HF.NODE, cli, "render", "--output", raw, "--fps", str(tmg["fps"]), "--quality", "high",
             "--workers", os.environ.get("HF_WORKERS", "2")], cwd=pdir)
        out = ctx.clip(sc)
        tmp = out[:-4] + ".tmp.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-vf", f"fps={tmg['fps']},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p",
             "-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-r", str(tmg["fps"]), "-movflags", "+faststart", tmp])
        os.replace(tmp, out)
        os.remove(raw)
        got = run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames,width,height",
                   "-of", "csv=p=0", out]).stdout.strip()
        print(f"rendered {out}  ({got}; want {W},{H},{n})")


def stitch(ctx):
    lst = os.path.join(ctx.out, "_concat.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for sc in ctx.scenes():
            f.write(f"file '{ctx.clip(sc).replace(os.sep, '/')}'\n")
    # real stills -> anim\opening_preview.mp4 (the review copy; the film itself uses the per-scene clips)
    # placeholders -> anim\preview\opening_preview_PLACEHOLDERS.mp4 (motion test only, never final)
    out = os.path.join(ctx.out, "opening_preview_PLACEHOLDERS.mp4") if ctx.ph else os.path.join(ctx.anim, "opening_preview.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-an", out])
    os.remove(lst)
    print("stitched", out)


def stills(ctx):
    tmg = json.load(open(os.path.join(ctx.out, "timing.json"), encoding="utf-8"))
    sd = os.path.join(ctx.out, "stills")
    os.makedirs(sd, exist_ok=True)
    for sc in ctx.scenes():
        tm = tmg["scenes"][sc["id"]]
        ts = sorted({1.0, *[min(tm["dur_s"] - .6, b["at"] + 2.2) for b in tm["beats"]], tm["dur_s"] - .6})
        for t in ts:
            o = os.path.join(sd, f"{sc['id']}_t{t:05.2f}.png")
            run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", ctx.clip(sc), "-frames:v", "1", o])
        print("stills", sc["id"], len(ts))


if __name__ == "__main__":
    a = sys.argv[1:]
    cmd, anim = a[0], a[1]
    ph, force = "--placeholders" in a, "--force" in a
    only = a[a.index("--only") + 1].split(",") if "--only" in a else None
    ctx = Ctx(anim, ph)
    if not ph:
        miss = [sc["image"] for sc in ctx.scenes(only) if not os.path.exists(ctx.image(sc))]
        if miss and cmd in ("layers", "write", "render", "all"):
            raise SystemExit(f"missing in {os.path.join(ctx.ep, 'flow')}: {', '.join(miss)} - save the Flow stills first "
                             "(or add --placeholders for a motion test)")
    if cmd == "placeholders":
        make_placeholders(ctx)
    elif cmd == "layers":
        for sc in ctx.scenes(only):
            derive_layers(ctx, sc)
    elif cmd == "retime":
        t = write(ctx, only, require_ledger=not ph)
        print(f"timing from {t['source']}: opening = {t['total_s']:.2f}s")
    elif cmd == "write":
        write(ctx, only)
    elif cmd == "render":
        render(ctx, only, force)
    elif cmd == "stitch":
        stitch(ctx)
    elif cmd == "stills":
        stills(ctx)
    elif cmd == "all":
        for sc in ctx.scenes(only):
            derive_layers(ctx, sc)
        write(ctx, only)
        render(ctx, only, force)
        if not only:
            stitch(ctx)
            stills(ctx)
    else:
        raise SystemExit(__doc__)
