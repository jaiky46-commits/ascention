"""Ep.2 "The Impossible Galaxies" -- asset prep for the HyperFrames build.

    .venv\\Scripts\\python tools\\cosmic2_assets.py [flow|real|video|all]

Flow art  -> f_<id>.jpg (1920x1080, sparkle patched, 1K files Lanczos-upscaled + sharpened)
             f_<id>_cut.webp (subject keyed off the flat navy background, RGBA) + meta (bg colour, bbox, centroid)
Real photo-> r_<id>.jpg (contain-fit for a plain black frame; zoom shots stored at higher res)
             r_<id>_hi.webp (bright-object luminance layer for parallax), meta (size, glow colour, twinkle points)
Videos    -> v_<id>.mp4 (NASA footage, 1920x1080 30fps, silent, trimmed)
Writes assets/meta.json. One image at a time (low-memory PC), JPEG draft decoding for the huge Webb files.
"""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep02-the-impossible-galaxies"
EP1 = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep01-the-997-problem"
OUT = f"{EP}/build/assets"
FFDIR = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
W, H = 1920, 1080

FLOW = {  # id -> filename prefix in flow_images/ (plus "jwst": the Ep.1 telescope image, as the brief asks)
    "astro": "Astronomer_looking", "balance": "Balance_scale", "cocoon": "Black_hole_with_gas_cocoon", "bluestars": "Blue_stars_towering",
    "brasstel": "Brass_telescope", "bread": "Cartoon_bread_rising", "radio": "Cartoon_radio", "fogframe": "Cosmic_fog_inside",
    "webq": "Cosmic_web_question", "earthcrack": "Earth_containing", "feeding": "Feeding_black_hole", "pillars4": "Four_glowing_stone",
    "suspects": "Four_silhouettes", "crib": "Galaxy_sitting_in_baby", "collapsebh": "Gas_cloud_collapsing_into", "starform": "Gas_cloud_forming",
    "oxygen": "Glowing_oxygen_atom", "goldrow": "Gold_bar", "hand": "Hand_holding_sand", "hourglass": "Hourglass_with_galaxy",
    "hubble": "Hubble_Space_Telescope", "milkyway": "Milky_Way_spiral", "neutron": "Neutron_stars_colliding", "dishes": "Radio_dishes_in_desert",
    "reddots": "Red_dots_floating", "debate": "Scientists_facing", "qgalaxy": "Spiral_galaxy_question", "sunbeam": "Sun_beam_reaching",
    "supernova": "Supernova_explosion", "andtel": "Telescope_pointing_at_Andromeda", "twoscopes": "Telescopes_observing", "threebh": "Three_black_holes",
    "clocks": "Two_clocks_and_rising",
}
JWST_EP1 = glob.glob(f"{EP}/flow_images/webb_telescope*.jpg")[0]  # the new Ep.2 Flow image (was the Ep.1 telescope)

WEBB = "ESA/Webb, NASA, ESA, CSA, STScI"
# id -> (file under real_images/, credit, opts)   opts: crop=(l,t,r,b) fractions, focus=(fx,fy,zoom), pan=True, ann=True (annotated figure)
REAL = {
    "deepfield": ("webb/first_deep_field.jpg", WEBB, {"focus": (0.82, 0.298, 4.0)}),
    "gnz11": ("webb/gn_z11.jpg", WEBB, {"focus": (0.925, 0.2, 2.6), "ann": True}),
    "macs0416": ("webb/macs0416.jpg", WEBB, {}),
    "m87": ("m87_eht.jpg", "NASA · Event Horizon Telescope Collaboration", {"focus": (0.72, 0.42, 1.8), "ann": True}),
    "andromeda": ("andromeda.jpg", "NASA, ESA, Hubble (PHAT)", {"pan": True}),
    "udf": ("ultra_deep.jpg", "NASA, ESA, Hubble Ultra Deep Field", {}),
    "plancksat": ("planck_sat.jpg", "ESA / Planck", {}),
    "planckcmb": ("planck_cmb.jpg", "ESA and the Planck Collaboration", {}),
    "arp142": ("webb/arp142.jpg", WEBB, {}),
    "arp107": ("webb/arp107.jpg", WEBB, {}),
    "gaia": ("gaia_milkyway.jpg", "ESA / Gaia / DPAC", {}),
    "hdf95": ("hubble_deep_1995.jpg", "R. Williams (STScI), Hubble Deep Field Team, NASA", {"crop": (0.012, 0.006, 0.988, 0.772)}),
    "xdf": ("hubble_xdf.jpg", "NASA, ESA, G. Illingworth et al. · Hubble XDF", {}),
    "launch": ("webb_launch.jpg", "NASA", {}),
    "mirror": ("webb/webb_cleanroom.jpg", WEBB, {}),
    "webbart": ("webb/webb_artist.jpg", WEBB + " (artist's impression)", {}),
    "mirrorlab": ("webb_mirror_cleanroom.jpg", "NASA", {}),
    "macs1423": ("webb/macs_j1423.jpg", WEBB, {}),
    "ndg9422": ("webb/gs_ndg_9422.jpg", WEBB, {"focus": (0.555, 0.30, 2.6), "ann": True}),
    "egsy8p7": ("webb/egsy8p7.jpg", WEBB, {"focus": (0.73, 0.71, 2.2), "ann": True}),
    "jadesz13": ("webb/jades_z13.jpg", WEBB, {"focus": (0.745, 0.5, 1.9), "ann": True}),
    "ngc602": ("webb/ngc602.jpg", WEBB, {}),
    "ngc346": ("webb/ngc346.jpg", WEBB, {}),
    "redquasar": ("webb/red_quasar.jpg", WEBB, {"focus": (0.665, 0.48, 2.0), "ann": True}),
    "sn1987a": ("webb/sn1987a.jpg", WEBB, {"focus": (0.31, 0.5, 1.55), "ann": True}),
    "southring": ("webb/southern_ring.jpg", WEBB, {}),
    "sptcl": ("webb/spt_cl.jpg", WEBB, {}),
    "pandoradist": ("webb/pandora_distant.jpg", WEBB, {"focus": (0.5, 0.55, 2.5), "ann": True}),
    "cartwheel": ("webb/cartwheel.jpg", WEBB, {}),
    "tarantula": ("webb/tarantula.jpg", WEBB, {}),
    "lensing": ("lensing_cluster.jpg", "NASA, ESA, Hubble", {}),
    "wr124": ("webb/wr124.jpg", WEBB, {}),
    "globular": ("globular_cluster.jpg", "NASA, ESA, Hubble", {}),
    "snr": ("supernova_remnant.jpg", "NASA, ESA, CXC · SN 1987A composite", {}),
    "orion": ("webb/orion.jpg", WEBB, {"focus": (0.875, 0.76, 2.3), "ann": True}),
    "sgrb2": ("webb/sgr_b2.jpg", WEBB, {}),
    "pillars": ("webb/pillars.jpg", WEBB, {}),
    "darkmatter": ("dark_matter_map.png", "NASA, ESA · dark-matter map", {}),
    "serpens": ("webb/serpens.jpg", WEBB, {}),
    "stephan": ("webb/stephans_quintet.jpg", WEBB, {}),
    "abell1689": ("abell1689.jpg", "NASA, ESA, Hubble", {}),
    "lrd": ("webb/little_red_dot_canucs.jpg", WEBB, {"focus": (0.85, 0.5, 1.9), "ann": True}),
    "sombrero": ("sombrero.jpg", "NASA/JPL-Caltech, Hubble Heritage", {}),
    "chandra": ("chandra_observatory.jpg", "NASA/CXC (artist's illustration)", {}),
    "pandora": ("webb/pandora_cluster.jpg", WEBB, {}),
    "spiderweb": ("webb/spiderweb.jpg", WEBB, {}),
    "m82": ("webb/m82.jpg", WEBB, {"focus": (0.78, 0.56, 1.8), "ann": True}),
    "cliffs": ("webb/cosmic_cliffs.jpg", WEBB, {}),
    "whirlpool": ("whirlpool.jpg", "NASA, ESA, Hubble / JPL-Caltech", {}),
    "issnight": ("iss_night_earth.jpg", "NASA (ISS crew photograph)", {}),
    "kilonova": ("webb/kilonova_host.jpg", WEBB, {"focus": (0.19, 0.27, 2.0), "ann": True}),
    "sombmiri": ("webb/sombrero_miri.jpg", WEBB, {}),
}
SKIPPED = {
    "real_images/southern_ring.jpg": "a conference-room photo, not the nebula (brief: do not use)",
    "real_images/earth_interior.jpg": "a Mars interior diagram, not Earth (brief: do not use)",
    "real_images/hubble_orbit.jpg": "tiny telescope in a mostly empty frame (brief: do not use)",
    "real_images/webb_sunshield.jpg": "people / cleanroom close-up (brief: do not use)",
    "real_images/carina_wide.png": "same Cosmic Cliffs picture as webb/cosmic_cliffs.jpg (would repeat the image)",
    "real_images/pillars_webb.jpg": "Spitzer infrared Eagle Nebula, same subject as webb/pillars.jpg (would look like a repeat)",
    "real_images/milkyway_ir.jpg": "Spitzer telescope artist concept; off-topic for this script and easily confused with Webb",
    "webb/k2_18b_illustration.jpg": "Episode 1 planet, not mentioned in this script",
    "webb/moon_forming_disc.jpg": "moon-forming disc artist concept with molecule labels, not in this script",
}
# (id -> file, credit, start s, length s). The Spitzer Cepheus fly-through was downloaded but has burned-in labels almost throughout -> not used.
VIDEOS = {"m101drift": ("nasa_video/cos_zoom.mp4", "NASA Goddard · Hubble imagery", 0.3, 14.2), "zoomout": ("nasa_video/cos_zoom.mp4", "NASA Goddard · Hubble imagery", 14.5, 18.0)}


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def prep_flow(meta):
    for k, pre in FLOW.items():
        f = [p for p in glob.glob(f"{EP}/flow_images/*.jpg") if os.path.basename(p).startswith(pre)]
        assert len(f) == 1, (k, f)
        one_flow(k, f[0], meta)
    one_flow("jwst", JWST_EP1, meta)


def one_flow(k, path, meta):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    small = w < 2000
    # patch the bottom-right generator sparkle with texture from just left of it
    bw, bh = int(w * 0.075), int(h * 0.13); x0, y0 = w - bw - int(w * 0.012), h - bh - int(h * 0.012)
    patch = im.crop((x0 - bw - 8, y0, x0 - 8, y0 + bh)); mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mask).rectangle((6, 6, bw - 6, bh - 6), fill=255); mask = mask.filter(ImageFilter.GaussianBlur(10))
    im.paste(patch, (x0, y0), mask)
    im = cover(im, W, H)
    if small:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    im.save(f"{OUT}/f_{k}.jpg", quality=93)
    # key the flat navy background: colour distance from the median border colour
    a = np.asarray(im).astype(np.float32)
    border = np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)])
    bg = np.median(border, 0)
    # the background is a soft gradient: estimate it per-pixel with a heavy blur of a border-filled frame
    d = np.sqrt(((a - bg) ** 2).sum(-1))
    # local background model (handles vignettes): blur the image where it is close to bg
    lum = a.mean(-1)
    alpha = np.clip((d - 26) / 34, 0, 1)
    # stars/specks of the background stay faint; boost solid subject
    al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    alpha = np.asarray(al).astype(np.float32) / 255
    rgba = np.dstack([a, alpha * 255]).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(f"{OUT}/f_{k}_cut.webp", quality=88, method=4)
    ys, xs = np.nonzero(alpha > 0.5)
    if len(xs):
        bbox = [int(np.percentile(xs, 1)), int(np.percentile(ys, 1)), int(np.percentile(xs, 99)), int(np.percentile(ys, 99))]
        wts = alpha[alpha > 0.5] * (lum[alpha > 0.5] + 1)
        cx, cy = float((xs * wts).sum() / wts.sum()), float((ys * wts).sum() / wts.sum())
    else:
        bbox, cx, cy = [0, 0, W, H], W / 2, H / 2
    # glow colour: mean of the brightest subject pixels
    sel = (alpha > 0.6)
    if sel.sum() > 100:
        px = a[sel]; br = px.sum(-1); top = px[br >= np.percentile(br, 90)]
        glow = [int(x) for x in top.mean(0)]
    else:
        glow = [120, 180, 255]
    meta[f"f_{k}"] = {"bg": [int(x) for x in bg], "bbox": bbox, "c": [round(cx), round(cy)], "glow": glow, "src": os.path.basename(path)}
    print(f"flow {k:11s} bg={tuple(int(x) for x in bg)} bbox={bbox} c=({cx:.0f},{cy:.0f})", flush=True)


def load_big(path, want_long):
    im = Image.open(path)
    if im.format == "JPEG":
        im.draft("RGB", (want_long, want_long))
    return im.convert("RGB")


def prep_real(meta, only=None):
    for k, (rel, credit, o) in REAL.items():
        if only and k not in only: continue
        path = f"{EP}/real_images/{rel}"
        z = o.get("focus", (0, 0, 1.0))[2]
        im = load_big(path, int(3600))
        if "crop" in o:
            l, t, r, b = o["crop"]; im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
        if o.get("pan"):
            dh = 820; s = dh / im.height
        else:
            s = min(1800 / im.width, 990 / im.height)
        dw, dh = round(im.width * s), round(im.height * s)
        store = min(z, max(1.0, im.width / dw))  # zoom shots: keep extra resolution
        sw, sh = round(dw * store), round(dh * store)
        big = im.resize((sw, sh), Image.LANCZOS)
        if s * store > 1.05:
            big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=45, threshold=2))
        big.save(f"{OUT}/r_{k}.jpg", quality=92)
        disp = big.resize((dw, dh), Image.LANCZOS) if (sw, sh) != (dw, dh) else big
        a = np.asarray(disp).astype(np.float32)
        lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
        br = lum.reshape(-1); top = a.reshape(-1, 3)[br >= np.percentile(br, 97)]
        glow = [int(x) for x in top.mean(0)]
        m = {"w": dw, "h": dh, "sw": sw, "sh": sh, "glow": glow, "credit": credit, "src": rel, **{kk: vv for kk, vv in o.items() if kk != "crop"}}
        if not o.get("ann"):
            # bright-object layer: luminance-keyed so bright stars/galaxies can drift against the dark sky
            al = np.clip((lum - 120) / 90, 0, 1) ** 1.3
            al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)
            rgba = np.dstack([a, al]).astype(np.uint8)
            Image.fromarray(rgba, "RGBA").save(f"{OUT}/r_{k}_hi.webp", quality=85, method=4)
            m["hi"] = True
            # twinkle points: brightest compact local maxima (compactness = bright centre vs 9px ring)
            sm = np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
            mx = np.asarray(Image.fromarray(sm.astype(np.uint8)).filter(ImageFilter.MaxFilter(9))).astype(np.float32)
            ring = np.asarray(Image.fromarray(sm.astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))).astype(np.float32)
            cand = (sm >= mx) & (sm > 200) & (sm - ring > 60)
            ys, xs = np.nonzero(cand)
            order = np.argsort(-(sm[ys, xs] - ring[ys, xs]))
            pts = []
            for i in order:
                x, y = int(xs[i]), int(ys[i])
                if all((x - p[0]) ** 2 + (y - p[1]) ** 2 > 90 ** 2 for p in pts):
                    pts.append((x, y, int(sm[y, x])))
                if len(pts) >= 14: break
            m["tw"] = pts
        meta[f"r_{k}"] = m
        print(f"real {k:12s} {dw}x{dh} store {sw}x{sh} glow={glow} tw={len(m.get('tw', []))}", flush=True)
        del im, big, disp, a


def prep_video(meta):
    for k, (rel, credit, ss, ln) in VIDEOS.items():
        src = f"{EP}/{rel}"
        if not os.path.exists(src): print("video missing", k); continue
        out = f"{OUT}/v_{k}.mp4"
        subprocess.run([f"{FFDIR}/ffmpeg.exe", "-y", "-loglevel", "error", "-ss", str(ss), "-i", src, "-t", str(ln), "-an", "-vf",
                        "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30", "-c:v", "libx264", "-preset", "fast", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-g", "30", out], check=True)
        meta[f"v_{k}"] = {"credit": credit, "src": rel, "len": ln}
        print("video", k, "->", out, flush=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    mp = f"{OUT}/meta.json"
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    if what in ("flow", "all"): prep_flow(meta)
    if what in ("real", "all"): prep_real(meta, sys.argv[2:])
    if what in ("video", "all"): prep_video(meta)
    json.dump(meta, open(mp, "w"), indent=1)
    print("meta:", len(meta))


if __name__ == "__main__":
    main()
