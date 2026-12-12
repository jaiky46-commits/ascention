# -*- coding: utf-8 -*-
"""Wikimedia Commons photos for Thanjavur Big Temple: licence-checked, with credits + an HTML gallery.
   .venv\Scripts\python tools\fetch_commons_thanjavur.py"""
import csv, html, json, os, re, ssl, sys, time, urllib.parse, urllib.request, certifi
OUT = r"D:\Claude Project\Ascension\thanjavur-big-temple\commons"
H = {"User-Agent": "AscensionVideoBot/1.2 (personal documentary research)"}
CTX = ssl.create_default_context(cafile=certifi.where())
OK = re.compile(r"^(CC0|Public domain|PD|CC BY(-SA)? \d(\.\d)?)", re.I)
PLAN = [  # (folder, query, take)
 ("01_overview", "Brihadisvara Temple Thanjavur", 9), ("01_overview", "Thanjavur Big Temple vimana", 3),
 ("02_king_chola", "Rajaraja Chola statue Thanjavur", 3), ("02_king_chola", "Chola bronze Nataraja", 2),
 ("03_gateways", "Keralantakan gateway Thanjavur temple", 3), ("03_gateways", "Brihadisvara Temple gopuram entrance", 3),
 ("04_kaveri_water", "Kallanai Grand Anicut", 3), ("04_kaveri_water", "Kaveri river Thanjavur paddy", 3),
 ("05_tiers_stone", "Brihadisvara Temple vimana tiers", 4), ("05_tiers_stone", "Brihadisvara Temple granite wall", 3),
 ("06_capstone", "Brihadisvara Temple kalasam top", 3), ("06_capstone", "Brihadisvara Temple shikhara top", 2),
 ("07_karuvurar", "Karuvurar Thanjavur", 2), ("07_karuvurar", "Siddhar Tamil Nadu painting", 1),
 ("08_art", "Brihadisvara Temple sculpture", 5), ("08_art", "Brihadisvara Temple Nandi", 4),
 ("08_art", "Brihadisvara Temple dwarapala", 3), ("08_art", "Brihadisvara Temple fresco", 3),
 ("09_inscription", "Brihadisvara Temple inscription", 4), ("09_inscription", "Rajarajeswaram Tamil inscription", 1),
 ("10_evening", "Brihadisvara Temple night", 3), ("10_evening", "Brihadisvara Temple sunset", 3),
]
def get(u):
    for i in range(8):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=H), context=CTX, timeout=60).read()
        except Exception as e:
            if "429" in str(e): time.sleep(20 * (i + 1))
            else: time.sleep(5)
    raise RuntimeError(u)
def api(**kw):
    kw.update(format="json"); return json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(kw)))
def clean(s): return re.sub(r"<[^>]+>", "", html.unescape(s or "")).strip()
seen, rows = set(), []
for folder, q, take in PLAN:
    r = api(action="query", generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=40,
            prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1600)
    got = 0
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = clean(md.get("LicenseShortName", {}).get("value", ""))
        if not ii or ii.get("mime") != "image/jpeg" or max(ii.get("width", 0), ii.get("height", 0)) < 1600 or not OK.match(lic): continue
        if ii["width"] < ii["height"] * 1.2: continue          # landscape only
        t = p["title"]
        if t in seen or not re.search(r"brihad|thanjavur|tanjore|tanjavur|peruvudaiyar|rajaraja|kallanai|anicut|karuvur|chola|cauvery|kaveri", t + clean(md.get("ImageDescription", {}).get("value", "")), re.I): continue
        seen.add(t); got += 1
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        fn = re.sub(r"[^\w.-]+", "_", t[5:])[:70]
        path = os.path.join(OUT, folder, "%02d_%s" % (len(rows) + 1, fn))
        if not path.lower().endswith(".jpg"): path = os.path.splitext(path)[0] + ".jpg"
        if not os.path.exists(path): open(path, "wb").write(get(ii["thumburl"])); time.sleep(0.6)
        rows.append(dict(n=len(rows) + 1, folder=folder, file=path, title=t, author=clean(md.get("Artist", {}).get("value", ""))[:80], licence=lic, page=ii["descriptionurl"]))
        if got >= take: break
    print(folder, q, got, flush=True)
with open(os.path.join(OUT, "credits.csv"), "w", encoding="utf8", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
cards = "".join(f'<figure><img src="{os.path.relpath(r["file"], OUT).replace(chr(92), "/")}"><figcaption><b>{r["n"]}. {html.escape(r["folder"])}</b><br>{html.escape(r["title"][5:90])}<br>{html.escape(r["author"])} - {html.escape(r["licence"])}</figcaption></figure>' for r in rows)
open(os.path.join(OUT, "gallery.html"), "w", encoding="utf8").write(f'<!doctype html><meta charset=utf-8><title>Thanjavur Commons photos</title><style>body{{font:14px sans-serif;background:#111;color:#eee;margin:16px}}main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:12px}}img{{width:100%}}figure{{margin:0;background:#222;padding:6px}}figcaption{{font-size:12px;color:#bbb}}</style><h2>{len(rows)} Wikimedia Commons photos (free licences, credits in credits.csv)</h2><main>{cards}</main>')
print("TOTAL", len(rows))
