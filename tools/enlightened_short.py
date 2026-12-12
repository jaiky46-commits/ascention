# -*- coding: utf-8 -*-
r"""Vertical 1080x1920 Short from a NARRATION.md folder under C:\Users\Radhika\Ascension_render\shorts\<name>.
   python tools\enlightened_short.py <name>
One cleaned Flow still (cropped 9:16, slow zoom on a 4x canvas = no jitter) per line, burned Tamil captions,
Earthly Pulse bed from 10 s. Output: <name>\<name>.mp4 + .ta.srt (the narration is already the cut-down teaser)."""
import glob, json, os, re, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
NAME = sys.argv[1]
D = os.path.join(r"C:\Users\Radhika\Ascension_render\shorts", NAME)
FLOW = r"C:\Users\Radhika\Ascension_render\clean\enlightened-part1-ramakrishnar"
MUS = r"D:\Claude Project\Music\Earthly Pulse (1).mp3"
W, H, FPS, GAP, SR = 1080, 1920, 30, 0.45, 24000
IMGS = {
 "enlightened-part1-short1": ["Riverside_temple_complex", "Figure_rolling", "Close-up_of_Kali_idol_eyes", "Bare_feet", "Curved_sword_hanging",
    "Hand_raising_sword", "Sword_dropping", "Temple_walls_dissolving", "Golden_light_swallowing", "Man_kneeling_before_temple", "Man_kneeling_before_temple"],
 "enlightened-part1-short2": ["Ascetic_arriving", "Silhouettes_sitting_by_fire", "Black_stone_idol", "Close-up_of_Kali_idol_eyes", "Hand_pressing_glass_shard",
    "Seated_meditator_watching", "Glowing_form_seen", "White_light_slicing", "Ascetic_wading", "Ascetic_standing_in_river", "Ascetic_holding_lamp", "Ascetic_holding_lamp"],
}[NAME]
def find(p):
    for f in sorted(glob.glob(os.path.join(FLOW, "*.png"))):
        if os.path.basename(f).startswith(p): return f
    raise SystemExit("no image " + p)
T = json.load(open(os.path.join(D, "voice", "timing.json"), encoding="utf8"))
assert len(T) == len(IMGS), (len(T), len(IMGS))
# voice with real gaps
cues = re.findall(r"file '([^']+cues/[^']+\.mp3)'", open(os.path.join(D, "voice", "list.txt")).read())
vw = os.path.join(D, "voice_fixed.wav"); sil = b"\x00\x00" * int(SR * GAP)
with wave.open(vw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    for i, c in enumerate(cues):
        w.writeframes(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", c, "-f", "s16le", "-ar", str(SR), "-ac", "1", "-"], capture_output=True, check=True).stdout)
        w.writeframes(sil)
total = T[-1]["start"] + T[-1]["dur"] + 0.8
WORK = os.path.join(D, "work"); os.makedirs(WORK, exist_ok=True)
def shot(i):
    out = os.path.join(WORK, "s%02d.mp4" % i)
    st = 0.0 if i == 0 else T[i]["start"] - 0.2
    en = total if i == len(T) - 1 else T[i + 1]["start"] - 0.2
    n = max(1, round((en - st) * FPS))
    z = ["1.00+0.10*on/%d" % n, "1.10-0.10*on/%d" % n][i % 2]
    cw, ch = 4320, 7680
    import cv2
    pc = os.path.join(WORK, "p%02d.png" % i)
    im = cv2.imread(find(IMGS[i])); sc = ch / im.shape[0]
    im = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC); x0 = (im.shape[1] - cw) // 2
    cv2.imwrite(pc, im[:, x0:x0 + cw])
    vf = ("zoompan=z='%s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=%dx%d:fps=%d,format=yuv420p" % (z, W, H, FPS))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-loop", "1", "-i", pc, "-frames:v", str(n), "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out], check=True)
    return out
with ThreadPoolExecutor(2) as ex: clips = list(ex.map(shot, range(len(T))))
with open(os.path.join(WORK, "list.txt"), "w") as f:
    for c in clips: f.write("file '%s'\n" % c.replace("\\", "/"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "list.txt"), "-c", "copy", os.path.join(WORK, "v.mp4")], check=True)
# audio
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vw, "-ss", "10", "-stream_loop", "-1", "-i", MUS, "-filter_complex",
    "[0:a]aresample=44100,aformat=channel_layouts=stereo[v];[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.10,afade=t=in:d=1.5,afade=t=out:st=%.2f:d=2[m];[v][m]amix=inputs=2:duration=first:normalize=0[o]" % (total - 2),
    "-map", "[o]", "-t", "%.3f" % total, "-c:a", "aac", "-b:a", "192k", os.path.join(WORK, "a.m4a")], check=True)
# captions (<=26 chars per caption, proportional timing)
def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60); return "%02d:%02d:%06.3f" % (h, m, s)
srt, n = [], 0
for t in T:
    words = t["text"].split(); chunks, cur = [], ""
    for wd in words:
        if cur and len(cur) + 1 + len(wd) > 26: chunks.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    chunks.append(cur)
    tot = sum(len(c) for c in chunks); x = t["start"]
    for c in chunks:
        d = t["dur"] * len(c) / tot; n += 1
        srt.append("%d\n%s --> %s\n%s\n" % (n, ts(x), ts(x + d), c)); x += d
cap = os.path.join(D, NAME + ".ta.srt"); open(cap, "w", encoding="utf8").write("\n".join(srt))
style = "Fontname=Noto Sans Tamil,Bold=1,Fontsize=12,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=1.6,Shadow=0.6,MarginV=78,Alignment=2"
shutil_cap = "cap_" + NAME + ".srt"
import shutil; shutil.copy(cap, shutil_cap)
out = os.path.join(D, NAME + ".mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(WORK, "v.mp4"), "-i", os.path.join(WORK, "a.m4a"), "-vf",
    "subtitles=%s:fontsdir=fonts:force_style='%s'" % (shutil_cap, style), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
    "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", out], check=True)
os.remove(shutil_cap)
print("DONE", out, round(total, 1))
