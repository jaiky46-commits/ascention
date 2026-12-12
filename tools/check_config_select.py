"""Regression test for pipeline/config_select.py (the "rendered with the wrong config" bug of 2026-10-16).
    .venv\\Scripts\\python tools\\check_config_select.py
Exits non-zero if any rule breaks. Also scans every brief in briefs/ and prints which config each one would use."""
import glob
import json
import os
import sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.getcwd())
from pipeline import config_select as cs  # noqa: E402

fails = []


def expect(name, got, want):
    ok = got == want
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else f"  got={got} want={want}"))
    if not ok:
        fails.append(name)


def err(fn):
    try:
        fn()
    except SystemExit as e:
        return str(e)
    return None


# inference
expect("long documentary -> config_doc.json", cs.resolve({"slug": "perumal-99"}, quiet=True), "config_doc.json")
expect("short -> config_shorts.json", cs.resolve({"slug": "x-short", "format": "short"}, quiet=True), "config_shorts.json")
expect("english dub -> config_doc_en.json", cs.resolve({"slug": "sarangapani-gates-english"}, quiet=True), "config_doc_en.json")
expect("pinnani long -> config_pinnani.json", cs.resolve({"slug": "pinnani-ep01"}, quiet=True), "config_pinnani.json")
expect("pinnani short -> config_pinnani_shorts.json", cs.resolve({"slug": "pinnani-x-teaser", "format": "short"}, quiet=True), "config_pinnani_shorts.json")
# the brief wins; a matching explicit flag is fine
expect("brief config used", cs.resolve({"slug": "a", "config": "config_doc.json"}, quiet=True), "config_doc.json")
expect("explicit matching flag ok", cs.resolve({"slug": "a", "config": "config_doc.json"}, "config_doc.json", quiet=True), "config_doc.json")
# THE BUG: a long documentary brief must never be rendered with config.json
expect("mismatching flag is refused", bool(err(lambda: cs.resolve({"slug": "a", "config": "config_doc.json"}, "config.json", quiet=True))), True)
expect("config.json is never inferred", cs.infer({"slug": "anything"}) != "config.json", True)
# no explicit flag + no brief config must not give config.json
expect("default is not config.json", cs.resolve({"slug": "perumal-02"}, quiet=True) != "config.json", True)

print("\nconfig each brief in briefs/ would use:")
rows = {}
for f in sorted(glob.glob("briefs/*.json")):
    b = json.load(open(f, encoding="utf-8"))
    c = b.get("config") or cs.infer(b)
    rows.setdefault(c, []).append(os.path.basename(f)[:-5])
for c, names in rows.items():
    print(f"  {c}: {len(names)} briefs")

if fails:
    sys.exit(f"{len(fails)} FAILED")
print("\nall config-select checks passed")
