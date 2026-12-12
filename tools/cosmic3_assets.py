"""Ep.3 "The Planet Still Inside You" -- asset prep for the HyperFrames build (copied from cosmic2_assets.py and adapted).

    .venv\\Scripts\\python tools\\cosmic3_assets.py [flow|real|all] [ids...]

Flow art  -> f_<NN>.jpg (1920x1080, generator sparkle patched, upscaled if needed) + f_<NN>_cut.webp (navy background keyed) + meta
Real photo-> r_<id>.jpg (contain-fit for a plain black frame) + r_<id>_hi.webp (bright layer) + meta (size, glow, twinkle points)
Writes build/assets/meta.json. One image at a time (low-memory PC).
"""
import glob, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
import cosmic2_assets as A2  # reuse cover/one_flow logic (same keying), with OUT patched below

Image.MAX_IMAGE_PIXELS = None
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep03-the-planet-inside-you"
OUT = f"{EP}/build/assets"
A2.OUT = OUT
W, H = 1920, 1080

NASA = "NASA"
# id -> (file under real_images/, credit, opts)  opts: crop=(l,t,r,b) fractions, focus=(fx,fy,zoom), pan=True, ann=True, space=False
REAL = {
    "africa_earth": ("africa_earth.jpg", "NASA / DSCOVR EPIC", {"space": False}),
    "ancient_stars": ("ancient_stars.jpg", "NASA, ESA, Hubble", {}),
    "andromeda": ("andromeda.jpg", "NASA/JPL-Caltech (GALEX)", {}),
    "asteroid_bennu": ("asteroid_bennu.jpg", "NASA · sample from asteroid Bennu", {"space": False}),
    "blue_marble": ("blue_marble.jpg", "NASA/NOAA/GSFC Suomi NPP · Blue Marble 2012", {"space": False}),
    "cas_a": ("cas_a.jpg", "NASA, ESA, Hubble Heritage (STScI/AURA)", {"crop": (0.035, 0.085, 0.965, 0.905)}),
    "comet_67p": ("comet_67p.jpg", "ESA/Rosetta/NAVCAM · CC BY-SA IGO 3.0", {"space": False}),
    "crab_nebula": ("crab_nebula.jpg", "NASA, ESA, J. Hester (ASU)", {}),
    "earth_night": ("earth_night.jpg", "NASA (STS-36 crew photograph)", {"space": False}),
    "earthrise": ("earthrise.jpg", "NASA/GSFC SVS · Apollo 8 Earthrise", {"crop": (0, 0, 1, 0.86), "space": False}),
    "gw_merger_sim": ("gw_merger_sim.jpg", "NASA Goddard (simulation)", {}),
    "hubble_deep": ("hubble_deep.jpg", "NASA, ESA · Hubble Deep Field", {}),
    "iss_earth": ("iss_earth.jpg", "NASA (ISS crew photograph)", {"space": False}),
    "magnetar_art": ("magnetar_art.jpg", "NASA/JPL-Caltech (artist's concept)", {}),
    "mantle_plume": ("mantle_plume.jpg", "NASA/JPL-Caltech · Earth interior graphic", {"space": False, "ann": True}),
    "mercury": ("mercury.jpg", "NASA/JHUAPL/Carnegie Institution (MESSENGER)", {"space": False}),
    "moon_rock": ("moon_rock.jpg", "NASA · Apollo 14 lunar samples, 1971", {"space": False}),
    "neutron_star_art": ("neutron_star_art.jpg", "NASA/JPL-Caltech (artist's concept)", {"crop": (0, 0, 0.93, 0.93)}),
    "ngc4993": ("ngc4993.jpg", "NASA/JPL-Caltech (Spitzer) · GW170817", {"ann": True}),
    "orion_nebula": ("orion_nebula.jpg", "NASA, ESA, Hubble · Orion Nebula", {}),
    "pacific_earth": ("pacific_earth.jpg", "NASA (STS-49 crew photograph, SW Pacific)", {"space": False}),
    "protoplanetary_disk": ("protoplanetary_disk.jpg", "NASA/JPL-Caltech (artist's concept)", {}),
    "sn1987a": ("sn1987a.jpg", "NASA, ESA, Hubble · SN 1987A", {}),
    "sun_sdo": ("sun_sdo.jpg", "NASA/SDO", {"crop": (0, 0, 1, 0.93)}),
    "supernova_art": ("supernova_art.jpg", "NASA/JPL-Caltech (artist's concept)", {}),
    "theia_impact": ("theia_impact.jpg", "NASA/JPL-Caltech (artist's concept)", {}),
    "venus": ("venus.jpg", "NASA/JPL (Magellan) · a volcano on Venus", {"space": False}),
    "volcano": ("volcano.jpg", "NASA Earth Observatory · Eyjafjallajökull", {"space": False}),
    "x_allende": ("x_allende.jpg", "NASA Ames · Allende meteorite fragments", {"space": False}),
    "x_apollo17_boulder": ("x_apollo17_boulder.jpg", "NASA · Apollo 17, Harrison Schmitt", {"space": False}),
    "x_asteroid_belt": ("x_asteroid_belt.jpg", "NASA/JPL-Caltech (artist's impression)", {}),
    "x_carina": ("x_carina.jpg", "NASA, ESA, Hubble · Carina Nebula", {}),
    "x_carina_mtn": ("x_carina_mtn.jpg", "NASA, ESA, M. Livio & Hubble 20th Anniv. Team", {}),
    "x_dust_disk": ("x_dust_disk.jpg", "NASA/JPL-Caltech (artist's concept)", {}),
    "x_early_earth": ("x_early_earth.jpg", "NASA Goddard (artist's concept, early Earth)", {"space": False}),
    "x_earth_limb": ("x_earth_limb.jpg", "NASA (STS-9 crew photograph)", {"space": False}),
    "x_earth_limb_moon": ("x_earth_limb_moon.jpg", "NASA (STS-52 crew photograph)", {"space": False}),
    "x_earth_moon_dscovr": ("x_earth_moon_dscovr.jpg", "NASA/NOAA · DSCOVR EPIC", {"space": False}),
    "x_eta_carinae": ("x_eta_carinae.jpg", "NASA, ESA, Hubble · Eta Carinae", {}),
    "x_hawaii": ("x_hawaii.jpg", "NASA (ISS crew photograph, Pacific)", {"space": False}),
    "x_kepler_snr": ("x_kepler_snr.jpg", "NASA, ESA, JHU, R. Sankrit & W. Blair", {}),
    "x_moon_farside": ("x_moon_farside.jpg", "NASA/GSFC/Arizona State Univ. (LRO)", {"space": False}),
    "x_sahara": ("x_sahara.jpg", "NASA/METI/ERSDAC/JAROS (ASTER) · Mauritania", {"space": False}),
    "x_solar_flare": ("x_solar_flare.jpg", "NASA/SDO", {}),
    "x_tycho": ("x_tycho.jpg", "NASA/CXC/SAO, JPL-Caltech, MPIA", {}),
    "x_veil": ("x_veil.jpg", "NASA, ESA, Hubble Heritage · Veil Nebula", {}),
}
SKIPPED = {
    "gold_nugget.jpg": "not gold: a rock texture (PIA06312, 'A Pot of Gold' is a Mars rock)",
    "earth_interior.jpg": "Mars SEIS seismometer on the InSight lander, not Earth",
    "seismic_waves.jpg": "Mars canyon (Ius Chasma), not seismic waves",
    "giant_impact.jpg": "Saturn's moon Tethys, not a giant impact",
    "periodic_table.jpg": "same Spitzer kilonova panel as ngc4993.jpg (would repeat)",
    "young_earth.jpg": "Commercial Crew Program logo",
    "milky_way.jpg": "a Hubble/SDSS chart of galaxies with axes and text",
    "moon_apollo.jpg": "festival crowd photo",
    "mars.jpg": "costume contest photo",
    "pillars.jpg": "almost empty black frame",
    "ligo_hanford.jpg / ligo_livingston.jpg": "tiny satellite-style false-colour panels (and the same picture twice)",
    "gw_ripples.jpg": "LISA Pathfinder spacecraft, not a 2017 detector",
    "fermi.jpg": "Planck/Fermi all-sky map on white, not the Fermi telescope",
    "moon_lro.jpg": "red/cyan 3-D anaglyph",
    "meteorite.jpg": "a cratered planetary surface, not a meteorite",
    "asteroid_vesta.jpg": "odd artist rendering, no sentence needs it",
    "webb_first.jpg": "people at an exhibit, not the deep field",
    "solar_system_formation.jpg": "actually 'Ancient Planet in a Globular Cluster Core' art; no sentence matches",
    "jupiter.jpg": "Juno illustration; Jupiter is not in the script",
    "x_fermi_art.jpg": "fetched, but it is a blazar artist concept, not the 2017 gamma-ray burst (would mislead)",
    "volcano.jpg": "annotated satellite image (labels, mostly snow): weak match for 'the ground under your feet'",
    "venus.jpg / mercury.jpg": "no sentence about Venus or Mercury; would only be filler",
    "orion_nebula.jpg": "actually a close-up of the LL Ori bow shock; the Carina photos fit the 'clouds of gas' line better",
    "x_asteroid_belt.jpg": "fetched; it is a Ceres artist impression, no sentence needs it",
}


def _one_flow_nopatch():
    """cosmic2_assets.one_flow without its own corner patch (the sparkle is already removed here; its patch left a visible box)."""
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(A2.one_flow))
    a = src.index("    # patch the bottom-right"); b = src.index("    im = cover(im, W, H)")
    ns = dict(vars(A2)); exec(src[:a] + src[b:], ns)
    return ns["one_flow"]


def prep_flow(meta, only=None):
    A2.one_flow = _one_flow_nopatch()
    """flow_images/NN_*.webp|jpg -> f_NN ; flow_extras/extra_NN_*.webp -> f_eNN (alternate takes Flow returned instead of prompt NN)."""
    for k in [k for k in meta if k.startswith("f_")]:
        if meta[k].get("placeholder"): del meta[k]
    files = []
    for ext in ("jpg", "jpeg", "png", "webp"):
        files += [(os.path.basename(p)[:2], p) for p in glob.glob(f"{EP}/flow_images/*.{ext}") if os.path.basename(p)[:2].isdigit()]
        files += [("e" + os.path.basename(p)[6:8], p) for p in glob.glob(f"{EP}/flow_extras/extra_*.{ext}")]
    tmp = f"{EP}/build/flow_clean"; os.makedirs(tmp, exist_ok=True)
    for k, p in sorted(files):
        if only and k not in only: continue
        # remove the generator sparkle (centre ~95 px in from the right/bottom of a 1376x768 frame, ~50 px wide):
        # cover a 150x150 corner block with the flat background texture from just left of it, feathered
        im = Image.open(p).convert("RGB"); w, h = im.size; sc = w / 1376
        if k in ("09", "34", "06"):   # subject reaches the corner: crop the sparkle out instead (keeps 16:9)
            im = im.crop((0, 0, int(w * .905), int(h * .905)))
            cp = f"{tmp}/{k}.png"; im.save(cp); A2.one_flow(k, cp, meta); meta[f"f_{k}"]["src"] = os.path.basename(p)
            continue
        bw, bh = int(150 * sc), int(150 * sc); x0, y0 = w - int(170 * sc), h - int(170 * sc)
        patch = im.crop((x0 - bw - 20, y0, x0 - 20, y0 + bh))
        mask = Image.new("L", (bw, bh), 0); ImageDraw.Draw(mask).rectangle((14, 14, bw - 14, bh - 14), fill=255)
        im.paste(patch, (x0, y0), mask.filter(ImageFilter.GaussianBlur(9)))
        cp = f"{tmp}/{k}.png"; im.save(cp)
        A2.one_flow(k, cp, meta)
        meta[f"f_{k}"]["src"] = os.path.basename(p)


def prep_real(meta, only=None):
    for k, (rel, credit, o) in REAL.items():
        if only and k not in only: continue
        path = f"{EP}/real_images/{rel}"
        z = o.get("focus", (0, 0, 1.0))[2]
        im = A2.load_big(path, 3600)
        if "crop" in o:
            l, t, r, b = o["crop"]; im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
        if o.get("pan"):
            s = 820 / im.height
        else:
            s = min(1780 / im.width, 960 / im.height)
        dw, dh = round(im.width * s), round(im.height * s)
        store = min(max(z, 1.12), max(1.0, im.width / dw))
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
        if not o.get("ann") and o.get("space", True):
            al = np.clip((lum - 120) / 90, 0, 1) ** 1.3
            al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)
            Image.fromarray(np.dstack([a, al]).astype(np.uint8), "RGBA").save(f"{OUT}/r_{k}_hi.webp", quality=85, method=4)
            m["hi"] = True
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
        print(f"real {k:20s} {dw}x{dh} store {sw}x{sh} glow={glow} tw={len(m.get('tw', []))}", flush=True)
        del im, big, disp, a


def main():
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    mp = f"{OUT}/meta.json"
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    if what in ("flow", "all"): prep_flow(meta, sys.argv[2:])
    if what in ("real", "all"): prep_real(meta, sys.argv[2:])
    json.dump(meta, open(mp, "w"), indent=1)
    print("meta:", len(meta))


if __name__ == "__main__":
    main()
