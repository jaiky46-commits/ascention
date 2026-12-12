r"""Kakabhushundi, the crow sage (Ascension long documentary, slug "kakabhushundi-crow-sage") -- brief builder (slot based).

Clone of tools/pp_build.py.  Cue c000 is a real cue (video starts at c000).  25 Flow stills + Commons photos + 10 HyperFrames inserts.
"""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from PIL import Image, ImageFilter  # noqa: E402

import kb_voice as V  # noqa: E402  (sets PATH to the winget ffmpeg; chdir ROOT)
from pipeline import ledger, tts, visuals  # noqa: E402

SLUG = "kakabhushundi-crow-sage"
PROJ_IN = "output/Ascention/kakabhushundi-crow-sage"   # source pictures (photos / flow / hf) are always read from the original project
PROJ = f"output/Ascention/{SLUG}"
REF = f"output/{SLUG}"          # junction -> PROJ, the path used inside the brief
WORK = f"work/{SLUG}"
OVERLAY_DIR = "work/kakabhushundi-crow-sage/overlays"  # shared, so slot cache keys match the original build
BUMPER = "assets/brand/ascension_bumper.mp4"
INTRO_MIN_S = 120.0
CONFIG = json.load(open("config_doc.json", encoding="utf-8"))
FPS = CONFIG["video"]["fps"]
W, H = CONFIG["video"]["width"], CONFIG["video"]["height"]
VOICE, RATE, PITCH, STYLE = V.VOICE, V.RATE, V.PITCH, V.STYLE
CHIP_TA = "புராணக் காட்சி - கலைஞரின் கற்பனை, புகைப்படம் அல்ல"
IMAG_TA = "கலைநயக் கற்பனை - உண்மையான சந்நிதி அல்ல"
ILLUS_TA = "விளக்கப் படம்"
IMAG_FLOW = {4, 5, 6, 11, 23}
CRED = {int(re.search(r"kb_p(\d+)", c["file"]).group(1)): c for c in json.load(open(f"{PROJ_IN}/photos/CREDITS.json", encoding="utf-8"))}

# photo -> (mode, pre-crop rect or None, honest caption (Tamil), generic?)   mode: "crop" (16:9 rect) | "fit" (blurred-background fit)
PHOTO = {
    1: ("crop", None, "வீட்டுக் காகம் (ஊட்டி) - இனத்தைக் காட்டும் உண்மைப் புகைப்படம்", True),
    2: ("crop", None, "தென்னை ஓலையில் வீட்டுக் காகம் - இனத்தைக் காட்டும் புகைப்படம்", True),
    3: ("fit", None, "மாலை வானில் ஓட்டுக் கூரைமேல் காகம் - இனத்தைக் காட்டும் புகைப்படம்", True),
    5: ("fit", None, "பெரிய ஆலமரம், கொல்கத்தா - ஆலமரத்தைக் காட்டும் புகைப்படம்", True),
    6: ("crop", (0, 0, 1733, 1733), "விழுதுகளுடன் ஆலமரம் - ஆலமரத்தைக் காட்டும் புகைப்படம்", True),
    8: ("crop", None, "நந்தா தேவி சிகரம், உத்தராகண்ட் - இமயத்தைக் காட்டும் புகைப்படம்", True),
    9: ("crop", None, "இமயச் சிகரத்தில் சூரிய உதயம் - இமயத்தைக் காட்டும் புகைப்படம்", True),
    13: ("crop", None, "அயோத்தி சரயு நதிக்கரை, இரவு விளக்குகள் - அலங்காரப் படம்", True),
    12: ("crop", (0, 0, 2600, 1330), "அயோத்தி சரயு நதிக்கரை, ராம் கீ பைடி - புகைப்படம்", False),
    14: ("fit", None, "அயோத்தி சரயு நதி, குப்தர் படித்துறை - புகைப்படம்", True),
    15: ("crop", None, "ராமர், சீதை, லட்சுமணர், அனுமன் - தங்க நிறப் புடைப்புச் சிற்பம்", True),
    16: ("crop", None, "ராமர், சீதை, லட்சுமணர் - அஹோபிலம் கற்சிற்பம்", True),
    17: ("fit", (300, 0, 2300, 1500), "கருடன் சிலை, கேரளா ராமர் கோயில் - கருடனைக் காட்டும் புகைப்படம்", True),
    18: ("crop", (0, 0, 2600, 1450), "சிவலிங்கங்கள், தஞ்சாவூர் - சிவலிங்கத்தைக் காட்டும் புகைப்படம்", True),
    19: ("fit", None, "வசிஷ்டர் சிலை, குவாஹாட்டி - இக்கதையின் இடம் அல்ல", True),
    20: ("crop", None, "தமிழ் பனையோலைச் சுவடிகள் - சுவடி எப்படி இருக்கும் என்பதைக் காட்ட மட்டும்", True),
    21: ("fit", None, "காகபுஜண்டர் திருவுருவம் - இடம் குறிப்பிடப்படவில்லை", False),
    22: ("crop", None, "திருவண்ணாமலை அண்ணாமலையார் கோயில் - சமாதி இடம் அல்ல", True),
    24: ("crop", None, "அருணாசல மலை, திருவண்ணாமலை - புகைப்படம்", False),
    25: ("crop", None, "ஆதியோகி சிவன், கோயம்புத்தூர் - சிவனை நினைவூட்டும் படம்", True),
    26: ("crop", None, "காவிரிக் கரையில் மாலை வானம், ஸ்ரீரங்கம் - அலங்காரப் படம்", True),
    27: ("fit", None, "அகல் விளக்கு - அலங்காரப் படம்", True),
    29: ("crop", None, "அருங்காட்சியகத்தில் ஓலைச்சுவடிகளும் எழுத்தாணிகளும் - படம்", True),
}
ZMAX = {3: 0.03, 5: 0.03, 14: 0.03, 19: 0.03, 21: 0.03, 27: 0.03}

# (slot, first cue, last cue, source)   source: psNN (Flow) | pNN (photo) | hf:<name> (HyperFrames insert)
SLOTS = [
    (1, 0, 1, "ps02"), (2, 2, 3, "ps01"), (3, 4, 4, "hf:hf_questions"), (4, 5, 6, "ps03"),
    (5, 7, 7, "p12"), (6, 8, 9, "ps04"), (7, 10, 11, "ps05"), (8, 12, 13, "ps06"), (9, 14, 15, "ps07"), (10, 16, 17, "p18"), (11, 18, 20, "ps08"),
    (12, 21, 21, "ps09"), (13, 22, 23, "hf:hf_two_paths"), (14, 24, 24, "ps10"), (15, 25, 27, "hf:hf_curse_chain"), (16, 28, 28, "ps11"),
    (17, 29, 32, "ps12"), (18, 33, 34, "ps13"), (19, 35, 35, "ps14"), (20, 36, 37, "hf:hf_rama_mouth"), (21, 38, 39, "ps15"), (22, 40, 41, "p16"),
    (23, 42, 43, "ps16"), (24, 44, 45, "hf:hf_garuda_chain"), (25, 46, 47, "ps17"), (26, 48, 49, "p17"), (58, 50, 51, "p13"),
    (27, 52, 55, "p19"), (28, 56, 57, "ps18"), (29, 58, 60, "ps19"), (30, 61, 61, "ps20"), (31, 62, 62, "hf:hf_breath_chain"), (32, 63, 65, "p09"), (33, 66, 68, "ps21"),
    (34, 69, 71, "ps24"), (35, 72, 74, "p08"), (36, 75, 76, "p26"), (37, 77, 78, "ps23"), (38, 79, 80, "p21"), (39, 81, 81, "p20"), (40, 82, 83, "ps22"), (59, 84, 85, "p27"),
    (41, 86, 88, "p22"), (42, 89, 90, "hf:hf_places"), (43, 91, 92, "p24"), (45, 93, 93, "hf:hf_tradition"), (46, 94, 96, "p29"),
    (47, 97, 98, "p02"), (48, 99, 101, "p01"), (49, 102, 103, "p03"), (50, 104, 105, "p25"), (51, 106, 108, "p15"), (52, 109, 110, "p05"),
    (53, 111, 112, "hf:hf_lessons"), (54, 113, 114, "p06"), (55, 115, 115, "ps25"), (56, 116, 118, "hf:hf_closing"), (57, 119, 119, "p14"),
]

SLOTS = [(i + 1, a, b, c) for i, (_, a, b, c) in enumerate(SLOTS)]


def log(*a):
    print(*a, flush=True)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(cmd[:6])} ... failed\n{r.stderr[-2500:]}")
    return r


def probe(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout.strip().split("\n")[0])


def nb_frames(path):
    return int(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                    "stream=nb_read_frames", "-of", "csv=p=0", path]).stdout.strip().split("\n")[0].split(",")[0])


def sha1_file(path):
    import hashlib
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def kind_of(src):
    return "hf" if src.startswith("hf:") else ("flow" if src.startswith("ps") else "photo")


def source_path(src):
    if src.startswith("hf:"):
        return f"{PROJ_IN}/hf/{src[3:]}.mp4"
    if src.startswith("ps"):
        return f"{PROJ_IN}/flow/kb_{src[2:]}.jpg"
    return f"{PROJ_IN}/photos/kb_p{int(src[1:]):02d}.jpg"


def rect16(rect, size):
    """rect forced to exact 16:9 around its centre, kept inside the image."""
    if rect is None:
        rect = (0, 0, size[0], size[1])
    x0, y0, x1, y1 = rect
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if w / h > 16 / 9:
        w = h * 16 / 9
    else:
        h = w * 9 / 16
    x0, y0 = min(max(0, cx - w / 2), size[0] - w), min(max(0, cy - h / 2), size[1] - h)
    return (round(x0), round(y0), round(x0 + w), round(y0 + h))


def make_canvas(src, out_png):
    """The picture as the 1.2x Ken Burns canvas.  Flow / landscape photos: a 16:9 crop.  'fit' photos: sharp picture
    contained in the frame over a blurred, darkened copy of itself (never stretched)."""
    cw, ch = int(round(W * visuals.CANVAS_SCALE)), int(round(H * visuals.CANVAS_SCALE))
    im = Image.open(source_path(src)).convert("RGB")
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    if src.startswith("ps"):
        r = rect16(None, im.size)
        im.crop(r).resize((cw, ch), Image.LANCZOS).save(out_png)
        return r, "crop"
    mode, pre, _, _ = PHOTO[int(src[1:])]
    if pre:
        im = im.crop(pre)
    if mode == "crop":
        r = rect16(None, im.size)
        im.crop(r).resize((cw, ch), Image.LANCZOS).save(out_png)
        return ((pre[0] if pre else 0) + r[0], (pre[1] if pre else 0) + r[1], (pre[0] if pre else 0) + r[2], (pre[1] if pre else 0) + r[3]), "crop"
    # fit
    sc = max(cw / im.width, ch / im.height)
    bg = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    bx, by = (bg.width - cw) // 2, (bg.height - ch) // 2
    bg = bg.crop((bx, by, bx + cw, by + ch)).filter(ImageFilter.GaussianBlur(28))
    bg = Image.eval(bg, lambda v: int(v * 0.45))
    k = min(cw * 0.96 / im.width, ch * 0.94 / im.height)
    fg = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    bg.paste(fg, ((cw - fg.width) // 2, (ch - fg.height) // 2))
    bg.save(out_png)
    return (0, 0, im.width, im.height), "fit"


# ------------------------------------------------------------------ chips
def chip_overlay(tag, note):
    import hashlib
    key = hashlib.sha1(json.dumps([tag, note], ensure_ascii=False).encode("utf-8")).hexdigest()[:14]
    png = f"{OVERLAY_DIR}/{key}.png"
    if not os.path.exists(png):
        os.makedirs(os.path.dirname(png), exist_ok=True)
        visuals.make_overlay(png, CONFIG, [], None, tag, note=note)
    return png


def slot_chips(src):
    k = kind_of(src)
    if k == "hf":
        return None, None
    if k == "flow":
        return CHIP_TA, (IMAG_TA if int(src[2:]) in IMAG_FLOW else None)
    _, _, cap, generic = PHOTO[int(src[1:])]
    return (ILLUS_TA if generic else None), cap


# ------------------------------------------------------------------ still slot rendering
def fast_grade(look):
    """Same grade as visuals._grade_fn (LUT + vignette) in 8-bit integer maths: about 10x faster per frame."""
    import cv2
    import numpy as np
    x = np.arange(256, dtype=np.float32) / 255.0
    c = look.get("contrast", 0.08)
    base = x + c * (x - 0.5) * (1 - np.abs(2 * x - 1))
    warm = look.get("warmth", 0.04)
    luts = [np.clip((base - warm * 0.6 * x) * 255, 0, 255), np.clip((base + warm * 0.15 * x) * 255, 0, 255),
            np.clip((base + warm * x) * 255, 0, 255)]
    lut = np.stack(luts, axis=1).astype(np.uint8).reshape(256, 1, 3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / np.sqrt(2)
    vig = 1 - look.get("vignette", 0.22) * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.6
    vig8 = np.repeat(np.clip(vig * 255 + 0.5, 0, 255).astype(np.uint8)[:, :, None], 3, axis=2)
    return lambda fr: cv2.multiply(cv2.LUT(fr, lut), vig8, scale=1 / 255.0)


def open_part(path, n):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-threads", "3", "-pix_fmt", "yuv420p",
                             "-r", str(FPS), path], stdin=subprocess.PIPE)


# real-3D photo moves (tools/photo3d.py: MoGe-2 mesh + Blender camera), picked in HERO_3D_SHOTS.md: slot -> (move, direction)
HERO3D = {}


def frame_at(can, motion, nframes, i, pan, zmax):
    import cv2
    import numpy as np
    ch, cw = can.shape[:2]
    base = cw / visuals.CANVAS_SCALE
    span = min(zmax, CONFIG["render"].get("zoom_rate", 0.02) * nframes / FPS)
    t = i / max(1, nframes - 1)
    t = t * t * (3 - 2 * t)
    z = 1.0 + span * (1 - t) if motion == "zoom_out" else 1.0 + span * t
    k = W / (base / z)
    dx = pan * 45.0 * (2 * t - 1) * k
    m = np.float32([[k, 0, W / 2 - k * cw / 2 + dx], [0, k, H / 2 - k * ch / 2]])
    return cv2.warpAffine(can, m, (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)


def render_still_slot(canvas_png, motion, nframes, parts, prev, pan, zmax, hero=None):
    import cv2
    import numpy as np
    look = CONFIG["render"].get("look") or {}
    grade = fast_grade(look) if look else None
    fade_n = int(round(look.get("dissolve_s", 0) * FPS)) if (look and prev is not None) else 0
    can = cv2.imread(canvas_png, cv2.IMREAD_COLOR)
    assert sum(p[0] for p in parts) == nframes

    def load_ov(png):
        if not png:
            return None
        o = cv2.imread(png, cv2.IMREAD_UNCHANGED).astype(np.float32)
        a = o[:, :, 3:4] / 255.0
        ys, xs = np.nonzero(a[:, :, 0] > 0)
        if len(ys) == 0:
            return None
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        return o[y0:y1, x0:x1, :3], a[y0:y1, x0:x1], (y0, y1, x0, x1)
    f3_dir = plate = None
    if hero:
        import photo3d
        f3_dir = f"{WORK}/hero3d_{os.path.basename(parts[0][2])[:-4]}"
        m3 = nframes // 2 + 2  # render every 2nd frame in Blender, blend between neighbours (slow camera: invisible)
        if photo3d.render(os.path.abspath(canvas_png), os.path.abspath(f3_dir), m3, W, H, hero[0], direction=hero[1], base_w=can.shape[1] / visuals.CANVAS_SCALE):
            m0 = frame_at(can, "zoom_in", nframes, 0, 0, 0.0)  # plain cover-crop of the photo, blurred, shows only where the mesh does not reach
            plate = cv2.GaussianBlur(m0, (0, 0), 25).astype(np.float32)
        else:
            f3_dir = None  # 3D failed: fall back to the normal Ken Burns move
    pi, left = 0, parts[0][0]
    proc = open_part(parts[0][2], parts[0][0])
    ov = load_ov(parts[0][1])
    fr = None
    for i in range(nframes):
        if f3_dir:
            x = i * (m3 - 1) / max(1, nframes - 1)
            j, fx = min(int(x), m3 - 2), x - min(int(x), m3 - 2)
            f3 = cv2.imread(f"{f3_dir}/{j + 1:05d}.png", cv2.IMREAD_UNCHANGED).astype(np.float32)
            if fx > 1e-3:
                f3 = f3 * (1 - fx) + cv2.imread(f"{f3_dir}/{j + 2:05d}.png", cv2.IMREAD_UNCHANGED).astype(np.float32) * fx
            a3 = f3[:, :, 3:4] / 255.0
            fr = (f3[:, :, :3] * a3 + plate * (1 - a3)).astype(np.uint8)
        else:
            fr = frame_at(can, motion, nframes, i, pan, zmax)
        if grade is not None:
            fr = grade(fr)
        if prev is not None and i < fade_n:
            a = (i + 1) / (fade_n + 1)
            a = a * a * (3 - 2 * a)
            fr = cv2.addWeighted(fr, a, prev, 1 - a, 0)
        out = fr
        if ov is not None:
            y0, y1, x0, x1 = ov[2]
            out = fr.copy()
            out[y0:y1, x0:x1] = (fr[y0:y1, x0:x1].astype(np.float32) * (1 - ov[1]) + ov[0] * ov[1]).astype(np.uint8)
        proc.stdin.write(out.tobytes())
        left -= 1
        if left == 0:
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(f"ffmpeg failed for {parts[pi][2]}")
            pi += 1
            if pi < len(parts):
                left = parts[pi][0]
                proc = open_part(parts[pi][2], parts[pi][0])
                ov = load_ov(parts[pi][1])
    if f3_dir:
        shutil.rmtree(f3_dir, ignore_errors=True)
    return fr


def render_hf_slot(src_mp4, parts):
    """HyperFrames insert played 1.0x from its first frame, sliced per cue; the last frame holds if the slot outlasts the clip."""
    a = 0
    for n, _png, out in parts:
        flt = (f"[0:v]fps={FPS},scale={W}:{H},tpad=stop_mode=clone:stop_duration=40,trim=start_frame={a}:end_frame={a + n},"
               f"setpts=PTS-STARTPTS,format=yuv420p[v]")
        run(["ffmpeg", "-v", "error", "-y", "-i", src_mp4, "-filter_complex", flt, "-map", "[v]", "-frames:v", str(n), "-r", str(FPS), "-an",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-threads", "3", "-pix_fmt", "yuv420p", out])
        a += n


def last_frame(mp4, n_frames):
    import cv2
    png = f"{WORK}/lastframe_{os.path.basename(mp4)}.png"
    run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vf", f"select=eq(n\\,{max(0, n_frames - 1)})", "-frames:v", "1", png])
    return cv2.imread(png, cv2.IMREAD_COLOR)


def main():
    only = None
    if "--slots" in sys.argv:
        a, b = sys.argv[sys.argv.index("--slots") + 1].split("-")
        only = (int(a), int(b))
    cues = V.parse_script()
    assert cues[0]["id"] == "c000" and cues[-1]["id"] == "c119" and len(cues) == 120, (cues[0]["id"], cues[-1]["id"], len(cues))
    N = len(cues)
    for c in cues:
        assert V.tts_text(c["text"]) == c["text"], f"{c['id']}: respelt text; add ledger re-registration like ck_build"

    # slot table sanity
    assert SLOTS[0][1] == 0 and SLOTS[-1][2] == 119 and all(a[2] + 1 == b[1] for a, b in zip(SLOTS, SLOTS[1:])), "cue ranges are not contiguous"
    srcs = [s[3] for s in SLOTS]
    assert len(set(srcs)) == len(srcs), "a picture is used twice"
    assert {f"ps{n:02d}" for n in range(1, 26)} <= set(srcs), "a Flow still is missing"
    assert sum(1 for s in srcs if s.startswith("hf:")) == 10

    # audio (as pipeline.render pads it) -> cumulative clock
    L = ledger.Ledger(f"{WORK}/tts_index.json")
    audio = []
    for i, c in enumerate(cues):
        pause = 2.5 if i == N - 1 else (1.0 if cues[i + 1]["chapter"] != c["chapter"] else 0.25)
        c["pause_after"] = pause
        r = tts.synth_cue(c["id"], c["text"], VOICE, RATE, PITCH, f"{WORK}/tts", L, STYLE)
        assert os.path.abspath(r["path"]).replace("\\", "/").find("/work/kakabhushundi-crow-sage/tts/") >= 0, f"{c['id']}: not the approved recording"
        padded = r["path"][:-4] + f".pad{int(pause * 1000)}.mp3"
        if not os.path.exists(padded) or os.path.getmtime(padded) < os.path.getmtime(r["path"]):
            run(["ffmpeg", "-y", "-i", r["path"], "-af", f"apad=pad_dur={pause}", "-b:a", "96k", padded])
        want = probe(r["path"]) + pause
        if abs(probe(padded) - want) > 0.06:
            run(["ffmpeg", "-y", "-i", r["path"], "-af", f"apad=pad_dur={pause}", "-b:a", "96k", padded])
        audio.append({**r, "path": padded, "duration_s": probe(padded)})
    starts, ends, t = [], [], 0.0
    for a in audio:
        starts.append(t)
        t += a["duration_s"]
        ends.append(t)
    total_s = ends[-1]
    cfr = [(round(starts[i] * FPS), round(ends[i] * FPS)) for i in range(N)]
    idx = {c["id"]: i for i, c in enumerate(cues)}
    log(f"narration {total_s:.2f}s ({total_s / 60:.2f} min) from c000")

    intro_i = next(i for i in range(N - 1) if cues[i + 1]["chapter"] != cues[i]["chapter"] and ends[i] >= INTRO_MIN_S)
    intro_dur = probe(BUMPER)
    assert any(idx[f"c{s[2]:03d}"] == intro_i for s in SLOTS), "a slot straddles the channel intro"
    log(f"channel intro after {cues[intro_i]['id']} at {ends[intro_i]:.2f}s")

    rows = []
    for sid, c0, c1, src in SLOTS:
        i0, i1 = idx[f"c{c0:03d}"], idx[f"c{c1:03d}"]
        row = {"slot": sid, "i0": i0, "i1": i1, "src": src, "kind": kind_of(src), "f0": cfr[i0][0], "f1": cfr[i1][1]}
        row["dur_s"] = (row["f1"] - row["f0"]) / FPS
        row["s"] = row["f0"] / FPS
        row["file"] = source_path(src)
        rows.append(row)
    assert rows[0]["f0"] == 0 and rows[-1]["f1"] == cfr[-1][1]
    for r in rows:
        r["tag"], r["note"] = slot_chips(r["src"])

    write_slot_table(rows, cues)
    out_cues_base = [{"id": c["id"], "text": c["text"], "pause_after": c["pause_after"]} for c in cues]
    if "--brief-only" in sys.argv:
        write_brief(cues, rows, intro_i, ends, starts, total_s, intro_dur, final=False)
        log("brief (preliminary, no pieces) + SLOT_TABLE.md written")
        return

    hf_missing = [r["src"] for r in rows if r["kind"] == "hf" and not os.path.exists(r["file"])]
    assert not hf_missing, f"HyperFrames inserts not rendered yet: {hf_missing}"

    os.makedirs(f"{WORK}/slots", exist_ok=True)
    for r in rows:
        if r["kind"] == "hf":
            r["got"] = nb_frames(r["file"])
            r["need"] = r["f1"] - r["f0"]
            continue
        canvas = f"{WORK}/slots/s{r['slot']:02d}.canvas.png"
        r["canvas"] = canvas
        stale = (not os.path.exists(canvas) or os.path.getmtime(canvas) < os.path.getmtime(r["file"])
                 or os.path.getmtime(canvas) < os.path.getmtime(__file__))
        if stale or "--table" in sys.argv:
            r["rect"], r["mode"] = make_canvas(r["src"], canvas)
        else:
            r["rect"], r["mode"] = None, None
        r["chash"] = sha1_file(canvas)
    assert len({r["chash"] for r in rows if r["kind"] != "hf"}) == len([r for r in rows if r["kind"] != "hf"]), "two slots have identical canvases"
    for r in rows:
        if r["kind"] == "hf":
            log(f"  HF slot {r['slot']} {r['src']}: clip {r['got']} frames, slot {r['need']} frames ({r['got'] - r['need']:+d})")
            assert r["got"] >= r["need"] - 6, f"{r['src']}: clip is shorter than its slot by more than 0.2 s; re-render the insert"
    longest = max(rows, key=lambda r: r["dur_s"])
    shortest = min(rows, key=lambda r: r["dur_s"])
    log(f"{len(rows)} slots; longest slot {longest['slot']} = {longest['dur_s']:.1f}s, shortest {shortest['slot']} = {shortest['dur_s']:.1f}s")

    if "--table" in sys.argv:
        for part, chunk in enumerate((rows[:32], rows[32:])):
            sh = Image.new("RGB", (480 * 8, 270 * 4))
            for k, r in enumerate(chunk):
                if r["kind"] == "hf":
                    continue
                sh.paste(Image.open(r["canvas"]).convert("RGB").resize((480, 270)), ((k % 8) * 480, (k // 8) * 270))
            sh.save(f"{WORK}/contact_{part}.jpg", quality=85)
        return

    pieces = f"{PROJ}/slots/pieces"
    parts_dir = f"{WORK}/parts"
    os.makedirs(pieces, exist_ok=True)
    os.makedirs(parts_dir, exist_ok=True)
    flip = 0
    for r in rows:
        r["parts"] = [(ci, min(r["f1"], cfr[ci][1]) - max(r["f0"], cfr[ci][0])) for ci in range(r["i0"], r["i1"] + 1)]
        r["after_intro"] = (r["f0"] == cfr[intro_i][1])
        if r["kind"] != "hf":
            r["motion"] = "zoom_in" if flip % 2 == 0 else "zoom_out"
            r["pan"] = 1 if flip % 2 == 0 else -1
            flip += 1
            r["zmax"] = ZMAX.get(int(r["src"][1:]) if r["kind"] == "photo" else 0, CONFIG["render"].get("zoom_max", 0.07))

    def prev_frame_for(idx_):
        import cv2
        r = rows[idx_]
        if idx_ == 0 or r["after_intro"]:
            return None
        p = rows[idx_ - 1]
        look = CONFIG["render"].get("look") or {}
        if p["kind"] == "hf":
            return last_frame(p["file"], p["f1"] - p["f0"])
        if p["slot"] in HERO3D and os.path.exists(p["_parts"][-1][2]):
            return last_frame(p["_parts"][-1][2], p["_parts"][-1][0])  # the 3D move's real last frame (already graded)
        can = cv2.imread(p["canvas"], cv2.IMREAD_COLOR)
        fr = frame_at(can, p["motion"], p["f1"] - p["f0"], p["f1"] - p["f0"] - 1, p["pan"], p["zmax"])
        return visuals._grade_fn(W, H, look)(fr) if look else fr

    import hashlib
    for idx_, r in enumerate(rows):
        in_scope = only is None or only[0] <= r["slot"] <= only[1]
        parts = []
        for ci, n in r["parts"]:
            png = chip_overlay(r["tag"], r["note"]) if (r["tag"] or r["note"]) else None
            parts.append((n, png, f"{parts_dir}/s{r['slot']:02d}_{cues[ci]['id']}.mp4"))
        r["_parts"] = parts
        key = hashlib.sha1(json.dumps([r.get("chash"), r["f0"], r["f1"], [(p[0], p[1]) for p in parts], r.get("motion"), r.get("pan"), r.get("zmax"),
                                       r["after_intro"], CONFIG["render"], rows[idx_ - 1].get("chash") if idx_ else None,
                                       sha1_file(r["file"]) if r["kind"] == "hf" else None,
                                       sha1_file(rows[idx_ - 1]["file"]) if idx_ and rows[idx_ - 1]["kind"] == "hf" else None]
                                      + ([HERO3D[r["slot"]]] if r["slot"] in HERO3D else []) + (["prev3d"] if idx_ and rows[idx_ - 1]["slot"] in HERO3D else []),
                                      ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        keyf = f"{WORK}/slots/s{r['slot']:02d}.key"
        done = os.path.exists(keyf) and open(keyf).read() == key and all(os.path.exists(q[2]) for q in parts)
        if not in_scope:
            continue
        if done:
            log(f"slot {r['slot']:2d} cached")
            continue
        n_total = r["f1"] - r["f0"]
        log(f"slot {r['slot']:2d} {r['src']} {r['dur_s']:5.1f}s ({n_total} frames, {len(parts)} cue part(s))")
        if r["kind"] == "hf":
            render_hf_slot(r["file"], parts)
        else:
            render_still_slot(r["canvas"], r["motion"], n_total, parts, prev_frame_for(idx_), r["pan"], r["zmax"], HERO3D.get(r["slot"]))
        open(keyf, "w").write(key)
    if only is not None:
        log("slot range done")
        return

    for r in rows:
        for (ci, n), p in zip(r["parts"], r["_parts"]):
            out = f"{pieces}/{cues[ci]['id']}.mp4"
            shutil.copyfile(p[2], out)
            got = nb_frames(out)
            want = cfr[ci][1] - cfr[ci][0]
            if got != want:
                raise RuntimeError(f"{cues[ci]['id']}: piece has {got} frames, the cumulative clock wants {want}")
    write_brief(cues, rows, intro_i, ends, starts, total_s, intro_dur, final=True)
    log(f"narration {total_s / 60:.2f} min, with intro {(total_s + intro_dur) / 60:.2f} min; {len(rows)} slots; brief written")


def write_slot_table(rows, cues):
    lines = ["# SLOT TABLE - kakabhushundi-crow-sage (generated by tools/kb_build.py)", "",
             "One unique picture per slot. Times = narration clock (without the channel intro, inserted after the first chapter boundary at or after 2:00).", "",
             "| slot | cues | start | dur | source | on-screen chip / caption |", "|---|---|---|---|---|---|"]
    for r in rows:
        s = r["s"]
        c0, c1 = cues[r["i0"]]["id"], cues[r["i1"]]["id"]
        if r["kind"] == "hf":
            what, chip = f"HyperFrames `{r['src'][3:]}`", "(animated card)"
        elif r["kind"] == "flow":
            what, chip = f"Flow `kb_{r['src'][2:]}`", " / ".join(x for x in (r["tag"], r["note"]) if x)
        else:
            what, chip = f"photo `kb_p{int(r['src'][1:]):02d}` ({'GENERIC' if PHOTO[int(r['src'][1:])][3] else 'REAL'})", " / ".join(x for x in (r["tag"], r["note"]) if x)
        lines.append(f"| {r['slot']} | {c0}-{c1} | {int(s // 60)}:{s % 60:04.1f} | {r['dur_s']:.1f}s | {what} | {chip} |")
    n_f = sum(1 for r in rows if r["kind"] == "flow")
    n_p = sum(1 for r in rows if r["kind"] == "photo")
    n_h = sum(1 for r in rows if r["kind"] == "hf")
    lines += ["", f"Totals: {len(rows)} slots = {n_f} Flow + {n_p} photos + {n_h} HyperFrames.",
              "Portrait / odd-aspect photos (p03, p05, p14, p19, p21, p27) are shown blur-fitted, never stretched.",
              "Honesty: no Commons photo exists of Kakbhushundi Tal or the Thenponparappi temple; GENERIC photos only show the kind of place or object. Nothing connects this story to Tirupati."]
    open(f"{PROJ}/SLOT_TABLE.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")


def write_brief(cues, rows, intro_i, ends, starts, total_s, intro_dur, final):
    out_cues = []
    en_file = f"{PROJ}/en_lines.json"
    en = json.load(open(en_file, encoding="utf-8")) if os.path.exists(en_file) else {}
    for c in cues:
        piece = f"{PROJ}/slots/pieces/{c['id']}.mp4"
        v = {"kind": "clip", "src": f"{REF}/slots/pieces/{c['id']}.mp4", "darken": 0.0}
        if final and os.path.exists(piece):
            v["v"] = sha1_file(piece)[:10]
        oc = {"id": c["id"], "text": c["text"], "pause_after": c["pause_after"], "visual": v}
        if c["id"] in en:
            oc["en"] = en[c["id"]]
        out_cues.append(oc)
    credits = []
    used = sorted(int(r["src"][1:]) for r in rows if r["kind"] == "photo")
    for n in used:
        c = CRED[n]
        t = c["title"]
        credits.append(f"\"{t}\" by {c['author']}, {c['license']}, via Wikimedia Commons ({c['url']})")
    brief = {
        "slug": SLUG, "config": "config_doc.json",
        "title": "காகபுசுண்டி: காகத்தில் ஒரு முனிவர் | Kakabhushundi, the Crow Sage",
        "description": "", "start_bumper": False,
        "mid_intro": {"after_cue": cues[intro_i]["id"], "src": BUMPER},
        "music_credit": "Original tanpura-style drone made for this channel.",
        "source": "Wikipedia (Kakabhushundi, Kaagapujandar), Ramcharitmanas, Yoga Vasishtha, Tamil Siddhar tradition, as written in output/Ascention/kakabhushundi-crow-sage/NARRATION.md; tradition and unverified parts are labelled in the script.",
        "tags": ["Kakabhushundi", "Kakabhusundi", "Kagapujandar", "crow sage", "Siddhar", "ascension the sacred journey"],
        "photo_credits": credits,
        "image_policy": "25 Flow stills (watermark removed) + Commons photos + 10 HyperFrames inserts; one unique picture per slot",
        "thumbnail": {"image": "output/kakabhushundi-crow-sage/flow/kb_03.jpg", "text": "காகத்தில் ஒரு முனிவர்?!"},
        "cues": out_cues,
    }
    os.makedirs("briefs", exist_ok=True)
    json.dump(brief, open(f"briefs/{SLUG}.json.new", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace(f"briefs/{SLUG}.json.new", f"briefs/{SLUG}.json")
    chapters = []
    for i, c in enumerate(cues):
        if i == 0 or cues[i - 1]["chapter"] != c["chapter"]:
            st = starts[i] + (intro_dur if i > intro_i else 0.0)
            chapters.append({"title": c["chapter"], "cue": c["id"], "start_s": round(st, 2)})
    info = {"intro_after_cue": cues[intro_i]["id"], "intro_start_s": ends[intro_i], "intro_end_s": ends[intro_i] + intro_dur,
            "narration_s": total_s, "total_s": total_s + intro_dur, "chapters": chapters,
            "slots": [{"slot": r["slot"], "kind": r["kind"], "src": r["src"], "cues": f"{cues[r['i0']]['id']}-{cues[r['i1']]['id']}",
                       "start_s": round(r["s"], 2), "dur_s": round(r["dur_s"], 2), "tag": r.get("tag"), "note": r.get("note")} for r in rows]}
    json.dump(info, open(f"{PROJ}/_build_info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
