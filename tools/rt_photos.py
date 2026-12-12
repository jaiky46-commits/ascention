"""Download licence-checked Commons photos for a slug into output/Ascention/<slug>/photos (ps_pNN_*.jpg) + CREDITS.json.  Usage: python tools/rt_photos.py <slug>"""
import sys, json, os, re, urllib.request, urllib.parse
slug = sys.argv[1]
LISTS = {"ramanujar-part1": [
 ("Varadaraja Perumal Temple Kanchipuram (29).jpg", "Varadaraja Perumal temple, Kanchipuram"),
 ("Varadharaja Perumal Temple 12.jpg", "Varadaraja Perumal temple, Kanchipuram"),
 ("Varadharaja Perumal Temple 14.jpg", "Varadaraja Perumal temple, Kanchipuram"),
 ("Varadharaja Perumal Temple 16.jpg", "Varadaraja Perumal temple, Kanchipuram"),
 ("Colorful gopurams Ranganathaswamy Temple, Srirangam temples town.jpg", "Ranganathaswamy temple gopurams, Srirangam"),
 ("Ranganathaswamy Temple, Srirangam (49997987621).jpg", "Ranganathaswamy temple, Srirangam"),
 ("Srirangam Temple Gopuram View.jpg", "Srirangam temple gopuram"),
 ("Sowmyanarayana Perumal (3).jpg", "Sowmya Narayana Perumal temple, Thirukoshtiyur"),
 ("Sowmyanarayana Perumal (4).jpg", "Sowmya Narayana Perumal temple, Thirukoshtiyur"),
 ("Sowmyanarayana Perumal (5).jpg", "Sowmya Narayana Perumal temple, Thirukoshtiyur"),
 ("Vedas palm leaf manuscript, Tamil Grantha Script, Sanskrit, Tamil Nadu.jpg", "Palm-leaf manuscript (shown only to illustrate what one looks like)"),
]}
P = f"output/Ascention/{slug}/photos"; os.makedirs(P, exist_ok=True)
H = {"User-Agent": "AscensionChannel/1.0 (research)"}
out = []
for i, (t, cap) in enumerate(LISTS[slug], 1):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "titles": "File:" + t, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 2560, "format": "json"})
    p = list(json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H)))["query"]["pages"].values())[0]["imageinfo"][0]
    m = p["extmetadata"]
    fn = f"ps_p{i:02d}_" + re.sub(r"[^a-z0-9]+", "_", t.lower())[:28] + ".jpg"
    data = urllib.request.urlopen(urllib.request.Request(p["thumburl"], headers=H)).read()
    open(f"{P}/{fn}", "wb").write(data)
    out.append({"file": fn, "caption": cap, "licence": m["LicenseShortName"]["value"], "author": re.sub("<[^>]+>", "", m["Artist"]["value"]).strip(), "commons_title": t,
                "url": "https://commons.wikimedia.org/wiki/File:" + t.replace(" ", "_"), "orig_pixels": f'{p["width"]}x{p["height"]}'})
    print(fn, len(data) // 1000, "KB", out[-1]["licence"], out[-1]["author"][:25], flush=True)
json.dump(out, open(f"{P}/CREDITS.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
