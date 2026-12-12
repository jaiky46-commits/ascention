"""One-off: makes the two Kanchi Shorts' metadata truthful (real Wikimedia photos, with per-photo credits) and brings the tags to 25-27.
Edits tools/w1_shorts.py: (1) write()/upload() read photo_credits / images_note / credits_block from each SHORTS entry (defaults unchanged for
every other Short), (2) appends a block that computes the Kanchi credits from the photos each Short really uses. Safe to re-run."""
import os

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "w1_shorts.py")
t = open(p, encoding="utf-8").read().replace("\r\n", "\n")

if "def _kanchi_meta()" in t:
    raise SystemExit("already patched")

old1 = '"photo_credits": ["AI-generated images (Google Flow)."],'
new1 = '"photo_credits": sh.get("photo_credits", ["AI-generated images (Google Flow)."]),'
if old1 in t:                      # (the rebuilt file already has this change)
    t = t.replace(old1, new1)

old2 = "AI-generated images (Google Flow). Legends and traditions are labelled on screen, not presented as fact."
new2 = "{sh.get('images_note', 'AI-generated images (Google Flow).')} Legends and traditions are labelled on screen, not presented as fact.{sh.get('credits_block', '')}"
if t.count(old2) == 1:             # (the rebuilt file already has this change)
    t = t.replace(old2, new2)

block = '''def _kanchi_meta():
    """Kanchi Shorts use real Wikimedia Commons photos: credit exactly the photos each Short uses, and top the tags up to 25-27."""
    import csv
    import importlib.util
    spec = importlib.util.spec_from_file_location("kanchi_prep", r"D:\\Claude Project\\Perumal\\kanchi-varadaraja\\kanchi_prep.py")
    kp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kp)
    src_of = {}
    for topic, files in kp.TOPICS.items():
        seen = []
        for f in files:
            if f not in seen:
                seen.append(f)
        for i, f in enumerate(seen):
            src_of[f"k_{topic}{i}.jpg"] = os.path.basename(f)
    rows = {}
    with open(os.path.join(kp.SRC, "credits.csv"), encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            rows[os.path.basename(r["file"].replace("\\\\", "/"))] = r
    extra = {"kanchi-riddle-short": ["stone chain kanchipuram", "100 pillar mandapam kanchipuram"],
             "kanchi-umbrella-short": ["garuda vahanam", "kanchipuram vaikasi festival"]}
    for slug in ("kanchi-riddle-short", "kanchi-umbrella-short"):
        sh = SHORTS[slug]
        names = []
        for _text, _en, d in sh["cues"]:
            v = d["visual"]
            names.append(os.path.basename(v.get("src") or v["bg"]))
        names.append(os.path.basename(sh["thumb"][0]))
        lines, seenp = [], set()
        for n in dict.fromkeys(names):
            r = rows.get(src_of.get(n, ""))
            if r and r["page"] not in seenp:
                seenp.add(r["page"])
                lines.append(f"{(r['author'] or 'Unknown')[:60]} -- {r['license']} -- {r['page']}")
        sh["images_note"] = "Photos: Wikimedia Commons (credits below); no AI-generated images."
        sh["photo_credits"] = lines
        sh["credits_block"] = "\\n\\n📷 Photo credits (Wikimedia Commons):\\n" + "\\n".join("- " + x for x in lines)
        base = [x for x in sh["tags"] if x != "Shorts"]
        sh["tags"] = base + [x for x in extra[slug] if x not in base] + ["Shorts"]


_kanchi_meta()


'''
marker = "def fit_scale(text, scale, label, cfg, tmp):"
assert marker in t
t = t.replace(marker, block + marker, 1)
import ast
ast.parse(t)                       # never write a broken file
with open(p + ".new", "w", encoding="utf-8", newline="\n") as fh:   # write beside, then swap: never open the real file for "w"
    fh.write(t)
os.replace(p + ".new", p)
print("patched w1_shorts.py")
