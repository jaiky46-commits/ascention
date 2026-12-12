"""Ep.3: fetch extra public-domain NASA photos (images-api.nasa.gov) as CANDIDATES for review.
    .venv\\Scripts\\python tools\\cosmic3_real_extra.py fetch      -> real_images/_cand/<name>__<k>.jpg + _cand/cand_index.json
    .venv\\Scripts\\python tools\\cosmic3_real_extra.py keep a__0 b__1 ...   -> moves picks to real_images/x_<name>.jpg, adds to real_index.json
Every pick is looked at on a contact sheet before it is kept (many NASA search hits are mislabelled).
"""
import json, os, shutil, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RI = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep03-the-planet-inside-you/real_images"
CAND = f"{RI}/_cand"
Q = {
    "fermi_art": "Fermi Gamma-ray Space Telescope", "kilonova_art": "kilonova", "hubble_kilonova": "Hubble NGC 4993",
    "chandra_gw": "GW170817", "sgr1806": "SGR 1806-20", "hltau": "HL Tau", "full_moon": "full moon", "apollo17_boulder": "Apollo 17 boulder Schmitt",
    "bennu": "Bennu OSIRIS-REx mosaic", "ryugu": "Ryugu", "vesta": "Vesta Dawn", "allende": "Allende meteorite", "hawaii": "Hawaiian Islands from space",
    "sahara": "Sahara desert astronaut", "klyuchevskoy": "Klyuchevskoy", "eta_carinae": "Eta Carinae", "kepler_snr": "Kepler supernova remnant",
    "tycho": "Tycho supernova remnant", "solar_flare": "solar flare SDO", "grasberg": "Grasberg mine", "carina": "Carina Nebula Hubble",
    "early_earth": "early Earth", "lunar_sample": "lunar sample 76015", "moon_farside": "far side of the Moon", "earth_moon_dscovr": "DSCOVR Moon Earth",
    "m80": "globular cluster M80", "veil": "Veil Nebula", "dust_disk": "debris disk", "earth_limb": "Earth limb sunrise", "asteroid_belt": "asteroid belt artist",
}
BAD = ("poster", "logo", "patch", "briefing", "crew portrait", "interview", "lecture", "ceremony", "award", "press conference", "panel")


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()


def one(item):
    name, q = item
    out = []
    try:
        d = json.loads(get("https://images-api.nasa.gov/search?media_type=image&page_size=12&q=" + urllib.parse.quote(q)))
        items = [i for i in d["collection"]["items"] if not any(b in i["data"][0]["title"].lower() for b in BAD)][:3]
        for k, it in enumerate(items):
            nid, title = it["data"][0]["nasa_id"], it["data"][0]["title"]
            center = it["data"][0].get("center", "")
            assets = [x["href"] for x in json.loads(get("https://images-api.nasa.gov/asset/" + urllib.parse.quote(nid)))["collection"]["items"]]
            jp = [u for u in assets if u.lower().endswith((".jpg", ".jpeg", ".png"))]
            url = next((u for u in jp if "~large" in u), None) or next((u for u in jp if "~orig" in u), None) or (jp[0] if jp else None)
            if not url: continue
            data = get(url.replace(" ", "%20"))
            fn = f"{name}__{k}{os.path.splitext(url)[1].lower()}"
            open(f"{CAND}/{fn}", "wb").write(data)
            out.append((fn, {"id": nid, "title": title, "center": center, "url": url}))
        return out, f"{name}: {len(out)}"
    except Exception as e:
        return out, f"ERR {name} {e}"


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fetch"
    if cmd == "fetch":
        os.makedirs(CAND, exist_ok=True)
        idx = {}
        with ThreadPoolExecutor(4) as ex:
            for res, msg in ex.map(one, Q.items()):
                print(msg, flush=True)
                for fn, m in res: idx[fn] = m
        json.dump(idx, open(f"{CAND}/cand_index.json", "w", encoding="utf-8"), indent=1)
        for fn, m in sorted(idx.items()): print(fn, "|", m["id"], "|", m["title"][:80])
    elif cmd == "keep":
        idx = json.load(open(f"{CAND}/cand_index.json", encoding="utf-8"))
        ri = json.load(open(f"{RI}/real_index.json", encoding="utf-8"))
        for stem in sys.argv[2:]:
            fn = next(f for f in idx if f.rsplit(".", 1)[0] == stem)
            name = "x_" + stem.split("__")[0]
            ext = os.path.splitext(fn)[1]
            shutil.copy(f"{CAND}/{fn}", f"{RI}/{name}{ext}")
            ri[name] = {"id": idx[fn]["id"], "title": idx[fn]["title"], "center": idx[fn]["center"], "source": "images.nasa.gov (public domain)"}
            print("kept", name, idx[fn]["title"][:70])
        json.dump(ri, open(f"{RI}/real_index.json", "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
