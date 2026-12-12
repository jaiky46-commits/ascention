"""Unsolved Universe "What Would an Alien Even Be?" Part 1 -- asset prep for the HyperFrames build
(adapted from cosmic3_assets.py / cosmic2_assets.py; those files are not touched).

    .venv\\Scripts\\python tools\\alien1_assets.py [flow|real|all] [ids...]

Flow art  -> f_<NN>.jpg (1920x1080; Gemini sparkle in the bottom-right corner painted out with the local flat background colour)
             + f_<NN>_cut.webp (navy background keyed, for parallax) + meta
Real photo-> r_<NN>.jpg (contain-fit for a plain BLACK frame, never stretched; stored 1.5x for push-ins) + meta (caption, credit)
Writes <P>/part1/build/assets/meta.json. One image at a time (low-memory PC).
"""
import glob, json, os, sys
import numpy as np
import cv2
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = r"D:/Claude Project/Unsolved Universe/what-is-an-alien"
OUT = f"{P}/part1/build/assets"
W, H = 1920, 1080
MAXW, MAXH = 1760, 880     # photo box: centre y=470 -> the caption band (y>905) stays mostly on black

# NN -> (caption shown on screen, short credit + licence shown on screen, opts)
# opts: crop=(l,t,r,b) fractions of the source; tall=True (stored wider, panned vertically); wide=True (stored taller, panned sideways)
REAL = {
    "01": ("Enceladus, an icy moon of Saturn: jets from its hidden ocean", "NASA/JPL/SSI (Cassini) · public domain", {}),
    "02": ("Schiaparelli's Mars atlas (1888 edition)", "G. Schiaparelli · public domain", {"crop": (0, 0, 1, 0.80)}),
    "03": ("Schiaparelli's map of Mars, as printed in 1888", "J. V. Schiaparelli · public domain", {"crop": (0, 0.04, 1, 0.90)}),
    "04": ("The Clark telescope, Lowell Observatory, Flagstaff", "LittlefieldEmery · CC BY-SA 4.0", {}),
    "05": ("Lowell Observatory, Flagstaff, Arizona", "Marine 69-71 · CC BY-SA 4.0", {}),
    "06": ("Lowell Observatory in winter", "Nancy-pics · CC BY-SA 3.0", {}),
    "07": ("Lowell's chart of Martian 'canals', summer 1911", "Percival Lowell, E. C. Slipher · public domain", {"wide": True}),
    "08": ("Mars as drawn at Lowell Observatory, 1894", "Percival Lowell · public domain (Internet Archive scan)", {"crop": "auto8"}),
    "09": ("Mars, Hubble Space Telescope, July 2018", "NASA, ESA, STScI · public domain", {"crop": (0.12, 0.12, 0.88, 0.88)}),
    "10": ("Mars, Hubble Space Telescope, August 2003", "NASA, ESA, Hubble Heritage Team (STScI/AURA) · public domain", {"crop": (0.06, 0.06, 0.94, 0.94)}),
    "11": ("Craters on Mars, imaged by Mariner 4, 1965", "NASA · public domain", {}),
    "12": ("The Mariner 4 spacecraft", "NASA · public domain", {"crop": (0, 0.12, 1, 0.88)}),
    "13": ("Mariner 4 being prepared for launch, 1964", "NASA/JPL · public domain", {}),
    "14": ("Sunset at the pyramids of Giza", "Spottedviper · CC BY-SA 4.0", {}),
    "15": ("The pyramids of Giza at dusk", "Maro tharwat · CC BY-SA 3.0", {}),
    "16": ("The Sphinx and the pyramids at golden hour", "Jkordik · CC BY-SA 4.0", {}),
    "17": ("Stele of Ra-Horakhty, Louvre", "Unknown Egyptian artist · public domain", {}),
    "18": ("Ra enthroned: painting in the tomb of Roy, Thebes", "Unknown Egyptian artist · public domain", {}),
    "19": ("Apollo 11 launch, 16 July 1969", "NASA · public domain", {"tall": True}),
    "20": ("An excavation in progress (a dig site in England, for illustration)", "Worcestershire Archaeology · CC BY 4.0", {}),
    "21": ("An Old Kingdom papyrus from Gebelein (Museo Egizio). NOT the Merer papyri", "Museo Egizio · CC0", {"wide": True}),
    "22": ("The step pyramid of Djoser, Saqqara", "Vyacheslav Argenberg · CC BY 4.0", {}),
    "23": ("The Bent Pyramid of Sneferu, Dahshur", "Darer101 · CC BY-SA 4.0", {}),
    "24": ("The Great Pyramid of Khufu, Giza", "Gary Todd · CC0", {}),
    "25": ("The Great Pyramid's blocks, up close", "Warren LeMay · CC0", {}),
    "26": ("The pyramids of Giza", "Morhaf Kamal Aljanee · CC BY-SA 3.0", {}),
    "27": ("The Milky Way, full panorama", "ESO/S. Brunier · CC BY 4.0", {"wide": True}),
    "28": ("A laser guide star at ESO's Very Large Telescope, Chile", "ESO/Y. Beletsky · CC BY 4.0", {}),
    "29": ("The heart of the Milky Way", "ESO/S. Guisard · CC BY 4.0", {}),
}


def flow_files():
    out = {}
    for p in glob.glob(f"{P}/Flow/*_2K.jpg"):
        n = os.path.basename(p).split("_")[0]
        if n.isdigit(): out[f"{int(n):02d}"] = p
    return out


def remove_sparkle(im):
    """Paint out the generator sparkle: it sits ~113 px in from the right/bottom of a 2752x1536 frame (~50 px wide).
    Mask = pixels in a 120x120 corner box that are brighter than the local background; dilate, then fill with the local
    flat colour (cv2 inpaint over a smooth area = the surrounding navy) and add matching grain so no smooth patch shows."""
    a = np.asarray(im).copy(); h, w = a.shape[:2]; sc = w / 2752
    cx, cy, r = int(w - 113 * sc), int(h - 113 * sc), int(62 * sc)
    box = a[cy - r:cy + r, cx - r:cx + r].astype(np.float32)
    ring = np.concatenate([a[cy - r - 12:cy - r, cx - r:cx + r].reshape(-1, 3), a[cy + r:cy + r + 12, cx - r:cx + r].reshape(-1, 3),
                           a[cy - r:cy + r, cx - r - 12:cx - r].reshape(-1, 3), a[cy - r:cy + r, cx + r:cx + r + 12].reshape(-1, 3)]).astype(np.float32)
    bg = np.median(ring, 0); std = ring.std(0).mean()
    diff = np.sqrt(((box - bg) ** 2).sum(-1))
    m = (diff > max(10, std * 2.5)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((9, 9), np.uint8), iterations=2)
    mask = np.zeros((h, w), np.uint8); mask[cy - r:cy + r, cx - r:cx + r] = m
    out = cv2.inpaint(a, mask, 9, cv2.INPAINT_TELEA)
    # grain to match the flat art's texture
    rng = np.random.default_rng(1)
    noise = rng.normal(0, min(1.2, max(.5, std * .35)), out.shape).astype(np.float32)
    soft = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 3)[..., None]
    out = np.clip(out.astype(np.float32) + noise * soft, 0, 255).astype(np.uint8)
    return Image.fromarray(out), (cx, cy, r)


CROP_INSTEAD = {"06"}


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def one_flow(k, path, meta):
    im = Image.open(path).convert("RGB")
    if k in CROP_INSTEAD:   # subject (Mars surface) runs into the corner: crop the sparkle out instead of painting (keeps 16:9)
        w0, h0 = im.size; im = im.crop((0, 0, int(w0 * .905), int(h0 * .905))); spot = "cropped"
    else:
        im, spot = remove_sparkle(im)
    im = cover(im, W, H)
    im.save(f"{OUT}/f_{k}.jpg", quality=93)
    a = np.asarray(im).astype(np.float32)
    border = np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)])
    bg = np.median(border, 0)
    d = np.sqrt(((a - bg) ** 2).sum(-1))
    alpha = np.clip((d - 26) / 34, 0, 1)
    al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    alpha = np.asarray(al).astype(np.float32) / 255
    Image.fromarray(np.dstack([a, alpha * 255]).astype(np.uint8), "RGBA").save(f"{OUT}/f_{k}_cut.webp", quality=88, method=4)
    lum = a.mean(-1)
    ys, xs = np.nonzero(alpha > 0.5)
    if len(xs):
        bbox = [int(np.percentile(xs, 1)), int(np.percentile(ys, 1)), int(np.percentile(xs, 99)), int(np.percentile(ys, 99))]
        wts = alpha[alpha > 0.5] * (lum[alpha > 0.5] + 1)
        cx, cy = float((xs * wts).sum() / wts.sum()), float((ys * wts).sum() / wts.sum())
    else:
        bbox, cx, cy = [0, 0, W, H], W / 2, H / 2
    sel = alpha > 0.6
    if sel.sum() > 100:
        px = a[sel]; br = px.sum(-1); top = px[br >= np.percentile(br, 90)]
        glow = [int(x) for x in top.mean(0)]
    else:
        glow = [120, 180, 255]
    meta[f"f_{k}"] = {"bg": [int(x) for x in bg], "bbox": bbox, "c": [round(cx), round(cy)], "glow": glow, "src": os.path.basename(path)}
    print(f"flow {k} bg={tuple(int(x) for x in bg)} c=({cx:.0f},{cy:.0f}) sparkle@{spot}", flush=True)


def auto_crop8(im):
    """The 1894 plate is a book-page scan: keep the dark photographic square (plus a little margin)."""
    g = np.asarray(im.convert("L")).astype(np.float32)
    dark = g < 110
    rows, cols = np.nonzero(dark.mean(1) > .35)[0], np.nonzero(dark.mean(0) > .35)[0]
    t, b, l, r = rows.min(), rows.max(), cols.min(), cols.max()
    return im.crop((max(0, l - 10), max(0, t - 10), min(im.width, r + 10), min(im.height, b + 10)))


def real_file(nn):
    f = glob.glob(f"{P}/part1/real_images/{nn}_cue*.jpg")
    assert len(f) == 1, (nn, f)
    return f[0]


def one_real(nn, meta):
    cap, credit, o = REAL[nn]
    path = real_file(nn)
    im = Image.open(path).convert("RGB")
    c = o.get("crop")
    if c == "auto8": im = auto_crop8(im)
    elif c:
        l, t, r, b = c; im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
    if o.get("tall"):      # show at a comfortable width and pan vertically through it
        dw = 880; dh = round(im.height * dw / im.width)
    elif o.get("wide"):    # show at full box height and pan sideways
        dh = MAXH; dw = round(im.width * dh / im.height)
        if dw < MAXW * 1.15: dw = round(MAXW * 1.15); dh = round(im.height * dw / im.width)
    else:
        s = min(MAXW / im.width, MAXH / im.height); dw, dh = round(im.width * s), round(im.height * s)
    store = max(1.0, min(1.5, im.width / dw))
    sw, sh = round(dw * store), round(dh * store)
    big = im.resize((sw, sh), Image.LANCZOS)
    if sw > im.width * 1.02:
        big = big.filter(ImageFilter.UnsharpMask(radius=1.4, percent=40, threshold=2))
    big.save(f"{OUT}/r_{nn}.jpg", quality=92)
    a = np.asarray(big.resize((max(1, sw // 4), max(1, sh // 4)))).astype(np.float32)
    lum = a @ np.array([.299, .587, .114], np.float32)
    top = a.reshape(-1, 3)[lum.reshape(-1) >= np.percentile(lum, 95)]
    glow = [int(x) for x in top.mean(0)]
    meta[f"r_{nn}"] = {"w": dw, "h": dh, "sw": sw, "sh": sh, "glow": glow, "caption": cap, "credit": credit, "src": os.path.basename(path),
                       "tall": bool(o.get("tall")), "wide": bool(o.get("wide"))}
    print(f"real {nn} {dw}x{dh} (store {sw}x{sh}) src {im.width}x{im.height} {os.path.basename(path)}", flush=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "all"; only = sys.argv[2:]
    mp = f"{OUT}/meta.json"
    meta = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
    if what in ("flow", "all"):
        for k, p in sorted(flow_files().items()):
            if only and k not in only: continue
            one_flow(k, p, meta)
    if what in ("real", "all"):
        for nn in sorted(REAL):
            if only and nn not in only: continue
            one_real(nn, meta)
    json.dump(meta, open(mp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("meta:", len(meta))


if __name__ == "__main__":
    main()
