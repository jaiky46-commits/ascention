# -*- coding: utf-8 -*-
r"""Ascension Short renderer for Pallavi-voiced Shorts (9:16, 1080x1920): one Flow still per spoken line from the LONG video's Flow folder,
slow push, a closer hard-cut crop on long lines, burned Tamil captions (libass), honesty label, drone bed.  No channel intro.

    .venv\Scripts\python tools\mt_short_render.py murugan-thirukalyanam-short-1
Needs <short>/voice_pallavi/{narration.wav,timing.json} (tools/tk_pallavi_voice.py + tk_pallavi_assemble.py) and PICS below."""
import glob, json, os, re, subprocess, sys
SLUG = sys.argv[1]
LONG_SLUG = SLUG.split("-short-")[0]
sys.argv = [sys.argv[0], LONG_SLUG]          # ascension_render reads argv[1] as its slug
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascension_render as R
import cv2, numpy as np
from PIL import Image

W, H, FPS, SR = 1080, 1920, 30, R.SR
PROJ = os.path.join(R.A, SLUG); WORK = os.path.join(PROJ, "work"); os.makedirs(WORK, exist_ok=True)
FLOW = os.path.join(R.A, LONG_SLUG, "Flow")
# one picture per spoken line (8-hex Flow hash).  Teaser rule: nothing here shows the answer.
PICS = {
    "murugan-thirukalyanam-short-1": ["27e20c2e", "b1721be2", "2d983736", "dab94868", "53b0aa2f", "3ac198f5", "3f7f3c2b"],
    "yali-part1-short-1": ["d4e6fc53", "c8eb1fbe", "0988c781", "ea643f2c", "51991133", "296b30f5", "df23d464", "64d2586c"],
}[SLUG]
VOICE_DIR = "voice_omni" if os.path.isdir(os.path.join(R.A, SLUG, "voice_omni")) else "voice_pallavi"
FOC = [(0.5, 0.5), (0.35, 0.5), (0.65, 0.5)]


def pic(h):
    f = glob.glob(os.path.join(FLOW, f"*{h}*.jpg"))
    if not f:
        raise SystemExit(f"STOP: picture {h} missing")
    return f[0]


def canvas(path):
    im = Image.open(path).convert("RGB")
    cw, ch = 1500, 2667          # 1.39x output, 9:16
    sc = max(cw / im.width, ch / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x0, y0 = (im.width - cw) // 2, (im.height - ch) // 2
    return np.asarray(im.crop((x0, y0, x0 + cw, y0 + ch)))[:, :, ::-1].copy()


def frame(can, p, crop, fx):
    s0, s1 = (1.0, 1.10) if crop == 0 else (1.30, 1.42)
    s = (s0 + (s1 - s0) * p) / 1.39
    cx = 750 + (fx - 0.5) * 1500 * (1 - 1 / (s * 1.39))
    cy = 1333.5
    k = s
    M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
    return cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_LINEAR)


def main():
    led = json.load(open(os.path.join(PROJ, VOICE_DIR, "timing.json"), encoding="utf8"))
    narr = os.path.join(PROJ, VOICE_DIR, "narration.wav")
    a = R.read_wav(narr); total = len(a) / SR + 1.5
    assert len(PICS) == len(led), (len(PICS), len(led))
    cues = []
    for m in led:
        ws = m["text"].split(); wt = np.array([len(w) + (4 if re.search(r"[.?!,:]$", w) else 0) for w in ws], float)
        e = m["start"] + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * m["dur"]
        cues.append({"start_s": m["start"], "end_s": m["start"] + m["dur"], "text": m["text"],
                     "words": [{"text": w, "t0": float(e[i]), "t1": float(e[i + 1])} for i, w in enumerate(ws)]})
    # shots: line i owns [start_i - 0.15 (0 for first), start_{i+1} - 0.15); long lines get a closer second crop
    shots = []
    for i, c in enumerate(cues):
        t0 = 0.0 if i == 0 else cues[i]["start_s"] - 0.15
        t1 = total if i == len(cues) - 1 else cues[i + 1]["start_s"] - 0.15
        n = 1 if t1 - t0 <= 5.0 else 2
        for q in range(n):
            shots.append((t0 + (t1 - t0) * q / n, t0 + (t1 - t0) * (q + 1) / n, pic(PICS[i]), q, FOC[(i + q) % 3][0]))
    phr = R.phrases(cues)
    with open(os.path.join(PROJ, SLUG + ".ta.srt"), "w", encoding="utf8") as f:
        for i, p in enumerate(phr, 1):
            f.write(f"{i}\n{R.srt_time(p['t0'])} --> {R.srt_time(p['t1'] + 0.05)}\n{p['text']}\n\n")
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,54,&H00FFFFFF,&H00FFFFFF,&HD00C0A0A,&HD00C0A0A,-1,0,0,0,100,100,0,0,3,14,0,2,60,60,420,1",
           "Style: Honest,Noto Sans Tamil,30,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,1,40,40,330,1"]
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in phr:
        ev.append(f"Dialogue: 0,{R.ass_t(p['t0'] - 0.02)},{R.ass_t(min(total, p['t1'] + 0.05))},Cap,,0,0,0,,{p['text']}")
    ev.append(f"Dialogue: 0,{R.ass_t(0)},{R.ass_t(total)},Honest,,0,0,0,,{R.HONESTY}")
    os.makedirs(os.path.join(WORK, "fonts"), exist_ok=True)
    import shutil; shutil.copy(R.FONT, os.path.join(WORK, "fonts", "NotoSansTamil-Bold.ttf"))
    open(os.path.join(WORK, "subs.ass"), "w", encoding="utf-8-sig").write(chr(10).join(hdr + ev) + chr(10))
    nfr = int(round(total * FPS)); out = os.path.join(WORK, "video_only.mp4"); tmp = out + ".tmp.mp4"
    pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    si, cur, can = 0, None, None
    for fi in range(nfr):
        t = fi / FPS
        while si + 1 < len(shots) and t >= shots[si + 1][0] - 1e-6:
            si += 1
        s0, s1, p, crop, fx = shots[si]
        if p != cur:
            can, cur = canvas(p), p
        fr = frame(can, min(1, max(0, (t - s0) / max(0.1, s1 - s0))), crop, fx)
        if t > total - 1.0:
            fr = (fr.astype(np.float32) * max(0, (total - t))).astype(np.uint8)
        pipe.stdin.write(fr.tobytes())
    pipe.stdin.close(); pipe.wait(); assert pipe.returncode == 0
    os.replace(tmp, out)
    bed = "music/drone_G.wav"; gain = R.lufs(narr) - 19.0 - R.lufs(bed)
    final = os.path.join(PROJ, SLUG + ".mp4"); ftmp = final + ".tmp.mp4"
    fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{total:.2f},afade=t=in:st=0:d=1,afade=t=out:st={max(0, total - 2):.2f}:d=2[bed];"
          f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", os.path.join(R.ROOT, bed), "-i", out, "-filter_complex", fc,
                        "-vf", "ass=subs.ass:fontsdir=fonts", "-map", "2:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", ftmp], capture_output=True, text=True, cwd=WORK)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    os.replace(ftmp, final); print("FINAL", final, f"{total:.1f}s")


if __name__ == "__main__":
    main()
