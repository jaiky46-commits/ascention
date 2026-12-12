r"""Song-video cover in the golden-idol 'MUSIC VIDEO' style (ref: Enge Manakkuthu Santhanam).
Tamil title shaped by libass (masks), gold gradient + maroon outline + glow composited in numpy; Latin text/badge in Pillow.
python tools/gold_song_cover.py base.png out.jpg "line1|line2" "English line" [--sparkle x0,y0,x1,y1] [--cx 0.75]
"""
import argparse, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tk_cover  # noqa: F401  (sets ffmpeg PATH)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1280, 720


def patch_sparkle(img, box):
    x0, y0, x1, y1 = box
    a = np.asarray(img).astype(np.float32)
    pad = 40
    src = a[y0 - pad - (y1 - y0):y0 - pad, x0:x1].copy()          # same-size patch from just above
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0]
    cy, cx = (y1 - y0) / 2, (x1 - x0) / 2
    m = np.clip(1.4 - np.hypot((yy - cy) / cy, (xx - cx) / cx), 0, 1)[..., None]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + src * m
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def ass_mask(lines, sizes, cx, ys, font, border, blur=0):
    ev = []
    BS = chr(92)
    for t, fs, y in zip(lines, sizes, ys):
        ev.append(f"Dialogue: 0,0:00:00.00,0:00:05.00,T,,0,0,0,,{{{BS}an5{BS}pos({cx},{y}){BS}fs{fs}{BS}bord{border}{BS}blur{blur}}}{t}")
    ass = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
           f"Style: T,{font},100,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1\n\n"
           "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(ev) + "\n")
    d = os.path.join(ROOT, "work", "_gcov"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "m.ass"), "w", encoding="utf-8").write(ass)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}", "-vf", "ass=work/_gcov/m.ass:fontsdir=fonts",
                        "-frames:v", "1", "work/_gcov/m.png"], capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        raise RuntimeError(r.stderr[-600:])
    return np.asarray(Image.open(os.path.join(d, "m.png")).convert("L")).astype(np.float32) / 255


def main():
    p = argparse.ArgumentParser()
    p.add_argument("base"); p.add_argument("out"); p.add_argument("title"); p.add_argument("english")
    p.add_argument("--sparkle", default=""); p.add_argument("--cx", type=float, default=0.745)
    p.add_argument("--font", default="Baloo Thambi 2"); p.add_argument("--sizes", default="118,138")
    a = p.parse_args()
    img = Image.open(a.base).convert("RGB")
    if a.sparkle:
        img = patch_sparkle(img, [int(v) for v in a.sparkle.split(",")])
    img = tk_cover._cover_fit(img, W, H, 0.5, 0.5)
    bg = np.asarray(img).astype(np.float32) * np.array([1.04, 1.0, 0.94], np.float32)
    # darken the text zone on the right (radial, centred on the title) so gold text reads over the gold stairs
    cx = int(W * a.cx)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - cx) / 360, (yy - 330) / 330)
    bg *= (1 - 0.62 * np.clip(1.15 - r, 0, 1) ** 0.8)[..., None]
    lines = a.title.split("|"); sizes = [int(s) for s in a.sizes.split(",")]
    ys = [205, 345] if len(lines) == 2 else [290]
    fill = ass_mask(lines, sizes, cx, ys, a.font, 0)
    edge = ass_mask(lines, sizes, cx, ys, a.font, 7)
    glow = ass_mask(lines, sizes, cx, ys, a.font, 16, blur=14)
    # glow (warm orange), outline (deep maroon-brown), fill (vertical gold gradient per line)
    out = bg * (1 - 0.85 * glow[..., None]) + np.array([255, 140, 20], np.float32) * 0.85 * glow[..., None] * 0.55
    out = out * (1 - edge[..., None]) + np.array([70, 12, 8], np.float32) * edge[..., None]
    grad = np.zeros((H, W, 3), np.float32)
    bands = [(y, s) for y, s in zip(ys, sizes)]
    for y, s in bands:
        t = np.clip((yy - (y - s * 0.55)) / (s * 1.1), 0, 1)[..., None]
        top, mid, bot = np.array([255, 246, 170.]), np.array([255, 200, 60.]), np.array([214, 120, 20.])
        g = np.where(t < 0.5, top + (mid - top) * (t / 0.5), mid + (bot - mid) * ((t - 0.5) / 0.5))
        band = (np.abs(yy - y) < s * 0.75)[..., None]
        grad = np.where(band, g, grad)
    out = out * (1 - fill[..., None]) + grad * fill[..., None]
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    # ornament divider above the title
    oy = 92
    for sx in (-1, 1):
        d.line([(cx + sx * 30, oy), (cx + sx * 150, oy)], fill=(232, 182, 80), width=3)
        d.ellipse([cx + sx * 150 - 5, oy - 5, cx + sx * 150 + 5, oy + 5], fill=(232, 182, 80))
    d.polygon([(cx, oy - 16), (cx + 16, oy), (cx, oy + 16), (cx - 16, oy)], fill=(245, 205, 100), outline=(110, 40, 10))
    # English line (white serif bold italic, dark shadow)
    ef = ImageFont.truetype(r"C:\Windows\Fonts\georgiaz.ttf", 40)
    tw = d.textlength(a.english, font=ef)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((cx - tw / 2 + 3, 448 + 3), a.english, font=ef, fill=(0, 0, 0, 230))
    im.paste(sh.filter(ImageFilter.GaussianBlur(3)), (0, 0), sh.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(im)
    d.text((cx - tw / 2, 448), a.english, font=ef, fill=(255, 250, 238))
    # MUSIC VIDEO badge: gold border + maroon box
    bf = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 40)
    bt = "MUSIC VIDEO"; bw = d.textlength(bt, font=bf)
    x0, y0, x1, y1 = cx - bw / 2 - 40, 525, cx + bw / 2 + 40, 590
    d.rounded_rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 5], 14, fill=(232, 182, 80))
    d.rounded_rectangle([x0, y0, x1, y1], 11, fill=(120, 14, 18))
    d.text((cx - bw / 2, y0 + 12), bt, font=bf, fill=(255, 236, 190))
    im.save(a.out, quality=93)
    print("saved", a.out)


if __name__ == "__main__":
    main()
