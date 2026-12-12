# -*- coding: utf-8 -*-
r"""Ascension Part 1 SHORT renderer (9:16, 1080x1920). One Flow still per spoken line, taken from the matching LONG video's Flow folder and
panned/zoomed to 9:16. Same voice cache, captions (ASS/libass), honesty label and drone bed as the long renderer. No channel intro.

    .venv\Scripts\python tools\ascension_short.py thiruvannamalai-part1-short-1 [--limit N]
"""
import json, os, re, subprocess, sys
sys.argv_slug = sys.argv[1]
import ascension_render as R          # same folder; main() is not run on import
import cv2
import numpy as np
from PIL import Image

SLUG = sys.argv[1]
LIMIT = float(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0.0
PROJ = os.path.join(R.A, SLUG)
LONG = os.path.join(R.A, "deepam-row", "flow") if SLUG.startswith("deepam") else os.path.join(R.A, "thanjavur-big-temple" if SLUG.startswith("thanjavur") else "thiruvannamalai-part1", "Flow")
WORK = os.path.join(PROJ, "work"); os.makedirs(WORK, exist_ok=True); os.makedirs(os.path.join(PROJ, "voice"), exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, R.SR
# one picture per spoken line (numbers = Flow file prefix in the long video); no picture shows a Part 2 answer
PICS = {
    "thiruvannamalai-part1-short-1": [5, 1, 6, 9, 10, 16, 15, 28, 21, 57, 24, 58, 38],
    "thiruvannamalai-part1-short-2": [27, 19, 20, 12, 16, 13, 18, 15, 22, 25, 14, 10, 5],
    "thiruvannamalai-part1-short-3": [1, 38, 32, 2, 35, 30, 31, 34, 37, 39, 36, 3],
    "thiruvannamalai-part1-short-4": [44, 41, 45, 40, 46, 43, 42, 47, 36, 56, 49, 38],
    "deepam-row-short-1": [8, 10, 37, 18, 23, 63, 38, 11],
    "deepam-row-short-2": [43, 44, 51, 45, 52, 46, 55, 56],
    "deepam-row-short-3": [12, 13, 14, 20, 15, 34, 60],
    "thanjavur-big-temple-short-1": [2, 9, 60, 27, 8, 35, 53, 89, 1, 43, 19, 59, 3, 7, 97, 100],
    "thanjavur-big-temple-short-2": [10, 75, 14, 57, 24, 74, 13, 72, 76, 83, 84, 69, 78, 97, 100],
    "thanjavur-big-temple-short-3": [27, 29, 6, 56, 67, 70, 15, 65, 63, 69, 64, 66, 71, 68, 97, 100],
    "thanjavur-big-temple-short-4": [54, 55, 53, 57, 33, 22, 21, 20, 59, 58, 56, 19, 97, 100],
    "thanjavur-big-temple-short-5": [17, 8, 27, 29, 15, 31, 33, 32, 92, 93, 94, 30, 97, 100],
    "thanjavur-big-temple-short-6": [83, 69, 84, 24, 86, 7, 13, 88, 78, 82, 76, 98, 97, 100],
    "thanjavur-big-temple-short-7": [89, 19, 98, 16, 53, 21, 22, 20, 23, 26, 95, 25, 97, 100],
}[SLUG]


def pic(n):
    if SLUG.startswith("deepam"):
        return os.path.join(LONG, "dr_%02d.png" % n)
    import glob, hashlib
    fs = sorted(glob.glob(os.path.join(LONG, (f"th_{n:02d}_*.jpg" if SLUG.startswith("thanjavur") else f"{n}_*.jpg"))))
    if not fs:
        raise SystemExit(f"STOP: Flow picture {n} missing in the long video folder")
    return fs[0]


def ledger():
    man = json.load(open(os.path.join(R.VT, "manifests", SLUG + ".json"), encoding="utf8"))
    cues, parts, t = [], [], 0.0
    for i, m in enumerate(man):
        p = os.path.join(R.VT, "omni_cache", m["hash"] + ".wav")
        if not os.path.exists(p):
            raise SystemExit(f"STOP: line not voiced yet: {m['text'][:40]}")
        a = R.read_wav(p)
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
    cw, ch = 3480, 1980                                   # 16:9-ish source scaled to cover a 1.03x taller canvas
    im = Image.open(path).convert("RGB")
    sc = max(cw / im.width, ch / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x0, y0 = (im.width - cw) // 2, (im.height - ch) // 2
    a = np.asarray(im.crop((x0, y0, x0 + cw, y0 + ch))).astype(np.float32)
    a = np.clip((a - 128) * 1.05 + 128, 0, 255).astype(np.uint8)
    return a[:, :, ::-1].copy()


def frame(can, p, k):
    """Slow pan across the picture (direction alternates per shot) with a gentle push-in."""
    ch, cw = can.shape[:2]
    s = 1.0 + 0.07 * p
    vw, vh = 1080 / s * (ch / 1920) * 1.0, ch / s
    vw = vh * 1080 / 1920
    span = max(0.0, cw - vw)
    u = (0.30 + 0.40 * p) if k % 2 == 0 else (0.70 - 0.40 * p)
    x0 = span * u
    y0 = (ch - vh) / 2
    sc = 1920 / vh
    M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
    return cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_LINEAR)


def write_ass(phr, total):
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,56,&H00FFFFFF,&H00FFFFFF,&HD00C0A0A,&HD00C0A0A,-1,0,0,0,100,100,0,0,3,14,0,2,70,70,330,1",
           "Style: Honest,Noto Sans Tamil,32,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,8,40,40,150,1"]
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in phr:
        if p["t0"] < total:
            ev.append(f"Dialogue: 0,{R.ass_t(max(0, p['t0'] - 0.02))},{R.ass_t(min(total, p['t1'] + 0.05))},Cap,,0,0,0,,{p['text']}")
    ev.append(f"Dialogue: 0,{R.ass_t(0)},{R.ass_t(total)},Honest,,0,0,0,,{R.HONESTY}")
    os.makedirs(os.path.join(WORK, "fonts"), exist_ok=True)
    import shutil
    shutil.copy(R.FONT, os.path.join(WORK, "fonts", "NotoSansTamil-Bold.ttf"))
    open(os.path.join(WORK, "subs.ass"), "w", encoding="utf-8-sig").write(chr(10).join(hdr + ev) + chr(10))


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


def main():
    cues, audio, total = ledger()
    assert len(cues) == len(PICS), (len(cues), len(PICS))
    narr = os.path.join(PROJ, "voice", "narration.wav")
    R.write_wav(narr, audio)
    run_total = min(total, LIMIT) if LIMIT else total
    print(f"{len(cues)} cues, {total:.1f} s, one picture per line", flush=True)
    phr = phrases(cues)
    with open(os.path.join(PROJ, SLUG + ".ta.srt"), "w", encoding="utf8") as f:
        for i, p in enumerate(phr, 1):
            f.write(f"{i}\n{R.srt_time(p['t0'])} --> {R.srt_time(p['t1'] + 0.05)}\n{p['text']}\n\n")
    write_ass(phr, run_total)
    starts = [0.0] + [c["start_s"] - 0.15 for c in cues[1:]] + [total]
    nfr = int(round(run_total * FPS))
    out = os.path.join(WORK, "video_only.mp4"); tmp = out + ".tmp.mp4"
    pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    si, can = -1, None
    for fi in range(nfr):
        t = fi / FPS
        while si + 1 < len(cues) and t >= starts[si + 1] - 1e-6:
            si += 1
            can = canvas(pic(PICS[si]))
        p = min(1, max(0, (t - starts[si]) / max(0.1, starts[si + 1] - starts[si])))
        fr = frame(can, p, si)
        if t > run_total - 1.0:
            fr = (fr.astype(np.float32) * max(0, run_total - t)).astype(np.uint8)
        pipe.stdin.write(fr.tobytes())
    pipe.stdin.close(); pipe.wait()
    assert pipe.returncode == 0
    os.replace(tmp, out)
    bed = "music/drone_G.wav"
    gain = R.lufs(narr) - 17.0 - R.lufs(bed)
    final = os.path.join(PROJ, SLUG + (".mp4" if not LIMIT else "_TEST.mp4")); ftmp = final + ".tmp.mp4"
    fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{run_total:.2f},afade=t=in:st=0:d=1,afade=t=out:st={max(0, run_total - 2.5):.2f}:d=2.5[bed];"
          f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", os.path.join(R.ROOT, bed), "-i", out, "-filter_complex", fc,
                        "-vf", "ass=subs.ass:fontsdir=fonts", "-map", "2:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-t", f"{run_total:.2f}", ftmp], capture_output=True, text=True, cwd=WORK)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    os.replace(ftmp, final)
    print("FINAL", final, flush=True)


if __name__ == "__main__":
    main()
