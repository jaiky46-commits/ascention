"""Divya Desam explainer Short (2026-10-19): "What is 108 Divya Desam? 106 are here, where are the other 2?"
Reuses footage 0:46-1:13.5 of output/Ascention/perumal-02/perumal-02.mp4 (the Divya Desam explainer), adds a new hook line,
a bridge line, the linked-video CTA and the channel outro in the same Pallavi voice.

    .venv\\Scripts\\python tools\\dd_short.py tts     # narration lines + durations
    .venv\\Scripts\\python tools\\dd_short.py cover   # thumbnail / first frame
    .venv\\Scripts\\python tools\\dd_short.py build   # video + subtitles
Run with .venv\\Scripts and ffmpeg on PATH (mv.cmd does this) so Tamil shapes with fribidi.
"""
import json
import math
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from pipeline import thumbnail as TH, tts as TTS  # noqa: E402

SLUG = "divya-desam-short"
OUT = f"output/Ascention/{SLUG}"
AUD = f"{OUT}/audio"
TMP = f"{OUT}/_tmp"
SRC = "output/Ascention/perumal-02/perumal-02.mp4"
K = "output/Ascention/perumal-02/flow/"
CFG = json.load(open("config_shorts.json", encoding="utf-8"))
W, H = 1080, 1920
VOICE, RATE, PITCH = "ta-IN-PallaviNeural", "-6%", "+0Hz"
FX = "bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08"
BED = "music/perumal-02_bed.wav"
CLIP_START, CLIP_END = 46.15, 61.95    # 0:46.0 -> 1:01.9; 1:02-1:08.5 names where the other two are, so it is cut (answer stays in the full video)

OUTRO = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
         "எங்கள் சேனலை Subscribe செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
LINES = [
    ("hook", "நூற்றெட்டு திவ்ய தேசங்கள்… ஆனால், இந்த பூமியில் நூற்றாறு மட்டுமே?! மீதி இரண்டு எங்கே?",
     "108 Divya Desams… but only 106 are on this earth?! Where are the other two?"),
    ("bridge", "மீதி இரண்டு எங்கே? அதன் விடை, முழு வீடியோவில். இன்று, அந்த நூற்றெட்டில் ஒரு கோயிலைப் பற்றிப் பேசப் போகிறோம்.",
     "Where are the other two? The answer is in the full video. Today, we will talk about one of those 108 temples."),
    ("cta", "அந்தக் கோயிலின் முழு வீடியோவை, இந்த வீடியோவுக்குக் கீழே லிங்க் செய்திருக்கிறோம். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள்.",
     "The full video of that temple is linked below this one. Tap that link and watch it now."),
    ("outro", OUTRO,
     "For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story."),
]
# the reused clip's own captions (from perumal-02.en.srt / .ta.srt, 46.2 -> 73.4)


def sh(*a):
    subprocess.run(a, check=True, capture_output=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True, check=True).stdout)


def do_tts():
    os.makedirs(AUD, exist_ok=True)
    info = {}
    for key, ta, en in LINES:
        raw, fx = f"{AUD}/{key}_raw.mp3", f"{AUD}/{key}.wav"
        TTS._run_synth(ta, VOICE, RATE, PITCH, raw)
        sh("ffmpeg", "-y", "-i", raw, "-af", FX, "-ar", "44100", "-ac", "2", fx)
        info[key] = round(dur(fx), 3)
        print(key, info[key], flush=True)
    json.dump(info, open(f"{AUD}/durations.json", "w"))


def font(size):
    return ImageFont.truetype("fonts/NotoSerifTamil-Bold.ttf", size)


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for wd in text.split():
        t = (cur + " " + wd).strip()
        if d.textbbox((0, 0), t, font=f)[2] <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


def cover_fit(img, w, h, bx=0.5, by=0.5):
    s = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x, y = int((img.width - w) * bx), int((img.height - h) * by)
    return img.crop((x, y, x + w, y + h))


def lamp_layers(dark_tail=2):
    """108 lamps (12 x 9) as an additive glow layer + a crisp RGBA layer; the last `dark_tail` are unlit rings with a '?'."""
    cols, rows, gap, r = 12, 9, 76, 27
    x0 = (W - (cols - 1) * gap) // 2
    y0 = 120
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    crisp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(crisp)
    pts = [(x0 + c * gap, y0 + rr * gap) for rr in range(rows) for c in range(cols)]
    for i, (x, y) in enumerate(pts):
        if i >= len(pts) - dark_tail:
            continue
        gd.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=(255, 150, 30))
        cd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 205, 80, 255))
        cd.ellipse([x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55], fill=(255, 245, 200, 255))
    qf = font(44)
    for x, y in pts[-dark_tail:]:
        cd.ellipse([x - r, y - r, x + r, y + r], outline=(255, 90, 54, 255), width=5, fill=(15, 10, 12, 255))
        bb = cd.textbbox((0, 0), "?", font=qf)
        cd.text((x - (bb[2] - bb[0]) / 2, y - (bb[3] - bb[1]) / 2 - bb[1]), "?", font=qf, fill=(255, 90, 54, 255))
    return glow.filter(ImageFilter.GaussianBlur(18)), crisp


FL = f"{OUT}/flow/"


def do_cover():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    out = f"{OUT}/{SLUG}.thumb.jpg"
    orig = TH._wrap
    TH._wrap = lambda d, t, f, w: sum([orig(d, part, f, w) for part in t.split("\n")], [])   # honour our own line break
    TH.make_shorts_cover(FL + "dd_f01_lamps.jpg", "106 இங்கே…\n2 எங்கே?!", out, CFG, kicker="108 திவ்ய தேசம்", bias_y=0.3)
    TH._wrap = orig
    print("cover ->", out)


def text_png(path, lines_spec, fill_bg=None):
    """Transparent 1080x1920 overlay; lines_spec = [(text, size, y, kind)] kind: hook | white | badge."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    floor = 0
    for text, size, y, kind in lines_spec:
        y = max(y, floor)          # never start a line on top of the previous (wrapped) one
        f = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", size) if text.isascii() else font(size)
        for ln in wrap(d, text, f, int(W * 0.88)):
            bb = d.textbbox((0, 0), ln, font=f)
            x = (W - (bb[2] - bb[0])) / 2
            if kind == "badge":
                pw, ph = bb[2] - bb[0] + 70, bb[3] - bb[1] + 44
                d.rounded_rectangle([(W - pw) / 2, y - 14, (W + pw) / 2, y - 14 + ph + 14], radius=26, fill=(255, 90, 54, 255))
                d.text((x, y), ln, font=f, fill=(255, 255, 255, 255))
            elif kind == "hook":
                d.text((x, y), ln, font=f, fill=(255, 255, 255, 255), stroke_width=max(4, size // 16), stroke_fill=(255, 90, 54, 255))
            else:
                d.text((x, y), ln, font=f, fill=(255, 245, 225, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
            y += int(size * 1.2)
        floor = y + 10
    im.save(path)


def card_png(path, photo, spec, darken=0.5):
    img = cover_fit(Image.open(photo).convert("RGB"), W, H, 0.5, 0.4)
    img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), darken)
    img = img.convert("RGBA")
    ov = f"{path}.ov.png"
    text_png(ov, spec)
    img.alpha_composite(Image.open(ov))
    img.convert("RGB").save(path, quality=95)
    os.remove(ov)


def seg_still(png, wav, out, secs, zoom=0.06, mix_bed=True):
    """Ken Burns still + voice (+ music bed) -> mp4 segment of exactly `secs`."""
    n = round(secs * 30)
    zp = f"zoompan=z='1+{zoom}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps=30"
    if mix_bed:
        af = (f"[1:a]apad,atrim=0:{secs},asetpts=N/SR/TB[vo];[2:a]aloop=-1:size=2e9,atrim=0:{secs},volume=-20dB,asetpts=N/SR/TB[m];"
              f"[vo][m]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={secs - 0.25}:d=0.25,aresample=44100[a]")
    sh("ffmpeg", "-y", "-loop", "1", "-i", png, "-i", wav, "-i", BED, "-filter_complex",
       f"[0:v]scale=2160:3840,{zp},format=yuv420p[v];{af}", "-map", "[v]", "-map", "[a]", "-t", str(secs),
       "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-r", "30", "-c:a", "aac", "-b:a", "192k", out)


def caption_png(path, text):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(54)
    lines = wrap(d, text, f, int(W * 0.86))
    y = 1500
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=f)
        d.text(((W - (bb[2] - bb[0])) / 2, y), ln, font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
        y += 72
    im.save(path)


def do_build():
    os.makedirs(TMP, exist_ok=True)
    D = json.load(open(f"{AUD}/durations.json"))
    cover = f"{OUT}/{SLUG}.thumb.jpg"
    seg = []
    s1 = round(D["hook"] + 0.5, 3)
    seg_still(cover, f"{AUD}/hook.wav", f"{TMP}/s1.mp4", s1, 0.05)
    seg.append(("hook", s1))
    # 2 what-is-a-Divya-Desam: audio from the long video (0:46.1-1:01.95), hf_108 animation (12.5 s) on a blurred Flow
    # backdrop with NO other text (the animation carries its own title), then a Flow gopuram for the rest. One caption layer only.
    cl = round(CLIP_END - CLIP_START, 3)
    HF = 12.5
    sh("ffmpeg", "-y", "-ss", str(CLIP_START), "-t", str(cl), "-i", SRC, "-vn", "-af",
       f"afade=t=in:d=0.2,afade=t=out:st={cl - 0.35}:d=0.35,aresample=44100", f"{TMP}/s2.wav")
    caps = [(a - CLIP_START, b - CLIP_START, tx) for a, b, tx in parse_srt("output/Ascention/perumal-02/perumal-02.ta.srt")
            if a >= CLIP_START and b <= CLIP_END + 0.3]
    caps = merge_caps(caps)
    ins, fl, last = ["-i", f"{TMP}/s2a.mp4"], "", "[0:v]"
    for i, (a, b, tx) in enumerate(caps):
        caption_png(f"{TMP}/cap{i}.png", tx)
        ins += ["-i", f"{TMP}/cap{i}.png"]
        fl += f"{last}[{i + 1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[o{i}];"
        last = f"[o{i}]"
    # picture: animation part, then the gopuram still
    sh("ffmpeg", "-y", "-loop", "1", "-i", FL + "dd_f02_alvar.jpg", "-i", f"output/Ascention/perumal-02/hf/hf_108.mp4", "-filter_complex",
       f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.30[bg];"
       f"[1:v]split[h1][h2];[h2]crop=iw*0.46:ih*0.085:iw*0.27:ih*0.735,boxblur=10:3[hb];[h1][hb]overlay=W*0.27:H*0.735,"
       f"scale={W}:-2,setsar=1[fg];[bg][fg]overlay=0:(H-h)/2:shortest=1,fps=30,format=yuv420p[v]",
       "-map", "[v]", "-t", str(HF), "-c:v", "libx264", "-crf", "16", "-preset", "medium", f"{TMP}/s2_hf.mp4")
    n = round((cl - HF) * 30)
    sh("ffmpeg", "-y", "-loop", "1", "-i", FL + "dd_f04_gopuram.jpg", "-vf",
       f"scale=2160:3840,zoompan=z='1+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps=30,format=yuv420p",
       "-t", str(round(cl - HF, 3)), "-c:v", "libx264", "-crf", "16", "-preset", "medium", f"{TMP}/s2_g.mp4")
    sh("ffmpeg", "-y", "-i", f"{TMP}/s2_hf.mp4", "-i", f"{TMP}/s2_g.mp4", "-filter_complex",
       "[0:v]setsar=1,fps=30,format=yuv420p[a0];[1:v]setsar=1,fps=30,format=yuv420p[a1];[a0][a1]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-preset", "medium", f"{TMP}/s2a.mp4")
    sh("ffmpeg", "-y", *ins, "-i", f"{TMP}/s2.wav", "-filter_complex", fl.rstrip(";").replace(last, last) + f";{last}format=yuv420p[vv]" if fl else "[0:v]null[vv]",
       "-map", "[vv]", "-map", f"{len(ins) // 2}:a", "-t", str(cl), "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-r", "30",
       "-c:a", "aac", "-b:a", "192k", f"{TMP}/s2.mp4")
    seg.append(("clip", round(dur(f"{TMP}/s2.mp4"), 3)))
    card_png(f"{TMP}/c3.png", FL + "dd_f05_perumal.jpg", [("மீதி 2 எங்கே?!", 104, 520, "hook"), ("விடை, முழு வீடியோவில்!", 88, 700, "hook"),
                                                          ("இன்று, 108ல் ஒரு திவ்ய தேசம்", 52, 1060, "white")], 0.42)
    s3 = round(D["bridge"] + 0.5, 3)
    seg_still(f"{TMP}/c3.png", f"{AUD}/bridge.wav", f"{TMP}/s3.mp4", s3, 0.06)
    seg.append(("bridge", s3))
    card_png(f"{TMP}/c4.png", FL + "dd_f06_hands.jpg", [("முழு வீடியோ…", 112, 560, "hook"), ("கீழே லிங்கில்!", 112, 710, "hook")], 0.42)
    s4 = round(D["cta"] + 0.6, 3)
    seg_still(f"{TMP}/c4.png", f"{AUD}/cta.wav", f"{TMP}/s4.mp4", s4, 0.05)
    seg.append(("cta", s4))
    card_png(f"{TMP}/c5.png", FL + "dd_f07_corridor.jpg", [("SUBSCRIBE", 70, 560, "badge"), ("ஒவ்வொரு கோயிலும்", 78, 740, "hook"),
                                                          ("ஒரு கதை.", 78, 850, "hook"),
                                                          ("Ascension - The Sacred Journey", 50, 1010, "white")], 0.45)
    s5 = round(D["outro"] + 0.8, 3)
    seg_still(f"{TMP}/c5.png", f"{AUD}/outro.wav", f"{TMP}/s5.mp4", s5, 0.05)
    seg.append(("outro", s5))
    with open(f"{TMP}/list.txt", "w") as f:
        for i in range(1, 6):
            f.write(f"file 's{i}.mp4'\n")
    sh("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/joined.mp4")
    final = f"{OUT}/{SLUG}.mp4"
    sh("ffmpeg", "-y", "-i", f"{TMP}/joined.mp4", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", final)
    print("final", final, round(dur(final), 2), "s")
    json.dump(seg, open(f"{TMP}/segments.json", "w"))
    write_srts(seg)


def merge_caps(caps):
    """Tamil caption lines of the clip: join the 2-3 line fragments of one sentence so each caption is a full phrase."""
    out = []
    for a, b, tx in caps:
        if out and a - out[-1][1] < 0.05 and not out[-1][2].rstrip().endswith(("?", ".")):
            out[-1] = (out[-1][0], b, out[-1][2] + " " + tx)
        else:
            out.append((a, b, tx))
    return out


def ts(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def parse_srt(p):
    out = []
    for blk in open(p, encoding="utf-8").read().replace("\r", "").strip().split("\n\n"):
        ln = blk.split("\n")
        if len(ln) < 3:
            continue
        a, b = ln[1].split(" --> ")
        f = lambda x: sum(float(v) * m for v, m in zip(x.replace(",", ".").split(":"), (3600, 60, 1)))
        out.append((f(a), f(b), " ".join(ln[2:])))
    return out


def write_srts(seg):
    starts, t = {}, 0.0
    for k, d in seg:
        starts[k] = t
        t += d
    for lang, idx in (("ta", 1), ("en", 2)):
        cues = []
        for k, ta, en in LINES:
            if k == "clip":
                continue
        for k, d in seg:
            if k == "clip":
                src = parse_srt(f"output/Ascention/perumal-02/perumal-02.{lang}.srt")
                for a, b, tx in src:
                    if a >= CLIP_START and b <= CLIP_END + 0.3:
                        cues.append((starts["clip"] + a - CLIP_START, starts["clip"] + b - CLIP_START, tx))
            else:
                tx = [l for l in LINES if l[0] == k][0][idx]
                words = tx.split()
                n = max(1, math.ceil(len(tx) / 44))          # <=~44 chars a subtitle, time shared by length
                per = math.ceil(len(words) / n)
                chunks = [" ".join(words[i:i + per]) for i in range(0, len(words), per)]
                total = sum(len(c) for c in chunks)
                t0, span = starts[k] + 0.1, d - 0.2
                for c in chunks:
                    t1 = t0 + span * len(c) / total
                    cues.append((t0, t1 - 0.03, c))
                    t0 = t1
        cues.sort()
        with open(f"{OUT}/{SLUG}.{lang}.srt", "w", encoding="utf-8") as f:
            for i, (a, b, tx) in enumerate(cues, 1):
                f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{tx}\n\n")
    print("srt written")


if __name__ == "__main__":
    {"tts": do_tts, "cover": do_cover, "build": do_build}[sys.argv[1]]()
