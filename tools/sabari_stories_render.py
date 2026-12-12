r"""Sabarimala stories videos (A = 10 stories, B = 20 stories): Kumar narration + real Commons photos/clips + Flow stills,
smooth cv2 zoom, quiet spiritual pad, burned Tamil captions, story-number labels, channel bumper after the first subscribe ask.

    .venv\Scripts\python tools\sabari_stories_render.py a --plan    shot plan + checks only
    .venv\Scripts\python tools\sabari_stories_render.py a           render (resumable: finished segments kept by key)

Inputs in D:\Claude Project\Ayyappan\sabarimala-stories-<x>\ :
  voice\timing_ledger.json + narration.wav, SHOTS.json {"bumper_cue": n, "subscribe_cue": n, "pools": {"0": [...], ...}}, EN.md (Cnn lines)
Pool item names: G../F.. = Flow stills (flow_clean, else flow), A.._ = footage_a\photo, N.._ = -b\footage_new\photo,
  v:<clip>:<offset> = routes library video, anything else = routes library footage\prep\<name>.jpg.
Rules: every picture used once per video (checked); a hold over MAXHOLD becomes 2 framings of the same photo; stops on a shortfall.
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
from PIL import Image, ImageFilter, ImageOps

X = sys.argv[1].lower()
assert X in ("a", "b")
AY = r"D:\Claude Project\Ayyappan"
P = os.path.join(AY, f"sabarimala-stories-{X}")
SLUG = f"sabarimala-stories-{X}"
OUT = os.path.join(P, "final")
WORK = os.path.join(P, "work")
SEG = os.path.join(WORK, "seg")
LED = os.path.join(P, "voice", "timing_ledger.json")
VOICE = os.path.join(P, "voice", "narration.wav")
LIB = os.path.join(AY, "sabarimala-routes", "footage")
MUSIC = os.path.join(ROOT, "music", "spiritual_pad.mp3")
BUMPER = os.path.join(ROOT, "assets", "brand", "ascension_bumper.mp4")
W, H, FPS = 1920, 1080, 30
MAXHOLD = 8.5
PLAN = "--plan" in sys.argv
CFG = json.load(open(os.path.join(P, "SHOTS.json"), encoding="utf-8"))
NUM = {"ஒன்று": 1, "இரண்டு": 2, "மூன்று": 3, "நான்கு": 4, "ஐந்து": 5, "ஆறு": 6, "ஏழு": 7, "எட்டு": 8, "ஒன்பது": 9, "பத்து": 10,
       "பதினொன்று": 11, "பன்னிரண்டு": 12, "பதின்மூன்று": 13, "பதினான்கு": 14, "பதினைந்து": 15, "பதினாறு": 16, "பதினேழு": 17,
       "பதினெட்டு": 18, "பத்தொன்பது": 19, "இருபது": 20}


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
    ms = int(round((s - int(s)) * 1000))
    if ms == 1000:
        s, ms = int(s) + 1, 0
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{ms:03d}"


def ass_ts(t):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


led = json.load(open(LED, encoding="utf-8"))
cues = led["cues"]
TOTAL = led["total_s"]
BCUE = CFG["bumper_cue"]
T_INT = cues[BCUE]["start_s"]


def item_path(name):
    if name.startswith("v:"):
        _, n, off = name.split(":")
        return os.path.join(LIB, "video", n + ".webm"), float(off)
    base = name.split("#")[0]
    if re.match(r"^(G\d\d|GA)$", base):
        d = os.path.join(AY, "sabarimala-stories-a")
    elif re.match(r"^(F\d\d|CA|CB)$", base):
        d = os.path.join(AY, "sabarimala-stories-b")
    else:
        d = None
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
    pools = CFG["pools"]
    for i, c in enumerate(cues):
        a, b = c["start_s"], c["end_s"]
        take = pools.get(str(i), [])
        for x in take:
            if x in used:
                dup.append((i, x))
            used.add(x)
        if not take:
            missing.append((i, round(b - a, 1)))
            continue
        L = b - a
        d = L / len(take)
        for x in take:
            pth, off = item_path(x)
            parts = 2 if (d > MAXHOLD and not x.startswith("v:")) else 1
            for p in range(parts):
                segs.append({"kind": "video" if x.startswith("v:") else "photo", "src": pth, "dur": d / parts, "off": off, "cue": i, "id": x, "crop": p})
    return segs, missing, dup


def canvas(src, dst):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    w, h = im.size
    if w / h >= 1.3:
        sc = max(2560 / w, 1440 / h)
        im = im.resize((math.ceil(w * sc), math.ceil(h * sc)), Image.LANCZOS)
        x, y = (im.width - 2560) // 2, (im.height - 1440) // 2
        im = im.crop((x, y, x + 2560, y + 1440))
    else:
        bg = im.resize((2560, int(2560 * h / w)), Image.LANCZOS)
        y = max(0, (bg.height - 1440) // 2)
        bg = bg.crop((0, y, 2560, y + 1440)).filter(ImageFilter.GaussianBlur(40))
        bg = Image.blend(bg, Image.new("RGB", bg.size, (0, 0, 0)), 0.35)
        fg = im.resize((int(w * 1440 / h), 1440), Image.LANCZOS)
        bg.paste(fg, ((2560 - fg.width) // 2, 0))
        im = bg
    im.save(dst, quality=93)


def kb_smooth(cv, n, k, crop, enc):
    import cv2
    import numpy as np
    img = cv2.imread(cv)
    ch, cw = img.shape[:2]
    z0, z1 = (1.0, 1.08) if k % 2 == 0 else (1.08, 1.0)
    if crop:
        z0, z1 = z0 + 0.18, z1 + 0.18
    dx = [0, -1, 1, 0][k % 4] * 0.03
    tw = int(round(W * max(z0, z1)))
    img = cv2.resize(img, (tw, int(round(tw * ch / cw))), interpolation=cv2.INTER_AREA)
    ch, cw = img.shape[:2]
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + enc,
                         stdin=subprocess.PIPE)
    for f in range(n):
        u = f / max(1, n - 1)
        e = u * u * (3 - 2 * u) * 0.35 + u * 0.65
        z = z0 + (z1 - z0) * e
        vw, vh = cw / z, ch / z
        x0 = (cw - vw) / 2 + dx * cw * e
        y0 = (ch - vh) / 2
        sc = W / vw
        M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
        p.stdin.write(cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed (kb_smooth)")


def render_seg(i, s, n):
    out = os.path.join(SEG, f"s{i:03d}.mp4")
    st = os.path.getmtime(s["src"]) if os.path.exists(s["src"]) else 0
    key = f"{s['src']}|{st}|{n}|{s.get('crop', 0)}|{s['off']}|{i % 4}"
    if os.path.exists(out) and os.path.exists(out + ".key") and open(out + ".key", encoding="utf-8").read() == key:
        return out
    enc = ["-r", str(FPS), "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"]
    norm = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"
    if s["kind"] == "video":
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(s["off"]), "-i", s["src"], "-vf", f"{norm},tpad=stop_mode=clone:stop_duration=10"] + enc)
    else:
        cv = os.path.join(WORK, "canvas", os.path.splitext(os.path.basename(s["src"]))[0] + f"_{int(st)}.jpg")
        if not os.path.exists(cv):
            canvas(s["src"], cv)
        kb_smooth(cv, n, i, s.get("crop", 0), enc)
    os.replace(out + ".tmp.mp4", out)
    open(out + ".key", "w", encoding="utf-8").write(key)
    return out


MAXC = 34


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
        if t.endswith(("?", "!", ".")) or (t.endswith(",") and len(" ".join(x["text"] for x in cur)) > MAXC):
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
    ids = {s["id"].split("#")[0] for s in segs}
    print(f"video {X.upper()}: cues {len(cues)}  segments {len(segs)}  unique pictures/clips {len(ids)}  timeline {tot:.2f} s vs voice {TOTAL:.2f} s  "
          f"bumper at {T_INT:.1f} s (cue {BCUE})")
    for i, c in enumerate(cues):
        ss = [s for s in segs if s["cue"] == i]
        print(f"  c{i:02d} {c['start_s']:6.1f}-{c['end_s']:6.1f}  " + ", ".join(f"{s['id']}{'(c)' if s.get('crop') else ''} {s['dur']:.1f}" for s in ss))
    if dup:
        raise SystemExit(f"REPEATED pictures: {dup}")
    if missing:
        raise SystemExit(f"SHORTFALL (no picture for cue): {missing}")
    miss = sorted({s["src"] for s in segs if not os.path.exists(s["src"])})
    if miss:
        raise SystemExit(f"missing files: {miss}")
    assert abs(tot - TOTAL) < 0.1, (tot, TOTAL)
    os.makedirs(WORK, exist_ok=True)
    json.dump(segs, open(os.path.join(WORK, "shot_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if PLAN:
        return
    os.makedirs(SEG, exist_ok=True)
    os.makedirs(os.path.join(WORK, "canvas"), exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    lists = {"A": [], "B": []}
    t = 0.0
    for i, s in enumerate(segs):
        n = max(1, round((t + s["dur"]) * FPS) - round(t * FPS))
        f = render_seg(i, s, n)
        lists["A" if s["cue"] < BCUE else "B"].append(f)
        t += s["dur"]
        if i % 10 == 0:
            print(f"  seg {i + 1}/{len(segs)}", flush=True)
    for k, fl in lists.items():
        with open(os.path.join(WORK, f"part{k}.txt"), "w", encoding="utf-8") as fh:
            fh.writelines(f"file '{x}'\n" for x in fl)
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, f"part{k}.txt"), "-c", "copy", os.path.join(WORK, f"part{k}.mp4")])
    DA = probe_dur(os.path.join(WORK, "partA.mp4"))
    print(f"partA {DA:.2f} s (bumper point {T_INT:.2f})")
    if abs(DA - T_INT) > 0.1:
        raise SystemExit("part A length does not match the bumper point")
    bnorm = os.path.join(WORK, "bumper_v.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", BUMPER, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1",
         "-an", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", bnorm])
    DB = probe_dur(bnorm)

    def sh(x):
        return x + DB if x >= T_INT - 1e-6 else x
    # Tamil captions (burned + .ta.srt)
    caps = [p for c in cues for p in phrases(c)]
    for a, b in zip(caps, caps[1:]):
        a["end"] = min(b["start"] - 0.02, a["end"] + 0.6)
    caps[-1]["end"] += 0.6
    with open(os.path.join(OUT, SLUG + ".ta.srt"), "w", encoding="utf-8") as f:
        for i, p in enumerate(caps, 1):
            f.write(f"{i}\n{ts(sh(p['start']))} --> {ts(sh(p['end']))}\n" + "\n".join(p["lines"]) + "\n\n")
    # English captions: per cue, split by sentence, timed by Tamil speech span (character share)
    en = dict(re.findall(r"^C(\d+) (.+)$", open(os.path.join(P, "EN.md"), encoding="utf-8").read(), re.M))
    assert len(en) == len(cues), (len(en), len(cues))
    n = 0
    with open(os.path.join(OUT, SLUG + ".en.srt"), "w", encoding="utf-8") as f:
        for i, c in enumerate(cues):
            sents = [s.strip() for s in re.findall(r"[^.!?]+[.!?\"]*", en[f"{i:02d}"]) if s.strip()]
            chunks, cur = [], ""
            for s in sents:
                if cur and len(cur) + len(s) > 80:
                    chunks.append(cur)
                    cur = s
                else:
                    cur = (cur + " " + s).strip()
            chunks.append(cur)
            a, b = c["speech_start_s"], c["speech_end_s"]
            tc = sum(len(x) for x in chunks)
            x0 = a
            for chn in chunks:
                d = (b - a) * len(chn) / tc
                n += 1
                f.write(f"{n}\n{ts(sh(x0))} --> {ts(sh(x0 + d - 0.02))}\n{chn}\n\n")
                x0 += d
    ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,2,120,120,58,1",
           "Style: Num,Noto Sans Tamil,64,&H0040C8FF,&H00FFFFFF,&H00000000,&HB4000000,1,0,0,0,100,100,0,0,3,14,0,7,70,0,60,1",
           "Style: Card,Noto Sans Tamil,86,&H0040C8FF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,3,5,100,100,0,1",
           "Style: Card2,Noto Sans Tamil,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,5,100,100,0,1",
           "Style: Sub,Noto Sans Tamil,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,1,0,0,0,100,100,0,0,3,10,0,9,0,60,60,1", "",
           "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in caps:
        ass.append(f"Dialogue: 0,{ass_ts(sh(p['start']))},{ass_ts(sh(p['end']))},Cap,,0,0,0,,{(chr(92) + 'N').join(p['lines'])}")
    # story-number label at the start of every story chapter
    seen = set()
    for c in cues:
        m = re.match(r"கதை (\S+) — (.+)$", c.get("chapter", ""))
        if m and c["chapter"] not in seen:
            seen.add(c["chapter"])
            k = NUM.get(m.group(1), m.group(1))
            a = sh(c["start_s"])
            ass.append(f"Dialogue: 1,{ass_ts(a + 0.2)},{ass_ts(a + 5.0)},Num,,0,0,0,,{{\\fad(300,400)}}கதை {k}  •  {m.group(2)}")
    sc = cues[CFG["subscribe_cue"]]
    ass.append(f"Dialogue: 1,{ass_ts(sh(sc['speech_start_s']))},{ass_ts(sh(sc['speech_end_s'] + 0.5))},Sub,,0,0,0,,{{\\fad(250,250)}}"
               "{\\c&H0000FF&}▶{\\c&HFFFFFF&} சப்ஸ்கிரைப் செய்யுங்கள்")
    last = cues[-1]
    l1, l2 = CFG["end_card"]
    a, b = sh(last["start_s"] + 0.3), sh(last["end_s"] - 0.2)
    ass.append(f"Dialogue: 1,{ass_ts(a)},{ass_ts(b)},Card,,0,0,0,,{{\\fad(400,400)\\pos({W // 2},{H // 2 - 90})}}{l1}")
    ass.append(f"Dialogue: 1,{ass_ts(a)},{ass_ts(b)},Card2,,0,0,0,,{{\\fad(400,400)\\pos({W // 2},{H // 2 + 20})}}{l2}")
    open(os.path.join(WORK, "cap.ass"), "w", encoding="utf-8").write("\n".join(ass) + "\n")
    dst = os.path.join(OUT, SLUG + ".mp4")
    af = "aformat=sample_rates=48000:channel_layouts=stereo"
    full = TOTAL + DB
    wav = os.path.join(WORK, "final_audio.wav")
    fc = (f"[0:a]{af},atrim=0:{DA:.3f},asetpts=N/SR/TB[na];"
          f"[1:a]{af},volume=-6dB,apad,atrim=0:{DB:.3f},asetpts=N/SR/TB[bm];"
          f"[2:a]{af},atrim=start={DA:.3f},asetpts=N/SR/TB[nb];"
          f"[na][bm][nb]concat=n=3:v=0:a=1[vo];"
          f"[3:a]{af},volume=-22dB,atrim=0:{full:.3f},asetpts=N/SR/TB,afade=t=in:d=1.5,afade=t=out:st={full - 3:.2f}:d=3[m];"
          f"[vo][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]")
    run(["ffmpeg", "-y", "-v", "error", "-i", VOICE, "-i", BUMPER, "-i", VOICE, "-stream_loop", "-1", "-i", MUSIC,
         "-filter_complex", fc, "-map", "[ao]", "-c:a", "pcm_s16le", wav])
    print(f"audio {probe_dur(wav):.2f} s (expected {full:.2f})", flush=True)
    with open(os.path.join(WORK, "all.txt"), "w", encoding="utf-8") as fh:
        for x in (os.path.join(WORK, "partA.mp4"), bnorm, os.path.join(WORK, "partB.mp4")):
            fh.write(f"file '{x}'\n")
    capname = f"work_{SLUG}_cap.ass"
    shutil.copy(os.path.join(WORK, "cap.ass"), os.path.join(ROOT, capname))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "all.txt"), "-i", wav,
           "-vf", f"ass={capname}:fontsdir=fonts", "-map", "0:v", "-map", "1:a", "-shortest",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", dst + ".tmp.mp4"]
    print("final encode ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stderr[-3000:])
        sys.exit(1)
    os.replace(dst + ".tmp.mp4", dst)
    print(f"done: {dst}  {probe_dur(dst):.2f} s (expected {full:.2f})  captions {len(caps)}  en cues {n}")


if __name__ == "__main__":
    main()
