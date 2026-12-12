r"""Thirukkadaiyur Shorts renderer v2 (2026-11-04): faster cuts, sharper picture, bigger captions.

    .venv\Scripts\python tools\tk_short_render2.py <1|2|3|4> [--check]

Why v2: v1 stretched a 492 px-wide window of the caption-free band of the long video to 1080x1920 (3.9x, soft), held one picture ~6 s,
used empty "cards" as filler and put thin 58 px captions over the faces.
v2 = poster layout: a 1080x1220 picture window cut from the same band (only 1.4x, sharp) over a blurred, darkened fill of the same frame,
captions in the clean band under the picture (bold 72 px, thick outline), 2-3 shots per line (~2.5-4 s, hard cuts like the long video),
no filler cards, a different frame for every shot. Voice, ledger, .srt and covers are reused from v1.
"""
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tk_short_render as T  # noqa: E402  (configures kdd_short_render for Thirukkadaiyur, reads sys.argv[1])

K, SID = T.K, T.SID
from pipeline import captions  # noqa: E402

PROJ = T.PROJ
SHOTS = os.path.join(PROJ, "shots")
W, H, FPS = 1080, 1920, 30
FG_Y, FG_H = 130, 1220             # picture window on screen
BAND = (70, 945)                    # caption-free rows of the 1080p source frame
DIS = 4                             # quick dissolve between hard cuts (frames)
REAL = {6, 7, 24, 25, 26, 27, 28, 29, 30, 63, 64, 87, 98, 102, 103, 116, 124, 125, 169, 172, 181, 187, 189}   # real photographs: no AI tag

# per Short, per content cue: list of (shot number, window centre fx 0..1). Shots are split evenly over the cue (snapped to a word start).
PLAN = {
    "1": [
        [(43, .30), (43, .76)],            # a boy, sixteen, sits before a lingam
        [(44, .50), (75, .50)],            # Yama will come tonight, he does not run
        [(40, .36), (40, .62)],            # Markandeya; lifespan fixed at birth
        [(35, .35), (36, .74)],            # parents asked one question
        [(37, .50), (42, .30)],            # they chose the first; the day was set
        [(45, .50), (50, .50)],            # Yama came, noose in hand
        [(46, .42), (47, .46)],            # he hugged the lingam
        [(61, .60), (21, .50)],            # where did the noose land?
        [(6, .50), (25, .50)],             # the Lord got a strange name
        [(8, .55), (26, .62)],             # ~1000-year-old inscription, a monastery with the boy's name
        [(63, .50), (98, .50)],            # story vs truth in stone
        [(81, .50), (82, .50)],            # what happened to Yama?
    ],
    "2": [
        [(118, .50), (116, .50)],          # a pot hides in the name
        [(184, .50), (57, .50)],           # Amirthaghateswarar
        [(121, .40), (123, .50)],          # a pot of nectar
        [(108, .50), (120, .50)],          # the milk ocean was churned
        [(119, .50), (126, .50)],          # Vinayagar brought it here
        [(64, .50), (169, .50)],           # the story splits in two
        [(122, .40), (48, .50)],           # one version: the nectar became a lingam
        [(58, .50), (183, .50)],           # another version
        [(127, .50), (54, .50)],           # temple for long life
        [(49, .50), (53, .50)],            # nectar + the kick at death
        [(73, .50), (188, .50)],           # one message?
        [(128, .50), (62, .50)],           # which version do you like?
    ],
    "3": [
        [(166, .50), (12, .50)],           # new-moon night
        [(141, .50), (131, .50)],          # the priest says "full moon"
        [(137, .50), (147, .50)],          # the king of Thanjavur
        [(144, .50), (145, .50)],          # Subramanian, lost in Abirami
        [(135, .40), (142, .50)],          # people called him mad
        [(132, .50), (134, .50)],          # the king's threat
        [(149, .50), (150, .50)],          # fire or sword
        [(148, .50), (153, .50)],          # the sling over the fire pit
        [(156, .50), (152, .50)],          # a rope cut after each song
        [(167, .50), (168, .50)],          # the song pattern
        [(162, .30), (162, .70)],          # ropes fewer, 79th song
        [(151, .30), (151, .70)],          # what did the sky show?
    ],
    "4": [
        [(90, .45), (187, .50)],           # a merchant cut his name in stone
        [(189, .50)],                      # before the Big Temple rose
        [(95, .50)],                       # the name
        [(100, .50)],                      # another name
        [(105, .50), (106, .50)],          # a god's name hidden inside
        [(93, .50), (110, .50)],           # bought land, tax lifted
        [(94, .50), (96, .50)],            # paddy; three lamps
        [(10, .50), (172, .50)],           # food for seventeen, year 1054
        [(85, .50), (179, .45)],           # a monastery with a boy's name
        [(63, .50), (98, .50)],            # what do they prove?
        [(26, .55), (64, .50)],            # story and history on one wall
        [(181, .50), (24, .50)],           # what is that other name?
    ],
}

_cache = {}


def band(n):
    if n not in _cache:
        img = cv2.imread(os.path.join(SHOTS, f"s{n:03d}.jpg"))
        if img is None:
            raise SystemExit(f"MISSING SHOT {n}")
        b = img[BAND[0]:BAND[1]]
        blur = cv2.GaussianBlur(b, (0, 0), 1.1)
        _cache[n] = cv2.addWeighted(b, 1.45, blur, -0.45, 0)     # light unsharp, once per shot
    return _cache[n]


def shot_frames(n, fx0, fx1, count):
    b = band(n)
    bh, bw = b.shape[:2]
    # blurred, darkened fill from the same frame (9:16 window around fx0, shrunk then stretched = cheap heavy blur)
    cw = bh * W / H
    x0 = int(min(max(fx0 * bw - cw / 2, 0), bw - cw))
    fill = cv2.resize(b[:, x0:x0 + int(cw)], (W // 20, H // 20), interpolation=cv2.INTER_AREA)
    fill = cv2.resize(fill, (W, H), interpolation=cv2.INTER_CUBIC)
    fill = cv2.GaussianBlur(fill, (0, 0), 18)
    yy = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
    fill = (fill.astype(np.float32) * (0.50 - 0.12 * np.abs(yy))[:, :, None])
    a = np.ones(FG_H, np.float32)                                # feathered top / bottom edge of the picture
    ramp = np.linspace(0, 1, 44, dtype=np.float32)
    a[:44], a[-44:] = ramp, ramp[::-1]
    a = a[:, None, None]
    for i in range(count):
        t = i / max(1, count - 1)
        z = 1.0 + 0.07 * t
        wh = bh / z
        ww = wh * W / FG_H
        cx = min(max((fx0 + (fx1 - fx0) * t) * bw, ww / 2), bw - ww / 2)
        cy = bh / 2
        k = FG_H / wh
        M = np.float32([[k, 0, W / 2 - k * cx], [0, k, FG_H / 2 - k * cy]])
        fg = cv2.warpAffine(b, M, (W, FG_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        out = fill.copy()
        out[FG_Y:FG_Y + FG_H] = out[FG_Y:FG_Y + FG_H] * (1 - a) + fg * a
        yield np.clip(out, 0, 255).astype(np.uint8)


def split_points(cue, k):
    """k shots over a cue -> k-1 cut times, snapped to the nearest word start."""
    a, b = cue["start_s"], cue["end_s"]
    starts = [w["offset_s"] for w in cue["word_timings"]]
    cuts = []
    for j in range(1, k):
        want = a + (b - a) * j / k
        cuts.append(min(starts, key=lambda s: abs(s - want)))
    return cuts


def timeline(L, plan):
    """[(t0, t1, shot, fx)] over the content cues; the last two cues are the CTA cards."""
    out = []
    for ci, shots in enumerate(plan):
        c = L[ci]
        cuts = [c["start_s"]] + split_points(c, len(shots)) + [c["end_s"]]
        for (n, fx), t0, t1 in zip(shots, cuts, cuts[1:]):
            out.append((t0, t1, n, fx))
    return out


def main():
    cfg = json.load(open("config_shorts.json", encoding="utf-8"))
    plan = PLAN[SID]
    used = [n for cue in plan for n, _ in cue]
    dup = sorted({n for n in used if used.count(n) > 1})
    if dup:
        print("note: shot reused (different window):", dup)
    led = os.path.join(K.D, "voice", "timing_ledger.json")
    J = json.load(open(led, encoding="utf-8"))
    L, total = J["cues"], J["total_s"]
    assert len(L) == len(plan) + 2, (len(L), len(plan))
    tl = timeline(L, plan)
    print(SID, f"{len(tl)} shots, mean {sum(t1 - t0 for t0, t1, _, _ in tl) / len(tl):.1f} s, longest {max(t1 - t0 for t0, t1, _, _ in tl):.1f} s")
    for n in used:
        band(n)
    if "--check" in sys.argv:
        return
    EN = json.load(open(os.path.join(K.OUT, "en_short.json"), encoding="utf-8"))

    ta = []
    for c in L:
        ta += captions._word_captions(c["text"], c["word_timings"], 0.0, cfg["text"]["caption_max_chars"])
    captions.write_srt(ta, os.path.join(K.OUT, f"{K.SLUG}.ta.srt"))
    captions.write_srt(K.srt_en(L, EN), os.path.join(K.OUT, f"{K.SLUG}.en.srt"))
    ass = f"{K.D}/audio/{K.SLUG}.ta.ass"
    captions.write_ass(ta, ass, cfg)
    s = open(ass, encoding="utf-8").read()
    s = re.sub(r"^Style: Default,.*$", "Style: Default,Noto Sans Tamil,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,6,2,2,64,64,430,1",
               s, count=1, flags=re.M)
    s = s.replace("\n[Events]", "\nStyle: Card,Noto Sans Tamil,84,&H0037AFD4,&H0037AFD4,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,4,0,5,60,60,600,1\n"
                  "Style: Tag,Noto Sans Tamil,38,&H00F5E9D8,&H00F5E9D8,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,3,0,8,40,40,56,1\n\n[Events]", 1)
    fmt = captions._fmt_ass_ts
    for t0, t1, n, fx in tl:
        if n not in REAL:
            s += f"Dialogue: 2,{fmt(t0)},{fmt(t1)},Tag,,0,0,0,,{K.CLIP_TAG}\n"
    for ci, style in ((len(L) - 2, "end"), (len(L) - 1, "logo")):
        t1_, t2_ = K.CARD_TEXT[style]
        s += f"Dialogue: 1,{fmt(L[ci]['start_s'] + 0.2)},{fmt(L[ci]['end_s'])},Card,,0,0,0,,{t1_}\\N{{\\fs60\\c&H00F5E9D8&}}{t2_}\n"
    open(ass, "w", encoding="utf-8").write(s)

    mix = K.audio_mix(total, cfg)
    out = os.path.join(K.OUT, f"{K.SLUG}.mp4")
    tmp = out + ".new.mp4"
    nframes = round(total * FPS)
    vf = "ass=" + ass.replace("\\", "/").replace(":", "\\:") + ":fontsdir=fonts,format=yuv420p"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix, "-vf", vf,
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    prev, done = None, 0
    rows = [(round(t0 * FPS), round(t1 * FPS), n, fx) for t0, t1, n, fx in tl]
    rows[0] = (0, rows[0][1], rows[0][2], rows[0][3])
    f_end = round(L[len(plan) - 1]["end_s"] * FPS)
    rows[-1] = (rows[-1][0], f_end, rows[-1][2], rows[-1][3])
    gens = []
    for f0, f1, n, fx in rows:
        gens.append((f0, f1, shot_frames(n, fx, min(0.95, fx + 0.05), f1 - f0)))
    # CTA cards
    gens.append((f_end, round(L[-2]["end_s"] * FPS), K.card_frames(round(L[-2]["end_s"] * FPS) - f_end, dict(style="end"))))
    gens.append((round(L[-2]["end_s"] * FPS), nframes, K.card_frames(nframes - round(L[-2]["end_s"] * FPS), dict(style="logo"))))
    for f0, f1, g in gens:
        assert f0 == done, (f0, done)
        for i, f in enumerate(g):
            if prev is not None and i < DIS:
                al = (i + 1) / (DIS + 1)
                f = cv2.addWeighted(f, al, prev, 1 - al, 0)
            p.stdin.write(f.tobytes())
            last = f
        prev, done = last, f1
    p.stdin.close()
    p.wait()
    if p.returncode == 0:
        if os.path.exists(out) and not os.path.exists(out + ".v1"):
            os.replace(out, out + ".v1")                      # keep the first version once
        os.replace(tmp, out)
    print("DONE", out, p.returncode, flush=True)


if __name__ == "__main__":
    main()
