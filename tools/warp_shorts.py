"""Warp Drive Ledger: 6 Shorts (9:16) + 2 long-video thumbnails, built with the alien_shorts engine.

    .venv\\Scripts\\python tools\\warp_shorts.py [1 2 3 4 5 6]      # no args = all six + thumbnails
Image specs in SHORTS.md: P1#n / P2#n = Flow image n of that part (cleaned copies in partN/build/fast/flow_NN.jpg), R1-xx / R2-xx = real photo by plan id.
"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alien_shorts as A
from PIL import Image, ImageDraw, ImageFont

PROJ = r"D:\Claude Project\Unsolved Universe\warp-drive-ledger"
A.PROJ = PROJ
A.COVER_CROP = {1: (0.45, 0.47, 1.4), 2: (0.75, 0.45, 1.3), 3: (0.5, 0.5, 1.6), 4: (0.5, 0.5, 1.7), 5: (0.52, 0.45, 1.5), 6: (0.5, 0.45, -1700)}
_orig = A.resolve


def resolve(spec):
    m = re.match(r"R(\d)-(\d+)", spec)
    if m:
        f = sorted(glob.glob(f"{PROJ}\\part{m.group(1)}\\real_images\\*_P{m.group(1)}-{int(m.group(2)):02d}_*.jpg"))
        if not f:
            raise SystemExit(f"no real photo for {spec}")
        return f[0], "real"
    return _orig(spec)


A.resolve = resolve


def thumb(part, flow_n, text, accent, out):
    W, H = 1280, 720
    src = f"{PROJ}\\part{part}\\build\\fast\\flow_{flow_n:02d}.jpg"
    im = Image.open(src).convert("RGB")
    z = 1.25
    cw, ch = im.width / z, im.height / z
    l, t = (im.width - cw) / 2 + im.width * 0.08, (im.height - ch) / 2
    im = im.crop((int(l), int(t), int(l + cw), int(t + ch))).resize((W, H), Image.LANCZOS).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for x in range(0, W // 2 + 200):
        gd.line([(x, 0), (x, H)], fill=(4, 10, 20, int(225 * max(0, 1 - x / (W / 2 + 200)) ** 1.2)))
    im = Image.alpha_composite(im, g)
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", 150)
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if d.textlength((cur + " " + w).strip(), font=font) > 600 and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    y = H // 2 - (len(lines) * 160) // 2
    for i, ln in enumerate(lines):
        d.text((50, y), ln, font=font, fill=(255, 255, 255) if i < len(lines) - 1 else accent, stroke_width=8, stroke_fill=(0, 0, 0))
        y += 160
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    nums = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4, 5, 6]
    sh = A.parse()
    for n in nums:
        A.build(n, sh[n])
    if len(sys.argv) == 1:
        thumb(1, 5, "WARP DRIVE: REAL?", (90, 220, 255), f"{PROJ}\\part1\\warp_part1_thumbnail.jpg")
        thumb(2, 2, "A REAL SHORTCUT?", (255, 170, 60), f"{PROJ}\\part2\\warp_part2_thumbnail.jpg")
        print("thumbnails done")
