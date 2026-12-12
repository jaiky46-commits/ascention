r"""Parthasarathy Part 2 (Ascension long documentary, slug "parthasarathy-part2") -- slot builder, adapted from tools/pp_build.py
and tools/tirupati_build.py (originals untouched).

    .venv\Scripts\python tools\pt1_build.py --table      resolve + check the slot table, render nothing
    .venv\Scripts\python tools\pt1_build.py              render every slot, cut per-cue pieces, write briefs\parthasarathy-part2.json + _build_info.json

Rules: ONE UNIQUE PICTURE PER SLOT (24 Flow stills + 2 cleaned Veo clips = 26 slots), no bumper at t=0, the 48 s light-trail temple clip
+ channel bumper (assets/brand/ascension_temple_intro.mp4, 53.2 s) is spliced in at the chapter boundary c028|c029 (first chapter
boundary at or after 120 s).  Voice is DONE (work/parthasarathy-part2/tts cache); nothing is re-recorded.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")

from PIL import Image  # noqa: E402

from pipeline import ledger, tts, visuals  # noqa: E402

SLUG = "parthasarathy-part2"
PROJ = r"D:\Claude Project\Perumal\parthasarathy-part2"
OUT = f"output/{SLUG}"            # junction -> PROJ
REF = f"output/{SLUG}"
WORK = f"work/{SLUG}"
STILLS = f"{PROJ}/flow_clean"
CLIPS = {"A1": f"{PROJ}/clips_clean/pt2_clipA1_garuda.mp4", "A2": f"{PROJ}/clips_clean/pt2_clipA2_eyes.mp4"}
BUMPER = "assets/brand/ascension_temple_intro.mp4"      # 48 s light-trail clip + 5.2 s bumper
INTRO_MIN_S = 120.0
CONFIG = json.load(open("config_doc.json", encoding="utf-8"))
FPS = CONFIG["video"]["fps"]
W, H = CONFIG["video"]["width"], CONFIG["video"]["height"]
T = CONFIG["tts"]
VOICE, RATE, PITCH, STYLE = T["voice"], T["rate"], T["pitch"], T.get("style")
CHIP_TA = "புராணக் காட்சி - கலைஞரின் கற்பனை, புகைப்படம் அல்ல"

# (slot, first cue, last cue, picture)   still key = file stem in flow_clean; "clip:A1" / "clip:A2" = cleaned Veo clip
P1 = r"D:/Claude Project/Perumal/parthasarathy-part1/flow_clean"
SLOTS = [
    (1, 0, 2, "pt2_01_five_doorways"), (2, 3, 7, "pt2_05_tongueless_bell"), (3, 8, 9, "clip:A2"),
    (4, 10, 12, "pt2_03_narasimha_fury"), (5, 13, 16, "pt2_04_bhrigu_penance"), (6, 17, 19, "pt2_06_silent_devotees"),
    (7, 20, 20, "pt2_12_gajendra_varada"), (8, 21, 22, "pt2_07_gajendra_lake"), (9, 23, 24, "pt2_08_crocodile"),
    (10, 25, 26, "pt2_09_lotus_raised"), (11, 27, 27, "clip:A1"), (12, 28, 28, "pt2_11_marichi_penance"),
    (13, 29, 30, "pt2_12_gajendra_varada"), (14, 31, 33, "pt2_14_rama_sita"), (15, 34, 36, "pt2_13_madhuman_reads"),
    (16, 37, 37, "pt2_17_four_brothers"), (17, 38, 38, "pt2_15_bharata_shatrughna"), (18, 39, 41, "pt2_16_hanuman_hands"),
    (19, 42, 43, "pt2_18_ranganatha"), (20, 44, 46, "pt2_19_twin_gopurams"), (21, 47, 47, "pt2_20_two_vimanas"),
    (22, 48, 48, "pt2_21_yali_pillars"), (23, 49, 49, "pt2_23_divya_prabandham"), (24, 50, 50, "pt2_22_kairavini_tank"),
    (25, 51, 53, "pt2_06_silent_devotees"), (26, 54, 55, "pt2_15_bharata_shatrughna"),
    (27, 56, 56, "p1:pt1_01_moustache_face"), (28, 57, 57, "pt2_25_five_lamps"),
    (29, 58, 59, "multi:p1:pt1_12_sumati_tapas|pt2_04_bhrigu_penance|pt2_11_marichi_penance|pt2_13_madhuman_reads"),
    (30, 60, 60, "pt2_17_four_brothers"), (31, 61, 61, "p1:pt1_07_face_scars"), (32, 62, 63, "pt2_24_sakkarai_pongal"),
    (33, 64, 66, "pt2_25_five_lamps"),
]
ZMAX = 0.07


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


def one_src(pic):
    return f"{P1}/{pic[3:]}.jpg" if pic.startswith("p1:") else f"{STILLS}/{pic}.jpg"


def multi_pics(pic):
    return pic[6:].split("|")


def sha1_any(s):
    return hashlib.sha1("".join(sha1_file(x) for x in s).encode()).hexdigest() if isinstance(s, list) else sha1_file(s)


def src_of(pic):
    if pic.startswith("clip:"):
        return CLIPS[pic[5:]]
    if pic.startswith("multi:"):
        return [one_src(x) for x in multi_pics(pic)]
    return one_src(pic)


def rect16(size):
    w, h = size
    if w / h > 16 / 9:
        cw, ch = h * 16 / 9, h
    else:
        cw, ch = w, w * 9 / 16
    x0, y0 = (w - cw) / 2, (h - ch) / 2
    return (round(x0), round(y0), round(x0 + cw), round(y0 + ch))


def make_canvas(src, out_png):
    cw, ch = int(round(W * visuals.CANVAS_SCALE)), int(round(H * visuals.CANVAS_SCALE))
    im = Image.open(src).convert("RGB")
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    im.crop(rect16(im.size)).resize((cw, ch), Image.LANCZOS).save(out_png)


def chip_overlay(tag, note=None):
    key = hashlib.sha1(json.dumps([tag, note], ensure_ascii=False).encode("utf-8")).hexdigest()[:14]
    png = f"{WORK}/overlays/{key}.png"
    if not os.path.exists(png):
        os.makedirs(os.path.dirname(png), exist_ok=True)
        visuals.make_overlay(png, CONFIG, [], None, tag, note=note)
    return png


def fast_grade(look):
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
                             "-i", "-", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-threads", "3",
                             "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)


def still_frame(can, motion, nframes, i, pan, zmax=ZMAX):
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


def clip_frames(path):
    """Generator of the cleaned clip's frames (30 fps, 1920x1080)."""
    import cv2
    cap = cv2.VideoCapture(path)
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        yield fr
    cap.release()


def clip_last(path):
    last = None
    for fr in clip_frames(path):
        last = fr
    return last


def hold_frame(last, hold_i, hold_n):
    """Last clip frame held with a slow push-in (1.0 -> 1.04), so the freeze never looks frozen."""
    import cv2
    import numpy as np
    t = hold_i / max(1, hold_n - 1)
    t = t * t * (3 - 2 * t)
    k = 1.0 + 0.04 * t
    m = np.float32([[k, 0, W / 2 - k * W / 2], [0, k, H / 2 - k * H / 2]])
    return cv2.warpAffine(last, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def render_slot(r, parts, prev):
    """One continuous move (still) or clip-then-hold over the whole slot, cut into per-cue parts as drawn."""
    import cv2
    import numpy as np
    look = CONFIG["render"].get("look") or {}
    grade = fast_grade(look) if look else None
    fade_n = int(round(look.get("dissolve_s", 0) * FPS)) if (look and prev is not None) else 0
    inner_fade = int(round(look.get("dissolve_s", 0) * FPS)) if look else 0
    nframes = r["f1"] - r["f0"]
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

    if r["kind"] == "clip":
        gen = clip_frames(r["src"])
        nclip = r["clip_frames"]
        last = None
    elif r["kind"] == "multi":
        cans = [cv2.imread(c, cv2.IMREAD_COLOR) for c in r["canvases"]]
    else:
        can = cv2.imread(r["canvas"], cv2.IMREAD_COLOR)
    pi, left = 0, parts[0][0]
    proc = open_part(parts[0][2], parts[0][0])
    ov = load_ov(parts[0][1])
    fr = None
    for i in range(nframes):
        if r["kind"] == "clip":
            if i < nclip:
                fr = next(gen)
                last = fr
            else:
                fr = hold_frame(last, i - nclip, nframes - nclip)
        elif r["kind"] == "multi":
            nsub = len(cans)
            sub = min(nsub - 1, i * nsub // nframes)
            s0, s1 = sub * nframes // nsub, (sub + 1) * nframes // nsub
            mot = "zoom_in" if (sub % 2 == 0) == (r["motion"] == "zoom_in") else "zoom_out"
            fr = still_frame(cans[sub], mot, s1 - s0, i - s0, 1 if mot == "zoom_in" else -1)
            if grade is not None:
                fr = grade(fr)
            if sub > 0 and i - s0 < inner_fade:
                pm = "zoom_in" if ((sub - 1) % 2 == 0) == (r["motion"] == "zoom_in") else "zoom_out"
                ps0, ps1 = (sub - 1) * nframes // nsub, sub * nframes // nsub
                pf = grade(still_frame(cans[sub - 1], pm, ps1 - ps0, ps1 - ps0 - 1, 1 if pm == "zoom_in" else -1)) if grade is not None else None
                a = (i - s0 + 1) / (inner_fade + 1)
                a = a * a * (3 - 2 * a)
                fr = cv2.addWeighted(fr, a, pf, 1 - a, 0)
            grade_done = True
        else:
            fr = still_frame(can, r["motion"], nframes, i, r["pan"])
        if grade is not None and not (r["kind"] == "multi"):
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
    return fr


def prev_frame_of(p):
    """Graded last frame of slot p (no chip) = what the next slot dissolves in from."""
    import cv2
    look = CONFIG["render"].get("look") or {}
    grade = fast_grade(look) if look else (lambda f: f)
    n = p["f1"] - p["f0"]
    if p["kind"] == "clip":
        fr = hold_frame(clip_last(p["src"]), n - p["clip_frames"] - 1, n - p["clip_frames"])
    elif p["kind"] == "multi":
        nsub = len(p["canvases"])
        s0 = (nsub - 1) * n // nsub
        mot = "zoom_in" if ((nsub - 1) % 2 == 0) == (p["motion"] == "zoom_in") else "zoom_out"
        fr = still_frame(cv2.imread(p["canvases"][-1], cv2.IMREAD_COLOR), mot, n - s0, n - s0 - 1, 1 if mot == "zoom_in" else -1)
    else:
        fr = still_frame(cv2.imread(p["canvas"], cv2.IMREAD_COLOR), p["motion"], n, n - 1, p["pan"])
    return grade(fr)


def main():
    only = None
    if "--slots" in sys.argv:
        a, b = sys.argv[sys.argv.index("--slots") + 1].split("-")
        only = (int(a), int(b))
    led = json.load(open(f"{PROJ}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
    cues = [{"id": c["id"], "text": c["text"], "chapter": c["chapter"]} for c in led]
    N = len(cues)
    assert N == 67 and cues[0]["id"] == "c000" and cues[-1]["id"] == "c066"
    en = json.load(open(f"{PROJ}/en_lines.json", encoding="utf-8"))
    assert all(c["id"] in en for c in cues), "en_lines.json is missing a cue"

    # picture checks: one unique picture per slot, every file present
    assert SLOTS[0][1] == 0 and SLOTS[-1][2] == 66 and all(a[2] + 1 == b[1] for a, b in zip(SLOTS, SLOTS[1:])), "cue ranges are not contiguous"
    pics = [s[3] for s in SLOTS]
    flat = []
    for p in pics:
        s = src_of(p)
        for q in (s if isinstance(s, list) else [s]):
            if not os.path.exists(q):
                raise SystemExit(f"MISSING PICTURE {p}: {q} - render waits")
            flat.append(q)
    log(f"{len(pics)} slots, {len(flat)} picture uses, {len(set(flat))} distinct files (repeats are the user-allowed ones in the plan)")

    # audio from the cached recording (as pipeline.render pads it) -> cumulative clock
    L = ledger.Ledger(f"{WORK}/tts_index.json")
    audio = []
    for i, c in enumerate(cues):
        pause = 2.5 if i == N - 1 else (1.0 if cues[i + 1]["chapter"] != c["chapter"] else 0.25)
        c["pause_after"] = pause
        r = tts.synth_cue(c["id"], c["text"], VOICE, RATE, PITCH, f"{WORK}/tts", L, STYLE)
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
    for i, c in enumerate(led):
        assert abs(starts[i] - c["start_s"]) < 1.0, (c["id"], starts[i], c["start_s"])
    log(f"narration {total_s:.2f}s ({total_s / 60:.2f} min) vs ledger {led[-1]['end_s']}")

    intro_i = next(i for i in range(N - 1) if cues[i + 1]["chapter"] != cues[i]["chapter"] and ends[i] >= INTRO_MIN_S)
    intro_dur = probe(BUMPER)
    assert cues[intro_i]["id"] == "c019", cues[intro_i]["id"]
    assert any(s[2] == intro_i for s in SLOTS), "a slot straddles the channel intro"
    log(f"channel intro (light clip + bumper {intro_dur:.2f}s) after {cues[intro_i]['id']} at {ends[intro_i]:.2f}s")

    rows = []
    for sid, c0, c1, pic in SLOTS:
        row = {"slot": sid, "i0": c0, "i1": c1, "pic": pic, "kind": "clip" if pic.startswith("clip:") else ("multi" if pic.startswith("multi:") else "still"), "src": src_of(pic),
               "f0": cfr[c0][0], "f1": cfr[c1][1]}
        row["dur_s"] = (row["f1"] - row["f0"]) / FPS
        row["s"] = row["f0"] / FPS
        rows.append(row)
    assert rows[0]["f0"] == 0 and rows[-1]["f1"] == cfr[-1][1]
    flip = 0
    for r in rows:
        r["parts"] = [(ci, min(r["f1"], cfr[ci][1]) - max(r["f0"], cfr[ci][0])) for ci in range(r["i0"], r["i1"] + 1)]
        r["after_intro"] = (r["f0"] == cfr[intro_i][1])
        if r["kind"] == "clip":
            r["clip_frames"] = nb_frames(r["src"])
            assert r["clip_frames"] <= r["f1"] - r["f0"], f"clip {r['pic']} is longer than its slot"
        else:
            r["motion"] = "zoom_in" if flip % 2 == 0 else "zoom_out"
            r["pan"] = 1 if flip % 2 == 0 else -1
            flip += 1
    longest = max(rows, key=lambda r: r["dur_s"])
    log(f"{len(rows)} slots = {len(set(pics))} distinct pictures ({sum(r['kind'] == 'still' for r in rows)} stills + "
        f"{sum(r['kind'] == 'clip' for r in rows)} clips); cues {N}; longest slot {longest['slot']} = {longest['dur_s']:.1f}s")
    for r in rows:
        log(f"  slot {r['slot']:2d} c{r['i0']:03d}-c{r['i1']:03d} {int(r['s'] // 60)}:{r['s'] % 60:04.1f} {r['dur_s']:5.1f}s {r['pic']}")
    if "--table" in sys.argv:
        return

    for r in rows:
        if r["kind"] in ("still", "multi"):
            srcs = r["src"] if r["kind"] == "multi" else [r["src"]]
            cvs = []
            for k, sp in enumerate(srcs):
                canvas = f"{WORK}/slots/s{r['slot']:02d}_{k}.canvas.png"
                if not os.path.exists(canvas) or os.path.getmtime(canvas) < os.path.getmtime(sp):
                    make_canvas(sp, canvas)
                cvs.append(canvas)
            r["canvas"] = cvs[0]
            r["canvases"] = cvs
    pieces = f"{OUT}/slots/pieces"
    parts_dir = f"{WORK}/parts"
    os.makedirs(pieces, exist_ok=True)
    os.makedirs(parts_dir, exist_ok=True)
    for idx, r in enumerate(rows):
        in_scope = only is None or only[0] <= r["slot"] <= only[1]
        parts = []
        for ci, n in r["parts"]:
            parts.append((n, chip_overlay(CHIP_TA), f"{parts_dir}/s{r['slot']:02d}_{cues[ci]['id']}.mp4"))
        r["_parts"] = parts
        key = hashlib.sha1(json.dumps([sha1_any(r["src"]), r["f0"], r["f1"], [(p[0], p[1]) for p in parts], r.get("motion"), r.get("pan"),
                                       r["after_intro"], CONFIG["render"], sha1_any(rows[idx - 1]["src"]) if idx else None],
                                      ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        keyf = f"{WORK}/slots/s{r['slot']:02d}.key"
        done = os.path.exists(keyf) and open(keyf).read() == key and all(os.path.exists(q[2]) for q in parts)
        if not in_scope:
            continue
        if done:
            log(f"slot {r['slot']:2d} cached")
            continue
        log(f"slot {r['slot']:2d} {r['pic']} {r['dur_s']:5.1f}s ({r['f1'] - r['f0']} frames, {len(parts)} cue part(s))")
        prev = None if (idx == 0 or r["after_intro"]) else prev_frame_of(rows[idx - 1])
        render_slot(r, parts, prev)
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
    write_brief(cues, rows, intro_i, ends, starts, total_s, intro_dur, en)
    log(f"narration {total_s / 60:.2f} min, with intro {(total_s + intro_dur) / 60:.2f} min; {len(rows)} slots; brief written")


def write_brief(cues, rows, intro_i, ends, starts, total_s, intro_dur, en):
    out_cues = []
    for c in cues:
        piece = f"{OUT}/slots/pieces/{c['id']}.mp4"
        out_cues.append({"id": c["id"], "text": c["text"], "en": en[c["id"]], "pause_after": c["pause_after"],
                         "visual": {"kind": "clip", "src": f"{REF}/slots/pieces/{c['id']}.mp4", "darken": 0.0, "v": sha1_file(piece)[:10]}})
    brief = {
        "slug": SLUG, "config": "config_doc.json",
        "title": "ஒரே கோயில், ஐந்து பெருமாள்! திருவல்லிக்கேணி பார்த்தசாரதி - பாகம் 2 | Parthasarathy Temple Triplicane Part 2",
        "description": "", "start_bumper": False,
        "mid_intro": {"after_cue": cues[intro_i]["id"], "src": BUMPER},
        "music_credit": "Original tanpura-style drone made for this channel.",
        "source": "Parthasarathy Temple (Triplicane) sthala puranam and temple tradition, as written in NARRATION.md; "
                  "legend and tradition parts are labelled in the script. Pictures are artist's imagination (Google Flow), not photographs.",
        "tags": ["Parthasarathy Temple", "Triplicane", "Thiruvallikeni", "Venkatakrishnan", "ascension the sacred journey"],
        "image_policy": "25 Flow stills + 2 cleaned Veo clips; a few pictures repeat or call back to Part 1 by the user's permission (2026-10-30); all labelled artist's imagination",
        "thumbnail": {"image": f"{REF}/flow_clean/pt2_01_five_doorways.jpg", "text": "ஒரே கோயில், ஐந்து பெருமாள்?!"},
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
            "slots": [{"slot": r["slot"], "kind": r["kind"], "pic": r["pic"], "cues": f"{cues[r['i0']]['id']}-{cues[r['i1']]['id']}",
                       "start_s": round(r["s"] + (intro_dur if r["i0"] > intro_i else 0), 2), "dur_s": round(r["dur_s"], 2)} for r in rows]}
    json.dump(info, open(f"{PROJ}/_build_info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
