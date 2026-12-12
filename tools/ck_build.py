r"""Chakrapani Temple, Kumbakonam (Ascension long documentary, slug "chakrapani-kumbakonam") -- brief builder (slot based).

    .venv\Scripts\python tools\ck_build.py --table      resolve + check the 48-slot table only (no files written except the ledger entries)
    .venv\Scripts\python tools\ck_build.py --contact    also write a contact sheet of every slot's picture (work\chakrapani-kumbakonam\contact_*.jpg)
    .venv\Scripts\python tools\ck_build.py              render every slot, cut per-cue pieces, write briefs\chakrapani-kumbakonam.json + _build_info.json

Modelled on tools/tirupati_build.py (not edited).  Differences:
  * voice is DONE (voice\timing_ledger.json, recorded by tools/ck_voice.py with the TTS-only pronunciation map).  This builder never
    records anything: it reuses work\chakrapani\tts_index.json (copied to work\chakrapani-kumbakonam\tts_index.json) and re-registers
    each respelt cue under its ORIGINAL script text, so captions show the script wording while the approved audio is used.
  * REDUCED IMAGE SET (user's choice, SLOT_PLAN.md): 15 Flow stills + 11 Commons photos for 48 slots.  Every slot is a DISTINCT CROP;
    the same source picture comes back only as a clearly different crop (checked here: IoU of same-source crops, canvas hashes).
  * slots 1-5 are the layered opening clips (anim\sNN_ckNN.mp4), played 1.0x from t=0, sliced per cue, nothing added.
  * channel intro (mid_intro) after the first CHAPTER boundary at or after 2:00; no bumper at t=0.
"""
import difflib
import hashlib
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

from PIL import Image  # noqa: E402

import ck_voice as V  # noqa: E402  (sets PATH to the winget ffmpeg; chdir ROOT)
from pipeline import ledger, tts, visuals  # noqa: E402

SLUG = "chakrapani-kumbakonam"
PROJ = "output/Ascention/chakrapani-kumbakonam"
REF = "output/chakrapani-kumbakonam"          # junction -> PROJ, the path used inside the brief
WORK = f"work/{SLUG}"
BUMPER = "assets/brand/ascension_bumper.mp4"
INTRO_MIN_S = 120.0
CONFIG = json.load(open("config_doc.json", encoding="utf-8"))
FPS = CONFIG["video"]["fps"]
W, H = CONFIG["video"]["width"], CONFIG["video"]["height"]
VOICE, RATE, PITCH, STYLE = V.VOICE, V.RATE, V.PITCH, V.STYLE
CHIP = "Artist's reconstruction of a temple legend - not a photograph"
CHIP_TA = "புராணக் காட்சி - கலைஞரின் கற்பனை, புகைப்படம் அல்ல"
IDOL_NOTE = "Painted depiction, not the temple's actual idol"
CRED = json.load(open(f"{PROJ}/photos/CREDITS.json", encoding="utf-8"))

DEF = (0, 0, 2590, 1457)   # Flow stills are 2752x1536 with the sparkle mark bottom-right: the default 16:9 window leaves it out
# crop code -> rect in source pixels (forced to exact 16:9 around its centre below)
CROPS = {
    ("ck_07", "A"): DEF, ("ck_07", "B"): (0, 300, 1500, 1144), ("ck_07", "C"): (1000, 620, 1950, 1155), ("ck_07", "D"): (1110, 70, 1830, 475),
    ("ck_01", "A"): DEF, ("ck_02", "A"): DEF, ("ck_03", "A"): DEF, ("ck_04", "A"): DEF, ("ck_05", "A"): DEF,
    ("ck_06", "A"): DEF, ("ck_06", "B"): (550, 150, 1650, 769),
    ("ck_12", "A"): DEF, ("ck_12", "B"): (730, 0, 2030, 731), ("ck_12", "C"): (0, 700, 1300, 1431),
    ("ck_02", "B"): (0, 0, 1300, 731), ("ck_02", "C"): (1450, 400, 2590, 1041),
    ("ck_03", "B"): (1000, 700, 2150, 1347), ("ck_03", "C"): (1100, 0, 2400, 731),
    ("ck_04", "B"): (1400, 700, 2590, 1370),
    ("ck_01", "B"): (400, 0, 1700, 731),
    ("ck_05", "B"): (0, 0, 1500, 844), ("ck_05", "C"): (250, 350, 1050, 800), ("ck_05", "D"): (1000, 200, 2400, 988),
    ("ck_14", "A"): (1100, 0, 2000, 506), ("ck_14", "B"): (0, 300, 1700, 1256), ("ck_14", "C"): (1780, 930, 2590, 1385),
    ("ck_08", "A"): DEF, ("ck_08", "B"): (500, 0, 1800, 731), ("ck_08", "C"): (700, 760, 2000, 1491),
    ("ck_09", "A"): DEF, ("ck_09", "B"): (1500, 0, 2590, 613), ("ck_09", "C"): (950, 150, 1950, 712),
    ("ck_10", "A"): DEF, ("ck_11", "A"): DEF, ("ck_13", "A"): DEF, ("ck_15", "A"): DEF,
    # photos (source px; slot number is the photo key)
    ("p6", "A"): (0, 100, 3840, 2260), ("p6", "B"): (1330, 420, 2830, 1264),
    ("p15", "A"): None, ("p27", "A"): (0, 200, 3840, 2360), ("p33", "A"): (623, 0, 3421, 1574),
    ("p35", "A"): (0, 60, 3840, 2220), ("p38", "A"): (0, 216, 3840, 2376), ("p40", "A"): (0, 200, 2938, 1853),
    ("p41", "A"): (0, 380, 3840, 2540), ("p42", "A"): (0, 120, 2048, 1272), ("p43", "A"): (0, 100, 3840, 2260),
    ("p47", "A"): (0, 60, 2300, 1354),
}
PHOTO_NOTE = {
    6: "Chakrapani Temple, Kumbakonam - photograph",
    15: "The Kaveri at Kumbakonam - photograph",
    27: "Sarangapani Temple gopuram, Kumbakonam - not Chakrapani",
    33: "Temple tank, Kumbakonam - not Chakrapani",
    35: "Kumbeswarar Temple gopuram, Kumbakonam - photograph",
    38: "Sarangapani Temple hall, Kumbakonam - not Chakrapani",
    39: "Chakrapani Temple rajagopuram (detail) - photograph",
    40: "Ramaswamy Temple, Kumbakonam - photograph",
    41: "Street by Sarangapani Temple, Kumbakonam - photograph",
    42: "Masi Magam, Kumbakonam (2010) - not Chakrapani-specific",
    43: "Mahamaham tank, Kumbakonam - photograph",
    47: "Ramaswamy Temple festival, Kumbakonam - photograph",
}
SLOT_PHOTO = {6: 6, 15: 15, 27: 27, 33: 33, 35: 35, 38: 38, 39: 6, 40: 40, 41: 41, 42: 42, 43: 43, 47: 47}   # slot -> photo file number
ZMAX = {15: 0.03}                                                                                            # gentle zoom: the file is only 2295 px wide

# (slot, first cue, last cue, source key, crop)   source key: ck_NN (Flow) | pNN (photo) | anim
SLOTS = [
    (1, 0, 2, "ck_01", "A"), (2, 3, 4, "ck_02", "A"), (3, 5, 5, "ck_03", "A"), (4, 6, 6, "ck_04", "A"), (5, 7, 7, "ck_05", "A"),
    (6, 8, 9, "p6", "A"), (7, 10, 12, "ck_07", "A"), (8, 13, 16, "ck_06", "A"), (9, 17, 20, "ck_06", "B"), (10, 21, 25, "ck_12", "A"),
    (11, 26, 31, "ck_02", "B"), (12, 32, 36, "ck_15", "A"), (13, 37, 39, "ck_02", "C"), (14, 40, 42, "ck_03", "B"),
    (15, 43, 45, "p15", "A"), (16, 46, 51, "ck_04", "B"), (17, 52, 56, "ck_01", "B"), (18, 57, 60, "ck_14", "A"),
    (19, 61, 64, "ck_05", "B"), (20, 65, 68, "ck_05", "D"), (21, 69, 72, "ck_14", "B"), (22, 73, 75, "ck_05", "C"),
    (23, 76, 79, "ck_14", "C"), (24, 80, 82, "ck_07", "B"), (25, 83, 85, "ck_07", "C"), (26, 86, 88, "ck_07", "D"),
    (27, 89, 91, "p27", "A"), (28, 92, 96, "ck_12", "B"), (29, 97, 100, "ck_09", "C"), (30, 101, 103, "ck_09", "B"),
    (31, 104, 107, "ck_09", "A"), (32, 108, 110, "ck_10", "A"), (33, 111, 114, "p33", "A"), (34, 115, 118, "ck_08", "A"),
    (35, 119, 121, "p35", "A"), (36, 122, 124, "ck_08", "B"), (37, 125, 129, "ck_08", "C"), (38, 130, 132, "p38", "A"),
    (39, 133, 135, "p6", "B"), (40, 136, 138, "p40", "A"), (41, 139, 141, "p41", "A"), (42, 142, 144, "p42", "A"),
    (43, 145, 147, "p43", "A"), (44, 148, 150, "ck_03", "C"), (45, 151, 153, "ck_11", "A"), (46, 154, 158, "ck_12", "C"),
    (47, 159, 161, "p47", "A"), (48, 162, 165, "ck_13", "A"),
]
ANIM = {1: "s01_ck01", 2: "s02_ck02", 3: "s03_ck03", 4: "s04_ck04", 5: "s05_ck05"}
NO_CHIP = {"ck_10", "ck_13"}            # generic images of no real place / no legend (SLOT_PLAN: GEN slots 32, 48 need no chip)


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
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def source_path(key):
    if key.startswith("ck_"):
        return f"{PROJ}/flow/{key}.jpg"
    n = int(key[1:])
    hits = sorted(f for f in os.listdir(f"{PROJ}/photos") if f.startswith(f"ckp_{n}_"))
    assert len(hits) == 1, (key, hits)
    return f"{PROJ}/photos/{hits[0]}"


def rect_for(key, code, size):
    r = CROPS[(key, code)]
    if r is None:
        r = (0, 0, size[0], size[1])
    x0, y0, x1, y1 = r
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if w / h > 16 / 9:        # too wide: narrow it
        w = h * 16 / 9
    else:
        h = w * 9 / 16
    x0, y0 = min(max(0, cx - w / 2), size[0] - w), min(max(0, cy - h / 2), size[1] - h)
    return (round(x0), round(y0), round(x0 + w), round(y0 + h))


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def make_canvas(key, code, out_png):
    """The crop, forced to 16:9, resized to the 1.2x Ken Burns canvas (same size make_image_canvas makes)."""
    cw, ch = int(round(W * visuals.CANVAS_SCALE)), int(round(H * visuals.CANVAS_SCALE))
    im = Image.open(source_path(key)).convert("RGB")
    r = rect_for(key, code, im.size)
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    im.crop(r).resize((cw, ch), Image.LANCZOS).save(out_png)
    return r


# ------------------------------------------------------------------ ledger: reuse the approved audio under the script text
def display_words(orig, spoken, words):
    """Voice word timings re-labelled with the script's own tokens where the TTS text was respelt (digits, 'Subscribe'),
    so captions align and show the script wording."""
    ot, st = orig.split(), spoken.split()
    if len(st) != len(words):
        return None
    out = []
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(a=ot, b=st, autojunk=False).get_opcodes():
        if tag == "equal":
            out += [{**words[j]} for j in range(b0, b1)]
        else:
            m, n = a1 - a0, b1 - b0
            if m == 0:
                continue
            if n == 0:
                return None
            for k in range(m):
                lo, hi = b0 + (k * n) // m, b0 + ((k + 1) * n) // m
                lo, hi = (lo, max(hi, lo + 1))
                seg = words[lo:hi]
                out.append({"text": ot[a0 + k], "offset_s": seg[0]["offset_s"],
                            "duration_s": seg[-1]["offset_s"] + seg[-1]["duration_s"] - seg[0]["offset_s"]})
    return out if len(out) == len(ot) else None


def register_ledger(cues):
    old = ledger.Ledger("work/chakrapani/tts_index.json")
    new_path = f"{WORK}/tts_index.json"
    os.makedirs(WORK, exist_ok=True)
    if not os.path.exists(new_path):
        shutil.copyfile("work/chakrapani/tts_index.json", new_path)
    new = ledger.Ledger(new_path)
    respelt = []

    def spec(c, text):
        s = {"kind": "tts", "id": c["id"], "text": text, "voice": VOICE, "rate": RATE, "pitch": PITCH}
        if STYLE:
            s["style"] = STYLE
        return s
    for c in cues:
        spoken = V.tts_text(c["text"])
        e = old.get(spec(c, spoken))
        assert e, f"{c['id']}: approved recording not found in work/chakrapani/tts_index.json"
        if spoken == c["text"]:
            if not new.get(spec(c, c["text"])):
                new.put(spec(c, c["text"]), e["path"], e["meta"])
            continue
        meta = json.loads(json.dumps(e["meta"]))
        dw = display_words(c["text"], spoken, meta["words"])
        if dw:
            meta["words"] = dw
        sents = [p for p in re.split(r"(?<=[.!?])\s+", c["text"]) if p.strip()]
        if len(sents) == len(meta["sentences"]):
            for s_, t_ in zip(meta["sentences"], sents):
                s_["text"] = t_
        new.put(spec(c, c["text"]), e["path"], meta)
        respelt.append((c["id"], bool(dw)))
    return respelt


# ------------------------------------------------------------------ chips
def chip_overlay(tag, note):
    key = hashlib.sha1(json.dumps([tag, note], ensure_ascii=False).encode("utf-8")).hexdigest()[:14]
    png = f"{WORK}/overlays/{key}.png"
    if not os.path.exists(png):
        os.makedirs(os.path.dirname(png), exist_ok=True)
        visuals.make_overlay(png, CONFIG, [], None, tag, note=note)
    return png


def slot_chips(src, slot):
    if src.startswith("p"):
        return None, PHOTO_NOTE[slot]
    if src in NO_CHIP:
        return None, None
    return CHIP, (IDOL_NOTE if src == "ck_07" else None)


# ------------------------------------------------------------------ still slot rendering
def open_part(path, n):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-frames:v", str(n), "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
                             "-r", str(FPS), path], stdin=subprocess.PIPE)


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
    dx = pan * 45.0 * (2 * t - 1) * k          # a slow sideways drift of +-45 canvas px (inside the 1.2x margin)
    m = np.float32([[k, 0, W / 2 - k * cw / 2 + dx], [0, k, H / 2 - k * ch / 2]])
    return cv2.warpAffine(can, m, (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)


def render_still_slot(canvas_png, motion, nframes, parts, prev, pan, zmax):
    """One continuous move over the whole slot, cut into per-cue parts as it is drawn.  parts = [(frames, overlay|None, out_mp4)]."""
    import cv2
    import numpy as np
    look = CONFIG["render"].get("look") or {}
    grade = visuals._grade_fn(W, H, look) if look else None
    fade_n = int(round(look.get("dissolve_s", 0) * FPS)) if (look and prev is not None) else 0
    can = cv2.imread(canvas_png, cv2.IMREAD_COLOR)
    assert sum(p[0] for p in parts) == nframes

    def load_ov(png):
        if not png:
            return None
        o = cv2.imread(png, cv2.IMREAD_UNCHANGED).astype(np.float32)
        return o[:, :, :3], o[:, :, 3:4] / 255.0
    pi, left = 0, parts[0][0]
    proc = open_part(parts[0][2], parts[0][0])
    ov = load_ov(parts[0][1])
    fr = None
    for i in range(nframes):
        fr = frame_at(can, motion, nframes, i, pan, zmax)
        if grade is not None:
            fr = grade(fr)
        if prev is not None and i < fade_n:
            a = (i + 1) / (fade_n + 1)
            a = a * a * (3 - 2 * a)
            fr = cv2.addWeighted(fr, a, prev, 1 - a, 0)
        out = fr
        if ov is not None:
            out = (fr.astype(np.float32) * (1 - ov[1]) + ov[0] * ov[1]).astype(np.uint8)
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
    return fr


def render_anim_slot(slot, f0, nframes, parts):
    """Slots 1-5: the layered clip at 1.0x, sliced per cue, nothing added (baked chip, fades, hook)."""
    src = f"{PROJ}/anim/{ANIM[slot]}.mp4"
    a = 0
    for n, _png, out in parts:
        flt = (f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=2,trim=start_frame={a}:end_frame={a + n},"
               f"setpts=PTS-STARTPTS,format=yuv420p[v]")
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", flt, "-map", "[v]", "-frames:v", str(n), "-r", str(FPS), "-an",
             "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", out])
        a += n


def main():
    only = None
    if "--slots" in sys.argv:
        a, b = sys.argv[sys.argv.index("--slots") + 1].split("-")
        only = (int(a), int(b))
    cues = V.parse_script()
    N = len(cues)
    assert N == 166
    respelt = register_ledger(cues)
    log("respelt cues re-registered under the script text:", respelt)

    # slot table vs SLOT_PLAN.md (cue ranges)
    plan = {}
    for ln in open(f"{PROJ}/SLOT_PLAN.md", encoding="utf-8"):
        m = re.match(r"\| (\d+) \| c(\d+)(?:-c(\d+))? \|", ln)
        if m:
            plan[int(m.group(1))] = (int(m.group(2)), int(m.group(3) or m.group(2)))
    assert len(SLOTS) == 48 and all(plan[s[0]] == (s[1], s[2]) for s in SLOTS), "SLOTS differ from SLOT_PLAN.md"
    assert SLOTS[0][1] == 0 and SLOTS[-1][2] == N - 1 and all(a[2] + 1 == b[1] for a, b in zip(SLOTS, SLOTS[1:]))

    # audio (exactly as pipeline.render pads it) -> cumulative clock
    L = ledger.Ledger(f"{WORK}/tts_index.json")
    audio = []
    for i, c in enumerate(cues):
        pause = 2.5 if i == N - 1 else (1.0 if cues[i + 1]["chapter"] != c["chapter"] else 0.25)
        c["pause_after"] = pause
        r = tts.synth_cue(c["id"], c["text"], VOICE, RATE, PITCH, f"{WORK}/tts", L, STYLE)    # cache hit only (asserted below)
        assert os.path.abspath(r["path"]).replace("\\", "/").find("/work/chakrapani/tts/") >= 0, f"{c['id']}: not the approved recording"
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
    log(f"narration {total_s:.2f}s (approved voice wav {json.load(open(PROJ + '/voice/timing_ledger.json'))['total_s']}s)")

    # channel intro: first CHAPTER boundary at or after 2:00
    intro_i = next(i for i in range(N - 1) if cues[i + 1]["chapter"] != cues[i]["chapter"] and ends[i] >= INTRO_MIN_S)
    intro_dur = probe(BUMPER)
    assert any(s[2] == intro_i for s in SLOTS), "a slot straddles the channel intro"
    log(f"channel intro after {cues[intro_i]['id']} at {ends[intro_i]:.2f}s (first chapter boundary >= {INTRO_MIN_S}s)")

    # resolve slots
    rows = []
    for sid, c0, c1, src, code in SLOTS:
        row = {"slot": sid, "c0": c0, "c1": c1, "src": src, "code": code, "f0": cfr[c0][0], "f1": cfr[c1][1],
               "kind": "anim" if sid in ANIM else ("photo" if src.startswith("p") else "painting")}
        row["dur_s"] = (row["f1"] - row["f0"]) / FPS
        row["s"] = row["f0"] / FPS
        row["file"] = source_path(src)
        if row["kind"] == "photo":
            row["photo_n"] = int(src[1:])
            assert SLOT_PHOTO[sid] == row["photo_n"]
        rows.append(row)
    assert rows[0]["f0"] == 0 and rows[-1]["f1"] == cfr[-1][1]

    # picture checks: distinct crops (canvas hash) and same-source crops clearly different
    os.makedirs(f"{WORK}/slots", exist_ok=True)
    seen, maxiou = {}, []
    for r in rows:
        canvas = f"{WORK}/slots/s{r['slot']:02d}.canvas.png"
        size = Image.open(r["file"]).size
        r["rect"] = rect_for(r["src"], r["code"], size)
        r["canvas"] = canvas
        stale = (not os.path.exists(canvas) or os.path.getmtime(canvas) < os.path.getmtime(r["file"]))
        if stale or "--contact" in sys.argv or "--table" in sys.argv:
            make_canvas(r["src"], r["code"], canvas)
        r["chash"] = sha1_file(canvas)
    for r in rows:
        key = (r["src"] if r["src"].startswith("ck_") else r["file"], tuple(r["rect"]))
        assert key not in seen, f"slots {seen[key]} and {r['slot']} show the identical crop"
        seen[key] = r["slot"]
    assert len({r["chash"] for r in rows}) == len(rows), "two slots have identical canvases"
    by_src = {}
    for r in rows:
        by_src.setdefault(r["src"] if r["kind"] != "photo" else f"photo{r['photo_n']}", []).append(r)
    for k, rs in by_src.items():
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                o = iou(rs[i]["rect"], rs[j]["rect"])
                maxiou.append((round(o, 3), k, rs[i]["slot"], rs[j]["slot"]))
                assert o < 0.5, f"crops of {k} in slots {rs[i]['slot']} and {rs[j]['slot']} overlap too much ({o:.2f})"
        for a, b in zip(rows, rows[1:]):
            pass
    adjacent = []
    for a, b in zip(rows, rows[1:]):     # SLOT_PLAN itself puts crops of one picture side by side (6-9, 24-26 ...): list them, require a clear difference
        ka = a["src"] if a["kind"] != "photo" else a["photo_n"]
        kb = b["src"] if b["kind"] != "photo" else b["photo_n"]
        if ka == kb and a["kind"] != "anim":
            o = iou(a["rect"], b["rect"])
            adjacent.append((a["slot"], b["slot"], ka, round(o, 3)))
            assert o < 0.25, f"neighbouring slots {a['slot']}, {b['slot']} are too similar crops of one picture"
    log("neighbouring slots that are crops of one picture (as in SLOT_PLAN):", adjacent)
    n_src = len({(r["src"] if r["kind"] != "photo" else f"p{r['photo_n']}") for r in rows})
    log(f"{len(rows)} slots = {len({r['chash'] for r in rows})} distinct crops of {n_src} source pictures "
        f"(15 Flow + 11 photos available); max IoU between same-source crops {max(maxiou)[0] if maxiou else 0}")
    longest = max(rows, key=lambda r: r["dur_s"])
    log(f"longest slot {longest['slot']} = {longest['dur_s']:.1f}s")
    # opening clips: frame counts against the running clock
    for r in rows:
        if r["kind"] == "anim":
            got = nb_frames(f"{PROJ}/anim/{ANIM[r['slot']]}.mp4")
            want = r["f1"] - r["f0"]
            r["anim_frames"] = got
            log(f"  anim slot {r['slot']}: clip {got} frames, slot {want} frames, diff {got - want:+d}")
            assert abs(got - want) <= 3, f"slot {r['slot']}: clip is {got} frames, the slot needs {want}: re-time the opening"

    if "--contact" in sys.argv or "--table" in sys.argv:
        for part, chunk in enumerate((rows[:24], rows[24:])):
            sh = Image.new("RGB", (480 * 6, 270 * 4))
            for k, r in enumerate(chunk):
                im = Image.open(r["canvas"]).convert("RGB").resize((480, 270))
                sh.paste(im, ((k % 6) * 480, (k // 6) * 270))
            sh.save(f"{WORK}/contact_{part}.jpg", quality=85)
    if "--table" in sys.argv or "--contact" in sys.argv:
        for r in rows:
            print(f"{r['slot']:2d} c{r['c0']:03d}-c{r['c1']:03d} {int(r['s'] // 60)}:{r['s'] % 60:05.2f} {r['dur_s']:5.1f}s {r['kind']:8s} "
                  f"{r['src']:6s}{r['code']} {os.path.basename(r['file'])[:40]} {r['rect']}")
        return

    # render slots
    pieces = f"{PROJ}/slots/pieces"
    parts_dir = f"{WORK}/parts"
    os.makedirs(pieces, exist_ok=True)
    os.makedirs(parts_dir, exist_ok=True)
    flip = 0
    for r in rows:
        r["parts"] = [(ci, min(r["f1"], cfr[ci][1]) - max(r["f0"], cfr[ci][0])) for ci in range(r["c0"], r["c1"] + 1)]
        r["after_intro"] = (r["f0"] == cfr[intro_i][1])
        if r["kind"] != "anim":
            r["motion"] = "zoom_in" if flip % 2 == 0 else "zoom_out"
            r["pan"] = 1 if flip % 2 == 0 else -1
            flip += 1
            r["zmax"] = ZMAX.get(r["slot"], CONFIG["render"].get("zoom_max", 0.07))

    def prev_frame_for(idx):
        import numpy as np
        r = rows[idx]
        if idx == 0 or r["after_intro"]:
            return None
        p = rows[idx - 1]
        if p["kind"] == "anim":
            return np.zeros((H, W, 3), np.uint8)      # the clip dips to black at its end: fade up from black
        import cv2
        can = cv2.imread(p["canvas"], cv2.IMREAD_COLOR)
        look = CONFIG["render"].get("look") or {}
        fr = frame_at(can, p["motion"], p["f1"] - p["f0"], p["f1"] - p["f0"] - 1, p["pan"], p["zmax"])
        return visuals._grade_fn(W, H, look)(fr) if look else fr

    for idx, r in enumerate(rows):
        in_scope = only is None or only[0] <= r["slot"] <= only[1]
        tag, note = (None, None) if r["kind"] == "anim" else slot_chips(r["src"], r["slot"])
        parts = []
        for ci, n in r["parts"]:
            png = chip_overlay(tag, note) if (tag or note) else None
            parts.append((n, png, f"{parts_dir}/s{r['slot']:02d}_{cues[ci]['id']}.mp4"))
        r["_parts"] = parts
        r["tag"], r["note"] = tag, note
        key = hashlib.sha1(json.dumps([r["chash"], r["f0"], r["f1"], [(p[0], p[1]) for p in parts], r.get("motion"), r.get("pan"), r.get("zmax"),
                                       r["after_intro"], CONFIG["render"], rows[idx - 1]["chash"] if idx else None,
                                       sha1_file(f"{PROJ}/anim/{ANIM[r['slot']]}.mp4") if r["kind"] == "anim" else None],
                                      ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        keyf = f"{WORK}/slots/s{r['slot']:02d}.key"
        done = os.path.exists(keyf) and open(keyf).read() == key and all(os.path.exists(q[2]) for q in parts)
        if not in_scope:
            continue
        if done:
            log(f"slot {r['slot']:2d} cached")
            continue
        n_total = r["f1"] - r["f0"]
        log(f"slot {r['slot']:2d} {r['src']}{r['code']} {r['dur_s']:5.1f}s ({n_total} frames, {len(parts)} cue part(s))")
        if r["kind"] == "anim":
            render_anim_slot(r["slot"], r["f0"], n_total, parts)
        else:
            render_still_slot(r["canvas"], r["motion"], n_total, parts, prev_frame_for(idx), r["pan"], r["zmax"])
        open(keyf, "w").write(key)
    if only is not None:
        log("slot range done")
        return

    # per-cue pieces
    for r in rows:
        for (ci, n), p in zip(r["parts"], r["_parts"]):
            out = f"{pieces}/{cues[ci]['id']}.mp4"
            shutil.copyfile(p[2], out)
            got = nb_frames(out)
            want = cfr[ci][1] - cfr[ci][0]
            if got != want:
                raise RuntimeError(f"{cues[ci]['id']}: piece has {got} frames, the cumulative clock wants {want}")

    out_cues = []
    for ci, c in enumerate(cues):
        piece = f"{pieces}/{c['id']}.mp4"
        out_cues.append({"id": c["id"], "text": c["text"], "pause_after": c["pause_after"],
                         "visual": {"kind": "clip", "src": f"{REF}/slots/pieces/{c['id']}.mp4", "darken": 0.0, "v": sha1_file(piece)[:10]}})
    # English line for the subtitle track: NARRATION has Tamil only; tools/make_en_srt.py reads cue['en'] (filled by the English pass)
    en_file = f"{PROJ}/en_lines.json"
    if os.path.exists(en_file):
        en = json.load(open(en_file, encoding="utf-8"))
        for c in out_cues:
            if c["id"] in en:
                c["en"] = en[c["id"]]
    credits = []
    for n in sorted({r["photo_n"] for r in rows if r["kind"] == "photo"}):
        c = CRED[str(n)]
        credits.append(f"\"{c['commons_title'][5:-4] if c['commons_title'].lower().endswith(('.jpg', '.png')) else c['commons_title'][5:]}\" by "
                       f"{c['author']}, {c['licence']}, via Wikimedia Commons ({c['page']})")
    brief = {
        "slug": SLUG, "config": "config_doc.json",
        "title": "கும்பகோணம் சக்கரபாணி: சூரியனின் ஒளி மங்கியது ஏன்? 8 கரங்கள், 3 கண்கள் | Chakrapani Temple Kumbakonam",
        "description": "", "start_bumper": False,
        "mid_intro": {"after_cue": cues[intro_i]["id"], "src": BUMPER},
        "music_credit": "Original tanpura-style drone made for this channel.",
        "source": "Chakrapani Temple (Kumbakonam) sthala puranam and temple tradition, as written in output/Ascention/chakrapani-kumbakonam/NARRATION.md; "
                  "legend and tradition parts are labelled in the script.",
        "tags": ["Chakrapani Temple", "Kumbakonam", "Sudarshana Chakra", "ascension the sacred journey"],
        "photo_credits": credits,
        "image_policy": "reduced image set chosen by the user: 15 Flow stills + 11 Commons photos for 48 slots; every slot is a distinct crop",
        "thumbnail": {"image": f"{REF}/flow/ck_01.jpg", "text": "சூரியனின் ஒளி மங்கியது?!"},
        "cues": out_cues,
    }
    os.makedirs("briefs", exist_ok=True)
    json.dump(brief, open(f"briefs/{SLUG}.json.new", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace(f"briefs/{SLUG}.json.new", f"briefs/{SLUG}.json")

    info = {"intro_after_cue": cues[intro_i]["id"], "intro_start_s": ends[intro_i], "intro_end_s": ends[intro_i] + intro_dur,
            "narration_s": total_s, "total_s": total_s + intro_dur, "distinct_crops": len({r["chash"] for r in rows}),
            "source_pictures": n_src, "same_source_max_iou": max(maxiou)[0] if maxiou else 0, "respelt_cues": respelt,
            "slots": [{"slot": r["slot"], "kind": r["kind"], "src": r["src"], "crop": r["code"], "rect": r["rect"], "file": os.path.basename(r["file"]),
                       "cues": f"{cues[r['c0']]['id']}-{cues[r['c1']]['id']}", "start_s": round(r["s"], 2), "dur_s": round(r["dur_s"], 2),
                       "motion": r.get("motion"), "tag": r.get("tag"), "note": r.get("note"), "anim_frames": r.get("anim_frames")} for r in rows],
            "chapters": [{"title": c["chapter"], "cue": c["id"], "start_s": starts[i]} for i, c in enumerate(cues)
                         if i == 0 or cues[i - 1]["chapter"] != c["chapter"]]}
    json.dump(info, open(f"{PROJ}/_build_info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(f"narration {total_s / 60:.2f} min, with intro {(total_s + intro_dur) / 60:.2f} min; {len(rows)} slots; brief written")


if __name__ == "__main__":
    main()
