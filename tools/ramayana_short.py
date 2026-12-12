# -*- coding: utf-8 -*-
r"""Ramayana-south Part 1 SHORT renderer (9:16, 1080x1920). One still per spoken line, taken from the long video's cleaned Flow stills
(Flow\ or Flow\extras\), panned/zoomed to 9:16. Female Omni voice cache, ASS captions (libass shaping), per-line chip from the NARRATION.md
table, honesty caption, light drone bed, no SFX, no channel intro. Adapted from tools/ascension_short.py.

    .venv\Scripts\python tools\ramayana_short.py 1 --plan        check narration rows, manifest, stills (no render; voice not needed)
    .venv\Scripts\python tools\ramayana_short.py 1 [--limit 20]   render shorts\short1\ramayana-south-part1-short-1.mp4 (+ .ta.srt, .en.srt)
Rules enforced: STOP if a still file is missing, if two lines of a Short use the same picture, or a line is not voiced yet.
"""
import hashlib, json, os, re, subprocess, sys, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
import numpy as np

N = sys.argv[1]
PLAN = "--plan" in sys.argv
LIMIT = float(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0.0
A = r"D:\Claude Project\Ascension"
LONGP = os.path.join(A, "ramayana-south-part1")
VT = r"D:\Claude Project\VoiceTest"
SLUG = f"ramayana-south-part1-short-{N}"
PROJ = os.path.join(LONGP, "shorts", f"short{N}")
WORK = os.path.join(PROJ, "work"); os.makedirs(WORK, exist_ok=True); os.makedirs(os.path.join(PROJ, "voice"), exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 24000
FONT = "fonts/NotoSansTamil-Bold.ttf"
HONESTY = "ஓவியம் – கலைஞரின் கற்பனை"
HONESTY_TRAD = "மரபுக் காட்சி – கலைஞரின் கற்பனை"
TRAD_ART = {1, 2, 4, 5, 7, 12, 13, 14, 16, 17, 18, 22, 23, 24, 27, 28, 33, 35, 39, 43, 44, 45, 51, 52, 53, 57, 59, 65}


def rows():
    raw = open(os.path.join(PROJ, "NARRATION.md"), encoding="utf8").read().splitlines()
    i = next(k for k, l in enumerate(raw) if l.startswith("## /NARRATION"))
    out = []
    for l in raw[i + 1:]:
        if l.startswith("## "):
            break
        l = l.strip().replace("\u201c", "").replace("\u201d", "").replace('"', "")
        if l:
            t, key, chip = [x.strip() for x in l.split(" | ")]
            out.append((t, key, chip))
    return out


def pic(key):
    for d in ("", "extras"):
        f = os.path.join(LONGP, "Flow", d, key + ".jpg")
        if os.path.exists(f):
            return f
    raise SystemExit(f"STOP: still missing for {key}")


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


def check():
    R = rows()
    man = json.load(open(os.path.join(VT, "manifests_female", SLUG + ".json"), encoding="utf8"))
    assert len(man) == len(R) and all(m["text"] == r[0] for m, r in zip(man, R)), "manifest and NARRATION.md differ - voice must be regenerated"
    keys = [r[1] for r in R]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup:
        raise SystemExit(f"STOP: a picture is used twice in this Short: {dup}")
    h = set()
    for k in keys:
        f = pic(k)
        md = hashlib.md5(open(f, "rb").read()).hexdigest()
        if md in h:
            raise SystemExit(f"STOP: {k} is the same picture as another line")
        h.add(md)
    return R, man


def ledger(man):
    cues, parts, t = [], [], 0.0
    for i, m in enumerate(man):
        p = os.path.join(VT, "omni_cache_female", m["hash"] + ".wav")
        if not os.path.exists(p):
            raise SystemExit(f"STOP: line {i + 1} not voiced yet: {m['text'][:40]}")
        a = read_wav(p)
        h = SR // 100
        rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
        idx = np.where(20 * np.log10(rms) > -45)[0]
        a = a[max(0, idx[0] * h - int(0.05 * SR)): min(len(a), (idx[-1] + 1) * h + int(0.08 * SR))]
        gap = 0.25 if i == 0 else 0.30
        parts.append(np.zeros(int(gap * SR), np.float32)); t += gap
        dur = len(a) / SR
        ws = m["text"].split()
        wt = np.array([len(w) + (4 if re.search(r"[.?!,:]$", w) else 0) for w in ws], float)
        edges = t + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * dur
        cues.append({"text": m["text"], "start_s": t, "end_s": t + dur,
                     "words": [{"text": w, "t0": float(edges[k]), "t1": float(edges[k + 1])} for k, w in enumerate(ws)]})
        parts.append(a); t += dur
    parts.append(np.zeros(int(1.2 * SR), np.float32)); t += 1.2
    return cues, np.concatenate(parts), t


def canvas(path):
    from PIL import Image
    cw, ch = 3480, 1980
    im = Image.open(path).convert("RGB")
    sc = max(cw / im.width, ch / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x0, y0 = (im.width - cw) // 2, (im.height - ch) // 2
    a = np.asarray(im.crop((x0, y0, x0 + cw, y0 + ch))).astype(np.float32)
    return np.clip((a - 128) * 1.05 + 128, 0, 255).astype(np.uint8)[:, :, ::-1].copy()


def frame(can, p, k):
    import cv2
    ch, cw = can.shape[:2]
    s = 1.0 + 0.07 * p
    vh = ch / s
    vw = vh * 1080 / 1920
    span = max(0.0, cw - vw)
    u = (0.30 + 0.40 * p) if k % 2 == 0 else (0.70 - 0.40 * p)
    x0 = span * u
    y0 = (ch - vh) / 2
    sc = 1920 / vh
    M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
    return cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_LINEAR)


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def ass_t(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def phrases(cues):
    out = []
    for c in cues:
        cur, chars = [], 0
        ws = c["words"]
        for k, w in enumerate(ws):
            cur.append(w); chars += len(w["text"]) + 1
            if k == len(ws) - 1 or chars > 26 or (re.search(r"[.?!…,:]$", w["text"]) and chars > 12):
                out.append({"t0": cur[0]["t0"], "t1": cur[-1]["t1"], "text": " ".join(x["text"] for x in cur)})
                cur, chars = [], 0
    for a, b in zip(out, out[1:]):
        if 0 < b["t0"] - a["t1"] < 0.5:
            a["t1"] = b["t0"]
    return out


def write_ass(phr, cues, R, starts, total):
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,56,&H00FFFFFF,&H00FFFFFF,&HD00C0A0A,&HD00C0A0A,-1,0,0,0,100,100,0,0,3,14,0,2,70,70,330,1",
           "Style: Honest,Noto Sans Tamil,32,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,8,40,40,150,1",
           "Style: Chip,Noto Sans Tamil,40,&H00FFFFFF,&H00FFFFFF,&H14222B91,&H14222B91,-1,0,0,0,100,100,0,0,3,10,0,8,40,40,230,1"]
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in phr:
        if p["t0"] < total:
            ev.append(f"Dialogue: 0,{ass_t(max(0, p['t0'] - 0.02))},{ass_t(min(total, p['t1'] + 0.05))},Cap,,0,0,0,,{p['text']}")
    for i, (t, key, chip) in enumerate(R):
        a, b = starts[i], min(starts[i + 1], total)
        if a >= total:
            break
        n = int(re.match(r"ram1_(\d+)", key).group(1)) if re.match(r"ram1_(\d+)", key) else -1
        ev.append(f"Dialogue: 0,{ass_t(a)},{ass_t(b)},Honest,,0,0,0,,{HONESTY_TRAD if n in TRAD_ART else HONESTY}")
        ev.append(f"Dialogue: 1,{ass_t(a)},{ass_t(b)},Chip,,0,0,0,,{chip}")
    os.makedirs(os.path.join(WORK, "fonts"), exist_ok=True)
    import shutil
    shutil.copy(FONT, os.path.join(WORK, "fonts", "NotoSansTamil-Bold.ttf"))
    open(os.path.join(WORK, "subs.ass"), "w", encoding="utf-8-sig").write(chr(10).join(hdr + ev) + chr(10))


def lufs(p):
    e = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def main():
    R, man = check()
    print(f"short {N}: {len(R)} lines, {len(set(r[1] for r in R))} distinct stills (one per line, no repeats), {sum(len(r[0].split()) for r in R)} words", flush=True)
    if PLAN:
        done = sum(os.path.exists(os.path.join(VT, "omni_cache_female", m["hash"] + ".wav")) for m in man)
        print(f"voiced lines: {done}/{len(man)}")
        return
    import cv2
    cues, audio, total = ledger(man)
    narr = os.path.join(PROJ, "voice", "narration.wav")
    write_wav(narr, audio)
    run_total = min(total, LIMIT) if LIMIT else total
    print(f"{total:.1f} s", flush=True)
    phr = phrases(cues)
    with open(os.path.join(PROJ, SLUG + ".ta.srt"), "w", encoding="utf8") as f:
        for i, p in enumerate(phr, 1):
            f.write(f"{i}\n{srt_time(p['t0'])} --> {srt_time(p['t1'] + 0.05)}\n{p['text']}\n\n")
    en = json.load(open(os.path.join(ROOT, "tools", "ramayana_shorts_part1_en.json"), encoding="utf8"))[N]
    assert len(en) == len(cues)
    with open(os.path.join(PROJ, SLUG + ".en.srt"), "w", encoding="utf8") as f:
        for i, (c, e) in enumerate(zip(cues, en), 1):
            mid = len(e) // 2
            cut = min((m.start() for m in re.finditer(" ", e)), key=lambda k: abs(k - mid)) if len(e) > 40 else None
            txt = e if cut is None else e[:cut] + "\n" + e[cut + 1:]
            f.write(f"{i}\n{srt_time(c['start_s'])} --> {srt_time(c['end_s'] + 0.05)}\n{txt}\n\n")
    starts = [0.0] + [c["start_s"] - 0.15 for c in cues[1:]] + [total]
    write_ass(phr, cues, R, starts, run_total)
    nfr = int(round(run_total * FPS))
    out = os.path.join(WORK, "video_only.mp4"); tmp = out + ".tmp.mp4"
    pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    si, can = -1, None
    for fi in range(nfr):
        t = fi / FPS
        while si + 1 < len(cues) and t >= starts[si + 1] - 1e-6:
            si += 1
            can = canvas(pic(R[si][1]))
        p = min(1, max(0, (t - starts[si]) / max(0.1, starts[si + 1] - starts[si])))
        fr = frame(can, p, si)
        if t > run_total - 1.0:
            fr = (fr.astype(np.float32) * max(0, run_total - t)).astype(np.uint8)
        pipe.stdin.write(fr.tobytes())
    pipe.stdin.close(); pipe.wait()
    assert pipe.returncode == 0
    os.replace(tmp, out)
    bed = "music/drone_G.wav"
    gain = lufs(narr) - 17.0 - lufs(bed)
    final = os.path.join(PROJ, SLUG + (".mp4" if not LIMIT else "_TEST.mp4")); ftmp = final + ".tmp.mp4"
    fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{run_total:.2f},afade=t=in:st=0:d=1,afade=t=out:st={max(0, run_total - 2.5):.2f}:d=2.5[bed];"
          f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", os.path.join(ROOT, bed), "-i", out, "-filter_complex", fc,
                        "-vf", "ass=subs.ass:fontsdir=fonts", "-map", "2:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-t", f"{run_total:.2f}", ftmp], capture_output=True, text=True, cwd=WORK)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    os.replace(ftmp, final)
    print("FINAL", final, flush=True)


if __name__ == "__main__":
    main()
