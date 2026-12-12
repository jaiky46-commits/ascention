# -*- coding: utf-8 -*-
r"""Ascension Part 1 long-video renderer (Flow stills, OmniVoice male narration, hard cuts + slow zoom, burned Tamil captions,
honesty chips, drone bed, NO channel intro).  Voice comes straight from the VoiceTest cache (no timing_ledger step).

    .venv\Scripts\python tools\ascension_render.py thiruvannamalai-part1            full render
    .venv\Scripts\python tools\ascension_render.py thiruvannamalai-part1 --plan     print the shot plan only
    .venv\Scripts\python tools\ascension_render.py thiruvannamalai-part1 --limit 40  render only the first 40 s (layout test)

Output (in D:\Claude Project\Ascension\<slug>\): <slug>.mp4, <slug>.ta.srt, voice\narration.wav, work\shot_plan.json
Rules: every Flow image is used once; an image held longer than ~6 s is shown as 2-3 hard-cut crops of the SAME picture (wide, then closer).
"""
import glob, hashlib, json, os, re, subprocess, sys, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")      # libraqm for Tamil shaping
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SLUG = sys.argv[1]
PLAN = "--plan" in sys.argv
LIMIT = float(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0.0
A = r"D:\Claude Project\Ascension"
VT = r"D:\Claude Project\VoiceTest"
PROJ = os.path.join(A, SLUG)
WORK = os.path.join(PROJ, "work")
os.makedirs(WORK, exist_ok=True); os.makedirs(os.path.join(PROJ, "voice"), exist_ok=True)
W, H, FPS = 1920, 1080, 30
FONT = "fonts/NotoSansTamil-Bold.ttf"
SR = 24000

# image-number ranges per chapter (from FLOW_PROMPTS.md section B; WONDER 6 has no images of its own, it takes the last of WONDER 5's)
POOL_RANGES = {
    "thiruvannamalai-part1": {"HOOK": (1, 4), "WHERE": (5, 8), "WONDER 1": (9, 20), "WONDER 2": (21, 29), "WONDER 3": (30, 39),
                              "WONDER 4": (40, 48), "WONDER 5": (49, 51), "WONDER 6": (52, 53), "THE ANSWER": (54, 56), "CLIFFHANGER": (57, 60)},
}
CHIPS = {"thiruvannamalai-part1": {"WONDER 1": ("மரபுக் கதை", "#c9822b"), "WONDER 2": ("மரபுக் கதை", "#c9822b"), "WONDER 3": ("கோயில் மரபு", "#c9822b"),
                                   "WONDER 4": ("வரலாற்றுப் பதிவு", "#2f8f5b"), "WONDER 5": ("கோயில் மரபு", "#c9822b")}}
HONESTY = "ஓவியம் – கலைஞரின் கற்பனை"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import palani_pools as PP          # palani-part1: explicit ordered pools (Flow index / Commons file), chips, insert table
except ImportError:
    PP = None
USE_POOLS = SLUG in (PP.POOLS if PP else {})
if SLUG == "murugan-thirukalyanam":
    import tk_pools as PP     # Pallavi voice + own pools (palani_pools constants below are set on tk_pools)
    PP.GAP_SAME, PP.GAP_CHAP, PP.SPLIT_AT, PP.SPLIT3_AT, PP.MAX_HOLD = 0.45, 0.45, 4.6, 9.5, 26
    USE_POOLS = True
if SLUG == "karthigai-deepam":
    import karthigai_pools as PP
    USE_POOLS = True
    CHIPS[SLUG] = PP.CHIPS
if SLUG == "thanjavur-big-temple":
    import thanjavur_pools as PP
    USE_POOLS = True
DEEPAM = SLUG == "deepam-row"       # one cleaned mural still per spoken line: flow\dr_NN.png = line NN (no chips, no pools)
if DEEPAM:
    CHIPS[SLUG] = {}
if USE_POOLS:
    CHIPS[SLUG] = getattr(PP, "CHIPS_BY_SLUG", {}).get(SLUG, PP.CHIPS)
    if SLUG == "murugan-thirukalyanam": CHIPS[SLUG] = PP.CHIPS
    CHAP_KEYS = PP.CHAP_KEYS
elif DEEPAM:
    CHAP_KEYS = ["தொடக்கம்"] + ["அங்கம் %d" % i for i in range(1, 7)]
else:
    CHAP_KEYS = ["HOOK", "WHERE", "WONDER 1", "WONDER 2", "WONDER 3", "WONDER 4", "WONDER 5", "WONDER 6", "THE ANSWER", "CLIFFHANGER"]


# ------------------------------------------------------------------ lines + chapters + audio
def lines_with_chapters():
    raw = open(os.path.join(PROJ, "NARRATION.md"), encoding="utf8").read().splitlines()
    i = next(k for k, l in enumerate(raw) if l.startswith("## "))
    out, chap = [], None
    for l in raw[i:]:
        l = l.strip().replace("\u201c", "").replace("\u201d", "").replace('"', "")
        if l.startswith("## "):
            chap = l[3:].strip()
        elif l and not l.startswith("#"):
            out.append((chap, l))
    return out


def chap_key(c):
    for k in sorted(CHAP_KEYS, key=len, reverse=True):
        if c.startswith(k):
            return k
    raise KeyError(c)


def read_wav(p):
    with wave.open(p) as w:
        n, ch = w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        assert w.getframerate() == SR, p
    return a.reshape(-1, ch).mean(1) if ch > 1 else a


def build_ledger_pallavi():
    """Pallavi (edge-tts) narration: <proj>/voice_pallavi/narration.wav + timing.json (start/dur per line, same order as NARRATION.md)."""
    vd = os.path.join(PROJ, "voice_pallavi")
    led = json.load(open(os.path.join(vd, "timing.json"), encoding="utf8"))
    L = lines_with_chapters()
    assert len(L) == len(led) and all(m["text"] == t for m, (_, t) in zip(led, L)), "timing.json and NARRATION.md differ - rerun tools/tk_pallavi_voice.py"
    a = read_wav(os.path.join(vd, "narration.wav"))
    cues = []
    for (chap, text), m in zip(L, led):
        k = chap_key(chap); t, dur = m["start"], m["dur"]
        ws = text.split()
        wt = np.array([len(w) + (4 if re.search(r"[.?!,:]$", w) else 0) for w in ws], float)
        edges = t + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * dur
        cues.append({"chapter": k, "text": text, "start_s": t, "end_s": t + dur,
                     "words": [{"text": w, "t0": float(edges[i]), "t1": float(edges[i + 1])} for i, w in enumerate(ws)]})
    return cues, np.concatenate([a, np.zeros(int(1.5 * SR), np.float32)]), len(a) / SR + 1.5


def build_ledger():
    if SLUG in ("murugan-thirukalyanam", "karthigai-deepam"):
        return build_ledger_pallavi()
    man = json.load(open(os.path.join(VT, "manifests", SLUG + ".json"), encoding="utf8"))
    L = lines_with_chapters()
    assert len(L) == len(man) and all(m["text"] == t for m, (_, t) in zip(man, L)), "manifest and NARRATION.md differ - rerun gen_part1_queue.py"
    cues, parts, t, prev = [], [], 0.0, None
    for (chap, text), m in zip(L, man):
        p = os.path.join(VT, os.environ.get("OMNI_CACHE", "omni_cache"), m["hash"] + ".wav")
        if not os.path.exists(p):
            raise SystemExit(f"STOP: line not voiced yet: {text[:40]}")
        a = read_wav(p)
        h = SR // 100
        rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
        idx = np.where(20 * np.log10(rms) > -45)[0]
        s0 = max(0, (idx[0] * h) - int(0.06 * SR)); s1 = min(len(a), (idx[-1] + 1) * h + int(0.10 * SR))
        a = a[s0:s1]
        k = chap_key(chap)
        gap = 0.5 if prev is None else (0.25 if prev == k else 0.75)    # longer breath at a chapter change
        if USE_POOLS and prev is not None:
            gap = PP.GAP_SAME if prev == k else PP.GAP_CHAP      # palani: natural storyteller pauses (cue wavs are silence-trimmed)
        parts.append(np.zeros(int(gap * SR), np.float32)); t += gap
        dur = len(a) / SR
        ws = text.split()
        wt = np.array([len(w) + (4 if re.search(r"[.?!,:]$", w) else 0) for w in ws], float)
        edges = t + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * dur
        cues.append({"chapter": k, "text": text, "start_s": t, "end_s": t + dur,
                     "words": [{"text": w, "t0": float(edges[i]), "t1": float(edges[i + 1])} for i, w in enumerate(ws)]})
        parts.append(a); t += dur; prev = k
    parts.append(np.zeros(int(1.5 * SR), np.float32)); t += 1.5
    return cues, np.concatenate(parts), t


def write_wav(path, a):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------ images
def load_images():
    if DEEPAM:
        out = {}
        for n in range(1, 67):
            f = os.path.join(PROJ, "flow", "dr_%02d.png" % n)
            if not os.path.exists(f):
                raise SystemExit("STOP: missing " + f)
            out[n] = f
        return out
    if USE_POOLS:
        return load_images_pools()
    seen, out = {}, []
    for f in sorted(glob.glob(os.path.join(PROJ, "Flow", "*.jpg")), key=lambda f: (int(os.path.basename(f).split("_")[0]), os.path.basename(f))):
        md = hashlib.md5(open(f, "rb").read()).hexdigest()
        if md in seen:
            print("duplicate image skipped:", os.path.basename(f), "= same as", os.path.basename(seen[md]), flush=True)
            continue
        seen[md] = f
        out.append((int(os.path.basename(f).split("_")[0]), f))
    return out


def load_images_pools():
    """Palani: Flow files are Flow-named, so they are keyed by alphabetical index; Commons photos by file name."""
    seen, out = {}, {}
    fl = sorted(glob.glob(os.path.join(PROJ, "Flow", "*.jpg")))
    for i, f in enumerate(fl):
        md = hashlib.md5(open(f, "rb").read()).hexdigest()
        if md in seen:
            raise SystemExit(f"STOP: duplicate Flow image {os.path.basename(f)} = {os.path.basename(seen[md])}")
        seen[md] = f; out[i] = f
        out[os.path.basename(f)[-12:-4]] = f      # stable key: the 8-hex hash ending the Flow file name
        _m = re.search(r"_([0-9a-f]{8})(?:_2K)?\.jpg$", os.path.basename(f))
        if _m: out[_m.group(1)] = f
    for f in glob.glob(os.path.join(PROJ, "commons", "**", "*.jpg"), recursive=True):
        md = hashlib.md5(open(f, "rb").read()).hexdigest()
        if md in seen:
            raise SystemExit(f"STOP: duplicate Commons image {f}")
        seen[md] = f; out[os.path.basename(f)[:6]] = f
    return out


def plan_shots_pools(cues, total, imgs, ins):
    """Ordered pools per chapter. Insert windows are cut points (a picture never straddles an insert); each chapter's visible time
    is shared over its pictures; a picture is never used twice anywhere in the film."""
    chap_t = {}
    for c in cues:
        a, b = chap_t.get(c["chapter"], (c["start_s"], c["end_s"]))
        chap_t[c["chapter"]] = (min(a, c["start_s"]), max(b, c["end_s"]))
    keys = list(chap_t)
    bounds = {k: (0.0 if i == 0 else chap_t[k][0] - 0.35, total if i == len(keys) - 1 else chap_t[keys[i + 1]][0] - 0.35) for i, k in enumerate(keys)}
    used, shots = {}, []
    for k in keys:
        pool = PP.POOLS[SLUG][k]
        for n in pool:
            if n not in imgs:
                raise SystemExit(f"STOP: {k}: image {n!r} not found")
            if n in used:
                raise SystemExit(f"STOP: picture {n!r} used twice ({used[n]} and {k})")
            used[n] = k
        a, b = bounds[k]
        segs = minus(a, b, ins)
        if not segs:
            raise SystemExit(f"STOP: {k} fully covered by inserts")
        tot = sum(y - x for x, y in segs)
        # share the pictures over the segments by their length (each segment with >0.2 s gets at least 1 when possible)
        cnt = [max(1 if y - x > 1.5 else 0, int(round(len(pool) * (y - x) / tot))) for x, y in segs]
        while sum(cnt) > len(pool):
            cnt[cnt.index(max(cnt))] -= 1
        while sum(cnt) < len(pool):
            cnt[max(range(len(segs)), key=lambda i: (segs[i][1] - segs[i][0]) / (cnt[i] + 1))] += 1
        pi = 0
        for (x, y), c in zip(segs, cnt):
            if c == 0:
                continue
            per = (y - x) / c
            for j in range(c):
                p = imgs[pool[pi]]; pi += 1
                s0, s1 = x + j * per, x + (j + 1) * per
                nparts = 1 if s1 - s0 <= getattr(PP, 'SPLIT_AT', 6.0) else (2 if s1 - s0 <= getattr(PP, 'SPLIT3_AT', 9.5) else 3)
                for q in range(nparts):
                    shots.append([s0 + (s1 - s0) * q / nparts, s0 + (s1 - s0) * (q + 1) / nparts, k, p, q])
                if s1 - s0 > getattr(PP, 'MAX_HOLD', 14):
                    raise SystemExit(f"STOP: {k}: picture {pool[pi - 1]!r} would be held {s1 - s0:.0f} s - add pictures")
    return shots


FOCI = [(0.5, 0.5), (0.30, 0.45), (0.70, 0.45)]


def plan_shots_deepam(cues, total, imgs):
    """Cue i shows picture dr_(i+1). A picture held longer than ~4.6 s is cut into 2-3 crops of the same picture (wide, then closer)."""
    assert len(cues) == len(imgs), (len(cues), len(imgs))
    edges = [0.0] + [(cues[i - 1]["end_s"] + cues[i]["start_s"]) / 2 for i in range(1, len(cues))] + [total]
    shots = []
    for i, c in enumerate(cues):
        x, y = edges[i], edges[i + 1]
        nparts = 1 if y - x <= 4.6 else (2 if y - x <= 9.5 else 3)
        for q in range(nparts):
            shots.append([x + (y - x) * q / nparts, x + (y - x) * (q + 1) / nparts, c["chapter"], imgs[i + 1], q])
    return shots


def plan_shots(cues, total, imgs):
    """Hard-cut shots [t0, t1, chapter, image path, crop_index]. Each chapter's duration is shared out over its images in order."""
    ranges = POOL_RANGES[SLUG]
    chap_t = {}
    for c in cues:
        a, b = chap_t.get(c["chapter"], (c["start_s"], c["end_s"]))
        chap_t[c["chapter"]] = (min(a, c["start_s"]), max(b, c["end_s"]))
    keys = list(chap_t)
    bounds = {k: (0.0 if i == 0 else chap_t[k][0] - 0.35, total if i == len(keys) - 1 else chap_t[keys[i + 1]][0] - 0.35) for i, k in enumerate(keys)}
    shots = []
    for k in keys:
        lo, hi = ranges[k]
        pool = [p for n, p in imgs if lo <= n <= hi]
        if not pool:
            raise SystemExit(f"STOP: no images for {k} (numbers {lo}-{hi})")
        a, b = bounds[k]
        per = (b - a) / len(pool)
        for i, p in enumerate(pool):
            x, y = a + i * per, a + (i + 1) * per
            nparts = max(1, round((y - x) / 6.0))
            for j in range(nparts):
                shots.append([x + (y - x) * j / nparts, x + (y - x) * (j + 1) / nparts, k, p, j])
    return shots


# ------------------------------------------------------------------ drawing
def tfont(sz):
    return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def text_box(txt, size, fill=(255, 255, 255), box=(10, 10, 12, 205), pad=(26, 12), radius=14):
    f = tfont(size)
    l, t, r, b = ImageDraw.Draw(Image.new("RGBA", (4, 4))).textbbox((0, 0), txt, font=f)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2 + 6
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=box)
    d.text((pad[0] - l, pad[1] - t), txt, font=f, fill=fill)
    return np.array(im)


_cap = {}


def caption(txt):
    if txt not in _cap:
        _cap[txt] = text_box(txt, 46)
    return _cap[txt]


def blend(frame, rgba, x, y):
    h, w = rgba.shape[:2]
    x, y = int(x), int(y)
    if x < 0 or y < 0 or x + w > frame.shape[1] or y + h > frame.shape[0]:
        return
    a = rgba[:, :, 3:4].astype(np.float32) / 255.0
    reg = frame[y:y + h, x:x + w].astype(np.float32)
    frame[y:y + h, x:x + w] = (reg * (1 - a) + rgba[:, :, [2, 1, 0]].astype(np.float32) * a).astype(np.uint8)


VIG = None


def prep_canvas(path):
    global VIG
    cw, ch = 2112, 1188
    im = Image.open(path).convert("RGB")
    if USE_POOLS and SLUG != "thanjavur-big-temple" and os.sep + "Flow" + os.sep in path:
        # Flow stamps a small grey 4-point sparkle at ~(0.93 W, 0.875 H): paint it out before the image is zoomed
        g = np.array(im)
        h0, w0 = g.shape[:2]
        mask = np.zeros((h0, w0), np.uint8)
        cv2.circle(mask, (int(0.9295 * w0), int(0.8745 * h0)), int(0.024 * w0), 255, -1)
        im = Image.fromarray(cv2.inpaint(g, mask, 5, cv2.INPAINT_TELEA))
    sc = max(cw / im.width, ch / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x0, y0 = (im.width - cw) // 2, (im.height - ch) // 2
    a = np.asarray(im.crop((x0, y0, x0 + cw, y0 + ch))).astype(np.float32)
    a = (a - 128) * 1.05 + 128
    if VIG is None:
        yy, xx = np.mgrid[0:ch, 0:cw]
        r = np.sqrt(((xx - cw / 2) / (cw / 2)) ** 2 + ((yy - ch / 2) / (ch / 2)) ** 2)
        VIG = (1 - 0.20 * np.clip(r - 0.35, 0, 1) ** 1.5).astype(np.float32)[:, :, None]
    return np.clip(a * VIG, 0, 255).astype(np.uint8)[:, :, ::-1].copy()


def zoom_frame(can, p, crop, idx):
    """Crop 0 = wide, slow push in/out; crop 1/2 = closer on a different focal point (hard-cut feel)."""
    if crop == 0:
        s0, s1 = (1.0, 1.08) if idx % 2 == 0 else (1.08, 1.0)
    else:
        s0, s1 = (1.30, 1.40) if crop % 2 == 1 else (1.42, 1.32)
    s = s0 + (s1 - s0) * p
    fx, fy = FOCI[crop % 3]
    cx = 1056 + (fx - 0.5) * 2112 * (1 - 1 / s)
    cy = 594 + (fy - 0.5) * 1188 * (1 - 1 / s)
    k = (W / 2112.0) * s
    M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
    return cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_LINEAR)


# ---- karthigai-deepam: animated look = depth parallax + drifting embers / stars on top of the slow push ----
ANIM = SLUG == "karthigai-deepam"
EMBER_CH = {"HOOK", "INTRO", "SANGAM", "PILLAR", "REVEAL", "MURUGAN", "FESTIVAL", "CLOSE", "LINGO", "BEYOND"}
_PART = {}


def _particles(key, n, warm):
    if key not in _PART:
        r = np.random.default_rng(abs(hash(key)) % (2 ** 32))
        _PART[key] = dict(x=r.uniform(0, W, n), y=r.uniform(0, H, n), v=r.uniform(18, 70, n), sw=r.uniform(8, 40, n), ph=r.uniform(0, 6.28, n),
                          sz=r.uniform(1.2, 3.6, n), tw=r.uniform(0.6, 2.2, n))
    return _PART[key]


def anim_frame(can, dep, p, crop, idx, t, chap):
    fr = zoom_frame(can, p, crop, idx)
    if dep is not None:
        d = zoom_frame(dep, p, crop, idx)[:, :, 0].astype(np.float32) / 255.0
        amp = 16.0 * (p - 0.5) * (1 if idx % 2 == 0 else -1)
        gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        fr = cv2.remap(fr, gx + amp * (d - 0.45), gy + 0.35 * amp * (d - 0.45), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    warm = chap in EMBER_CH
    P = _particles(chap, 70 if warm else 60, warm)
    ov = np.zeros((H, W, 3), np.float32)
    for i in range(len(P["x"])):
        if warm:
            y = (P["y"][i] - P["v"][i] * t) % H
            x = P["x"][i] + P["sw"][i] * np.sin(t * 0.9 + P["ph"][i])
            a = 0.55 + 0.45 * np.sin(t * 3 * P["tw"][i] + P["ph"][i])
            col = (40, 150, 255)       # BGR warm gold
        else:
            y = P["y"][i]; x = (P["x"][i] + P["v"][i] * 0.25 * t) % W
            a = 0.35 + 0.65 * abs(np.sin(t * P["tw"][i] + P["ph"][i]))
            col = (255, 235, 215)      # cool star
        cv2.circle(ov, (int(x) % W, int(y) % H), max(1, int(P["sz"][i])), tuple(c * a for c in col), -1, cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), 1.6)
    return np.clip(fr.astype(np.float32) + ov * 1.1, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ captions
def phrases(cues):
    out = []
    for c in cues:
        cur, chars = [], 0
        ws = c["words"]
        for k, w in enumerate(ws):
            cur.append(w); chars += len(w["text"]) + 1
            if k == len(ws) - 1 or chars > 44 or (re.search(r"[.?!…,:]$", w["text"]) and chars > 20):
                out.append({"t0": cur[0]["t0"], "t1": cur[-1]["t1"], "text": " ".join(x["text"] for x in cur)})
                cur, chars = [], 0
    for a, b in zip(out, out[1:]):
        if 0 < b["t0"] - a["t1"] < 0.5:
            a["t1"] = b["t0"]
    return out


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


# ------------------------------------------------------------------ main
def ass_t(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def bgr(hexc, a="00"):
    r, g, b = hexc[1:3], hexc[3:5], hexc[5:7]
    return f"&H{a}{b}{g}{r}".upper()


def load_inserts():
    """HyperFrames inserts + 3D map shots (tools/ascension_inserts.py -> <project>/inserts/plan.json): [{id, kind, t0, t1, file}]."""
    f = os.path.join(PROJ, "inserts", "plan.json")
    if "--no-inserts" in sys.argv or not os.path.exists(f):
        return []
    return json.load(open(f, encoding="utf8"))


def minus(a, b, wins):
    """[(a, b)] minus the insert windows (the honesty label and tradition chips are not shown over a graphic or a map)."""
    segs = [(a, b)]
    for w in wins:
        nxt = []
        for x, y in segs:
            if w["t1"] <= x or w["t0"] >= y:
                nxt.append((x, y)); continue
            if w["t0"] > x:
                nxt.append((x, w["t0"]))
            if w["t1"] < y:
                nxt.append((w["t1"], y))
        segs = nxt
    return [(x, y) for x, y in segs if y - x > 0.2]


def write_ass(phr, shots, run_total, ins=()):
    """Captions + chips as ASS (libass shapes Tamil correctly; Pillow here has no Raqm). Fonts from fonts/."""
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,46,&H00FFFFFF,&H00FFFFFF,&HD00C0A0A,&HD00C0A0A,-1,0,0,0,100,100,0,0,3,14,0,2,60,60,52,1",
           "Style: Honest,Noto Sans Tamil,30,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,1,40,40,168,1"]
    if SLUG == "vimana-part2":      # cartoon look: italic serif subtitle, thin outline, no box; honesty label top-right
        hdr[-2] = "Style: Cap,Noto Serif Tamil,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,-1,0,0,100,100,0,0,1,4,1,2,60,60,78,1"
        hdr[-1] = "Style: Honest,Noto Sans Tamil,28,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,9,40,40,80,1"
    for i, (k, v) in enumerate(CHIPS[SLUG].items()):
        c = bgr(v[1], "14")
        hdr.append(f"Style: Chip{i},Noto Sans Tamil,34,&H00FFFFFF,&H00FFFFFF,{c},{c},-1,0,0,0,100,100,0,0,3,10,0,7,40,40,36,1")
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in phr:
        if p["t0"] < run_total:
            ev.append(f"Dialogue: 0,{ass_t(p['t0'] - 0.02)},{ass_t(min(run_total, p['t1'] + 0.05))},Cap,,0,0,0,,{p['text']}")
    if USE_POOLS:
        flow = []
        for s in shots:
            if os.sep + "Flow" + os.sep in s[3]:
                if flow and abs(flow[-1][1] - s[0]) < 0.02:
                    flow[-1][1] = s[1]
                else:
                    flow.append([s[0], s[1]])
        hon = [(a, b) for fa, fb in flow for a, b in minus(fa, min(fb, run_total), ins) if fa < run_total]
    else:
        hon = minus(0, run_total, ins)
    for x, y in hon:
        ev.append(f"Dialogue: 0,{ass_t(x)},{ass_t(y)},Honest,,0,0,0,,{HONESTY}")
    keys = list(CHIPS[SLUG])
    for i, k in enumerate(keys):
        ss = [s for s in shots if s[2] == k]
        if ss and ss[0][0] < run_total:
            for x, y in minus(ss[0][0], min(run_total, ss[-1][1]), ins):
                ev.append(f"Dialogue: 1,{ass_t(x)},{ass_t(y)},Chip{i},,0,0,0,,{CHIPS[SLUG][k][0]}")
    os.makedirs(os.path.join(WORK, "fonts"), exist_ok=True)
    import shutil
    shutil.copy(FONT, os.path.join(WORK, "fonts", "NotoSansTamil-Bold.ttf"))
    shutil.copy("fonts/NotoSerifTamil-Bold.ttf", os.path.join(WORK, "fonts", "NotoSerifTamil-Bold.ttf"))
    open(os.path.join(WORK, "subs.ass"), "w", encoding="utf-8-sig").write(chr(10).join(hdr + ev) + chr(10))


def lufs(p):
    e = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def main():
    cues, audio, total = build_ledger()
    narr = os.path.join(PROJ, "voice", "narration.wav")
    write_wav(narr, audio)
    imgs = load_images()
    ins = load_inserts()
    shots = plan_shots_deepam(cues, total, imgs) if DEEPAM else (plan_shots_pools(cues, total, imgs, ins) if USE_POOLS else plan_shots(cues, total, imgs))
    print(f"{len(ins)} inserts: " + ", ".join(f"{w['id']}@{w['t0']:.0f}s" for w in ins), flush=True)
    print(f"{len(cues)} cues, {total:.1f} s ({total / 60:.2f} min), {len(set(s[3] for s in shots))} distinct images used ({len(imgs)} available), {len(shots)} shots ({len(shots) / (total / 60):.1f}/min)", flush=True)
    json.dump([{"t0": round(s[0], 2), "t1": round(s[1], 2), "chapter": s[2], "image": os.path.basename(s[3]), "source": ("Flow" if os.sep + "Flow" + os.sep in s[3] else "Commons"), "crop": s[4]} for s in shots],
              open(os.path.join(WORK, "shot_plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    for k in dict.fromkeys(s[2] for s in shots):
        ss = [s for s in shots if s[2] == k]
        print(f"  {k:14s} {ss[0][0]:6.1f}-{ss[-1][1]:6.1f}s  {len(ss)} shots  {len(set(s[3] for s in ss))} images", flush=True)
    if PLAN:
        return
    phr = phrases(cues)
    with open(os.path.join(PROJ, SLUG + ".ta.srt"), "w", encoding="utf8") as f:
        for i, p in enumerate(phr, 1):
            f.write(f"{i}\n{srt_time(p['t0'])} --> {srt_time(p['t1'] + 0.05)}\n{p['text']}\n\n")
    write_ass(phr, shots, min(total, LIMIT) if LIMIT else total, ins)
    run_total = min(total, LIMIT) if LIMIT else total
    nfr = int(round(run_total * FPS))
    out = os.path.join(WORK, "video_only.mp4" if not LIMIT else "video_test.mp4")
    tmp = out + ".tmp.mp4"
    pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    si, can, pi, cur_img = -1, None, 0, None
    cur_w, cap, last = None, None, None
    for fi in range(nfr):
        t = fi / FPS
        while si + 1 < len(shots) and t >= shots[si + 1][0] - 1e-6:
            si += 1
        if si < 0:
            si = 0
        if shots[si][3] != cur_img:
            can = prep_canvas(shots[si][3]); cur_img = shots[si][3]
            dep = None
            if ANIM:
                try:
                    import depth as _dp
                    dm = _dp.depth_map(shots[si][3])
                    if dm is not None:
                        dep = cv2.resize((np.clip(dm, 0, 1) * 255).astype(np.uint8), (can.shape[1], can.shape[0]), interpolation=cv2.INTER_CUBIC)
                        dep = cv2.merge([dep, dep, dep])
                except Exception as e:
                    print("depth failed", e, flush=True)
        s0, s1, ck, _, crop = shots[si]
        _p = min(1, max(0, (t - s0) / max(0.1, s1 - s0)))
        fr = anim_frame(can, dep, _p, crop, si, t, ck) if ANIM else zoom_frame(can, _p, crop, si)
        w = next((x for x in ins if x["t0"] <= t < x["t1"]), None)
        if w is not cur_w:
            if cap is not None:
                cap.release()
            cap, last, cur_w = (cv2.VideoCapture(w["file"]) if w else None), None, w
        if w:
            ok, f2 = cap.read()
            if ok:
                last = f2 if f2.shape[1] == W else cv2.resize(f2, (W, H), interpolation=cv2.INTER_AREA)
            if last is not None:
                a = max(0.0, min(1.0, (t - w["t0"]) / 0.35, (w["t1"] - t) / 0.35))
                fr = last if a >= 1 else cv2.addWeighted(fr, 1 - a, last, a, 0)
        if SLUG == "vimana-part2":
            fr[:64] = 0; fr[-64:] = 0      # cinematic letterbox bars
        if t > run_total - 1.5:
            fr = (fr.astype(np.float32) * max(0, (run_total - t) / 1.5)).astype(np.uint8)
        pipe.stdin.write(fr.tobytes())
        if fi % 900 == 0:
            print(f"frame {fi}/{nfr} ({t:.0f}s of {run_total:.0f}s)", flush=True)
    pipe.stdin.close(); pipe.wait()
    assert pipe.returncode == 0
    os.replace(tmp, out)
    print("video_only done", out, flush=True)
    bed = "music/drone_G.wav"
    gain = lufs(narr) - 17.0 - lufs(bed)
    final = os.path.join(PROJ, SLUG + (".mp4" if not LIMIT else "_TEST.mp4"))
    ftmp = final + ".tmp.mp4"
    fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{run_total:.2f},afade=t=in:st=0:d=3,afade=t=out:st={max(0, run_total - 4):.2f}:d=4[bed];"
          f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", os.path.join(ROOT, bed), "-i", out, "-filter_complex", fc,
                        "-vf", "ass=subs.ass:fontsdir=fonts", "-map", "2:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-t", f"{run_total:.2f}", ftmp],
                       capture_output=True, text=True, cwd=WORK)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    os.replace(ftmp, final)
    print("FINAL", final, flush=True)


if __name__ == "__main__":
    main()
