r"""Kumbakonam's 5 Divya Desams (Ascension long documentary, slug "kumbakonam-5-divya-desams") -- slot builder.
Adapted from tools/pm1_build.py (OmniVoice female cue wavs, clips, graded Ken Burns, per-cue pieces) and tools/kb_build.py
(photos, HyperFrames inserts, mid-video channel intro).

    .venv\Scripts\python tools\kdd_build.py --table      resolve + check the slot table, render nothing
    .venv\Scripts\python tools\kdd_build.py              render every slot, cut per-cue pieces, write briefs\kumbakonam-5-divya-desams.json

Picture rule (one unique picture per slot, render stops on any shortfall):
  FLOW cue (40)      -> Set A Flow still, cleaned: flow_clean\<file>      (file from FLOW_MAP.json)
  PHOTO cue (35)     -> a real Commons photo (REAL_PHOTOS below) else a Set B Flow still: flow_b_clean\kdd_NNN_cue.jpg
  ANIM-WALK cues     -> the user's 3 Veo clips (32, 56, 76); cue 99 = route-map HF card; cue 10 = its HF card; cue 120 = Set B still
  HF / HF-ZOOM / HF-MAP cues -> HyperFrames insert hf\inserts\<name>.mp4 (an insert may span several cues)
"""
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
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")

from PIL import Image, ImageFilter  # noqa: E402

from pipeline import visuals  # noqa: E402

SLUG = "kumbakonam-5-divya-desams"
PROJ = r"D:\Claude Project\Perumal\kumbakonam-5-divya-desams"
OUT = f"output/{SLUG}"            # junction -> PROJ
WORK = f"work/{SLUG}"
BUMPER = "assets/brand/ascension_temple_intro.mp4"
INTRO_MIN_S = 120.0
CONFIG = json.load(open("config_doc.json", encoding="utf-8"))
FPS = CONFIG["video"]["fps"]
W, H = CONFIG["video"]["width"], CONFIG["video"]["height"]
CHIP_TA = "புராணக் காட்சி - கலைஞரின் கற்பனை, புகைப்படம் அல்ல"
IMAG_TA = "கலைநயக் கற்பனை - உண்மையான இடம் அல்ல"
PHOTO_TA = "புகைப்படம்"
PHOTO_NOTE = "விக்கிமீடியா காமன்ஸ் - படைப்பாளர் விவரம் விளக்கத்தில்"
# real Commons photos kept (the rest of the PHOTO cues use Set B stills). 44 and 90 have no Set B image.
REAL_PHOTOS = {38, 44, 52, 61, 65, 71, 72, 90, 91, 105, 126, 132}
# the user's Veo clips: cue -> file
CLIPS = {32: "Figure_walking_by_river_5a2848c8_1080p.mp4", 56: "Figure_walking_toward_camera_c9e49d68_1080p.mp4",
         76: "Figure_walking_toward_glowing_do\u2026_4c89cd90_1080p.mp4"}
# HF fallback cards that exist for PHOTO cues: not used, Set B stills are used instead
HF_SKIP = {15, 28, 30, 49, 53, 69, 73, 108, 123, 130}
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


# ------------------------------------------------------------------ tags + slot plan
def parse_tags():
    tags = {}
    for ln in open(f"{PROJ}/NARRATION.md", encoding="utf-8"):
        m = re.match(r"\| (\d+) \| [\d:]+ \| [^|]*\| \[([A-Z-]+)\]", ln)
        if m:
            tags[int(m.group(1))] = m.group(2)
    assert len(tags) == 135, len(tags)
    return tags


def hf_entries():
    sys.path.insert(0, PROJ)
    import hf_entries as h
    spans = {}
    for first, (name, tpl, params) in h.HF.items():
        a, b = params["cues"]
        spans[int(a[1:]) + 1] = (name, int(b[1:]) + 1)   # cue number (1-based) -> (name, last cue number)
    return spans


def plan():
    """[(slot, first_cue_no, last_cue_no, kind, picture_key, caption_kind)] ; cue numbers are 1-based (cue N = id c{N-1:03d})."""
    tags = parse_tags()
    spans = hf_entries()
    fmap = json.load(open(f"{PROJ}/FLOW_MAP.json", encoding="utf-8"))
    slots, n = [], 1
    while n <= 135:
        t = tags[n]
        if n in spans and n not in HF_SKIP:
            name, last = spans[n]
            slots.append((n, last, "hf", name, None))
            n = last + 1
            continue
        if n in spans and n in HF_SKIP:
            pass  # fall through to the Set B still
        if t == "FLOW":
            slots.append((n, n, "still", f"{PROJ}/flow_clean/{fmap[str(n)]['file']}", "flow"))
        elif t == "PHOTO" or (t == "ANIM-WALK" and n == 120):
            if t == "PHOTO" and n in REAL_PHOTOS:
                slots.append((n, n, "still", f"{PROJ}/photos/kdd_{n:03d}_cue.jpg", "photo"))
            else:
                slots.append((n, n, "still", f"{PROJ}/flow_b_clean/kdd_{n:03d}_cue.jpg", "setb"))
        elif t == "ANIM-WALK" and n in CLIPS:
            slots.append((n, n, "clip", f"{PROJ}/clips_clean/{CLIPS[n]}", "clip"))
        else:
            raise SystemExit(f"cue {n} tag {t}: no picture rule (HF entry missing?)")
        n += 1
    return [(i + 1,) + s for i, s in enumerate(slots)]


# ------------------------------------------------------------------ pictures
def rect16(size):
    w, h = size
    if w / h > 16 / 9:
        cw, ch = h * 16 / 9, h
    else:
        cw, ch = w, w * 9 / 16
    x0, y0 = (w - cw) / 2, (h - ch) / 2
    return (round(x0), round(y0), round(x0 + cw), round(y0 + ch))


def make_canvas(src, out_png):
    """16:9 pictures: centre crop. Photos that are not close to 16:9 (portraits, panoramas): sharp picture contained over a blurred, darkened copy."""
    cw, ch = int(round(W * visuals.CANVAS_SCALE)), int(round(H * visuals.CANVAS_SCALE))
    im = Image.open(src).convert("RGB")
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    ar = im.width / im.height
    if 1.6 <= ar <= 2.0:
        im.crop(rect16(im.size)).resize((cw, ch), Image.LANCZOS).save(out_png)
        return "crop"
    sc = max(cw / im.width, ch / im.height)
    bg = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    bx, by = (bg.width - cw) // 2, (bg.height - ch) // 2
    bg = bg.crop((bx, by, bx + cw, by + ch)).filter(ImageFilter.GaussianBlur(28))
    bg = Image.eval(bg, lambda v: int(v * 0.45))
    k = min(cw * 0.96 / im.width, ch * 0.94 / im.height)
    fg = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    bg.paste(fg, ((cw - fg.width) // 2, (ch - fg.height) // 2))
    bg.save(out_png)
    return "fit"


def chip_overlay(tag, note=None):
    key = hashlib.sha1(json.dumps([tag, note], ensure_ascii=False).encode("utf-8")).hexdigest()[:14]
    png = f"{WORK}/overlays/{key}.png"
    if not os.path.exists(png):
        os.makedirs(os.path.dirname(png), exist_ok=True)
        visuals.make_overlay(png, CONFIG, [], None, tag, note=note)
    return png


def chips_for(kind):
    if kind == "hf":
        return None, None
    if kind == "photo":
        return PHOTO_TA, PHOTO_NOTE
    if kind == "setb":
        return CHIP_TA, IMAG_TA
    return CHIP_TA, None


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
    import cv2
    cap = cv2.VideoCapture(path)
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        if fr.shape[1] != W or fr.shape[0] != H:
            fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
        yield fr
    cap.release()


def clip_last(path):
    last = None
    for fr in clip_frames(path):
        last = fr
    return last


def hold_frame(last, hold_i, hold_n):
    import cv2
    import numpy as np
    t = hold_i / max(1, hold_n - 1)
    t = t * t * (3 - 2 * t)
    k = 1.0 + 0.04 * t
    m = np.float32([[k, 0, W / 2 - k * W / 2], [0, k, H / 2 - k * H / 2]])
    return cv2.warpAffine(last, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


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


def render_slot(r, parts, prev):
    import cv2
    import numpy as np
    look = CONFIG["render"].get("look") or {}
    grade = fast_grade(look) if look else None
    fade_n = int(round(look.get("dissolve_s", 0) * FPS)) if (look and prev is not None) else 0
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
        else:
            fr = still_frame(can, r["motion"], nframes, i, r["pan"], r["zmax"])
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
    return fr


def prev_frame_of(p):
    import cv2
    look = CONFIG["render"].get("look") or {}
    grade = fast_grade(look) if look else (lambda f: f)
    n = p["f1"] - p["f0"]
    if p["kind"] == "hf":
        return last_frame(p["src"], n)
    if p["kind"] == "clip":
        fr = hold_frame(clip_last(p["src"]), n - p["clip_frames"] - 1, n - p["clip_frames"])
    else:
        fr = still_frame(cv2.imread(p["canvas"], cv2.IMREAD_COLOR), p["motion"], n, n - 1, p["pan"], p["zmax"])
    return grade(fr)


def hf_src(name):
    return f"{PROJ}/hf/inserts/{name}.mp4"


def main():
    only = None
    if "--slots" in sys.argv:
        a, b = sys.argv[sys.argv.index("--slots") + 1].split("-")
        only = (int(a), int(b))
    led = json.load(open(f"{PROJ}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
    cues = [{"id": c["id"], "text": c["text"], "chapter": c["chapter"]} for c in led]
    N = len(cues)
    assert N == 135 and cues[0]["id"] == "c000" and cues[-1]["id"] == "c134", (N, cues[0]["id"], cues[-1]["id"])
    en_file = f"{PROJ}/en_lines.json"
    en = json.load(open(en_file, encoding="utf-8")) if os.path.exists(en_file) else {}
    if "--table" not in sys.argv:
        assert all(c["id"] in en for c in cues), "en_lines.json is missing a cue (English subtitles are required)"

    # ---- slot plan + picture checks
    SL = plan()
    assert SL[0][1] == 1 and SL[-1][2] == 135 and all(a[2] + 1 == b[1] for a, b in zip(SL, SL[1:])), "cue ranges are not contiguous"
    rows = []
    for sid, c0, c1, kind, key, ck in SL:
        src = hf_src(key) if kind == "hf" else key
        rows.append({"slot": sid, "i0": c0 - 1, "i1": c1 - 1, "kind": kind, "src": src, "ck": ck or kind, "pic": os.path.basename(src)})
    missing = [r["src"] for r in rows if not os.path.exists(r["src"])]
    if missing:
        log(f"MISSING {len(missing)} pictures:")
        for m in missing:
            log("  ", m)
        raise SystemExit("render waits: every cue needs its own picture")
    shas = [sha1_file(r["src"]) for r in rows]
    assert len(set(shas)) == len(shas), "two slots have an identical file"
    n_by = {k: sum(1 for r in rows if r["ck"] == k) for k in ("flow", "photo", "setb", "clip", "hf")}
    log(f"{len(rows)} slots: {n_by}")

    # ---- audio: padded OmniVoice wavs -> cumulative clock
    audio = []
    for c in cues:
        wav = os.path.abspath(f"{WORK}/omni/pad/{c['id']}.g1.wav")
        assert os.path.exists(wav), f"missing padded narration {wav} (run tools\\kb_voice_omni.py)"
        audio.append(probe(wav))
    starts, ends, t = [], [], 0.0
    for d in audio:
        starts.append(t)
        t += d
        ends.append(t)
    total_s = ends[-1]
    cfr = [(round(starts[i] * FPS), round(ends[i] * FPS)) for i in range(N)]
    for i, c in enumerate(led):
        assert abs(starts[i] - c["start_s"]) < 1.0, (c["id"], starts[i], c["start_s"])
    pad_of = lambda i: 2.5 if i == N - 1 else (1.0 if cues[i + 1]["chapter"] != cues[i]["chapter"] else 0.25)  # noqa: E731
    for i, c in enumerate(cues):
        c["pause_after"] = pad_of(i)
    log(f"narration {total_s:.2f}s ({total_s / 60:.2f} min)")

    intro_i = 14   # the narration's [INTRO BUMPER HERE] row: after cue 15 (c014), about 1:32, where the hook section ends
    intro_dur = 0.0   # channel intro removed at the user's request (2026-11-04)
    assert any(r["i1"] == intro_i for r in rows), "a slot straddles the channel intro"
    log(f"channel intro after {cues[intro_i]['id']} at {ends[intro_i]:.2f}s")

    flip = 0
    for r in rows:
        r["f0"], r["f1"] = cfr[r["i0"]][0], cfr[r["i1"]][1]
        r["dur_s"] = (r["f1"] - r["f0"]) / FPS
        r["s"] = r["f0"] / FPS
        r["parts"] = [(ci, min(r["f1"], cfr[ci][1]) - max(r["f0"], cfr[ci][0])) for ci in range(r["i0"], r["i1"] + 1)]
        r["after_intro"] = (r["i0"] == intro_i + 1)
        r["tag"], r["note"] = chips_for(r["ck"])
        if r["kind"] == "clip":
            r["clip_frames"] = nb_frames(r["src"])
            assert r["clip_frames"] <= r["f1"] - r["f0"] + 30, f"clip {r['pic']} is much longer than its slot"
            r["clip_frames"] = min(r["clip_frames"], r["f1"] - r["f0"])
        elif r["kind"] == "hf":
            r["got"] = nb_frames(r["src"])
            assert r["got"] >= (r["f1"] - r["f0"]) - 6, f"{r['pic']}: insert is shorter than its slot by more than 0.2 s; re-render it"
        else:
            r["motion"] = "zoom_in" if flip % 2 == 0 else "zoom_out"
            r["pan"] = 1 if flip % 2 == 0 else -1
            flip += 1
            r["zmax"] = ZMAX
    longest = max(rows, key=lambda r: r["dur_s"])
    log(f"longest slot {longest['slot']} = {longest['dur_s']:.1f}s")
    write_slot_table(rows, cues)
    if "--table" in sys.argv:
        return

    for r in rows:
        if r["kind"] == "still":
            canvas = f"{WORK}/slots/s{r['slot']:03d}.canvas.png"
            if not os.path.exists(canvas) or os.path.getmtime(canvas) < os.path.getmtime(r["src"]):
                r["mode"] = make_canvas(r["src"], canvas)
            r["canvas"] = canvas
    pieces = f"{PROJ}/slots/pieces"
    parts_dir = f"{WORK}/parts"
    os.makedirs(pieces, exist_ok=True)
    os.makedirs(parts_dir, exist_ok=True)
    for idx, r in enumerate(rows):
        in_scope = only is None or only[0] <= r["slot"] <= only[1]
        parts = []
        for ci, n in r["parts"]:
            png = chip_overlay(r["tag"], r["note"]) if (r["tag"] or r["note"]) else None
            parts.append((n, png, f"{parts_dir}/s{r['slot']:03d}_{cues[ci]['id']}.mp4"))
        r["_parts"] = parts
        key = hashlib.sha1(json.dumps([sha1_file(r["src"]), r["f0"], r["f1"], [(p[0], p[1]) for p in parts], r.get("motion"), r.get("pan"),
                                       r["after_intro"], CONFIG["render"], sha1_file(rows[idx - 1]["src"]) if idx else None],
                                      ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        keyf = f"{WORK}/slots/s{r['slot']:03d}.key"
        done = os.path.exists(keyf) and open(keyf).read() == key and all(os.path.exists(q[2]) for q in parts)
        if not in_scope:
            continue
        if done:
            log(f"slot {r['slot']:3d} cached")
            continue
        log(f"slot {r['slot']:3d} {r['ck']:5s} {r['pic'][:40]} {r['dur_s']:5.1f}s ({r['f1'] - r['f0']} frames, {len(parts)} cue part(s))")
        if r["kind"] == "hf":
            render_hf_slot(r["src"], parts)
        else:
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
    write_brief(cues, rows, intro_i, ends, starts, total_s, intro_dur, en, led)
    log(f"narration {total_s / 60:.2f} min, with intro {(total_s + intro_dur) / 60:.2f} min; {len(rows)} slots; brief written")


def write_slot_table(rows, cues):
    lines = [f"# SLOT TABLE - {SLUG} (generated by tools/kdd_build.py)", "",
             "One unique picture per slot. Times = narration clock (without the channel intro).", "",
             "| slot | cues | start | dur | kind | picture |", "|---|---|---|---|---|---|"]
    for r in rows:
        s = r["s"]
        lines.append(f"| {r['slot']} | {cues[r['i0']]['id']}-{cues[r['i1']]['id']} | {int(s // 60)}:{s % 60:04.1f} | {r['dur_s']:.1f}s | {r['ck']} | `{r['pic']}` |")
    n_by = {k: sum(1 for r in rows if r["ck"] == k) for k in ("flow", "photo", "setb", "clip", "hf")}
    lines += ["", f"Totals: {len(rows)} slots = {n_by}"]
    open(f"{PROJ}/SLOT_TABLE.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")


def write_brief(cues, rows, intro_i, ends, starts, total_s, intro_dur, en, led):
    ledd = {x["id"]: x for x in led}
    out_cues = []
    for c in cues:
        piece = f"{PROJ}/slots/pieces/{c['id']}.mp4"
        oc = {"id": c["id"], "text": c["text"], "en": en[c["id"]], "pause_after": c["pause_after"],
              "visual": {"kind": "clip", "src": f"{OUT}/slots/pieces/{c['id']}.mp4", "darken": 0.0, "v": sha1_file(piece)[:10]}}
        lc = ledd[c["id"]]
        t0 = lc["start_s"]
        oc["audio_file"] = os.path.abspath(f"{WORK}/omni/pad/{c['id']}.g1.wav")
        oc["sentences"] = [{"text": c["text"], "offset_s": round(lc["speech_start_s"] - t0, 3),
                            "duration_s": round(lc["speech_end_s"] - lc["speech_start_s"], 3)}]
        oc["words"] = [{**w, "offset_s": round(w["offset_s"] - t0, 3)} for w in lc["word_timings"]]
        out_cues.append(oc)
    brief = {
        "slug": SLUG, "config": "config_doc.json",
        "title": "கும்பகோணத்தின் 5 திவ்ய தேசங்கள் | Kumbakonam's 5 Divya Desams, Full Explanation",
        "description": "", "start_bumper": False,
        "music_credit": "Original tanpura-style drone made for this channel.",
        "source": "Temple sthala puranam, Divya Prabandham hymns of Thirumangai Alvar, temple publications and Wikimedia Commons, as written in NARRATION.md; tradition and unverified parts are labelled in the script.",
        "tags": ["Kumbakonam", "Divya Desam", "Oppiliappan", "Thirucherai", "Sarangapani", "Aadhanur", "Nachiyar Koil", "ascension the sacred journey"],
        "image_policy": "Flow stills (artist's imagination), Wikimedia Commons photos (credited), HyperFrames inserts, 3 Veo clips; one unique picture per slot",
        "thumbnail": {"image": f"{OUT}/thumb_base.jpg", "text": "ஐந்து கோயில்கள், ஒரே குரல்?!"},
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
            "slots": [{"slot": r["slot"], "kind": r["ck"], "pic": r["pic"], "cues": f"{cues[r['i0']]['id']}-{cues[r['i1']]['id']}",
                       "start_s": round(r["s"], 2), "dur_s": round(r["dur_s"], 2)} for r in rows]}
    json.dump(info, open(f"{PROJ}/_build_info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
