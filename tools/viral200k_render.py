# -*- coding: utf-8 -*-
r"""Viral_200k long-video renderer: Arupadai (V2, 149 cues) and Meenakshi (V1, 138 cues).  Adapted from tools/ramayana_render.py.
One unique picture (or one HyperFrames insert) per cue, hard cuts, one slow continuous push per picture (never a second crop of the same
picture), OmniVoice male narration from the CUT manifests, burned Tamil captions, light drone bed, NO SFX, channel bumper after ~2 min.

    .venv\Scripts\python tools\viral200k_render.py arupadai-long --plan      checks + ledger + subtitles only (light)
    .venv\Scripts\python tools\viral200k_render.py arupadai-long --limit 40  render only the first 40 s (layout test)
    .venv\Scripts\python tools\viral200k_render.py arupadai-long             full render, resumable (finished 2-minute segments are kept)

HARD RULES enforced: every picture once (distinct files == image cues, else STOP); a cue whose picture or HyperFrames file is missing
STOPS the run with the cue ids (never filled with a repeat); a picture held > ~26 s STOPS.
"""
import glob, hashlib, json, math, os, re, subprocess, sys, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
import numpy as np

SLUG = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "arupadai-long"
PLAN = "--plan" in sys.argv
NO_INTRO = "--no-intro" in sys.argv
LIMIT = float(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0.0
A = r"D:\Claude Project\Ascension"
PL = os.path.join(A, "Viral_200k_Plan")
VT = r"D:\Claude Project\VoiceTest"
CACHE_DIR = os.path.join(VT, "omni_cache")
CFG = {
    "arupadai-long": dict(V="V2", man="V2_arupadai_CUT.json", narr="V2_arupadai_NARRATION"),
    "meenakshi-long": dict(V="V1", man="V1_meenakshi_CUT.json", narr="V1_meenakshi_NARRATION"),
}[SLUG]
V = CFG["V"]
PROJ = os.path.join(A, SLUG)
WORK = os.path.join(PROJ, "work")
FINAL = os.path.join(PL, V + "_final")
HFDIR = os.path.join(PL, V + "_hf")
os.makedirs(WORK, exist_ok=True); os.makedirs(os.path.join(PROJ, "voice"), exist_ok=True)
W, H, FPS = 1920, 1080, 30
FONT = "fonts/NotoSansTamil-Bold.ttf"
SR = 24000
BUMPER = "assets/brand/ascension_bumper.mp4"
BUMPER_S = 5.2
INTRO_AFTER_S = 120.0
MAX_HOLD_S = 26.0
PAD_S = 0.25
SEG_FRAMES = 3600            # 2-minute resumable video segments

HONESTY = "ஓவியம் – கலைஞரின் கற்பனை"          # AI picture caption (same wording as the Ramayana film)
STANDIN = "மாதிரிப் படம்"                      # representative (stand-in) real photo
STANDINS = {                                    # cues whose Commons photo is a stand-in, not the place named (V2_CUE_MAP honesty note / V1 CUE_MAP Commons notes)
    "V2": {"020", "025", "078", "082", "091", "091b", "091c", "097", "098b", "098c", "099", "104", "106b", "107b", "107c", "116", "117", "093"},
    "V1": {"V1-040", "V1-071", "V1-079", "V1-082", "V1-076", "V1-098", "V1-037", "V1-093"},
}[V]


# ------------------------------------------------------------------ cue map
def parse_rows():
    rows = []
    for l in open(os.path.join(PL, V + "_CUE_MAP.md"), encoding="utf8").read().splitlines():
        if not l.startswith("|"):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) < 7 or not re.match(r"^(V1-\d+|\d+[a-z]?)$", c[0]):
            continue
        m = re.search(r"(?:k)?(\d+)(?:-(\d+))?", c[1])
        lo = int(m.group(1)); hi = int(m.group(2) or lo)
        rows.append({"id": c[0], "lo": lo, "hi": hi})
    if V == "V2":        # the user's 59.4 s animated first minute replaces cues 001-010 (one video insert, voice kept)
        head = [r for r in rows if r["id"] in {"001", "002", "003", "004", "005", "006", "007", "008", "009", "010"}]
        assert len(head) == 10 and [r["id"] for r in rows[:10]] == [r["id"] for r in head]
        rows = [{"id": "001-010", "lo": 1, "hi": head[-1]["hi"]}] + rows[10:]
    return rows


def read_wav(p):
    with wave.open(p) as w:
        n, ch = w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        assert w.getframerate() == SR, p
    return a.reshape(-1, ch).mean(1) if ch > 1 else a


def write_wav(path, a):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def build_ledger():
    """(lines, audio, total).  Trim silence at -45 dB, 0.25 s pad after every line (assemble_test.py logic), 0.3 s lead, 1.5 s tail."""
    man = json.load(open(os.path.join(PROJ, CFG["man"]), encoding="utf8"))
    lines, parts, t = [], [np.zeros(int(0.3 * SR), np.float32)], 0.3
    for i, m in enumerate(man):
        p = os.path.join(CACHE_DIR, m["hash"] + ".wav")
        if not os.path.exists(p):
            raise SystemExit(f"STOP: line {i + 1} not voiced: {m['text'][:40]}")
        a = read_wav(p)
        h = SR // 100
        rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
        idx = np.where(20 * np.log10(rms) > -45)[0]
        s0 = max(0, idx[0] * h - int(0.10 * SR)); s1 = min(len(a), (idx[-1] + 1) * h + int(0.30 * SR))   # keep a natural breath: total lands on the planned ~30 min
        a = a[s0:s1]
        dur = len(a) / SR
        ws = m["text"].split()
        wt = np.array([len(w) + (4 if re.search(r"[.?!,:]$", w) else 0) for w in ws], float)
        edges = t + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * dur
        lines.append({"k": i + 1, "text": m["text"], "start_s": t, "end_s": t + dur,
                      "words": [{"text": w, "t0": float(edges[j]), "t1": float(edges[j + 1])} for j, w in enumerate(ws)]})
        parts.append(a); parts.append(np.zeros(int(PAD_S * SR), np.float32)); t += dur + PAD_S
    parts.append(np.zeros(int(1.25 * SR), np.float32)); t += 1.25
    return lines, np.concatenate(parts), t


# ------------------------------------------------------------------ cues, pictures, inserts
def build_cues(lines, total, rows):
    nxt = 1
    for r in rows:
        if r["lo"] != nxt:
            raise SystemExit(f"STOP: cue map gap/overlap before cue {r['id']} (expected line {nxt}, got {r['lo']})")
        nxt = r["hi"] + 1
    if nxt != len(lines) + 1:
        raise SystemExit(f"STOP: cue map covers lines 1..{nxt - 1}, narration has {len(lines)}")
    cues = []
    for i, r in enumerate(rows):
        t0 = 0.0 if i == 0 else lines[r["lo"] - 1]["start_s"] - PAD_S / 2
        cues.append(dict(r, t0=t0))
    for i, c in enumerate(cues):
        c["t1"] = cues[i + 1]["t0"] if i + 1 < len(cues) else total
    return cues


def check_pictures(cues):
    cf = json.load(open(os.path.join(FINAL, "CUE_FILES.json"), encoding="utf8"))
    miss, seen, imgs, hfs = [], {}, {}, {}
    for c in cues:
        e = cf.get(c["id"])
        if e is None:
            miss.append((c["id"], "not in CUE_FILES.json")); continue
        if e["kind"] == "hf":
            f = os.path.join(HFDIR, e["file"])
            if not os.path.exists(f):
                miss.append((c["id"], "HF " + e["file"]))
            else:
                hfs[c["id"]] = f
            continue
        if e["kind"].startswith("MISSING") or not os.path.exists(e["file"]):
            miss.append((c["id"], "image " + os.path.basename(e["file"]))); continue
        md = hashlib.md5(open(e["file"], "rb").read()).hexdigest()
        if md in seen:
            raise SystemExit(f"STOP: cue {c['id']} is the same picture as cue {seen[md]} (no picture twice)")
        seen[md] = c["id"]; imgs[c["id"]] = (e["file"], e["kind"])
    return imgs, hfs, miss


# ------------------------------------------------------------------ drawing
VIG = None


def prep_canvas(path):
    """2112x1188 canvas.  Wide-enough pictures are cover-cropped; portrait / near-square ones are laid over a blurred copy of themselves."""
    import cv2
    from PIL import Image
    global VIG
    cw, ch = 2112, 1188
    im = Image.open(path).convert("RGB")
    ar = im.width / im.height
    def cover(img):
        sc = max(cw / img.width, ch / img.height)
        img = img.resize((int(img.width * sc) + 1, int(img.height * sc) + 1), Image.LANCZOS)
        x0, y0 = (img.width - cw) // 2, (img.height - ch) // 2
        return img.crop((x0, y0, x0 + cw, y0 + ch))
    if ar >= 1.45:
        base = cover(im)
    else:
        bg = cover(im).resize((cw // 8, ch // 8), Image.BILINEAR)
        bgc = cv2.GaussianBlur(np.asarray(bg), (0, 0), 6)
        bg = Image.fromarray(bgc).resize((cw, ch), Image.BILINEAR)
        bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.55).astype(np.uint8))
        sc = ch / im.height
        fg = im.resize((max(1, int(im.width * sc)), ch), Image.LANCZOS)
        if fg.width > cw:
            fg = fg.resize((cw, int(fg.height * cw / fg.width)), Image.LANCZOS)
        bg.paste(fg, ((cw - fg.width) // 2, (ch - fg.height) // 2))
        base = bg
    a = np.asarray(base).astype(np.float32)
    a = (a - 128) * 1.05 + 128
    if VIG is None:
        yy, xx = np.mgrid[0:ch, 0:cw]
        r = np.sqrt(((xx - cw / 2) / (cw / 2)) ** 2 + ((yy - ch / 2) / (ch / 2)) ** 2)
        VIG = (1 - 0.20 * np.clip(r - 0.35, 0, 1) ** 1.5).astype(np.float32)[:, :, None]
    return np.clip(a * VIG, 0, 255).astype(np.uint8)[:, :, ::-1].copy()


def zoom_frame(can, p, idx):
    """One continuous slow push in (even cues) or out (odd cues) with a faint sideways drift, over the whole cue."""
    import cv2
    s0, s1 = (1.0, 1.09) if idx % 2 == 0 else (1.09, 1.0)
    s = s0 + (s1 - s0) * p
    dx = (p - 0.5) * (30 if idx % 4 < 2 else -30)
    cx = 1056 + dx
    cy = 594
    k = (W / 2112.0) * s
    M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
    return cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_LINEAR)


# ------------------------------------------------------------------ captions + subtitles
def phrases(lines):
    out = []
    for c in lines:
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


def en_phrases(lines, en):
    out = []
    for c in lines:
        txt = en[str(c["k"])].strip()
        parts = [p for p in re.split(r"(?<=[.?!])\s+", txt) if p]
        chunks, cur = [], ""
        for p in parts:
            if cur and len(cur) + len(p) + 1 > 80:
                chunks.append(cur); cur = p
            else:
                cur = (cur + " " + p).strip()
        if cur:
            chunks.append(cur)
        tot = sum(len(x) for x in chunks)
        t = c["start_s"]
        for x in chunks:
            d = (c["end_s"] - c["start_s"]) * len(x) / tot
            out.append({"t0": t, "t1": t + d, "text": x}); t += d
    return out


def wrap2(s, width=42):
    if len(s) <= width:
        return s
    mid = len(s) // 2
    cut = min((m.start() for m in re.finditer(" ", s)), key=lambda i: abs(i - mid))
    return s[:cut] + "\n" + s[cut + 1:]


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(path, phr, wrap=False, splice_at=None):
    sh = (lambda t: t + (BUMPER_S if splice_at is not None and t >= splice_at - 1e-6 else 0.0))
    with open(path, "w", encoding="utf8") as f:
        for i, p in enumerate(phr, 1):
            f.write(f"{i}\n{srt_time(sh(p['t0']))} --> {srt_time(sh(p['t1'] + 0.05))}\n{wrap2(p['text']) if wrap else p['text']}\n\n")


def ass_t(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass(phr, cues, kinds, hf_ids, run_total):
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,46,&H00FFFFFF,&H00FFFFFF,&HD00C0A0A,&HD00C0A0A,-1,0,0,0,100,100,0,0,3,14,0,2,60,60,52,1",
           "Style: Honest,Noto Sans Tamil,30,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,1,40,40,168,1"]
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in phr:
        if p["t0"] < run_total:
            ev.append(f"Dialogue: 0,{ass_t(p['t0'] - 0.02)},{ass_t(min(run_total, p['t1'] + 0.05))},Cap,,0,0,0,,{p['text']}")
    for c in cues:                                  # honesty label under every picture (never over an insert)
        if c["id"] in hf_ids or c["t0"] >= run_total:
            continue
        k = kinds[c["id"]]
        txt = HONESTY if k.startswith("flow") else (STANDIN if c["id"] in STANDINS else None)
        if txt:
            ev.append(f"Dialogue: 1,{ass_t(c['t0'])},{ass_t(min(c['t1'], run_total))},Honest,,0,0,0,,{txt}")
    os.makedirs(os.path.join(WORK, "fonts"), exist_ok=True)
    import shutil
    shutil.copy(FONT, os.path.join(WORK, "fonts", "NotoSansTamil-Bold.ttf"))
    open(os.path.join(WORK, "subs.ass"), "w", encoding="utf-8-sig").write(chr(10).join(hdr + ev) + chr(10))


def lufs(p):
    e = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def splice_time(cues, hf_ids):
    for c in cues:
        if c["t0"] >= INTRO_AFTER_S - 5 and c["id"] not in hf_ids:
            return c["t0"]
    return None


# ------------------------------------------------------------------ main
def main():
    import cv2
    lines, audio, total = build_ledger()
    rows = parse_rows()
    cues = build_cues(lines, total, rows)
    imgs, hfs, miss = check_pictures(cues)
    n_img_cues = len(cues) - sum(1 for c in cues if json.load(open(os.path.join(FINAL, "CUE_FILES.json"), encoding="utf8"))[c["id"]]["kind"] == "hf")
    print(f"{SLUG}: {len(cues)} cues ({n_img_cues} picture cues, {len(cues) - n_img_cues} HyperFrames), narration {total:.1f} s ({total / 60:.2f} min), "
          f"pictures found {len(imgs)} / {n_img_cues}, distinct files {len(imgs)}, HF found {len(hfs)}", flush=True)
    if miss:
        print("SHORTFALL (" + str(len(miss)) + "): " + "; ".join(f"cue {a}: {b}" for a, b in miss), flush=True)
    long_cues = [(c["id"], round(c["t1"] - c["t0"], 1)) for c in cues if c["t1"] - c["t0"] > MAX_HOLD_S and c["id"] not in hfs]
    if long_cues:
        print("LONG HOLDS (> %.0f s): %s" % (MAX_HOLD_S, long_cues), flush=True)
    narr = os.path.join(PROJ, "voice", "narration.wav")
    write_wav(narr, audio)
    json.dump([{"k": c["k"], "text": c["text"], "start_s": round(c["start_s"], 3), "end_s": round(c["end_s"], 3)} for c in lines],
              open(os.path.join(PROJ, "voice", "ledger.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    cf = json.load(open(os.path.join(FINAL, "CUE_FILES.json"), encoding="utf8"))
    kinds = {c["id"]: cf[c["id"]]["kind"] for c in cues}
    sp = None if NO_INTRO else splice_time(cues, set(hfs))
    # HF duration vs cue span
    for cid, f in hfs.items():
        c = next(x for x in cues if x["id"] == cid)
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
        d = float(r.stdout.strip() or 0)
        flag = "" if abs(d - (c["t1"] - c["t0"])) < 1.5 else "   <-- differs from cue span"
        print(f"  HF {cid}: file {d:.1f} s, cue span {c['t1'] - c['t0']:.1f} s{flag}")
    phr = phrases(lines)
    write_srt(os.path.join(PROJ, SLUG + ".ta.srt"), phr, splice_at=sp)
    en_f = os.path.join(ROOT, "tools", f"{SLUG}_en_lines.json")
    if os.path.exists(en_f):
        en = json.load(open(en_f, encoding="utf8"))
        bad = [c["k"] for c in lines if str(c["k"]) not in en]
        if bad:
            raise SystemExit(f"STOP: English lines missing for {bad[:20]}")
        write_srt(os.path.join(PROJ, SLUG + ".en.srt"), en_phrases(lines, en), wrap=True, splice_at=sp)
    else:
        print("WARNING: no English lines file", en_f)
    print("bumper splice at", None if sp is None else f"{sp:.1f}s", flush=True)
    json.dump({"total_s": round(total, 2), "bumper_at_s": sp, "cues": [dict(c, file=(imgs.get(c["id"]) or (hfs.get(c["id"]),))[0]) for c in cues]},
              open(os.path.join(WORK, "shot_plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    if miss or long_cues:
        raise SystemExit("STOP: shortfall or long hold above. The render waits; nothing is filled with a repeat.")
    if PLAN:
        print("PLAN OK: every cue has its own picture / insert.")
        return
    run_total = min(total, LIMIT) if LIMIT else total
    write_ass(phr, cues, kinds, set(hfs), run_total)
    nfr = int(round(run_total * FPS))
    segdir = os.path.join(WORK, "seg" + ("_test" if LIMIT else ""))
    os.makedirs(segdir, exist_ok=True)
    # frame -> cue via cumulative clock
    bounds = [int(round(c["t0"] * FPS)) for c in cues] + [int(round(total * FPS))]
    cap, cur_hf = None, None
    can, cur_id = None, None
    segs = []
    for s0 in range(0, nfr, SEG_FRAMES):
        s1 = min(nfr, s0 + SEG_FRAMES)
        out = os.path.join(segdir, f"seg_{s0 // SEG_FRAMES:03d}.mp4")
        segs.append(out)
        if os.path.exists(out):
            print("segment kept", os.path.basename(out), flush=True); continue
        tmp = out + ".tmp.mp4"
        pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-g", "60", tmp], stdin=subprocess.PIPE)
        ci = max(0, np.searchsorted(bounds, s0, side="right") - 1)
        for fi in range(s0, s1):
            while ci + 1 < len(cues) and fi >= bounds[ci + 1]:
                ci += 1
            c = cues[ci]
            t = fi / FPS
            p = min(1.0, max(0.0, (fi - bounds[ci]) / max(1, bounds[ci + 1] - bounds[ci])))
            if c["id"] in hfs:
                if cur_hf != c["id"]:
                    if cap is not None:
                        cap.release()
                    cap, cur_hf, last = cv2.VideoCapture(hfs[c["id"]]), c["id"], None
                ok, f2 = cap.read()
                if ok:
                    last = f2 if f2.shape[1] == W else cv2.resize(f2, (W, H), interpolation=cv2.INTER_AREA)
                fr = last if last is not None else np.zeros((H, W, 3), np.uint8)
            else:
                if cur_id != c["id"]:
                    can = prep_canvas(imgs[c["id"]][0]); cur_id = c["id"]
                fr = zoom_frame(can, p, ci)
            if t > run_total - 1.5:
                fr = (fr.astype(np.float32) * max(0, (run_total - t) / 1.5)).astype(np.uint8)
            pipe.stdin.write(fr.tobytes())
        pipe.stdin.close(); pipe.wait()
        assert pipe.returncode == 0
        os.replace(tmp, out)
        print(f"segment done {os.path.basename(out)} (frames {s0}-{s1} of {nfr}, {s1 / FPS:.0f}s of {run_total:.0f}s)", flush=True)
    lst = os.path.join(segdir, "list.txt")
    open(lst, "w").write("".join(f"file '{p.replace(chr(92), '/')}'\n" for p in segs))
    vid = os.path.join(WORK, "video_only.mp4" if not LIMIT else "video_test.mp4")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    print("video_only done", vid, flush=True)
    bed = "music/drone_G.wav"
    gain = lufs(narr) - 17.0 - lufs(bed)
    final = os.path.join(PROJ, SLUG + (".mp4" if not LIMIT else "_TEST.mp4"))
    ftmp = final + ".tmp.mp4"
    mix = (f"[1:a]volume={gain:.2f}dB,atrim=0:{run_total:.2f},afade=t=in:st=0:d=3,afade=t=out:st={max(0, run_total - 4):.2f}:d=4[bed];"
           f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[am];")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", os.path.join(ROOT, bed), "-i", vid]
    if sp is not None and sp < run_total - 5:
        cmd += ["-i", os.path.join(ROOT, BUMPER)]
        fc = (mix + f"[am]aresample=48000,aformat=channel_layouts=stereo,asplit[a1][a2];"
              f"[a1]atrim=0:{sp:.3f},asetpts=PTS-STARTPTS[aA];[a2]atrim={sp:.3f},asetpts=PTS-STARTPTS[aC];"
              f"[3:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[aB];"
              f"[2:v]ass=subs.ass:fontsdir=fonts,fps={FPS},split[v1][v2];"
              f"[v1]trim=0:{sp:.3f},setpts=PTS-STARTPTS[vA];[v2]trim={sp:.3f},setpts=PTS-STARTPTS[vC];"
              f"[3:v]scale={W}:{H},fps={FPS},setsar=1,format=yuv420p,setpts=PTS-STARTPTS[vB];"
              f"[vA]format=yuv420p[vA2];[vC]format=yuv420p[vC2];"
              f"[vA2][aA][vB][aB][vC2][aC]concat=n=3:v=1:a=1[v][a]")
    else:
        fc = mix + f"[2:v]ass=subs.ass:fontsdir=fonts[v];[am]anull[a]"
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", ftmp]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=WORK)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    os.replace(ftmp, final)
    print("FINAL", final, flush=True)


if __name__ == "__main__":
    main()
