r"""Sabarimala stories Shorts (A1 = wristband girl, B1 = arrow + waiting goddess): vertical 1080x1920 render.
Kumar narration + photos/Flow stills (smooth cv2 zoom, 9:16 cover crop with per-image bias_x) + quiet spiritual pad,
burned Tamil captions from word timings, hook title on the first cue. No bumper.

    .venv\Scripts\python tools\sabari_stories_short_render.py a [--plan]
    .venv\Scripts\python tools\sabari_stories_short_render.py b [--plan]

Inputs in D:\Claude Project\Ayyappan\sabarimala-stories-<x>-short-1\ : voice\timing_ledger.json + narration.wav, SHOTS.json, EN.md.
Picture names resolve like tools/sabari_stories_render.py. Every picture once per Short (checked); stops on a shortfall.
"""
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.stdout.reconfigure(encoding="utf-8")
FF = glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))
os.environ["PATH"] = os.pathsep.join(FF) + os.pathsep + os.environ["PATH"]
from PIL import Image, ImageOps

X = sys.argv[1].lower()
assert X in ("a", "b")
AY = r"D:\Claude Project\Ayyappan"
SLUG = f"sabarimala-stories-{X}-short-1"
P = os.path.join(AY, SLUG)
OUT = os.path.join(P, "final")
WORK = os.path.join(P, "work")
SEG = os.path.join(WORK, "seg")
LIB = os.path.join(AY, "sabarimala-routes", "footage")
MUSIC = os.path.join(ROOT, "music", "spiritual_pad.mp3")
W, H, FPS = 1080, 1920, 30
CW, CH = 1296, 2304            # canvas 1.2x
MAXHOLD = 5.0
PLAN = "--plan" in sys.argv
CFG = json.load(open(os.path.join(P, "SHOTS.json"), encoding="utf-8"))
led = json.load(open(os.path.join(P, "voice", "timing_ledger.json"), encoding="utf-8"))
cues, TOTAL = led["cues"], led["total_s"]
VOICE = os.path.join(P, "voice", "narration.wav")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stderr[-2500:])
        raise SystemExit(f"ffmpeg failed: {' '.join(cmd[:6])}")


def probe_dur(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
    return float(r.stdout.strip())


def ts(t):
    t = max(t, 0)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    ms = min(999, int(round((s - int(s)) * 1000)))
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{ms:03d}"


def ass_ts(t):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def item_path(name):
    if name.startswith("v:"):
        _, n, off = name.split(":")
        return os.path.join(LIB, "video", n + ".webm"), float(off)
    base = name
    d = None
    if re.match(r"^(G\d\d|GA)$", base):
        d = os.path.join(AY, "sabarimala-stories-a")
    elif re.match(r"^(F\d\d|CA|CB)$", base):
        d = os.path.join(AY, "sabarimala-stories-b")
    if d:
        c = os.path.join(d, "flow_clean", base + ".png")
        return (c if os.path.exists(c) else os.path.join(d, "flow", base + ".png")), 0.0
    if re.match(r"^A\d\d_", base):
        hits = glob.glob(os.path.join(AY, "sabarimala-stories-a", "footage_a", "photo", base + ".*"))
        return (hits[0] if hits else base), 0.0
    if re.match(r"^N\d\d_", base):
        hits = glob.glob(os.path.join(AY, "sabarimala-stories-b", "footage_new", "photo", base + ".*"))
        return (hits[0] if hits else base), 0.0
    return os.path.join(LIB, "prep", base + ".jpg"), 0.0


def plan():
    segs, missing, used, dup = [], [], set(), []
    for i, c in enumerate(cues):
        take = CFG["pools"].get(str(i), [])
        for x in take:
            if x in used:
                dup.append((i, x))
            used.add(x)
        if not take:
            missing.append(i)
            continue
        d = (c["end_s"] - c["start_s"]) / len(take)
        for x in take:
            pth, off = item_path(x)
            parts = 2 if (d > MAXHOLD and not x.startswith("v:")) else 1
            for p in range(parts):
                segs.append({"kind": "video" if x.startswith("v:") else "photo", "src": pth, "dur": d / parts, "off": off, "cue": i, "id": x,
                             "crop": p, "bx": CFG.get("bias_x", {}).get(x, 0.5)})
    return segs, missing, dup


def canvas(src, dst, bx):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    w, h = im.size
    sc = max(CW / w, CH / h)
    im = im.resize((math.ceil(w * sc), math.ceil(h * sc)), Image.LANCZOS)
    x = int(round((im.width - CW) * bx))
    y = (im.height - CH) // 2
    im.crop((x, y, x + CW, y + CH)).save(dst, quality=93)


def kb_smooth(cv, n, k, crop, enc):
    import cv2
    import numpy as np
    img = cv2.imread(cv)
    ch, cw = img.shape[:2]
    z0, z1 = (1.0, 1.10) if k % 2 == 0 else (1.10, 1.0)
    if crop:
        z0, z1 = z0 + 0.15, z1 + 0.15
    dy = [0, -1, 1, 0][k % 4] * 0.025
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + enc,
                         stdin=subprocess.PIPE)
    for f in range(n):
        u = f / max(1, n - 1)
        e = u * u * (3 - 2 * u) * 0.35 + u * 0.65
        z = z0 + (z1 - z0) * e
        vw, vh = cw / z, ch / z
        x0 = (cw - vw) / 2
        y0 = (ch - vh) / 2 + dy * ch * e
        sc = W / vw
        M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
        p.stdin.write(cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed (kb_smooth)")


def render_seg(i, s, n):
    out = os.path.join(SEG, f"s{i:03d}.mp4")
    st = os.path.getmtime(s["src"])
    key = f"{s['src']}|{st}|{n}|{s['crop']}|{s['off']}|{i % 4}|{s['bx']}"
    if os.path.exists(out) and os.path.exists(out + ".key") and open(out + ".key", encoding="utf-8").read() == key:
        return out
    enc = ["-r", str(FPS), "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"]
    if s["kind"] == "video":
        norm = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(s["off"]), "-i", s["src"], "-vf", f"{norm},tpad=stop_mode=clone:stop_duration=10"] + enc)
    else:
        cv = os.path.join(WORK, "canvas", os.path.splitext(os.path.basename(s["src"]))[0] + f"_{int(st)}_{int(s['bx'] * 100)}.jpg")
        if not os.path.exists(cv):
            canvas(s["src"], cv, s["bx"])
        kb_smooth(cv, n, i, s["crop"], enc)
    os.replace(out + ".tmp.mp4", out)
    open(out + ".key", "w", encoding="utf-8").write(key)
    return out


MAXC = 20


def phrases(cue):
    out, cur = [], []

    def flush():
        if cur:
            out.append({"words": [w["text"] for w in cur], "start": cur[0]["offset_s"], "end": cur[-1]["offset_s"] + cur[-1]["duration_s"]})
            cur.clear()
    for w in cue["word_timings"]:
        if cur and len(" ".join([x["text"] for x in cur] + [w["text"]])) > 2 * MAXC:
            flush()
        cur.append(w)
        t = w["text"]
        if t.endswith(("?", "!", ".", ":")) or (t.endswith(",") and len(" ".join(x["text"] for x in cur)) > MAXC):
            flush()
    flush()
    for p in out:
        s = " ".join(p["words"])
        if len(s) > MAXC and len(p["words"]) > 1:
            k = min(range(1, len(p["words"])), key=lambda k: abs(len(" ".join(p["words"][:k])) - len(" ".join(p["words"][k:]))))
            p["lines"] = [" ".join(p["words"][:k]), " ".join(p["words"][k:])]
        else:
            p["lines"] = [s]
    return out


def main():
    segs, missing, dup = plan()
    tot = sum(s["dur"] for s in segs)
    print(f"{SLUG}: cues {len(cues)}  segments {len(segs)}  pictures {len({s['id'] for s in segs})}  timeline {tot:.2f} s vs voice {TOTAL:.2f} s")
    for i, c in enumerate(cues):
        print(f"  c{i:02d} {c['start_s']:6.1f}-{c['end_s']:6.1f}  " +
              ", ".join(f"{s['id']}{'(c)' if s['crop'] else ''} {s['dur']:.1f}" for s in segs if s["cue"] == i))
    if dup:
        raise SystemExit(f"REPEATED pictures: {dup}")
    if missing:
        raise SystemExit(f"SHORTFALL: cues {missing}")
    miss = sorted({s["src"] for s in segs if not os.path.exists(s["src"])})
    if miss:
        raise SystemExit(f"missing files: {miss}")
    assert abs(tot - TOTAL) < 0.1
    if PLAN:
        return
    for d in (SEG, os.path.join(WORK, "canvas"), OUT):
        os.makedirs(d, exist_ok=True)
    files, t = [], 0.0
    for i, s in enumerate(segs):
        n = max(1, round((t + s["dur"]) * FPS) - round(t * FPS))
        files.append(render_seg(i, s, n))
        t += s["dur"]
    with open(os.path.join(WORK, "all.txt"), "w", encoding="utf-8") as fh:
        fh.writelines(f"file '{x}'\n" for x in files)
    vid = os.path.join(WORK, "video.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "all.txt"), "-c", "copy", vid])
    print(f"video {probe_dur(vid):.2f} s")
    caps = [p for c in cues for p in phrases(c)]
    for a, b in zip(caps, caps[1:]):
        a["end"] = min(b["start"] - 0.02, a["end"] + 0.6)
    caps[-1]["end"] += 0.6
    with open(os.path.join(OUT, SLUG + ".ta.srt"), "w", encoding="utf-8") as f:
        for i, p in enumerate(caps, 1):
            f.write(f"{i}\n{ts(p['start'])} --> {ts(p['end'])}\n" + "\n".join(p["lines"]) + "\n\n")
    en = dict(re.findall(r"^C(\d+) (.+)$", open(os.path.join(P, "EN.md"), encoding="utf-8").read(), re.M))
    assert len(en) == len(cues), (len(en), len(cues))
    n = 0
    with open(os.path.join(OUT, SLUG + ".en.srt"), "w", encoding="utf-8") as f:
        for i, c in enumerate(cues):
            sents = [s.strip() for s in re.findall(r"[^.!?]+[.!?\"]*", en[f"{i:02d}"]) if s.strip()]
            chunks, cur = [], ""
            for s in sents:
                if cur and len(cur) + len(s) > 70:
                    chunks.append(cur)
                    cur = s
                else:
                    cur = (cur + " " + s).strip()
            chunks.append(cur)
            # time each chunk by the Tamil word timings, by character share
            a, b = c["speech_start_s"], c["speech_end_s"]
            tc = sum(len(x) for x in chunks)
            x0 = a
            for chn in chunks:
                d = (b - a) * len(chn) / tc
                n += 1
                f.write(f"{n}\n{ts(x0)} --> {ts(x0 + d - 0.02)}\n{chn}\n\n")
                x0 += d
    h1, h2 = CFG["hook"]
    ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,2,70,70,430,1",
           "Style: Hook,Noto Sans Tamil,84,&H001E8CFF,&H00FFFFFF,&H00FFFFFF,&H96000000,1,0,0,0,100,100,0,0,1,6,3,8,50,50,260,1",
           "Style: Hook2,Noto Sans Tamil,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,8,50,50,385,1", "",
           "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in caps:
        ass.append(f"Dialogue: 0,{ass_ts(p['start'])},{ass_ts(p['end'])},Cap,,0,0,0,,{(chr(92) + 'N').join(p['lines'])}")
    he = cues[1]["end_s"]
    ass.append(f"Dialogue: 1,{ass_ts(0.15)},{ass_ts(he)},Hook,,0,0,0,,{{\\fad(250,300)}}{h1}")
    ass.append(f"Dialogue: 1,{ass_ts(0.15)},{ass_ts(he)},Hook2,,0,0,0,,{{\\fad(250,300)}}{h2}")
    capname = f"work_{SLUG}_cap.ass"
    open(os.path.join(ROOT, capname), "w", encoding="utf-8").write("\n".join(ass) + "\n")
    shutil.copy(os.path.join(ROOT, capname), os.path.join(WORK, "cap.ass"))
    af = "aformat=sample_rates=48000:channel_layouts=stereo"
    fc = (f"[1:a]{af}[v];[2:a]{af},volume=-22dB,atrim=0:{TOTAL:.3f},asetpts=N/SR/TB,afade=t=in:d=1.5,afade=t=out:st={TOTAL - 3:.2f}:d=3[m];"
          f"[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a];"
          f"[0:v]ass={capname}:fontsdir=fonts[vo]")
    dst = os.path.join(OUT, SLUG + ".mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", VOICE, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex", fc,
         "-map", "[vo]", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst + ".tmp.mp4"])
    os.replace(dst + ".tmp.mp4", dst)
    print(f"done: {dst}  {probe_dur(dst):.2f} s (voice {TOTAL:.2f})  captions {len(caps)}  en cues {n}")


if __name__ == "__main__":
    main()
