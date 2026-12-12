r"""Clean three Nathamuni Flow assets that came back with text baked in (2026-10-04). Sources are the user's
untouched downloads in flow/_original_downloads and anim/_original_downloads; outputs replace the clean-named copies.
- nm_few_lines: an unrelated Sanskrit (Devanagari) verse on the leaf -> blurred into soft glowing, unreadable lines
- nm_history_faith: English "HISTORY OR TRADITION?" title + garbled pseudo-Tamil inscription -> blurred
- nm_madhurakavi_bow (photo + clip): an English/Tamil caption banner -> cropped inside the gold frame

    .venv\Scripts\python tools\nm_fix_assets.py
"""
import glob
import subprocess

from PIL import Image, ImageEnhance, ImageFilter

F = "output/nathamuni/flow/"
A = "output/nathamuni/anim/"
BOW = (0.035, 0.20, 0.965, 0.975)  # inside the gold frame, below the caption banner (fractions)


def orig(folder, name):
    return sorted(glob.glob(folder + "_original_downloads/*" + name + "*"))[-1]


def blur(im, box, radius, glow=1.0, feather=0.18):
    w, h = im.size
    b = tuple(int(v) for v in (max(0, box[0]) * w, box[1] * h, min(1, box[2]) * w, box[3] * h))
    reg = im.crop(b).filter(ImageFilter.GaussianBlur(radius))
    if glow != 1.0:
        reg = ImageEnhance.Brightness(reg).enhance(glow)
    # feathered paste so the blurred patch has no hard edge
    mask = Image.new("L", reg.size, 0)
    m = max(4, int(min(reg.size) * feather))
    mask.paste(255, (m, m, reg.size[0] - m, reg.size[1] - m))
    im.paste(reg, b[:2], mask.filter(ImageFilter.GaussianBlur(m / 2)))
    return im


im = Image.open(orig(F, "nm_few_lines")).convert("RGB")
blur(im, (0.14, 0.26, 0.88, 0.68), 26, 1.05).save(F + "nm_few_lines.jpg", quality=95)

im = Image.open(orig(F, "nm_history_faith")).convert("RGB")
blur(im, (-0.05, 0.0, 0.476, 0.605), 26, feather=0.02)  # the inscription, with margin so the feathered edge holds no letters
w, h = im.size
top = int(0.25 * h)  # the title band is cropped off, then the frame is cut back to 16:9 around the centre split
cw = int((h - top) * 16 / 9)
im.crop(((w - cw) // 2, top, (w - cw) // 2 + cw, h)).save(F + "nm_history_faith.jpg", quality=95)

im = Image.open(orig(F, "nm_madhurakavi_bow")).convert("RGB")
w, h = im.size
im.crop((int(BOW[0] * w), int(BOW[1] * h), int(BOW[2] * w), int(BOW[3] * h))).save(F + "nm_madhurakavi_bow.jpg", quality=95)

x0, y0, x1, y1 = BOW
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", orig(A, "nm_madhurakavi_bow_anim"),
                "-vf", f"crop=iw*{x1 - x0}:ih*{y1 - y0}:iw*{x0}:ih*{y0},scale=1920:-2",
                "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", A + "nm_madhurakavi_bow_anim.mp4"], check=True)
print("fixed: nm_few_lines, nm_history_faith, nm_madhurakavi_bow (photo + clip)")
