"""Download Ep.3 real photos from NASA's public-domain library. Output: <EP3>/real_images/<name>.<ext> + real_index.json
    .venv\\Scripts\\python tools\\cosmic_ep03_real.py
"""
import json, os, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep03-the-planet-inside-you/real_images"
os.makedirs(OUT, exist_ok=True)
Q = {
 "ligo_hanford": "LIGO Hanford", "ligo_livingston": "LIGO Livingston", "virgo": "Virgo gravitational wave detector", "gw_ripples": "gravitational waves artist concept",
 "gw_merger_sim": "neutron star merger simulation", "fermi": "Fermi Gamma-ray Space Telescope", "fermi_burst": "gamma-ray burst artist concept", "kilonova_art": "kilonova artist concept",
 "ngc4993": "NGC 4993", "neutron_star_art": "neutron star artist concept", "magnetar_art": "magnetar artist concept", "magnetar_flare": "magnetar flare",
 "crab_nebula": "Crab Nebula", "cas_a": "Cassiopeia A supernova remnant", "supernova_art": "supernova artist concept", "sn1987a": "Supernova 1987A", "sun_sdo": "Sun Solar Dynamics Observatory",
 "orion_nebula": "Orion Nebula", "pillars": "Pillars of Creation", "protoplanetary_disk": "protoplanetary disk", "alma_disk": "ALMA protoplanetary disk HL Tau",
 "solar_system_formation": "solar system formation artist concept", "young_earth": "young Earth artist concept", "giant_impact": "giant impact Moon formation", "theia_impact": "planetary collision artist concept",
 "moon_apollo": "Moon Apollo 11", "moon_lro": "Moon Lunar Reconnaissance Orbiter", "earthrise": "Earthrise Apollo 8", "blue_marble": "Blue Marble Earth", "earth_night": "Earth at night",
 "earth_interior": "Earth structure layers crust mantle core", "seismic_waves": "earthquake seismic waves", "mantle_plume": "mantle convection", "africa_earth": "Africa from space",
 "pacific_earth": "Pacific Ocean from space", "volcano": "volcano eruption", "moon_rock": "Apollo lunar sample", "meteorite": "meteorite", "asteroid_bennu": "asteroid Bennu", "asteroid_ryugu": "asteroid Ryugu",
 "asteroid_vesta": "asteroid Vesta", "comet_67p": "Comet 67P", "late_bombardment": "heavy bombardment early Earth", "gold_nugget": "gold nugget", "periodic_table": "periodic table elements",
 "andromeda": "Andromeda galaxy", "milky_way": "Milky Way galaxy", "m13_cluster": "globular cluster M13", "ancient_stars": "oldest stars globular cluster Hubble", "hubble_deep": "Hubble Deep Field",
 "webb_first": "Webb first deep field", "iss_earth": "International Space Station Earth", "mars": "Mars", "mercury": "Mercury MESSENGER", "venus": "Venus", "jupiter": "Jupiter Juno",
}
BAD = ("poster", "logo", "patch", "briefing", "crew", "interview", "lecture", "table of", "ceremony", "award")


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()


def one(item):
    name, q = item
    try:
        d = json.loads(get("https://images-api.nasa.gov/search?media_type=image&page_size=10&q=" + urllib.parse.quote(q)))
        items = d["collection"]["items"]
        pick = next((i for i in items if not any(b in i["data"][0]["title"].lower() for b in BAD)), None)
        if not pick: return name, None, f"NONE {q}"
        nid, title = pick["data"][0]["nasa_id"], pick["data"][0]["title"]
        assets = [x["href"] for x in json.loads(get("https://images-api.nasa.gov/asset/" + urllib.parse.quote(nid)))["collection"]["items"]]
        jp = [u for u in assets if u.lower().endswith((".jpg", ".jpeg", ".png"))]
        url = next((u for u in jp if "~large" in u), None) or next((u for u in jp if "~orig" in u), None) or (jp[0] if jp else None)
        if not url: return name, None, f"NOIMG {nid}"
        data = get(url.replace(" ", "%20"))
        ext = os.path.splitext(url)[1].lower()
        open(f"{OUT}/{name}{ext}", "wb").write(data)
        return name, {"id": nid, "title": title, "mb": round(len(data) / 1e6, 2)}, f"{name:24s} {nid[:28]:28s} {len(data) / 1e6:5.2f}MB {title[:55]}"
    except Exception as e:
        return name, None, f"ERR {name} {e}"


index = {}
with ThreadPoolExecutor(6) as ex:
    for name, meta, msg in ex.map(one, Q.items()):
        print(msg, flush=True)
        if meta: index[name] = meta
json.dump(index, open(f"{OUT}/real_index.json", "w", encoding="utf-8"), indent=1)
print("done", len(index), "of", len(Q))
