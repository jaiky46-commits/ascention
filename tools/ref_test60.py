r"""60 s test render of the new edit style: Short-1 narration + planner shots + hard cuts + drone bed + Tamil captions (1920x1080)."""
import glob, json, os, shutil, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot_planner as SP
import ref_cards as RC
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))
os.environ["PATH"] = os.pathsep.join(FF) + os.pathsep + os.environ["PATH"]
TK = r"D:\Claude Project\Perumal\thirukkadaiyur"
W, H, FPS, DUR = 1920, 1080, 30, 60.0
led = json.load(open(os.path.join(ROOT, "output/Ascention/thirukkadaiyur-short-1/voice/timing_ledger.json"), encoding="utf-8"))
cues = [c for c in led["cues"] if c["start_s"] < DUR]
cfg = json.load(open(os.path.join(ROOT, "config_doc_ref.json"), encoding="utf-8"))
shots = [s for s in SP.plan(cues, None, cfg) if s["start"] < DUR]
# pictures: Short-1 story order first, then the rest (no repeats: this is a pacing test, not the story)
order = [93, 87, 84, 66, 75, 99, 102, 105, 108, 309, 117, 168, 219, 177, 180, 183, 186, 189, 192, 213, 156, 210, 477, 417, 435, 429, 432, 453, 471, 468, 489, 498, 510, 255, 276, 240, 261, 267, 297, 225, 384, 378, 375, 387, 393, 408, 411, 162, 159]
CARDS = {5: ("stone_name", dict(label="கல்வெட்டில் உள்ள பெயர்", name="காலகால தேவர்")), 11: ("split_vs", dict(a="நம்பிக்கை", a_sub="மரபு சொல்வது", b="ஆதாரம்", b_sub="கல்லில் உள்ளது")),
         17: ("stone_claim", dict(lines=["இது ஆதாரம் அல்ல", "எமன் உதைபட்டான் என்பதற்கு", "இது ஆதாரம்", "இந்த நம்பிக்கை 1000 ஆண்டு பழையது"])),
         23: ("timeline", dict(points=[("7-ஆம் நூ.", "அப்பர் பாடல்"), ("998", "வணிகரின் கல்வெட்டு"), ("1054", "நிலக்கொடை"), ("1097", "மார்க்கண்டேயன் மடம்"), ("இன்று", "கல்யாணம்")]))}
os.makedirs(os.path.join(ROOT, "work", "_cards"), exist_ok=True)
for i, (k, kw) in CARDS.items(): RC.card(k, os.path.join(ROOT, "work", "_cards", f"s{i}.png"), seed=i, **kw)
ov = RC.Overlay()
for i, s in enumerate(shots):
    a, b = s["start"], min(DUR, s["start"] + s["dur"])
    if i in CARDS: ov.chip(a, b, "கல்வெட்டு")
    else:
        ov.ai_tag(a, b)
        if i in (1, 2, 3): ov.chip(a, b, "மரபு")
        if i in (13, 14): ov.chip(a, b, "இன்றும் நடப்பது")
ov.number_pop(shots[2]["start"], shots[2]["start"] + shots[2]["dur"], "16 வயது")
ov.chapter(shots[8]["start"], shots[8]["start"] + shots[8]["dur"], "அதிசயம் 1", "மறைந்திருக்கும் எமன்")
ov.year_chip(shots[25]["start"], shots[25]["start"] + shots[25]["dur"], "கி.பி. 1025")
ov.write(os.path.join(ROOT, "work", "_ov.ass"))
print("shots", len(shots), "pictures available", len(order))
if len(shots) > len(order): raise SystemExit("need more pictures")
zr, zm = cfg["render"]["zoom_rate"], cfg["render"]["zoom_max"]

def fit(img):
    h, w = img.shape[:2]; s = max(W / w, H / h) * 1.0
    img = cv2.resize(img, (round(w * s) + 2, round(h * s) + 2), interpolation=cv2.INTER_LANCZOS4)
    y, x = (img.shape[0] - H) // 2, (img.shape[1] - W) // 2
    return img[y:y + H, x:x + W]

def frame(img, p, mo, z):
    # p 0..1 progress, z max extra zoom for this shot
    if mo == "zoom_in": s, fx, fy = 1 + z * p, .5, .5
    elif mo == "zoom_out": s, fx, fy = 1 + z * (1 - p), .5, .5
    elif mo == "zoom_in_up": s, fx, fy = 1 + z * p, .5, .5 - .25 * p
    elif mo == "pan_left": s, fx, fy = 1 + z, .65 - .3 * p, .5
    elif mo == "pan_right": s, fx, fy = 1 + z, .35 + .3 * p, .5
    else: s, fx, fy = 1 + z, .5, .35 + .3 * p
    cw, ch = W / s, H / s
    x0 = (W - cw) * fx; y0 = (H - ch) * fy
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)

work = os.path.join(ROOT, "work"); os.makedirs(work, exist_ok=True)
shutil.copyfile(f"{TK}/short-1/thirukkadaiyur-short-1.ta.srt", os.path.join(work, "_t60.srt"))
out = f"{TK}/TEST_60s_newstyle_v2.mp4"
nar = os.path.join(ROOT, "output/Ascention/thirukkadaiyur-short-1/voice/narration.wav")
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-i", nar, "-stream_loop", "-1", "-i", "music/drone_G.wav",
       "-filter_complex", f"[0:v]ass=work/_ov.ass:fontsdir=fonts,subtitles=work/_t60.srt:fontsdir=fonts:force_style='FontName=Noto Sans Tamil,FontSize=12,Bold=1,Outline=2,Shadow=0,Alignment=2,MarginV=26,PrimaryColour=&H00FFFFFF'[v];"
                          f"[2:a]volume={cfg['music']['bed_db']}dB[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]",
       "-map", "[v]", "-map", "[a]", "-t", str(DUR), "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=ROOT)
nf = int(DUR * FPS); f = 0
for i, s in enumerate(shots):
    img = fit(cv2.imdecode(np.fromfile(os.path.join(ROOT, "work", "_cards", f"s{i}.png") if i in CARDS else f"{TK}/stills/t{order[i]}.jpg", np.uint8), cv2.IMREAD_COLOR))
    end = min(DUR, shots[i + 1]["start"] if i + 1 < len(shots) else DUR)
    n = max(1, round(end * FPS) - f)
    z = min(zm, zr * s["dur"])
    for k in range(n):
        if f >= nf: break
        pr.stdin.write(frame(img, k / max(1, n - 1), s["motion"], z).tobytes()); f += 1
while f < nf: pr.stdin.write(frame(img, 1, s["motion"], z).tobytes()); f += 1
pr.stdin.close(); pr.wait(); print("rc", pr.returncode, out)
