"""Download the Ep.2 real photos from NASA's public-domain image library (images-api.nasa.gov).
Saves to <EP2>/real_images/<name>.<ext> and writes real_index.json (name, nasa_id, title) for review.
    .venv\\Scripts\\python tools\\cosmic_ep02_real.py
"""
import json, os, sys, urllib.parse, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep02-the-impossible-galaxies/real_images"
os.makedirs(OUT, exist_ok=True)

Q = {
 "smacs_deep_field": "Webb first deep field SMACS 0723",
 "jades_deep_field": "Webb JADES deep field galaxies",
 "webb_launch": "James Webb Space Telescope launch Ariane 5",
 "webb_sunshield": "Webb sunshield deployed",
 "andromeda": "Andromeda galaxy Hubble mosaic",
 "planck_cmb": "Planck cosmic microwave background map",
 "wmap_cmb": "WMAP cosmic microwave background",
 "cobe_cmb": "COBE cosmic microwave background anisotropy",
 "planck_sat": "Planck spacecraft",
 "universe_timeline": "universe expansion timeline Big Bang cosmic dawn",
 "hubble_deep_1995": "Hubble Deep Field 1995",
 "hubble_xdf": "Hubble eXtreme Deep Field",
 "sombrero": "Sombrero galaxy Hubble",
 "whirlpool": "Whirlpool galaxy M51",
 "milkyway_ir": "Milky Way infrared Spitzer",
 "jades_z14": "most distant galaxy JADES-GS-z14-0",
 "stephans_quintet": "Webb Stephan's Quintet",
 "southern_ring": "Webb Southern Ring Nebula",
 "cartwheel": "Webb Cartwheel Galaxy",
 "phantom_m74": "Webb Phantom Galaxy M74",
 "tarantula": "Webb Tarantula Nebula",
 "pillars_webb": "Webb Pillars of Creation",
 "abell2744": "Pandora's Cluster Abell 2744",
 "alma_antennas": "ALMA antennas night sky",
 "ultra_deep": "Hubble Ultra Deep Field galaxies",
 "webb_mirror_cleanroom": "James Webb Space Telescope mirror cleanroom Goddard",
 "lensing_cluster": "gravitational lensing galaxy cluster arcs Hubble",
 "carina_wide": "Webb Carina Nebula",
 "chandra_deep": "Chandra Deep Field X-ray",
 "globular_cluster": "Hubble globular cluster",
 "westerlund1": "Westerlund 1 star cluster Webb",
 "wr124": "Wolf-Rayet 124 Webb",
 "supernova_remnant": "supernova remnant Hubble",
 "dark_matter_map": "dark matter map Hubble COSMOS",
 "webb_team": "James Webb Space Telescope first images release event",
 "m87_eht": "Event Horizon Telescope M87 black hole",
 "sgra_eht": "Sagittarius A* black hole Event Horizon Telescope",
 "uhz1": "Chandra Webb black hole early universe UHZ1",
 "little_red_dots": "Webb little red dots",
 "gn_z11": "GN-z11 galaxy Webb Hubble",
 "quasar_art": "quasar artist concept supermassive black hole",
 "bh_simulation": "black hole accretion disk simulation Goddard",
 "chandra_observatory": "Chandra X-ray Observatory artist concept",
 "abell1689": "galaxy cluster Abell 1689 Hubble",
 "wide_webb_field": "Webb early release observations deep field galaxies",
 "iss_night_earth": "Earth at night from International Space Station city lights",
 "kilonova": "kilonova GW170817 Hubble neutron star merger",
 "earth_interior": "Earth interior core cutaway",
 "ngc4414": "spiral galaxy NGC 4414 Hubble",
 "hubble_orbit": "Hubble Space Telescope in orbit",
 "gaia_milkyway": "Gaia Milky Way star map",
}
BAD = ("poster", "logo", "patch", "briefing", "crew", "interview", "portrait of", "lecture", "table")


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()


index = {}
for name, q in Q.items():
    try:
        d = json.loads(get("https://images-api.nasa.gov/search?media_type=image&page_size=8&q=" + urllib.parse.quote(q)))
        items = d["collection"]["items"]
        pick = next((i for i in items if not any(b in i["data"][0]["title"].lower() for b in BAD)), None)
        if not pick:
            print("NONE", name, q); continue
        nid, title = pick["data"][0]["nasa_id"], pick["data"][0]["title"]
        assets = [x["href"] for x in json.loads(get("https://images-api.nasa.gov/asset/" + urllib.parse.quote(nid)))["collection"]["items"]]
        jp = [u for u in assets if u.lower().endswith((".jpg", ".jpeg", ".png"))]
        url = next((u for u in jp if "~orig" in u), None) or next((u for u in jp if "~large" in u), None) or (jp[0] if jp else None)
        if not url:
            print("NOIMG", name, nid); continue
        data = get(url.replace(" ", "%20"))
        if len(data) > 45e6:
            url = next((u for u in jp if "~large" in u), url); data = get(url.replace(" ", "%20"))
        ext = os.path.splitext(url)[1].lower()
        open(f"{OUT}/{name}{ext}", "wb").write(data)
        index[name] = {"id": nid, "title": title, "mb": round(len(data) / 1e6, 2)}
        print(f"{name:24s} {nid[:30]:30s} {len(data) / 1e6:6.2f}MB  {title[:60]}", flush=True)
    except Exception as e:
        print("ERR", name, e, flush=True)
json.dump(index, open(f"{OUT}/real_index.json", "w", indent=1), indent=1)
print("done", len(index), "of", len(Q))
