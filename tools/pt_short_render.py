r"""Parthasarathy Part 1 Shorts renderer: 1080x1920, 30 fps, sub-pixel steady zoom/pan from the cleaned 2752x1536 Flow stills
(9:16 window, never stretched), clips centre-cropped, 0.4 s dissolves, word-timed Tamil captions burned (.ass), SFX mix.
usage: pt_short_render.py <1|2> [--nosfx]  -> <proj>/<slug>.mp4 + <slug>.ta.srt + <slug>.en.srt
SPEC rows: (cue_a, cue_b, kind, src, opts)  kind: still | clip | card ; opts: fx=(x0,x1) window centre as fraction of width, fy, z=zoom gain, dir=+1 in / -1 out."""
import glob, json, os, re, subprocess, sys, textwrap
import cv2
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, ROOT)
os.environ["PATH"] = os.pathsep.join(glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))) + os.pathsep + os.environ["PATH"]
from pipeline import captions

SID = sys.argv[1]; SLUG = f"parthasarathy-part1-short-{SID}"; D = f"output/Ascention/{SLUG}"
P = "D:/Claude Project/Perumal/parthasarathy-part1/"
W, H, FPS, DIS = 1080, 1920, 30, 12


def st(n):
    return glob.glob(P + f"flow_clean/pt1_{n:02d}_*.jpg")[0]


A1 = P + "clips_clean/pt1_clipA1_arrows.mp4"
A2 = P + "clips_clean/pt1_clipA2_face.mp4"
SPEC = {
    "1": [(0, 0, "still", 2, dict(fx=(0.40, 0.55), dir=1)),
          (1, 1, "clip", A2, dict(fx=0.5)),
          (2, 2, "still", 8, dict(fx=(0.5, 0.5), dir=-1, z=0.07)),
          (3, 3, "still", 11, dict(fx=(0.38, 0.70), dir=1)),
          (4, 4, "still", 12, dict(fx=(0.62, 0.70), dir=1)),
          (5, 5, "still", 25, dict(fx=(0.42, 0.58), dir=1)),
          (6, 6, "still", 16, dict(fx=(0.5, 0.5), dir=-1, z=0.08)),
          (7, 7, "card", 21, dict(fx=(0.5, 0.5)))],
    "2": [(0, 0, "still", 3, dict(fx=(0.40, 0.66), dir=1)),
          (1, 1, "still", 4, dict(fx=(0.5, 0.5), dir=1)),
          (2, 2, "still", 5, dict(fx=(0.5, 0.52), dir=-1)),
          (3, 3, "clip", A1, dict(fx=0.58)),
          (4, 4, "still", 9, dict(fx=(0.30, 0.72), dir=1)),
          (5, 5, "still", 7, dict(fx=(0.5, 0.5), fy=0.46, dir=1)),
          (6, 6, "still", 20, dict(fx=(0.5, 0.5), dir=-1)),
          (7, 7, "still", 22, dict(fx=(0.30, 0.72), dir=1))],
}[SID]
EN = {"1": [["One hundred and eight Divya Desams.", "One hundred and eight Perumals."],
            ["Yet in just one temple... the Perumal has a moustache!"],
            ["No discus in his hand.", "Only the conch.", "His other hand points down at his own foot."],
            ["That place was once a forest of tulasi.", "In the middle, a lily pond."],
            ["A king longed to see the Lord in just one form.", "He performed penance."],
            ["Another mystery.", "Inside this temple, in a single place, five Perumals!"],
            ["Why does the Lord have a moustache?", "Why no weapon?", "For whom did he stand in front?"],
            ["The answer is in the linked full video.", "Until then, write your guess in the comments!"]],
      "2": [["A great war.", "Vast armies, like seas, on both sides."],
            ["Before the war, the charioteer made a vow: I will not touch a weapon."],
            ["Opposite him stood a warrior no one could defeat.", "He too took a vow."],
            ["Then, arrows flew like rain."],
            ["A devotee sat down, broken.", "Before him, the Lord stood unmoving."],
            ["Even today, on the face of the utsava idol at the Thiruvallikeni temple in Chennai, there are tiny scars."],
            ["Priests say that during thirumanjanam, that sacred form appears golden."],
            ["Whose arrows left those marks?", "Why did the Lord bear it?", "The answer is in the linked full video!"]]}[SID]
CARD = ["உங்கள் யூகம் என்ன?", "முழு வீடியோ: இணைப்பில்"]


def ease(t):
    return t * t * (3 - 2 * t)


def window(img, fx, fy, zoom):
    ih, iw = img.shape[:2]
    wh = ih / zoom
    ww = wh * W / H
    cx = min(max(fx * iw, ww / 2), iw - ww / 2)
    cy = min(max(fy * ih, wh / 2), ih - wh / 2)
    k = H / wh
    M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def still_frames(path, n, o, card=False):
    img = cv2.imread(path)
    z = o.get("z", 0.09)
    d = o.get("dir", 1)
    x0, x1 = o["fx"]
    fy = o.get("fy", 0.5)
    for i in range(n):
        t = i / max(1, n - 1)
        zz = 1 + z * (t if d > 0 else 1 - t)          # steady (linear) zoom
        fr = window(img, x0 + (x1 - x0) * t, fy, zz)
        if card:
            fr = (fr.astype(np.float32) * 0.42).astype(np.uint8)
        yield fr


def clip_frames(path, n, o):
    cap = cv2.VideoCapture(path)
    fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(f)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    fh, fw = fr[0].shape[:2]
    cw = round(fh * W / H)
    x0 = int(min(max(o["fx"] * fw - cw / 2, 0), fw - cw))
    for i in range(n):
        f = fr[min(len(fr) - 1, int(i / FPS * fps))][:, x0:x0 + cw]      # real time, centre-crop to 9:16
        yield cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)


def sentences(c):
    toks = c["text"].split()
    wt = c["word_timings"]
    assert len(toks) == len(wt), c["id"]
    out, cur = [], []
    for tok, w in zip(toks, wt):
        cur.append(w)
        if re.search(r"[.!?]['\"”’]*$", tok) and not tok.endswith("..."):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def srt_en(L):
    ent = []
    for c, en in zip(L, EN):
        ss = sentences(c)
        assert len(ss) == len(en), (c["id"], len(ss), len(en))
        for ws, e in zip(ss, en):
            a, b = ws[0]["offset_s"], ws[-1]["offset_s"] + ws[-1]["duration_s"]
            lines = textwrap.wrap(e, 38)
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


def main():
    J = json.load(open(f"{D}/voice/timing_ledger.json", encoding="utf-8"))
    L = J["cues"]
    total = J["total_s"]
    cfg = json.load(open("config_shorts.json", encoding="utf-8"))
    ta = []
    for c in L:
        e = captions._word_captions(c["text"], c["word_timings"], 0.0, cfg["text"]["caption_max_chars"])
        assert e, c["id"]
        ta += e
    captions.write_srt(ta, f"{D}/{SLUG}.ta.srt")
    captions.write_srt(srt_en(L), f"{D}/{SLUG}.en.srt")
    ass = f"{D}/audio/{SLUG}.ta.ass"
    captions.write_ass(ta, ass, cfg)
    s = open(ass, encoding="utf-8").read()
    if SID == "1":
        s = s.replace("\n[Events]", "\nStyle: Card,Noto Sans Tamil,84,&H0037AFD4,&H0037AFD4,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,4,0,5,60,60,600,1\n\n[Events]", 1)
        cs = L[-1]["start_s"]
        s += f"Dialogue: 1,{captions._fmt_ass_ts(cs + 0.2)},{captions._fmt_ass_ts(total)},Card,,0,0,0,,{CARD[0]}\\N{{\\fs60\\c&H00F5E9D8&}}{CARD[1]}\n"
    open(ass, "w", encoding="utf-8").write(s)
    nos = "--nosfx" in sys.argv
    out = f"{D}/{SLUG}{'_nosfx' if nos else ''}.mp4"
    nframes = round(total * FPS)
    vf = "ass=" + ass.replace("\\", "/").replace(":", "\\:") + ":fontsdir=fonts,format=yuv420p"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", f"{D}/audio/mix_{'nosfx' if nos else 'sfx'}.wav", "-vf", vf,
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    prev, done, seen = None, 0, set()
    for a, b, kind, src, o in SPEC:
        assert src not in seen, ("image repeated", src)
        seen.add(src)
        f0 = round(L[a]["start_s"] * FPS)
        f1 = nframes if b == len(L) - 1 else round(L[b]["end_s"] * FPS)
        n = f1 - f0
        assert f0 == done, (f0, done)
        if kind == "still":
            gen = still_frames(st(src), n, o)
        elif kind == "card":
            gen = still_frames(st(src), n, o, True)
        else:
            gen = clip_frames(src, n, o)
        for i, f in enumerate(gen):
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


main()
