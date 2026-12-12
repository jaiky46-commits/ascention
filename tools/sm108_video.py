"""Shiva 108 meditation: 30-min video + the re-edited Short, both with a moving 108-bead rudraksha mala
(one bead slides past the guru-bead marker on every "ஓம் நமசிவாய").

    .venv\\Scripts\\python tools\\sm108_video.py long | short
Needs tools/sm108_audio.py run first (work/shiva-108-meditation/timeline.json + narration mp3).
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from pipeline import visuals, tts, ledger  # noqa: E402
import importlib  # noqa: E402
S = importlib.import_module(os.environ.get('SM_SCRIPT', 'sm108_script'))

FPS = 30
SLUG = S.SLUG
WORK = f"work/{SLUG}/"
OUT = f"output/{SLUG}/"
IMG = "assets/images/"
SHORT = "output/shiva-meditation-short/"
FONT_B = "fonts/NotoSansTamil-Bold.ttf"
SLIDE = [0.2, 0.45, 0.7, 0.9, 1.0]  # one bead's slide, 1 frame each at 15 fps -> ~0.33 s


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


# ---------------------------------------------------------------------------------------------- the mala
def draw_mala(W, H, cx, cy, R, br, k, frac, path):
    """k beads already counted, frac = how far the k-th bead has slid (0..1)."""
    sc = 2
    im = Image.new("RGBA", (W * sc, H * sc), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    X, Y, RR = cx * sc, cy * sc, R * sc
    d.ellipse([X - RR - 70 * sc, Y - RR - 70 * sc, X + RR + 70 * sc, Y + RR + 70 * sc], fill=(10, 5, 0, 120))
    d.ellipse([X - RR, Y - RR, X + RR, Y + RR], outline=(150, 40, 30, 230), width=2 * sc)  # thread
    step = 2 * math.pi / 112  # 108 beads + a gap at the guru bead
    pos = k - 1 + frac if k else 0.0
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for j in range(108):
        a = -math.pi / 2 + (j - pos) * step + 2 * step
        if j < k - 1 or (j == k - 1 and frac >= 1.0):
            col = (236, 178, 60, 255)            # counted: gold
        else:
            col = (112, 52, 28, 255)             # rudraksha brown
        r = br * sc
        if k and j == k - 1:
            r = int(br * 1.7) * sc
            col = (255, 214, 110, 255)
            bx, by = X + RR * math.cos(a), Y + RR * math.sin(a)
            gd.ellipse([bx - r * 2.4, by - r * 2.4, bx + r * 2.4, by + r * 2.4], fill=(255, 190, 80, 150))
        bx, by = X + RR * math.cos(a), Y + RR * math.sin(a)
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=col, outline=(50, 20, 8, 255), width=sc)
        d.ellipse([bx - r * .45, by - r * .55, bx - r * .05, by - r * .2], fill=(255, 240, 200, 90))  # shine
    # guru bead + marker at the top
    gx, gy, gr = X, Y - RR - 34 * sc, int(br * 2.1) * sc
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(150, 30, 20, 255), outline=(255, 200, 90, 255), width=2 * sc)
    d.polygon([(X - 9 * sc, Y - RR - 14 * sc), (X + 9 * sc, Y - RR - 14 * sc), (X, Y - RR + 2 * sc)], fill=(255, 210, 100, 255))
    im = Image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10 * sc)), im)
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype(FONT_B, int(R * 0.42) * sc)
    small = ImageFont.truetype(FONT_B, int(R * 0.12) * sc)
    d.text((X, Y - 10 * sc), str(k), font=big, fill=(255, 220, 130, 255), anchor="mm", stroke_width=3 * sc,
           stroke_fill=(60, 20, 0, 255))
    d.text((X, Y + R * 0.30 * sc), "/ 108", font=small, fill=(255, 235, 200, 230), anchor="mm")
    d.text((X, Y + R * 0.52 * sc), "ஓம் நமசிவாய", font=small, fill=(255, 200, 110, 255), anchor="mm")
    im.resize((W, H), Image.LANCZOS).save(path)


def mala_track(W, H, cx, cy, R, br, chant_times, t0, t_end, tag):
    """PNG states + concat list, timed so bead k starts sliding at chant_times[k-1]. Returns concat file path."""
    d = f"{WORK}mala_{tag}/"
    os.makedirs(d, exist_ok=True)
    entries = []
    def png(k, f):
        p = f"{d}m{k:03d}_{int(f * 100):03d}.png"
        if not os.path.exists(p):
            draw_mala(W, H, cx, cy, R, br, k, f, p)
        return os.path.abspath(p).replace("\\", "/")
    t = t0
    entries.append((png(0, 0.0), chant_times[0] - t0))
    for k, tc in enumerate(chant_times, 1):
        nxt = chant_times[k] if k < len(chant_times) else t_end
        for f in SLIDE[:-1]:
            entries.append((png(k, f), 1 / 15))
        entries.append((png(k, 1.0), nxt - tc - (len(SLIDE) - 1) / 15))
    lst = f"{d}list.txt"
    with open(lst, "w", encoding="utf-8") as fh:
        for p, du in entries:
            fh.write(f"file '{p}'\nduration {du:.4f}\n")
        fh.write(f"file '{entries[-1][0]}'\n")
    return lst


# ---------------------------------------------------------------------------------------------- long video
SECTIONS = [  # (first line starts with, images for the section)
    ("__START__", ["wm_corridor_ceiling.jpg", "gen_temple_bell.png"]),
    ("தரையிலோ", ["gen_hall_empty_dawn.png"]),
    ("இப்போது, உங்கள் மூச்சை", ["gen_breath_dawn.png", "gen_water_ripple.png"]),
    ("இப்போது, உடலின்", ["gen_lotus_pond_dawn.png", "gen_dewdrop_macro.png"]),
    ("இப்போது, உங்கள் மனக்கண்ணில்", ["gen_candle_flame.png", "gen_temple_bell.png"]),
    ("நமசிவாய. ந,", ["gen_hands_mudra.png"]),
    ("__CHANT__", ["gen_candle_flame.png"]),
    ("நூற்றியெட்டு.", ["gen_open_sky_dawn.png"]),
    ("இப்போது, மெதுவாக", ["gen_breath_dawn.png", "gen_temple_bell.png"]),
]


def srt_time(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srts(ev, base):
    for lang in ("ta", "en"):
        rows = []
        for e in ev:
            if e["kind"] == "line":
                rows.append((e["t"], e["t"] + e["dur"], e["text"] if lang == "ta" else e["en"]))
            elif e["kind"] == "chant":
                rows.append((e["t"], e["t"] + e["dur"] + 0.3,
                             f"{'ஓம் நமசிவாய' if lang == 'ta' else 'Om Namah Shivaya'}  ({e['n']}/108)"))
        with open(f"{base}.{lang}.srt", "w", encoding="utf-8") as fh:
            for i, (a, b, txt) in enumerate(rows, 1):
                fh.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")


def long():
    cfg = json.load(open("config_doc.json", encoding="utf-8"))
    tl = json.load(open(WORK + "timeline.json", encoding="utf-8"))
    ev, total = tl["events"], tl["total_s"]
    starts = []
    sections = getattr(S, 'SECTIONS', SECTIONS)
    for key, imgs in sections:
        if key == "__START__":
            t = 0.0
        elif key == "__CHANT__":
            t = next(e["t"] for e in ev if e["kind"] == "chant") - 4.0
        else:
            t = next(e["t"] for e in ev if e["kind"] == "line" and e["text"].startswith(key)) - 1.0
        starts.append(t)
    segs = []
    for si, (key, imgs) in enumerate(sections):
        a, b = starts[si], (starts[si + 1] if si + 1 < len(sections) else total)
        for n, im in enumerate(imgs):
            s0, s1 = a + (b - a) * n / len(imgs), a + (b - a) * (n + 1) / len(imgs)
            segs.append((im, s0, s1))
    os.makedirs(WORK + "seg", exist_ok=True)
    parts = []
    for i, (im, s0, s1) in enumerate(segs):
        frames = round(s1 * FPS) - round(s0 * FPS)
        out = f"{WORK}seg/s{i:02d}.mp4"
        if not os.path.exists(out):
            canvas = f"{WORK}seg/s{i:02d}.png"
            visuals.make_image_canvas(IMG + im, canvas, cfg, darken=0.35 if key == "__CHANT__" else 0.15)
            visuals.render_kenburns(canvas, out, frames / FPS, cfg, motion="zoom_in" if i % 2 == 0 else "zoom_out",
                                    frames=frames)
        parts.append((out, frames))
        print("seg", i, im, f"{frames / FPS:.0f}s", flush=True)
    chants = [e["t"] for e in ev if e["kind"] == "chant"]
    lst = mala_track(1920, 1080, 960, 520, 360, 9, chants, chants[0] - 3.5, chants[-1] + 12, "long")
    m0 = chants[0] - 3.5
    m1 = chants[-1] + 12
    inputs, fl = [], []
    for i, (p, frames) in enumerate(parts):
        inputs += ["-i", p]
        du = frames / FPS
        fl.append(f"[{i}:v]fps={FPS},format=yuv420p,fade=in:st=0:d=1.2,fade=out:st={du - 1.2:.3f}:d=1.2[v{i}]")
    n = len(parts)
    fl.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[bg]")
    fl.append(f"[{n}:v]fps={FPS},format=rgba,setpts=PTS+{m0:.3f}/TB,fade=in:st={m0:.3f}:d=2:alpha=1,"
              f"fade=out:st={m1 - 2:.3f}:d=2:alpha=1[mala]")
    fl.append(f"[bg][mala]overlay=0:0:eof_action=pass:enable='between(t,{m0:.3f},{m1:.3f})'[outv]")
    ff(*inputs, "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{OUT}audio/{SLUG}_narration.mp3",
       "-filter_complex", ";".join(fl), "-map", "[outv]", "-map", f"{n + 1}:a", "-c:v", "libx264", "-preset", "veryfast",
       "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart",
       f"{OUT}{SLUG}.mp4")
    write_srts(ev, f"{OUT}{SLUG}")
    print("done", f"{OUT}{SLUG}.mp4")


# ---------------------------------------------------------------------------------------------- short
CTA_TA = ("முப்பது நிமிட சிவ தியானம் வேண்டுமா? நூற்றியெட்டு முறை ஓம் நமசிவாய. முழு வீடியோவை, இந்த வீடியோவுக்குக் "
          "கீழே லிங்க் செய்திருக்கிறோம். அந்த லிங்கைத் தொட்டு, இப்போதே பாருங்கள்.")
CTA_EN = ["Would you like a 30-minute Shiva meditation?", "Om Namah Shivaya, 108 times.",
          "The full video is linked below this video.", "Tap that link and watch it now."]
CUT = 61.433  # start of the old "15-minute video" end card


def short():
    cfg = json.load(open("config_shorts.json", encoding="utf-8"))
    b = json.load(open("briefs/shiva-meditation-short.json", encoding="utf-8"))
    src = SHORT + "shiva-meditation-short.mp4"
    L = ledger.Ledger(WORK + "short_tts.json")
    cta_ta = getattr(S, "SHORT_CTA_TA", CTA_TA)
    cta_en = getattr(S, "SHORT_CTA_EN", CTA_EN)
    r = tts.synth_cue("cta", cta_ta, b["voice"], b["rate"], b["pitch"], WORK + "short_tts", L)
    tail = r["duration_s"] + 2.5
    canvas = WORK + "short_cta.png"
    visuals.make_quote_canvas("30 நிமிட சிவ தியானம் வேண்டுமா?\n108 முறை ஓம் நமசிவாய\nலிங்க் கீழே", canvas, cfg,
                              bg_image=IMG + "gen_temple_bell.png")
    chants = [46.908, 49.611, 52.314]
    lst = mala_track(1080, 1920, 540, 800, 330, 8, chants, 43.0, 54.1, "short")
    fl = (f"[0:v]trim=0:{CUT},setpts=PTS-STARTPTS,fps={FPS},format=yuv420p[a];"
          f"[1:v]fps={FPS},format=rgba,setpts=PTS+43/TB,fade=in:st=43:d=0.8:alpha=1,fade=out:st=53.3:d=0.8:alpha=1[m];"
          f"[a][m]overlay=0:0:eof_action=pass:enable='between(t,43,54.1)'[av];"
          f"[2:v]scale=1296:2304,zoompan=z='1+0.0006*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps={FPS},"
          f"trim=0:{tail:.2f},setpts=PTS-STARTPTS,format=yuv420p,fade=in:d=0.5,fade=out:st={tail - 0.8:.2f}:d=0.8[tv];"
          f"[av][tv]concat=n=2:v=1:a=0[v];"
          f"[0:a]atrim=0:{CUT},asetpts=PTS-STARTPTS,afade=t=out:st={CUT - 0.4}:d=0.4[oa];"
          f"[3:a]{b.get('voice_fx', 'anull')},adelay=500|500,apad,atrim=0:{tail:.2f}[cv];"
          f"[4:a]atrim=0:{tail:.2f},volume=0.35,afade=t=in:d=0.5,afade=t=out:st={tail - 1.2:.2f}:d=1.2[dr];"
          f"[cv][dr]amix=inputs=2:normalize=0[ta];[oa][ta]concat=n=2:v=0:a=1[aout]")
    out = f"{OUT}shiva-108-short.mp4"
    ff("-i", src, "-f", "concat", "-safe", "0", "-i", lst, "-loop", "1", "-i", canvas, "-i", r["path"],
       "-i", "music/spiritual_pad.mp3", "-filter_complex", fl, "-map", "[v]", "-map", "[aout]",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
       "-t", f"{CUT + tail:.2f}", "-movflags", "+faststart", out)
    # subtitles: the old ones up to the cut, then the new call to action
    for lang in ("ta", "en"):
        old = open(f"{SHORT}shiva-meditation-short.{lang}.srt", encoding="utf-8").read().strip().split("\n\n")
        keep = [blk for blk in old if blk.split("\n")[1].split(" --> ")[0] < "00:01:01,400"]
        lines = [cta_ta] if lang == "ta" else cta_en
        span = r["duration_s"] / len(lines)
        for j, txt in enumerate(lines):
            a = CUT + 0.5 + j * span
            keep.append(f"0\n{srt_time(a)} --> {srt_time(a + span)}\n{txt}")
        with open(f"{OUT}shiva-108-short.{lang}.srt", "w", encoding="utf-8") as fh:
            for i, blk in enumerate(keep, 1):
                fh.write(f"{i}\n" + "\n".join(blk.split("\n")[1:]) + "\n\n")
    print("done", out, f"{CUT + tail:.1f}s")


if __name__ == "__main__":
    {"long": long, "short": short}[sys.argv[1]]()
