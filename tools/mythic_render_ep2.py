# -*- coding: utf-8 -*-
"""Ink of the Gods (English) long-video renderer. One unique image per cue, steady push-in, burned English captions, soft drone bed.
    python tools\mythic_render.py chiranjeevis [--plan] [--limit SECONDS]
Out: D:\\Claude Project\\Mythic\\<slug>\\out\\<slug>.mp4 and <slug>.en.srt"""
import glob, hashlib, os, re, subprocess, sys, wave, shutil, json, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
import cv2, numpy as np
from PIL import Image
SLUG = sys.argv[1]; PLAN = "--plan" in sys.argv
LIMIT = float(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0.0
PROJ = os.path.join(r"D:\Claude Project\Mythic", SLUG); OUT = os.path.join(PROJ, "out"); WORK = os.path.join(OUT, "work")
os.makedirs(WORK, exist_ok=True)
W, H, FPS, SR = 1920, 1080, 30, 24000
GAP0, GAP = 0.6, 0.5


def read_wav(p):
    with wave.open(p) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1, p
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def spoken():
    out = {}
    for l in open(os.path.join(PROJ, "NARRATION.md"), encoding="utf8"):
        if l.startswith("## Chapter map"):
            break
        m = re.match(r"\|\s*(\d+)\s*\|(.*)\|[^|]*\|\s*$", l)
        if m:
            out[int(m.group(1))] = m.group(2).strip()
    return out


def ledger():
    sp = spoken(); cues = []; parts = []; t = 0.0
    n = len(sp); assert sorted(sp) == list(range(1, n + 1))
    for i in range(1, n + 1):
        p = os.path.join(PROJ, "voice", f"cue_{i:02d}.wav")
        if not os.path.exists(p):
            raise SystemExit(f"STOP: missing {p}")
        a = read_wav(p); h = SR // 100
        rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
        idx = np.where(20 * np.log10(rms) > -45)[0]
        a = a[max(0, idx[0] * h - int(.06 * SR)):min(len(a), (idx[-1] + 1) * h + int(.12 * SR))]
        g = GAP0 if i == 1 else GAP
        parts.append(np.zeros(int(g * SR), np.float32)); t += g
        d = len(a) / SR; cues.append({"n": i, "text": sp[i], "t0": t, "t1": t + d}); parts.append(a); t += d
    parts.append(np.zeros(int(2.0 * SR), np.float32)); t += 2.0
    return cues, np.concatenate(parts), t


def images(n):
    fs = {}
    for f in glob.glob(os.path.join(PROJ, "clean", "ch2_*.jpg")):
        m = re.match(r"ch2_(\d+)_", os.path.basename(f))
        if m:
            fs[int(m.group(1))] = f
    missing = [i for i in range(1, n + 1) if i not in fs]
    if missing:
        raise SystemExit(f"STOP: cues without an image: {missing}")
    seen = {}
    for i in range(1, n + 1):
        h = hashlib.md5(open(fs[i], "rb").read()).hexdigest()
        if h in seen:
            raise SystemExit(f"STOP: cue {i} image duplicates cue {seen[h]}")
        seen[h] = i
    return [fs[i] for i in range(1, n + 1)]


def phrases(cues):
    out = []
    for c in cues:
        ws = c["text"].split(); wt = np.array([len(w) + (4 if re.search(r"[.?!,:;]$", w) else 0) for w in ws], float)
        edges = c["t0"] + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * (c["t1"] - c["t0"])
        cur, ch, s = [], 0, 0
        for k, w in enumerate(ws):
            cur.append(w); ch += len(w) + 1
            if k == len(ws) - 1 or ch > 42 or (re.search(r"[.?!,:;]$", w) and ch > 18):
                out.append({"t0": edges[s], "t1": edges[k + 1], "text": " ".join(cur)}); cur, ch, s = [], 0, k + 1
    for a, b in zip(out, out[1:]):
        if 0 < b["t0"] - a["t1"] < 0.5:
            a["t1"] = b["t0"]
    return out


def st(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def at(t):
    cs = int(round(max(0, t) * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass(phr, total):
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Arial,48,&H00FFFFFF,&H00FFFFFF,&HC80C0A0A,&HC80C0A0A,-1,0,0,0,100,100,0,0,3,12,0,2,80,80,56,1", "", "[Events]",
           "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    ev = [f"Dialogue: 0,{at(p['t0'] - .02)},{at(min(total, p['t1'] + .05))},Cap,,0,0,0,,{p['text']}" for p in phr if p["t0"] < total]
    open(os.path.join(WORK, "subs.ass"), "w", encoding="utf-8-sig").write("\n".join(hdr + ev) + "\n")


def prep(path):
    cw, ch = 2112, 1188
    im = Image.open(path).convert("RGB")
    g = np.array(im); h0, w0 = g.shape[:2]; mk = np.zeros((h0, w0), np.uint8)   # Flow sparkle, bottom right (0.959 W, 0.926 H)
    cv2.circle(mk, (int(0.930 * w0), int(0.874 * h0)), int(0.023 * w0), 255, -1)
    im = Image.fromarray(cv2.inpaint(g, mk, 5, cv2.INPAINT_TELEA)); sc = max(cw / im.width, ch / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x0, y0 = (im.width - cw) // 2, (im.height - ch) // 2
    return np.asarray(im.crop((x0, y0, x0 + cw, y0 + ch)))[:, :, ::-1].copy()


def frame(can, p):
    s = 1.0 + 0.10 * p; k = (W / 2112.0) * s
    return cv2.warpAffine(can, np.float32([[k, 0, W / 2 - k * 1056], [0, k, H / 2 - k * 594]]), (W, H), flags=cv2.INTER_LINEAR)


def lufs(p):
    e = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


cues, audio, total = ledger(); imgs = images(len(cues))
bounds = [0.0] + [(cues[i]["t1"] + cues[i + 1]["t0"]) / 2 for i in range(len(cues) - 1)] + [total]
holds = [bounds[i + 1] - bounds[i] for i in range(len(cues))]
print(f"{len(cues)} cues, {len(set(imgs))} distinct images = cues; total {total:.1f}s ({total/60:.2f} min); longest hold {max(holds):.1f}s", flush=True)
json.dump([{"cue": i + 1, "t0": round(bounds[i], 2), "t1": round(bounds[i + 1], 2), "image": os.path.basename(imgs[i])} for i in range(len(cues))],
          open(os.path.join(WORK, "shot_plan.json"), "w"), indent=1)
phr = phrases(cues)
with open(os.path.join(OUT, f"{SLUG}.en.srt"), "w", encoding="utf8") as f:
    for i, p in enumerate(phr, 1):
        f.write(f"{i}\n{st(p['t0'])} --> {st(p['t1'] + .05)}\n{p['text']}\n\n")
if PLAN:
    sys.exit()
rt = min(total, LIMIT) if LIMIT else total
write_ass(phr, rt)
narr = os.path.join(WORK, "narration.wav")
with wave.open(narr, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
nfr = int(round(rt * FPS)); vid = os.path.join(WORK, "video_only.mp4" if not LIMIT else "video_test.mp4"); tmp = vid + ".tmp.mp4"
pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-f", "mp4", tmp], stdin=subprocess.PIPE)
bf = [int(round(b * FPS)) for b in bounds]; t_start = time.time()
for ci in range(len(cues)):
    if bf[ci] >= nfr:
        break
    can = prep(imgs[ci]); n = bf[ci + 1] - bf[ci]
    for j in range(n):
        fi = bf[ci] + j
        if fi >= nfr:
            break
        fr = frame(can, j / max(1, n - 1)); t = fi / FPS
        if t > rt - 1.5:
            fr = (fr.astype(np.float32) * max(0, (rt - t) / 1.5)).astype(np.uint8)
        pipe.stdin.write(fr.tobytes())
    done = min(bf[ci + 1], nfr) / FPS
    print(f"cue {ci+1}/{len(cues)} video {done:.0f}s/{rt:.0f}s  speed {done/(time.time()-t_start):.2f}x realtime  at {time.strftime('%H:%M:%S')}", flush=True)
pipe.stdin.close(); pipe.wait(); assert pipe.returncode == 0; os.replace(tmp, vid)
bed = "music/drone_G.wav"; gain = lufs(narr) - 20.0 - lufs(os.path.join(ROOT, bed))
final = os.path.join(OUT, SLUG + (".mp4" if not LIMIT else "_TEST.mp4")); ftmp = final + ".tmp.mp4"
fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{rt:.2f},afade=t=in:st=0:d=3,afade=t=out:st={max(0, rt-4):.2f}:d=4[bed];"
      f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", os.path.join(ROOT, bed), "-i", vid, "-filter_complex", fc,
                    "-vf", "ass=subs.ass", "-map", "2:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-t", f"{rt:.2f}", "-f", "mp4", ftmp], capture_output=True, text=True, cwd=WORK)
if r.returncode:
    raise SystemExit(r.stderr[-1500:])
os.replace(ftmp, final); print("FINAL", final, flush=True)
