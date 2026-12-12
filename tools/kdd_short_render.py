r"""Kumbakonam 5 Divya Desams Shorts renderer (clone of tools/pm1v2_short_render.py, no SFX).
1080x1920, 30 fps, steady (linear) zoom/pan from cleaned 2752x1536 stills (9:16 window, never stretched), Veo clips centre-cropped,
0.4 s dissolves, word-timed Tamil captions burned (.ass), light music bed under the female voice.

    .venv\Scripts\python tools\kdd_short_render.py <1|2|3>            render (needs voice from tools\kdd_short_voice.py and cleaned pictures)
    .venv\Scripts\python tools\kdd_short_render.py <1|2|3> --check    only verify every picture + the voice ledger exist
    .venv\Scripts\python tools\kdd_short_render.py <1|2|3> --cover    only the 1080x1920 cover

Writes D:\...\short-N\kumbakonam-short-N.mp4, .ta.srt, .en.srt, cover_short-N_1080x1920.jpg.
Pictures are read from the CLEANED folders (flow-auto clean --mark flow): flow_clean\ (Set A + Vishnu stills), clips_clean\ (3 Veo clips),
photos\ and flow_b_clean\ if a row ever names them. The render stops, naming the file, if any is missing.
SPEC row: (cue_a, cue_b, kind, src, opts)   kind: still | clip | card | map
  still opts: fx=(x0,x1) window centre as fraction of width, fy, z=zoom gain, base=start zoom (1 = whole height), dir=+1 in / -1 out
  clip  opts: t0 (source second to start), speed, fx, fy, z (crop zoom, 1=full height), dz (push-in gain), cont=True (carry on from the previous row of the same clip)
  card  opts: style in {lamps, ripple, five, night, glow, rings, end, logo}, lit=N
"""
import glob
import json
import math
import os
import re
import subprocess
import sys
import textwrap

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.pathsep.join(glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))) + os.pathsep + os.environ["PATH"]
from pipeline import captions  # noqa: E402

SID = sys.argv[1]
PROJ = r"D:\Claude Project\Perumal\kumbakonam-5-divya-desams"
SLUG = f"kumbakonam-short-{SID}"
D = f"output/Ascention/{SLUG}"                      # voice ledger lives here (pm_voice_omni.py output)
OUT = os.path.join(PROJ, f"short-{SID}")
FLOW = os.path.join(PROJ, "flow_clean")
CLIPD = os.path.join(PROJ, "clips_clean")
W, H, FPS, DIS = 1080, 1920, 30, 12
CLIP_TAG = "பக்தி சார்ந்த சித்தரிப்பு"


def st(prefix):
    """Cleaned still by file-name prefix (e.g. '1_df7aa5f1', 'Vishnu_standing_in_temple_corridor')."""
    g = sorted(glob.glob(os.path.join(FLOW, prefix + "*.jpg")))
    if not g:
        raise SystemExit(f"MISSING PICTURE (cleaned still): {FLOW}\\{prefix}*.jpg  -> run flow-auto clean --mark flow first")
    return g[0]


def cl(prefix):
    g = sorted(glob.glob(os.path.join(CLIPD, prefix + "*.mp4")))
    if not g:
        raise SystemExit(f"MISSING PICTURE (cleaned clip): {CLIPD}\\{prefix}*.mp4  -> run flow-auto clean --mark flow first")
    return g[0]


def spec():
    A, B, C = "Figure_walking_toward_camera", "Figure_walking_toward_glowing_do", "Figure_walking_by_river"
    V1, V2 = "Vishnu_standing_in_temple_corridor", "Vishnu_standing_in_granite_mandapa"
    mapmp4 = os.path.join(PROJ, "hf", "inserts", "kdd_003_map.mp4")
    end = (12, 12, "card", None, dict(style="end"))
    logo = (13, 13, "card", None, dict(style="logo"))
    return {
        "1": [
            (0, 0, "clip", cl(A), dict(t0=0.0, speed=0.8, fx=0.5, tag=True)),
            (1, 1, "clip", cl(A), dict(cont=True, speed=0.8, fx=0.5, tag=True)),
            (2, 2, "clip", cl(B), dict(t0=0.0, speed=0.8, fx=0.5, tag=True)),
            (3, 3, "clip", cl(B), dict(cont=True, speed=0.8, fx=0.5, tag=True)),
            (4, 4, "still", st("1_df7aa5f1"), dict(fx=(0.4, 0.6), dir=1)),
            (5, 5, "still", st("2_c4b971ee"), dict(fx=(0.4, 0.6), dir=1)),
            (6, 6, "card", None, dict(style="glow")),
            (7, 7, "still", st("30_c1b89ef3"), dict(fx=(0.5, 0.5), dir=1)),
            (8, 8, "map", mapmp4, dict(fx=0.5)),
            (9, 9, "still", st("40_7d4a4055"), dict(fx=(0.35, 0.65), dir=1)),
            (10, 10, "card", None, dict(style="five", lit=4)),
            (11, 11, "still", st(V1), dict(fx=(0.5, 0.5), dir=1)),
            end, logo,
        ],
        "2": [
            (0, 0, "clip", cl(C), dict(t0=0.0, speed=1.0, fx=0.5, tag=True)),
            (1, 1, "clip", cl(C), dict(cont=True, speed=1.0, fx=0.5, tag=True)),
            (2, 2, "still", st("10_9cce28a8"), dict(fx=(0.4, 0.6), dir=1)),
            (3, 3, "still", st("14_174d30f7"), dict(fx=(0.45, 0.6), dir=1)),
            (4, 4, "still", st("15_fc162098"), dict(fx=(0.5, 0.5), dir=-1)),
            (5, 5, "still", st("16_5c233277"), dict(fx=(0.4, 0.6), dir=1)),
            (6, 6, "card", None, dict(style="lamps")),
            (7, 7, "card", None, dict(style="ripple")),
            (8, 8, "card", None, dict(style="five", lit=5)),
            (9, 9, "still", st("12_eb03ec9a"), dict(fx=(0.45, 0.55), dir=1)),
            (10, 10, "still", st("17_cd7d3aad"), dict(fx=(0.35, 0.65), dir=1)),
            (11, 11, "still", st(V2), dict(fx=(0.5, 0.5), dir=1)),
            end, logo,
        ],
        "3": [
            (0, 0, "clip", cl(B), dict(t0=0.0, speed=0.8, fx=0.5, fy=0.55, z=1.7, tag=True)),
            (1, 1, "clip", cl(B), dict(cont=True, speed=0.8, fx=0.5, fy=0.55, z=1.7, tag=True)),
            (2, 2, "still", st("20_13bafc1b"), dict(fx=(0.4, 0.6), dir=1)),
            (3, 3, "still", st("21_2ec71c8c"), dict(fx=(0.4, 0.6), dir=1)),
            (4, 4, "card", None, dict(style="night", word="ஆதனூர்")),
            (5, 5, "still", st("22_c48c9cec"), dict(fx=(0.35, 0.6), dir=1)),
            (6, 6, "still", st("23_99254365"), dict(fx=(0.4, 0.6), dir=1)),
            (7, 7, "clip", cl(B), dict(t0=4.0, speed=0.8, fx=0.5, fy=0.5, z=1.0, dz=0.25, tag=True)),
            # reclining Lord: window pushed in on the knees / lower body, head area stays outside the frame
            (8, 8, "still", st("26_21bc9ad7"), dict(fx=(0.62, 0.72), fy=0.74, base=1.9, z=0.05, dir=1)),
            (9, 9, "card", None, dict(style="rings")),
            (10, 10, "still", st("27_c93394e6"), dict(fx=(0.4, 0.6), dir=1)),
            (11, 11, "still", st("19_71c9e5e2"), dict(fx=(0.4, 0.6), dir=1)),
            end, logo,
        ],
    }[SID]


COVER_PIC = {"1": "1_df7aa5f1", "2": "15_fc162098", "3": "23_99254365"}
CARD_TEXT = {"end": ("முழு வீடியோ: இணைப்பில்", "▶"), "logo": ("Ascension", "The Sacred Journey - சப்ஸ்கிரைப்")}


def ease(t):
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ frames
def window(img, fx, fy, zoom):
    ih, iw = img.shape[:2]
    wh = ih / zoom
    ww = wh * W / H
    cx = min(max(fx * iw, ww / 2), iw - ww / 2)
    cy = min(max(fy * ih, wh / 2), ih - wh / 2)
    k = H / wh
    M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def still_frames(path, n, o):
    img = cv2.imread(path)
    z, d, base = o.get("z", 0.09), o.get("dir", 1), o.get("base", 1.0)
    x0, x1 = o["fx"]
    fy = o.get("fy", 0.5)
    for i in range(n):
        t = i / max(1, n - 1)
        zz = base * (1 + z * (t if d > 0 else 1 - t))          # steady (linear) zoom
        yield window(img, x0 + (x1 - x0) * t, fy, zz)


class ClipSrc:
    """All frames of a clip in memory (they are 8 s), with a per-clip cursor so 'cont' rows carry on in source time."""
    cache, cursor = {}, {}

    @classmethod
    def get(cls, path):
        if path not in cls.cache:
            cap = cv2.VideoCapture(path)
            fr = []
            while True:
                ok, f = cap.read()
                if not ok:
                    break
                fr.append(f)
            cls.cache[path] = (fr, cap.get(cv2.CAP_PROP_FPS) or 30)
            cap.release()
        return cls.cache[path]


def clip_frames(path, n, o):
    fr, fps = ClipSrc.get(path)
    fh, fw = fr[0].shape[:2]
    t0 = ClipSrc.cursor.get(path, 0.0) if o.get("cont") else o.get("t0", 0.0)
    sp = o.get("speed", 1.0)
    z, dz = o.get("z", 1.0), o.get("dz", 0.0)
    fx, fy = o.get("fx", 0.5), o.get("fy", 0.5)
    for i in range(n):
        t = i / max(1, n - 1)
        src_t = t0 + i / FPS * sp
        f = fr[min(len(fr) - 1, int(src_t * fps))]            # past the end: the last frame holds (freeze)
        zz = z * (1 + dz * ease(t))
        wh = fh / zz
        ww = wh * W / H
        cx = min(max(fx * fw, ww / 2), fw - ww / 2)
        cy = min(max(fy * fh, wh / 2), fh - wh / 2)
        crop = f[int(cy - wh / 2):int(cy + wh / 2), int(cx - ww / 2):int(cx + ww / 2)]
        yield cv2.resize(crop, (W, H), interpolation=cv2.INTER_CUBIC)
    ClipSrc.cursor[path] = t0 + n / FPS * sp


def map_frames(path, n, o):
    """The built HyperFrames map insert (16:9) centre-cropped to 9:16 (the pins sit in the middle)."""
    cap = cv2.VideoCapture(path)
    fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(f)
    cap.release()
    fh, fw = fr[0].shape[:2]
    cw = round(fh * W / H)
    x0 = int(min(max(o.get("fx", 0.5) * fw - cw / 2, 0), fw - cw))
    for i in range(n):
        yield cv2.resize(fr[min(len(fr) - 1, i)][:, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC)


def glow(canvas, cx, cy, r, col, a):
    # only the window within 3.2 sigma of the centre is touched (a full-frame exp per glow was far too slow)
    h, w = canvas.shape[:2]
    ext = int(r * 3.2)
    x0, x1, y0, y1 = max(0, int(cx) - ext), min(w, int(cx) + ext), max(0, int(cy) - ext), min(h, int(cy) + ext)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.ogrid[y0:y1, x0:x1]
    g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2.0 * r * r))).astype(np.float32) * a
    canvas[y0:y1, x0:x1] += g[:, :, None] * np.array(col, np.float32)[None, None, :]


def card_frames(n, o):
    """Procedural dark cards (no text: captions / .ass carry the words). BGR."""
    style = o["style"]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.45) / (H / 2)) ** 2)
    bg = np.clip(1.0 - rr * 0.8, 0, 1) ** 1.5
    base = np.stack([bg * 38 + 6, bg * 30 + 4, bg * 14 + 3], axis=2).astype(np.float32)   # deep teal-black (BGR)
    gold, teal = (70, 175, 255), (150, 160, 60)
    for i in range(n):
        t = i / max(1, n - 1)
        s = i / FPS
        c = base.copy()
        if style == "lamps":             # three lotus lamps lighting one by one
            for k, (cx, cy) in enumerate([(W * 0.5, H * 0.38), (W * 0.28, H * 0.52), (W * 0.72, H * 0.52)]):
                a = min(1.0, max(0.0, (s - 0.5 - k * 0.9) / 0.5))
                if a > 0:
                    glow(c, cx, cy, 120 + 18 * math.sin(s * 4 + k), gold, 0.9 * a)
                    glow(c, cx, cy, 28, (200, 235, 255), 1.0 * a)
        elif style == "ripple":          # river-light ripples on black, three empty rings
            for k in range(3):
                rad = (s * 90 + k * 210) % 640
                cv2.circle(c, (W // 2, int(H * 0.45)), int(rad), (120, 150, 60), 3, cv2.LINE_AA)
            for k, cy in enumerate((0.3, 0.45, 0.6)):
                cv2.circle(c, (W // 2, int(H * cy)), 70, (90, 190, 255), 5, cv2.LINE_AA)
                glow(c, W // 2, int(H * cy), 110, gold, 0.25 + 0.1 * math.sin(s * 3 + k))
        elif style == "five":            # five lotus points, `lit` of them glowing, the rest dark
            lit = o.get("lit", 5)
            pts = [(0.5, 0.3), (0.25, 0.42), (0.75, 0.42), (0.35, 0.6), (0.65, 0.6)]
            for k, (px, py) in enumerate(pts):
                on = k < lit and s > 0.3 + 0.55 * k
                glow(c, W * px, H * py, 90, gold if on else (60, 60, 50), 0.9 if on else 0.18)
                cv2.circle(c, (int(W * px), int(H * py)), 16, (230, 245, 255) if on else (70, 70, 60), -1, cv2.LINE_AA)
        elif style == "night":           # night sky with a rising glow (the word is added by the .ass)
            rng = np.random.RandomState(7)
            for _ in range(90):
                cv2.circle(c, (int(rng.rand() * W), int(rng.rand() * H * 0.7)), 1 + int(rng.rand() * 2), (220, 230, 255), -1)
            glow(c, W * 0.5, H * 0.62, 420, gold, 0.30 * ease(t))
        elif style == "rings":           # dark vignette with slow rings, a held question
            for k in range(4):
                rad = (s * 60 + k * 160) % 640
                cv2.circle(c, (W // 2, int(H * 0.45)), int(rad), (110, 140, 60), 2, cv2.LINE_AA)
            glow(c, W * 0.5, H * 0.5, 200, gold, 0.12)
        elif style in ("end", "logo"):
            glow(c, W * 0.5, H * 0.45, 380, gold, 0.18 + 0.05 * math.sin(s * 2))
        else:                            # glow: a single warm light (verse card)
            glow(c, W * 0.5, H * 0.45, 260 + 25 * math.sin(s * 2), gold, 0.55)
        yield np.clip(c, 0, 255).astype(np.uint8)


def frames_for(kind, src, o, n):
    if kind == "still":
        return still_frames(src, n, o)
    if kind == "clip":
        return clip_frames(src, n, o)
    if kind == "map":
        return map_frames(src, n, o)
    return card_frames(n, o)


# ------------------------------------------------------------------ subtitles
def srt_en(L, EN):
    ent = []
    for c, en in zip(L, EN):
        wt = c["word_timings"]
        a, b = wt[0]["offset_s"], wt[-1]["offset_s"] + wt[-1]["duration_s"]
        lines = textwrap.wrap(en, 34)
        caps = ["\n".join(lines[i:i + 2]) for i in range(0, len(lines), 2)]
        tot = sum(len(x) for x in caps)
        t = a
        for x in caps:
            d = (b - a) * len(x) / tot
            ent.append({"text": x, "start": t, "end": t + d + 0.25})
            t += d
    for k in range(len(ent) - 1):
        ent[k]["end"] = min(ent[k]["end"], ent[k + 1]["start"] - 0.02)
    return ent


def make_cover(cfg, title):
    from pipeline import thumbnail as TH
    out = os.path.join(OUT, f"cover_short-{SID}_1080x1920.jpg")
    orig = TH._wrap
    TH._wrap = lambda d, t, f, w: sum([orig(d, part, f, w) for part in t.split("\n")], [])    # honour our own line break
    try:
        TH.make_shorts_cover(st(COVER_PIC[SID]), title, out, cfg, kicker="கும்பகோணம் · 5 திவ்ய தேசம்", bias_y=0.4)
    finally:
        TH._wrap = orig
    print("cover ->", out)


def load_cover_text():
    txt = open(os.path.join(PROJ, "SHORTS_v2.md"), encoding="utf-8").read()
    sec = re.split(r"^## SHORT ", txt, flags=re.M)[int(SID)]
    return re.search(r"Cover text: \*\*(.+?)\*\*", sec).group(1).strip()


def audio_mix(total, cfg):
    A = f"{D}/audio"
    os.makedirs(A, exist_ok=True)
    out = f"{A}/mix.wav"
    vfx, bed = cfg["tts"]["voice_fx"], cfg["music"]["bed_db"]
    fc = (f"[0:a]{vfx}[v];[1:a]volume={bed}dB,atrim=0:{total},afade=t=in:d=1.5,afade=t=out:st={total - 2.5}:d=2.5[m];"
          f"[v][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[o]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{D}/voice/narration.wav", "-stream_loop", "-1", "-i", "music/spiritual_pad.mp3",
                        "-filter_complex", fc, "-map", "[o]", "-ar", "44100", "-ac", "1", "-t", str(total), out], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return out


def main():
    cfg = json.load(open(os.environ.get("SHORTS_CONFIG", "config_shorts.json"), encoding="utf-8"))
    SP = spec()
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(f"{D}/audio", exist_ok=True)
    # picture check (spec() already stops with a clear message on any missing cleaned file)
    for a, b, kind, src, o in SP:
        if kind in ("still", "clip") and not os.path.exists(src):
            raise SystemExit(f"MISSING PICTURE: {src}")
        if kind == "map" and not os.path.exists(src):
            print(f"note: {src} not built yet; cue {a} falls back to a 'five pins' card")
    stills = [s[3] for s in SP if s[2] == "still"]
    assert len(set(stills)) == len(stills), "a still is used twice in this Short"
    if "--cover" in sys.argv:
        make_cover(cfg, load_cover_text())
        return
    led_f = f"{D}/voice/timing_ledger.json"
    if not os.path.exists(led_f):
        raise SystemExit(f"no voice yet: {led_f} (run tools\\kdd_short_voice.py)")
    J = json.load(open(led_f, encoding="utf-8"))
    L, total = J["cues"], J["total_s"]
    assert len(L) >= 13 and SP[-1][1] == len(L) - 1, (len(L), SP[-1][1])
    EN = json.load(open(os.path.join(OUT, "en_short.json"), encoding="utf-8"))
    assert len(EN) == len(L)
    if "--check" in sys.argv:
        print(f"check ok: {len(SP)} rows, all pictures present, voice {total:.1f} s" + ("  WARNING > 70 s" if total > 70 else ""))
        return
    # map fallback
    SP = [(a, b, ("card" if (k == "map" and not os.path.exists(s)) else k), (None if (k == "map" and not os.path.exists(s)) else s),
           (dict(style="five", lit=5) if (k == "map" and not os.path.exists(s)) else o)) for a, b, k, s, o in SP]

    # ---- subtitles (.ta word-timed, .en per cue)
    ta = []
    for c in L:
        e = captions._word_captions(c["text"], c["word_timings"], 0.0, cfg["text"]["caption_max_chars"])
        assert e, c["id"]
        ta += e
    captions.write_srt(ta, os.path.join(OUT, f"{SLUG}.ta.srt"))
    captions.write_srt(srt_en(L, EN), os.path.join(OUT, f"{SLUG}.en.srt"))
    ass = f"{D}/audio/{SLUG}.ta.ass"
    captions.write_ass(ta, ass, cfg)
    s = open(ass, encoding="utf-8").read()
    s = s.replace("\n[Events]", "\nStyle: Card,Noto Sans Tamil,84,&H0037AFD4,&H0037AFD4,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,4,0,5,60,60,600,1\n"
                  "Style: Tag,Noto Sans Tamil,40,&H00F5E9D8,&H00F5E9D8,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,3,0,8,40,40,70,1\n\n[Events]", 1)
    fmt = captions._fmt_ass_ts
    for a, b, kind, src, o in SP:
        c0, c1 = L[a], L[b]
        if kind == "card" and o.get("style") in CARD_TEXT:
            t1, t2 = CARD_TEXT[o["style"]]
            s += f"Dialogue: 1,{fmt(c0['start_s'] + 0.2)},{fmt(c1['end_s'])},Card,,0,0,0,,{t1}\\N{{\\fs60\\c&H00F5E9D8&}}{t2}\n"
        if kind == "card" and o.get("word"):
            s += f"Dialogue: 1,{fmt(c0['start_s'])},{fmt(c1['end_s'])},Card,,0,0,0,,{{\\fad(900,300)\\fs110}}{o['word']}\n"
        if o.get("tag"):
            s += f"Dialogue: 2,{fmt(c0['start_s'])},{fmt(c1['end_s'])},Tag,,0,0,0,,{CLIP_TAG}\n"
    open(ass, "w", encoding="utf-8").write(s)

    mix = audio_mix(total, cfg)
    out = os.path.join(OUT, f"{SLUG}.mp4")
    nframes = round(total * FPS)
    vf = "ass=" + ass.replace("\\", "/").replace(":", "\\:") + ":fontsdir=fonts,format=yuv420p"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix, "-vf", vf,
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    prev, done = None, 0
    for a, b, kind, src, o in SP:
        f0 = round(L[a]["start_s"] * FPS)
        f1 = nframes if b == len(L) - 1 else round(L[b]["end_s"] * FPS)
        n = f1 - f0
        assert f0 == done, (f0, done)
        last = None
        for i, f in enumerate(frames_for(kind, src, o, n)):
            if prev is not None and i < DIS:
                al = ease((i + 1) / (DIS + 1))
                f = cv2.addWeighted(f, al, prev, 1 - al, 0)
            p.stdin.write(f.tobytes())
            last = f
        prev, done = last, f1
        print(a, b, kind, os.path.basename(str(src)), n, "frames", flush=True)
    p.stdin.close()
    p.wait()
    print("DONE", out, p.returncode)
    make_cover(cfg, load_cover_text())


if __name__ == "__main__":
    main()
