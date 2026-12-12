"""Search Wikimedia Commons: prints title, size, licence, author for candidates.  Usage: python tools/rt_commons.py "query" [n]"""
import sys, json, urllib.request, urllib.parse, re
q = sys.argv[1]; n = sys.argv[2] if len(sys.argv) > 2 else "12"
u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": n,
    "prop": "imageinfo", "iiprop": "url|size|extmetadata", "format": "json"})
d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "AscensionChannel/1.0 (research)"})))
for p in d.get("query", {}).get("pages", {}).values():
    i = p["imageinfo"][0]; m = i["extmetadata"]
    print(p["title"], i["width"], i["height"], m.get("LicenseShortName", {}).get("value"), "|", re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))[:40])
