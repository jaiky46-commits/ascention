"""Catalogue ESA/Webb press images (weic22xx..weic25xx): print id + title, download the large JPEG.
Credit: ESA/Webb, NASA, ESA, CSA, STScI (ESA/Webb images are CC BY 4.0).
    .venv\\Scripts\\python tools\\cosmic_ep02_webb.py
"""
import json, os, re, sys, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/output/new-explainer-channel/cosmic-history/ep02-the-impossible-galaxies/real_images/webb"
os.makedirs(OUT, exist_ok=True)


def get(u, t=40):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=t).read()


cat = {}
for yr in (22, 23, 24, 25):
    for n in range(1, 40):
        for sfx in ("a",):
            i = f"weic{yr}{n:02d}{sfx}"
            try:
                html = get(f"https://esawebb.org/images/{i}/", 25).decode("utf-8", "replace")
                m = re.search(r"<title>(.*?)</title>", html, re.S)
                title = re.sub(r"\s+", " ", m.group(1)).strip() if m else "?"
                cat[i] = title
                print(i, "|", title[:90], flush=True)
            except Exception:
                pass
json.dump(cat, open(f"{OUT}/catalogue.json", "w", indent=1), indent=1)
print("catalogued", len(cat))
