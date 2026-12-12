"""Unsolved Universe Ep1 Short (teaser, ~50 s, 1080x1920). Voice = Ep1's Christopher.
    .venv\\Scripts\\python tools\\cosmic_ep01_short.py
Builds short/ep01_short.mp4, ep01_short.en.srt, ep01_short_cover.jpg
"""
import asyncio, glob, os, shutil, subprocess
import edge_tts
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.join(ROOT, "output", "new-explainer-channel", "cosmic-history", "ep01-the-997-problem")
OUT = os.path.join(EP, "short"); os.makedirs(OUT, exist_ok=True)
FI = os.path.join(EP, "flow_images"); AS = os.path.join(EP, "build", "assets")
FONT = os.path.join(EP, "build", "f.ttf")
FF = shutil.which("ffmpeg") or "ffmpeg"
W, H, FPS = 1080, 1920, 30
VOICE, RATE, PITCH = "en-US-ChristopherNeural", "-8%", "-2Hz"
MASTER = ("highpass=f=75,equalizer=f=130:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=2:g=1.5,"
          "acompressor=threshold=-18dB:ratio=3:attack=10:release=180:makeup=2")
GAP, HEAD, TAIL = 0.28, 0.5, 1.6


def fi(prefix):
    return glob.glob(os.path.join(FI, prefix + "*"))[0]


# (narration, image, kind)  kind: cover = full-bleed cartoon, real = photo on black
LINES = [
    ("April 2025. Astronomers announce a number: ninety-nine point seven percent.", fi("Teal_ocean_world"), "cover"),
    ("A sign of alien life, on a planet one hundred twenty-four light years away.", os.path.join(AS, "n_smacs.jpg"), "real"),
    ("It should have been the biggest day in science. Instead, most scientists said: not so fast.", fi("Giant_red_stamp"), "cover"),
    ("Because in physics, ninety-nine point seven percent is not enough to call it a discovery.", fi("Two_giant_glowing_dice"), "cover"),
    ("The gas behind the claim is made, on Earth, almost only by living things.", fi("Glowing_molecule"), "cover"),
    ("But then a twist arrived, from the most unexpected place.", fi("Judge_bench"), "cover"),
    ("So did we find alien life, or did we fool ourselves? The full trial is in the linked video.", fi("Glowing_nebula_question"), "cover"),
]


def run(*a):
    subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def dur(p):
    r = subprocess.run([shutil.which("ffprobe") or "ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout)


async def synth(i, text):
    mp3 = os.path.join(OUT, f"v{i}.mp3"); words = []
    c = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    return mp3, words


def ass_t(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def srt_t(t):
    ms = int(round(t * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def scene(i, img, kind, d, mode):
    """Ken Burns clip of exactly d seconds."""
    n = int(round(d * FPS))
    src = Image.open(img).convert("RGB")
    cv = Image.new("RGB", (int(W * 1.2), int(H * 1.2)), (0, 0, 0))
    if kind == "cover":
        s = max(cv.width / src.width, cv.height / src.height)
        im = src.resize((int(src.width * s) + 1, int(src.height * s) + 1), Image.LANCZOS)
        x = (im.width - cv.width) // 2
        cv = im.crop((x, 0, x + cv.width, cv.height))
    else:  # real photo on plain black
        s = cv.width / src.width
        im = src.resize((cv.width, int(src.height * s)), Image.LANCZOS)
        cv.paste(im, (0, (cv.height - im.height) // 2))
    p = os.path.join(OUT, f"s{i}.png"); cv.save(p)
    z = f"min(1+0.18*on/{n},1.18)" if mode == "in" else f"max(1.18-0.18*on/{n},1)"
    vf = f"zoompan=z='{z}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={n}:s={W}x{H}:fps={FPS},format=yuv420p"
    o = os.path.join(OUT, f"s{i}.mp4")
    run(FF, "-y", "-loop", "1", "-i", p, "-vf", vf, "-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-crf", "18", o)
    return o


def main():
    res = [asyncio.run(synth(i, t)) for i, (t, _, _) in enumerate(LINES)]
    starts, t = [], HEAD
    lens = [dur(m) for m, _ in res]
    for L in lens:
        starts.append(t); t += L + GAP
    total = t - GAP + TAIL
    inputs, filt = [], []
    for i, (m, _) in enumerate(res):
        inputs += ["-i", m]; filt.append(f"[{i}:a]adelay={int(starts[i]*1000)}:all=1[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(res))) + f"amix=inputs={len(res)}:normalize=0,{MASTER},apad=whole_dur={total}[o]"
    voice = os.path.join(OUT, "voice.wav")
    run(FF, "-y", *inputs, "-filter_complex", ";".join(filt) + ";" + mix, "-map", "[o]", "-t", f"{total}", voice)
    bounds = [0.0] + [(starts[i] - GAP / 2) for i in range(1, len(res))] + [total]
    clips = []
    for i, (_, img, kind) in enumerate(LINES):
        clips.append(scene(i, img, kind, bounds[i + 1] - bounds[i], "in" if i % 2 == 0 else "out"))
    cl = os.path.join(OUT, "concat.txt")
    open(cl, "w").write("".join("file '" + c.replace("\\", "/") + "'\n" for c in clips))
    vid = os.path.join(OUT, "video_nocap.mp4")
    run(FF, "-y", "-f", "concat", "-safe", "0", "-i", cl, "-c", "copy", vid)
    ev, srt, n = [], [], 1
    for i, (_, words) in enumerate(res):
        for j in range(0, len(words), 3):
            g = words[j:j + 3]; a = starts[i] + g[0][1]
            b = starts[i] + g[-1][2] + 0.12
            if j + 3 < len(words):
                b = max(b, starts[i] + words[j + 3][1])
            txt = " ".join(w[0] for w in g)
            ev.append(f"Dialogue: 0,{ass_t(a)},{ass_t(b)},Cap,,0,0,0,,{txt.upper()}")
            srt.append(f"{n}\n{srt_t(a)} --> {srt_t(b)}\n{txt}\n"); n += 1
    ass = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
           "Style: Cap,Arial Black,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,9,2,2,60,60,520,1\n\n"
           "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(ev) + "\n")
    ap = os.path.join(OUT, "cap.ass"); open(ap, "w", encoding="utf-8").write(ass)
    open(os.path.join(OUT, "ep01_short.en.srt"), "w", encoding="utf-8").write("\n".join(srt))
    final = os.path.join(OUT, "ep01_short.mp4")
    apq = ap.replace("\\", "/").replace(":", "\\:")
    run(FF, "-y", "-i", vid, "-i", voice, "-vf", f"ass='{apq}'", "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
        "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", final)
    print("DONE", final, round(total, 1), "s")
    cover()


def cover():
    img = Image.open(fi("Teal_ocean_world")).convert("RGB")
    s = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    x = (img.width - W) // 2
    img = img.crop((x, 0, x + W, H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(H):
        a = int(max(0, (y - H * 0.35) / (H * 0.65)) * 200)
        d.line([(0, y), (W, y)], fill=(5, 12, 24, a))
    img = Image.alpha_composite(img.convert("RGBA"), ov); d = ImageDraw.Draw(img)
    big = ImageFont.truetype(FONT, 190); mid = ImageFont.truetype(FONT, 64)

    def txt(t, y, f, fill, st):
        w = d.textlength(t, font=f)
        d.text(((W - w) / 2, y), t, font=f, fill=fill, stroke_width=st, stroke_fill=(0, 0, 0))
    d.rounded_rectangle((300, 1050, 780, 1140), 40, fill=(255, 183, 77))
    txt("99.7% SURE", 1048, mid, (20, 20, 20), 0)
    txt("ALIEN", 1160, big, (255, 255, 255), 12)
    txt("LIFE?!", 1350, big, (255, 183, 77), 12)
    img.convert("RGB").save(os.path.join(OUT, "ep01_short_cover.jpg"), quality=92)


if __name__ == "__main__":
    main()
