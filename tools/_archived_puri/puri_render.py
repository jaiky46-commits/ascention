# -*- coding: utf-8 -*-
r"""Puri Nabakalebara long video renderer (Commons photos, OmniVoice male narration, Thirukkadaiyur-style hard cuts + slow zoom,
burned Tamil captions in a dark box, honesty chips, drone bed, NO channel intro).

    .venv\Scripts\python tools\puri_render.py            full render (needs voice/timing_ledger.json from pm_voice_omni.py)
    .venv\Scripts\python tools\puri_render.py --fake     30 s layout test with a fake ledger (no voice needed)
    .venv\Scripts\python tools\puri_render.py --plan     only print the shot plan + photo usage

Rules: ONE UNIQUE PHOTO PER SHOT (render stops on shortfall).  Single process, single ffmpeg pipe; writes <tmp> then os.replace.
"""
import csv, glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")      # libraqm for Tamil shaping
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FAKE, PLAN = "--fake" in sys.argv, "--plan" in sys.argv
SLUG = "puri-nabakalebara"
PROJ = f"output/Ascention/{SLUG}"
PH = "output/Ascention/Photos of Puri"
WORK = f"work/{SLUG}" + ("_fake" if FAKE else "")
W, H, FPS = 1920, 1080, 30
os.makedirs(WORK, exist_ok=True)
FONT = "fonts/NotoSansTamil-Bold.ttf"

# ------------------------------------------------------------------ photo pools (prefix = folder number + index)
EXCLUDE = set("05_014 05_015 05_016 05_017 05_033 05_034 05_031 03_037 03_010 02_001 02_003 02_005 02_006 02_007 02_013 02_014 02_015 02_016".split())
P = lambda *a: list(a)
POOLS = {
    "HOOK": P("01_001", "01_027", "01_029", "01_028", "01_017", "01_016", "02_002", "02_004", "01_006", "02_008", "08_009", "04_011"),
    "WHERE": P("01_002", "01_004", "01_011", "01_013", "01_031", "01_032", "01_030", "02_009", "01_023", "01_018"),
    "WONDER 1": P("08_010", "08_011", "04_012", "04_013", "04_014", "04_015", "04_016", "04_001", "09_009", "09_010", "09_011", "09_012",
                  "09_013", "02_011", "02_012", "08_002", "08_003", "08_004", "08_005", "08_006", "08_007", "08_008", "08_001", "04_017",
                  "04_018", "04_019", "04_020", "01_042", "01_003", "01_005"),
    "WONDER 2": P("05_001", "05_002", "05_004", "05_005", "05_003", "05_007", "05_010", "05_021", "05_024", "01_010"),
    "WONDER 3": P("04_002", "04_003", "04_007", "04_004", "04_005", "04_006", "04_008", "04_009", "04_010", "05_026", "05_027", "05_029",
                  "05_032", "05_030", "09_014", "09_015", "09_016", "09_017", "06_003", "01_041"),
    "WONDER 4": P("01_033", "01_034", "01_035", "01_036", "01_038", "01_039", "01_040", "01_037", "01_019", "01_020", "01_021", "01_022",
                  "01_025", "01_026", "01_024"),
    "WONDER 5": P("03_001", "03_002", "03_003", "03_004", "03_005", "03_006", "03_007", "03_008", "03_009", "03_011", "03_012", "03_013",
                  "03_014", "03_015"),
    "WONDER 6": P("01_012", "01_014", "01_015", "01_007", "01_008", "01_009", "06_002", "06_007"),
    "WONDER 7": P("01_020", "01_022", "09_001", "09_002", "09_003", "09_004", "09_005", "09_006", "09_007", "09_008", "05_006", "05_008",
                  "05_009", "05_011", "05_022", "05_023", "05_025", "05_028", "05_012", "05_013", "05_018", "05_019", "05_020", "05_035",
                  "05_036", "05_037", "06_001"),
    "THE ANSWER": P("03_016", "03_017", "03_018", "03_019", "03_020", "03_021", "03_022", "03_023", "03_024", "03_025", "03_026", "03_027",
                    "03_028", "03_029", "03_030", "03_031", "03_032", "03_033", "03_034", "03_035", "03_036", "03_038"),
    "CLOSE": P("05_030", "05_012", "05_013", "05_023", "05_025", "05_028"),
}
SPILL = ["01_*", "05_*", "04_*", "03_*", "08_*", "09_*", "06_*", "02_*"]        # leftovers, in this order
CHIPS = {"WONDER 1": ("மரபுக் கதை", "#c9822b"), "WONDER 2": ("கோயில் மரபு", "#c9822b"), "WONDER 3": ("கோயில் மரபு", "#c9822b"),
         "WONDER 4": ("நம்பிக்கை – உறுதி இல்லை", "#b04a3c"), "WONDER 5": ("மரபுக் கதை", "#c9822b"), "WONDER 6": ("கோயில் மரபு", "#c9822b"),
         "WONDER 7": ("வரலாற்றுப் பதிவு", "#2f8f5b")}
LABELS = [(r"^03_", "ஓவியம் – கலைஞரின் படைப்பு"), (r"^04_", "பட்டசித்திர ஓவியம்"), (r"^09_00", "கோனார்க் சூரியன் கோயில் – புரி மாவட்டம்"),
          (r"^09_01[0-3]", "சிலிகா ஏரி – ஒடிசா"), (r"^09_01[4-7]", "ரகுராஜ்பூர் கலைக் கிராமம்"), (r"^08_", "புரி கடற்கரை"),
          (r"^02_", "ஜகந்நாதர் திருவுருவம்")]


def all_photos():
    d = {}
    for f in glob.glob(f"{PH}/*/*.jpg"):
        if "_removed" in f or "07_saints" in f:
            continue
        k = os.path.basename(f)[:6]
        if k not in EXCLUDE:
            d[k] = f
    return d


def key_for(chapter):
    for k in POOLS:
        if chapter.startswith(k):
            return k
    raise KeyError(chapter)


# ------------------------------------------------------------------ ledger + shot plan
def load_ledger():
    if FAKE:
        cues, t = [], 0.0
        for ln in open(f"{PROJ}/NARRATION.md", encoding="utf-8").read().splitlines():
            if ln.startswith("## "):
                chap = ln[3:].strip()
            m = re.match(r"^(\d+)\. (.+)$", ln.strip())
            if m:
                words = m.group(2).split()
                d = len(words) * 0.5 + 0.4
                wt, tt = [], t + 0.12
                for w in words:
                    wt.append({"text": w, "offset_s": round(tt, 3), "duration_s": 0.45}); tt += 0.5
                cues.append({"id": f"c{len(cues):03d}", "chapter": chap, "start_s": t, "end_s": t + d, "duration_s": d, "speech_start_s": t + 0.12,
                             "speech_end_s": t + d - 0.2, "text": m.group(2), "word_timings": wt})
                t += d
        return {"total_s": t, "cues": cues[:14]}
    return json.load(open(f"{PROJ}/voice/timing_ledger.json", encoding="utf-8"))


def plan_shots(led):
    """[(start_s, end_s, chapter_key)] hard cuts: new shot at a cue start once >=3.0 s have passed, forced cut after 6.5 s."""
    shots, cues = [], led["cues"]
    total = led["total_s"]
    i = 0
    while i < len(cues):
        ck = key_for(cues[i]["chapter"])
        j = i
        while j < len(cues) and key_for(cues[j]["chapter"]) == ck:
            j += 1
        a = cues[i]["start_s"] if i else 0.0
        b = cues[j]["start_s"] if j < len(cues) else total
        cuts, cur = [a], a
        starts = [c["start_s"] for c in cues[i:j]] + [b]
        for s in starts[1:]:
            while s - cur > 6.5:                      # a cue longer than 6.5 s: cut mid-cue at a word start
                words = [w["offset_s"] for c in cues[i:j] for w in c["word_timings"] if cur + 2.6 < w["offset_s"] < cur + 5.2]
                nxt = words[len(words) // 2] if words else cur + 4.0
                cuts.append(nxt); cur = nxt
            if s - cur >= 3.0 and s < b:
                cuts.append(s); cur = s
        cuts.append(b)
        for x, y in zip(cuts, cuts[1:]):
            if y - x > 0.05:
                shots.append([x, y, ck])
        i = j
    if shots[-1][1] < total:
        shots[-1][1] = total
    return shots


def assign_photos(shots):
    photos = all_photos()
    used, out = set(), []
    spill = []
    for pat in SPILL:
        pre = pat[:2]
        spill += [k for k in sorted(photos) if k.startswith(pre)]
    for s, e, ck in shots:
        cand = [k for k in POOLS[ck] if k in photos and k not in used] or [k for k in spill if k not in used]
        if not cand:
            raise SystemExit(f"STOP: out of unique photos at t={s:.1f}s ({ck}); need more photos")
        used.add(cand[0]); out.append(cand[0])
    return out, photos


# ------------------------------------------------------------------ drawing
def tfont(sz):
    return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def text_box(txt, size, fill=(255, 255, 255), box=(10, 10, 12, 205), pad=(26, 12), border=None, radius=14):
    f = tfont(size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = d0.textbbox((0, 0), txt, font=f)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2 + 6
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=box, outline=border, width=2 if border else 0)
    d.text((pad[0] - l, pad[1] - t), txt, font=f, fill=fill)
    return np.array(im)


_cap_cache = {}


def caption(txt):
    if txt not in _cap_cache:
        _cap_cache[txt] = text_box(txt, 46)
    return _cap_cache[txt]


def blend(frame, rgba, x, y):
    h, w = rgba.shape[:2]
    x, y = int(x), int(y)
    if x < 0 or y < 0 or x + w > frame.shape[1] or y + h > frame.shape[0]:
        return
    a = rgba[:, :, 3:4].astype(np.float32) / 255.0
    reg = frame[y:y + h, x:x + w].astype(np.float32)
    frame[y:y + h, x:x + w] = (reg * (1 - a) + rgba[:, :, 2::-1][:, :, ::-1].astype(np.float32)[:, :, ::-1] * a).astype(np.uint8) if False else \
        (reg * (1 - a) + rgba[:, :, [2, 1, 0]].astype(np.float32) * a).astype(np.uint8)


VIG = None


def prep_canvas(path):
    """RGB->BGR canvas 2112x1188 (1.1x frame), graded + vignette; portrait photos get a blurred-fill backdrop."""
    global VIG
    cw, ch = 2112, 1188
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    if iw / ih >= 1.45:
        sc = max(cw / iw, ch / ih)
        im = im.resize((int(iw * sc) + 1, int(ih * sc) + 1), Image.LANCZOS)
        x0 = (im.width - cw) // 2
        y0 = int((im.height - ch) * 0.4)
        can = im.crop((x0, y0, x0 + cw, y0 + ch))
    else:
        sc = max(cw / iw, ch / ih)
        bg = im.resize((int(iw * sc) + 1, int(ih * sc) + 1), Image.BILINEAR)
        bx, by = (bg.width - cw) // 2, (bg.height - ch) // 2
        bg = bg.crop((bx, by, bx + cw, by + ch)).filter(ImageFilter.GaussianBlur(38))
        bg = Image.eval(bg, lambda v: int(v * 0.5))
        fh = ch
        fw = int(iw * fh / ih)
        if fw > cw * 0.9:
            fw = int(cw * 0.9); fh = int(ih * fw / iw)
        fg = im.resize((fw, fh), Image.LANCZOS)
        bg.paste(fg, ((cw - fw) // 2, (ch - fh) // 2))
        can = bg
    a = np.asarray(can).astype(np.float32)
    a = (a - 128) * 1.07 + 128
    a[:, :, 0] += 7; a[:, :, 2] -= 5                                  # warm
    if VIG is None:
        yy, xx = np.mgrid[0:ch, 0:cw]
        r = np.sqrt(((xx - cw / 2) / (cw / 2)) ** 2 + ((yy - ch / 2) / (ch / 2)) ** 2)
        VIG = (1 - 0.22 * np.clip(r - 0.35, 0, 1) ** 1.5).astype(np.float32)[:, :, None]
    a = np.clip(a * VIG, 0, 255).astype(np.uint8)
    return a[:, :, ::-1].copy()                                       # BGR


def zoom_frame(can, p, idx):
    """p in 0..1 across the shot. Alternating slow zoom in / out with a small pan (hard-cut style)."""
    s = 1.0 + 0.075 * (p if idx % 2 == 0 else 1 - p)
    k = (W / 2112.0) * s
    px = (-1 if idx % 3 == 0 else 1) * 22 * (p - 0.5) if idx % 3 != 2 else 0
    py = (-1 if idx % 4 == 0 else 1) * 10 * (p - 0.5)
    M = np.float32([[k, 0, W / 2 - k * (1056 + px)], [0, k, H / 2 - k * (594 + py)]])
    return cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_LINEAR)


# ------------------------------------------------------------------ captions
def phrases(led):
    out = []
    for c in led["cues"]:
        cur, chars = [], 0
        ws = c["word_timings"]
        for k, w in enumerate(ws):
            cur.append(w); chars += len(w["text"]) + 1
            end = k == len(ws) - 1
            soft = re.search(r"[.?!…,:]$", w["text"]) is not None
            if end or chars > 44 or (soft and chars > 20):
                out.append({"t0": cur[0]["offset_s"], "t1": cur[-1]["offset_s"] + cur[-1]["duration_s"], "text": " ".join(x["text"] for x in cur)})
                cur, chars = [], 0
    for a, b in zip(out, out[1:]):
        if 0 < b["t0"] - a["t1"] < 0.5:
            a["t1"] = b["t0"]
        a["t1"] += 0.05
    return out


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srts(led, ph):
    base = f"{PROJ}/{SLUG}"
    with open(base + ".ta.srt", "w", encoding="utf-8") as f:
        for i, p in enumerate(ph, 1):
            f.write(f"{i}\n{srt_time(p['t0'])} --> {srt_time(p['t1'])}\n{p['text']}\n\n")
    from puri_en import EN
    with open(base + ".en.srt", "w", encoding="utf-8") as f:
        for i, c in enumerate(led["cues"], 1):
            t0, t1 = c["speech_start_s"], c["speech_end_s"] + 0.05
            f.write(f"{i}\n{srt_time(t0)} --> {srt_time(t1)}\n{EN[i - 1]}\n\n")


# ------------------------------------------------------------------ main
def main():
    led = load_ledger()
    shots = plan_shots(led)
    keys, photos = assign_photos(shots)
    total = led["total_s"]
    print(f"{len(led['cues'])} cues, {total:.1f} s, {len(shots)} shots ({len(shots) / (total / 60):.1f}/min), unique photos {len(set(keys))}", flush=True)
    json.dump([{"t0": round(s, 2), "t1": round(e, 2), "chapter": c, "photo": photos[k].replace('\\', '/').split('/')[-2] + '/' + os.path.basename(photos[k])}
               for (s, e, c), k in zip(shots, keys)], open(f"{WORK}/shot_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if PLAN:
        return
    phr = phrases(led)
    if not FAKE:
        write_srts(led, phr)
    chips = {k: text_box(v[0], 34, box=hexrgb(v[1]) + (235,), pad=(20, 8), radius=10) for k, v in CHIPS.items()}
    labs = {}
    nfr = int(round(total * FPS))
    out = f"{WORK}/video_only.mp4"
    tmp = out + ".tmp.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    si, can, pi = -1, None, 0
    for fi in range(nfr):
        t = fi / FPS
        while si + 1 < len(shots) and t >= shots[si + 1][0] - 1e-6:
            si += 1; can = None
        if si < 0:
            si = 0
        if can is None:
            can = prep_canvas(photos[keys[si]])
        s0, s1, ck = shots[si]
        fr = zoom_frame(can, min(1, max(0, (t - s0) / max(0.1, s1 - s0))), si)
        if ck in chips:
            blend(fr, chips[ck], 40, 36)
        k = keys[si]
        lab = next((txt for rx, txt in LABELS if re.match(rx, k)), None)
        if lab:
            if lab not in labs:
                labs[lab] = text_box(lab, 30, box=(10, 10, 12, 170), pad=(16, 6), radius=8)
            blend(fr, labs[lab], 40, 906)
        while pi < len(phr) and phr[pi]["t1"] < t:
            pi += 1
        if pi < len(phr) and phr[pi]["t0"] - 0.02 <= t < phr[pi]["t1"]:
            cb = caption(phr[pi]["text"])
            blend(fr, cb, (W - cb.shape[1]) // 2, 960)
        if t > total - 1.5:                                            # fade out
            fr = (fr.astype(np.float32) * max(0, (total - t) / 1.5)).astype(np.uint8)
        pipe.stdin.write(fr.tobytes())
        if fi % 900 == 0:
            print(f"frame {fi}/{nfr} ({t:.0f}s of {total:.0f}s)", flush=True)
    pipe.stdin.close(); pipe.wait()
    assert pipe.returncode == 0
    os.replace(tmp, out)
    print("video_only done", out, flush=True)
    mix(led, out)


def lufs(p):
    e = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def mix(led, vid):
    total = led["total_s"]
    if FAKE:
        return
    narr = f"{PROJ}/voice/narration.wav"
    bed = "music/drone_G.wav"
    gain = lufs(narr) - 17.0 - lufs(bed)
    final = f"{PROJ}/{SLUG}.mp4"
    tmp = final + ".tmp.mp4"
    fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{total:.2f},afade=t=in:st=0:d=3,afade=t=out:st={total - 4:.2f}:d=4[bed];"
          f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", bed, "-i", vid, "-filter_complex", fc,
                        "-map", "2:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", tmp], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    os.replace(tmp, final)
    print("FINAL", final, flush=True)


if __name__ == "__main__":
    main()
