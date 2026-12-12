"""Quick still-slideshow render of a Ramanujar/Thirumayam long: Flow stills + Commons photos, even split over the narration, Ken Burns, narration.mp3.  Usage: python tools/rt_render.py <slug>"""
import sys, os, json, glob, subprocess
os.environ["PATH"] = os.pathsep.join(glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))) + os.pathsep + os.environ["PATH"]
slug = sys.argv[1]; D = f"output/Ascention/{slug}"; W = f"work/{slug}_quick"; os.makedirs(W, exist_ok=True)
fl = {int(os.path.basename(f)[3:5]): f for f in glob.glob(f"{D}/Flow/ps_*.jpg")}
ph = sorted(glob.glob(f"{D}/photos/ps_p*.jpg"))
# narrative order: photos slotted after the Flow still of the matching story beat
ins = {3: [0], 5: [1], 9: [2], 13: [4, 5], 14: [6], 17: [7], 19: [8], 21: [3]}
seq = []
for n in sorted(fl):
    seq.append(fl[n])
    seq += [ph[i] for i in ins.get(n, []) if i < len(ph)]
T = json.load(open(f"{D}/voice/timing_ledger.json", encoding="utf-8"))["total_s"]
d = T / len(seq); fps = 25; fr = round(d * fps); clips = []
for i, s in enumerate(seq):
    o = f"{W}/c{i:02d}.mp4"; clips.append(o)
    if os.path.exists(o): continue
    import cv2, numpy as np
    im = cv2.imread(s); im = cv2.resize(im, (2304, 1296), interpolation=cv2.INTER_AREA if im.shape[1] > 2304 else cv2.INTER_CUBIC)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
    for j in range(fr):
        t = j / max(1, fr - 1); t = t * t * (3 - 2 * t)  # eased, sub-pixel zoom (no integer crop jumps)
        zz = 1.0 + 0.08 * (t if i % 2 == 0 else 1 - t)
        k = 1920 / 2304 * zz
        m = np.float32([[k, 0, 960 - k * 1152], [0, k, 540 - k * 648]])
        p.stdin.write(cv2.warpAffine(im, m, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).tobytes())
    p.stdin.close(); p.wait()
    print(i + 1, "/", len(seq), flush=True)
open(f"{W}/list.txt", "w").write("".join(f"file 'c{i:02d}.mp4'\n" for i in range(len(seq))))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", f"{W}/list.txt", "-i", f"{D}/voice/narration.mp3", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{D}/{slug}.mp4"], check=True)
print("DONE", f"{D}/{slug}.mp4", len(seq), "pictures", round(d, 1), "s each")
