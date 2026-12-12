"""Bulk-download free-licence reference photos from Wikimedia Commons into
chapter folders, with a credits.csv (author / licence / page) for attribution.

    .venv\\Scripts\\python tools\\fetch_commons.py

Only CC0 / public domain / CC BY / CC BY-SA files, >= MIN_SIDE px on the long
side, no PDFs/SVGs/scans of books. Throttled and 429-aware (Commons rate-limits).
"""
import csv
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import certifi

OUT = "output/Photos of Puri"
MIN_SIDE = 1400
H = {"User-Agent": "AscensionVideoBot/1.2 (personal documentary research)"}
CTX = ssl.create_default_context(cafile=certifi.where())
OK_LIC = re.compile(r"^(CC0|Public domain|PD|CC BY(-SA)? \d(\.\d)?)", re.I)

# folder -> [(search query, how many to take)]
PLAN = {
    "01_temple": [("Jagannath Temple Puri", 14), ("Shree Jagannath Temple Puri shikhara", 4),
                  ("Jagannath temple Puri Singhadwara", 3)],
    "02_deities_jagannath": [("Jagannath Balabhadra Subhadra", 8), ("Jagannath Puri idol painting", 4)],
    "03_krishna_balarama": [("Krishna and Balarama painting", 8), ("Balarama painting", 4),
                            ("Krishna lifting Govardhan painting", 4), ("Vasudeva carrying Krishna Yamuna", 3),
                            ("Subhadra Arjuna painting", 3)],
    "04_legend_pattachitra": [("Jagannath pattachitra", 6), ("Pattachitra Odisha painting", 4)],
    "05_rath_yatra": [("Rath Yatra Puri", 12), ("Ratha Jatra chariot Puri", 5), ("Gundicha temple Puri", 3)],
    "06_rituals": [("Snana Yatra Puri", 3), ("Mahaprasad Jagannath", 3), ("Ananda Bazar Puri", 2)],
    "07_saints": [("Chaitanya Mahaprabhu painting", 3), ("Adi Shankara painting", 2), ("Ramanuja statue", 2),
                  ("Jayadeva Gita Govinda painting", 2), ("Guru Nanak painting", 2)],
    "08_puri_town_beach": [("Puri beach Odisha", 8), ("Puri sea beach sunrise", 3)],
    "09_nearby": [("Konark Sun Temple", 8), ("Chilika lake", 5), ("Raghurajpur Odisha", 4)],
}


def get(url):
    for i in range(8):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=H), context=CTX, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(20 * (i + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            # the home Wi-Fi drops now and then: wait for it instead of dying
            print(f"network down ({e}); retrying in 30s", flush=True)
            time.sleep(30)
    raise RuntimeError("rate limited / network down")


def api(**kw):
    kw["format"] = "json"
    return json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(kw)))


def clean(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()


def main():
    global OUT, PLAN
    if len(sys.argv) == 3:  # fetch_commons.py <plan.json> <out dir>
        PLAN = json.load(open(sys.argv[1], encoding="utf-8"))
        OUT = sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    credits_path = os.path.join(OUT, "credits.csv")
    rows, seen = [], set()
    if os.path.exists(credits_path):
        with open(credits_path, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        seen = {r["commons_title"] for r in rows}
    for folder, queries in PLAN.items():
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        have = len([r for r in rows if r["folder"] == folder])
        for q, want in queries:
            got = 0
            d = api(action="query", generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=50,
                    prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1920)
            pages = sorted((d.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 0))
            for p in pages:
                if got >= want:
                    break
                t = p["title"]
                if t in seen or not t.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue
                ii = p["imageinfo"][0]
                m = ii.get("extmetadata", {})
                lic = clean(m.get("LicenseShortName", {}).get("value"))
                if max(ii["width"], ii["height"]) < MIN_SIDE or not OK_LIC.match(lic or ""):
                    continue
                if ii["height"] > ii["width"] * 1.05 or ii["width"] > ii["height"] * 2.2:
                    continue          # portrait / panorama strips do not fill a 16:9 frame
                if re.search(r"Boyang|Tim Bogar|Banda Aceh|poster|Golu|Besant|Singapore Airlines", t, re.I):
                    continue
                n = have + 1
                name = f"{folder[:2]}_{n:03d}_" + re.sub(r"[^A-Za-z0-9]+", "_", t[5:].rsplit(".", 1)[0])[:60] + ".jpg"
                try:
                    data = get(ii.get("thumburl") or ii["url"])
                except Exception as e:  # skip a file that keeps failing, keep going
                    print("skip", t, e, flush=True)
                    continue
                with open(os.path.join(OUT, folder, name), "wb") as f:
                    f.write(data)
                rows.append({"folder": folder, "file": name, "commons_title": t,
                             "author": clean(m.get("Artist", {}).get("value"))[:120], "license": lic,
                             "page": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_")),
                             "description": clean(m.get("ImageDescription", {}).get("value"))[:200]})
                seen.add(t)
                have += 1
                got += 1
                with open(credits_path, "w", encoding="utf-8-sig", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                    w.writeheader()
                    w.writerows(rows)
                print(f"{len(rows):3d} {folder}/{name}  [{lic}]", flush=True)
                time.sleep(2)
            time.sleep(2)
    print(f"DONE {len(rows)} photos", flush=True)


if __name__ == "__main__":
    sys.exit(main())
