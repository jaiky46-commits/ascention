r"""Parthasarathy Part 2 Shorts renderer: 1080x1920, 30 fps, sub-pixel steady zoom/pan from the cleaned 2752x1536 Flow stills
(9:16 window, never stretched), clips centre-cropped, 0.4 s dissolves, word-timed Tamil captions burned (.ass), SFX mix.
usage: pt2_short_render.py <1|2> [--nosfx]  -> <proj>/<slug>.mp4 + <slug>.ta.srt + <slug>.en.srt
SPEC rows: (cue_a, cue_b, kind, src, opts)  kind: still | clip | card ; opts: fx=(x0,x1) window centre as fraction of width, fy, z=zoom gain, dir=+1 in / -1 out."""
import glob, json, os, re, subprocess, sys, textwrap
import cv2
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, ROOT)
os.environ["PATH"] = os.pathsep.join(glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))) + os.pathsep + os.environ["PATH"]
from pipeline import captions

SID = "3"; SLUG = "parthasarathy-part2-short-3"; D = f"output/Ascention/{SLUG}"
P = "D:/Claude Project/Perumal/parthasarathy-part2/"
W, H, FPS, DIS = 1080, 1920, 30, 12


def st(n):
    return glob.glob(P + f"flow_clean/pt2_{n:02d}_*.jpg")[0]


A1 = P + "clips_clean/pt2_clipA1_garuda.mp4"
A2 = P + "clips_clean/pt2_clipA2_eyes.mp4"
SPEC = [(0, 0, "still", 14, dict(fx=(0.43, 0.46), dir=1, z=0.06)),
        (1, 1, "still", 17, dict(fx=(0.45, 0.55), dir=1, z=0.03)),
        (2, 3, "still", 13, dict(fx=(0.72, 0.77), dir=1, z=0.06)),
        (4, 4, "still", 22, dict(fx=(0.50, 0.68), dir=1, z=0.04)),
        (5, 6, "still", 15, dict(fx=(0.42, 0.48), dir=1, z=0.05)),
        (7, 7, "still", 16, dict(fx=(0.48, 0.48), dir=1, z=0.10)),
        (8, 8, "still", 20, dict(fx=(0.30, 0.70), dir=1, z=0.03)),
        (9, 9, "still", 18, dict(fx=(0.42, 0.58), dir=1, z=0.04)),
        (10, 11, "still", 21, dict(fx=(0.28, 0.55), dir=1, z=0.05))]
EN = [["Who usually stands in a Rama temple?", "Rama, Sita, Lakshmana, Hanuman.", "That is all."],
      ["But in the Thiruvallikeni temple in Chennai, Bharata and Shatrughna stand there too!", "All four brothers together!", "Why?"],
      ["The answer lies in the story of a sage named Madhuman.", "He read the Ramayana with a melting heart."],
      ["But one thing broke his heart.", "The times the brothers were parted.", "Fourteen years of exile.", "Then the burden of ruling the kingdom."],
      ["He did penance in this forest.", "Lord, not in war, not in exile.", "I wish to see you with all your brothers around you, happy."],
      ["The Lord appeared as Kodandarama.", "Surrounded by the whole family!"],
      ["Look at those statues.", "Lakshmana holds a bow.", "But Bharata holds a chamara.", "Shatrughna holds a white umbrella.", "Neither bears a weapon.", "They serve Rama."],
      ["Hanuman stands humbly, hands cupped near his mouth."],
      ["This is the story of just one sanctum.", "In this same temple, in another sanctum, the bells have no tongue.", "In yet another sanctum, a Perumal is ready to fly in the next instant."],
      ["Five Perumals in a single temple.", "A secret thread joins them.", "What is it?"],
      ["The full answer is in the linked long video!", "Please do watch it!"],
      ["To learn more temple stories like this, subscribe to our channel right now!"]]
CARD = ["நீண்ட வீடியோ: இணைப்பில்", "சப்ஸ்கிரைப் செய்யுங்கள்"]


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
        k = int(i / FPS * fps)
        f = fr[min(len(fr) - 1, k)][:, x0:x0 + cw]      # real time, centre-crop to 9:16
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
        if k >= len(fr):                                  # clip over: hold the last frame with a slow steady push-in
            zz = 1 + 0.06 * min(1.0, (k - len(fr)) / (fps * 4.0))
            f = cv2.warpAffine(f, np.float32([[zz, 0, W / 2 * (1 - zz)], [0, zz, H / 2 * (1 - zz)]]), (W, H), flags=cv2.INTER_CUBIC)
        yield f


def sentences(c):
    toks = c["text"].split()
    wt = [w for w in c["word_timings"] if w["text"].strip(".,!?\"") != ""]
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
    cfg["text"]["caption_y"] = 0.80      # lower third: keeps captions off the main subject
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
    if True:
        s = s.replace("\n[Events]", "\nStyle: Card,Noto Sans Tamil,84,&H0037AFD4,&H0037AFD4,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,4,0,5,60,60,600,1\n\n[Events]", 1)
        cs = L[-1]["start_s"]
        s += f"Dialogue: 1,{captions._fmt_ass_ts(cs + 0.2)},{captions._fmt_ass_ts(total)},Card,,0,0,0,,{CARD[0]}\\N{{\\fs60\\c&H00F5E9D8&}}{CARD[1]}\n"
    open(ass, "w", encoding="utf-8").write(s)
    nos = "--nosfx" in sys.argv
    out = f"{D}/{SLUG}.mp4"
    nframes = round(total * FPS)
    vf = "ass=" + ass.replace("\\", "/").replace(":", "\\:") + ":fontsdir=fonts,format=yuv420p"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", f"{D}/audio/mix_nosfx.wav", "-vf", vf,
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
            gi = f0 + i
            cf = round(L[-1]['start_s'] * FPS)
            if gi >= cf:      # end card: dim the picture so the CTA reads
                g = 1 - 0.58 * min(1.0, (gi - cf) / 18)
                f = (f.astype(np.float32) * g).astype(np.uint8)
            p.stdin.write(f.tobytes())
            last = f
        prev, done = last, f1
        print(a, b, kind, os.path.basename(str(src)), n, "frames", flush=True)
    p.stdin.close()
    p.wait()
    print("DONE", out, p.returncode)


main()

