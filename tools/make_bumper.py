"""Builds assets/brand/ascension_bumper.mp4 -- the channel's intro sting:
"ASCENSION / The Sacred Journey" title card (gold serif on deep indigo, a
glow rising upward) with an original synthesized signature: an ascending
temple-bell phrase (Sa - Ga - Pa - Sa') over a low drone swell.

Exactly 5.2s @ 30fps, 1920x1080, 44.1kHz stereo -- same length as the
previous bumper, so .srt offsets / chapter timestamps don't shift.

    .venv/Scripts/python tools/make_bumper.py
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 1920, 1080, 30, 5.2
OUT = "assets/brand/ascension_bumper.mp4"
WORK = "work/_bumper"
FONT_DIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
TITLE_FONT = os.path.join(FONT_DIR, "palab.ttf")    # Palatino Linotype Bold
SUB_FONT = os.path.join(FONT_DIR, "palai.ttf")      # Palatino Linotype Italic
GOLD, IVORY = (226, 190, 110), (240, 230, 212)


def canvas() -> str:
    cw, ch = int(W * 1.08), int(H * 1.08)
    bg = Image.new("RGB", (cw, ch), (8, 8, 22))
    # radial glow, centred a little below the title so light seems to rise
    glow = Image.new("L", (cw, ch), 0)
    gd = ImageDraw.Draw(glow)
    cx, cy = cw // 2, int(ch * 0.58)
    for r in range(700, 0, -10):
        gd.ellipse((cx - r * 1.6, cy - r, cx + r * 1.6, cy + r), fill=int(170 * (1 - r / 700) ** 1.6))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    bg = Image.composite(Image.new("RGB", (cw, ch), (120, 84, 40)), bg, glow)
    # faint vertical beam of light
    beam = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(beam).rectangle((cx - 90, 0, cx + 90, cy), fill=38)
    beam = beam.filter(ImageFilter.GaussianBlur(70))
    bg = Image.composite(Image.new("RGB", (cw, ch), (255, 225, 160)), bg, beam)

    d = ImageDraw.Draw(bg)
    tf = ImageFont.truetype(TITLE_FONT, 150)
    sf = ImageFont.truetype(SUB_FONT, 62)
    title = "ASCENSION"
    spacing = 26
    widths = [d.textlength(ch_, font=tf) for ch_ in title]
    total = sum(widths) + spacing * (len(title) - 1)
    x, y = cx - total / 2, int(ch * 0.36)
    for ch_, wdt in zip(title, widths):
        d.text((x, y), ch_, font=tf, fill=GOLD)
        x += wdt + spacing
    y_rule = y + 200
    d.line((cx - 300, y_rule, cx - 40, y_rule), fill=GOLD, width=2)
    d.line((cx + 40, y_rule, cx + 300, y_rule), fill=GOLD, width=2)
    d.regular_polygon((cx, y_rule, 9), 4, rotation=45, fill=GOLD)
    sub = "The Sacred Journey"
    d.text((cx - d.textlength(sub, font=sf) / 2, y_rule + 34), sub, font=sf, fill=IVORY)

    os.makedirs(WORK, exist_ok=True)
    path = os.path.join(WORK, "card.png")
    bg.save(path)
    return path


def bell(t0: float, f: float, amp: float) -> str:
    u = f"(t-{t0})"
    return (f"{amp}*gte(t,{t0})*(exp(-{u}*1.6)*sin(2*PI*{f}*{u})"
            f"+0.45*exp(-{u}*2.8)*sin(2*PI*{f * 2.76:.2f}*{u})"
            f"+0.22*exp(-{u}*4.5)*sin(2*PI*{f * 5.40:.2f}*{u}))")


def audio_expr() -> str:
    env = f"min(t/1.4,1)*min(({DUR}-t)/1.3,1)"
    drone = f"{env}*(0.22*sin(2*PI*73.42*t)+0.16*sin(2*PI*110*t)+0.08*sin(2*PI*146.83*t))"
    notes = [(0.35, 293.66, 0.30), (0.95, 369.99, 0.28), (1.55, 440.00, 0.28),
             (2.15, 587.33, 0.32), (2.90, 440.00, 0.14), (2.90, 587.33, 0.16), (2.95, 880.00, 0.08)]
    fade = f"min(({DUR}-t)/0.9,1)"
    return f"{drone}+{fade}*(" + "+".join(bell(*n) for n in notes) + ")"


def main():
    card = canvas()
    frames = round(DUR * FPS)
    vf = (f"zoompan=z='1+0.05*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
          f"fade=t=in:st=0:d=1.0,fade=t=out:st={DUR - 0.9}:d=0.9,format=yuv420p")
    af = "aecho=0.8:0.8:120|240|380:0.35|0.22|0.12,lowpass=f=7000,loudnorm=I=-18:TP=-2"
    expr = audio_expr()
    cmd = ["ffmpeg", "-y", "-loop", "1", "-i", card,
           "-f", "lavfi", "-i", f"aevalsrc=exprs='{expr}|{expr}':s=44100:d={DUR}",
           "-vf", vf, "-af", af, "-frames:v", str(frames), "-t", str(DUR),
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", OUT]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr[-3000:])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
