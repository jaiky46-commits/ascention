"""Download chosen ESA/Webb large JPEGs (credit: ESA/Webb, NASA, ESA, CSA, STScI; CC BY 4.0)."""
import os, sys, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep02-the-impossible-galaxies/real_images/webb"
os.makedirs(OUT, exist_ok=True)
PICK = {
 "weic2209a": "first_deep_field", "weic2208a": "stephans_quintet", "weic2211a": "cartwheel", "weic2212a": "tarantula", "weic2216a": "pillars",
 "weic2220a": "pandora_distant", "weic2305a": "pandora_cluster", "weic2307a": "wr124", "weic2301a": "ngc346", "weic2406a": "gn_z11",
 "weic2402a": "egsy8p7", "weic2424a": "gs_ndg_9422", "weic2428a": "spiderweb", "weic2429a": "macs_j1423", "weic2418a": "spt_cl",
 "weic2327a": "macs0416", "weic2505a": "jades_z13", "weic2522a": "little_red_dot_canucs", "weic2217a": "red_quasar", "weic2325a": "kilonova_host",
 "weic2204a": "webb_artist", "weic2201a": "webb_cleanroom", "weic2520a": "sgr_b2", "weic2315a": "orion", "weic2410a": "m82",
 "weic2420a": "arp142", "weic2423a": "arp107", "weic2521a": "moon_forming_disc", "weic2427a": "sombrero_miri", "weic2404a": "sn1987a",
 "weic2321a": "k2_18b_illustration", "weic2205a": "cosmic_cliffs", "weic2207a": "southern_ring", "weic2415a": "serpens", "weic2425a": "ngc602",
}
from concurrent.futures import ThreadPoolExecutor


def one(item):
    i, name = item
    if os.path.exists(f"{OUT}/{name}.jpg") and os.path.getsize(f"{OUT}/{name}.jpg") > 200000: return f"skip {name}"
    for size in ("publicationjpg", "large"):
        try:
            d = urllib.request.urlopen(urllib.request.Request(f"https://cdn.esawebb.org/archives/images/{size}/{i}.jpg", headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
            open(f"{OUT}/{name}.jpg", "wb").write(d)
            return f"{name:26s} {i} {len(d)/1e6:5.2f} MB ({size})"
        except Exception as e:
            err = e
    return f"ERR {name} {i} {err}"


with ThreadPoolExecutor(8) as ex:
    for r in ex.map(one, PICK.items()): print(r, flush=True)
print("done")
