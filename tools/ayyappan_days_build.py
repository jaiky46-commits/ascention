# -*- coding: utf-8 -*-
r"""Build render briefs for one Ayyappan day: briefs/ayyappan-day-NN.json (long, 16:9) and briefs/ayyappan-day-NN-short-1.json (Short, 9:16).
Pictures are mapped by file-name keyword in tools/ayyappan_days/dayNN.map ('merge a>b' folds line a into b when a picture is missing).
.venv\Scripts\python tools\ayyappan_days_build.py 1"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ayyappan_days as ad

ROOT = r"D:\Claude Project\Ayyappan"
OUTRO = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
TAG = {"புராணம்": "புராணம்", "மரபு": "மரபு", "நம்பிக்கை": "பக்தர்களின் நம்பிக்கை", "விளக்கம்": "பெரியோர் விளக்கம்"}


def load_map(n):
    merge, img, cover = {}, {}, None
    for line in open(os.path.join(ad.HERE, "ayyappan_days", f"day{n:02d}.map"), encoding="utf-8"):
        p = line.split()
        if not p:
            continue
        if p[0] == "merge":
            a, b = p[1].split(">"); merge[int(a)] = int(b)
        elif p[0] == "cover":
            cover = p[1]
        else:
            img[int(p[0])] = p[1]
    return merge, img, cover


def find(folder, kw):
    hits = [f for f in glob.glob(os.path.join(folder, "*.jpg")) if os.path.basename(f).startswith(kw)]
    assert len(hits) == 1, (kw, hits)
    return hits[0]


def build(n):
    d = ad.parse(n)
    merge, img, cover = load_map(n)
    folder = next(f for f in (os.path.join(ROOT, f"ayyappan-{n:02d}", "Flow"), os.path.join(ROOT, f"ayyappan-{n:02d}"),
                              os.path.join(ROOT, "DAILY41", f"day{n:02d}", "flow")) if glob.glob(os.path.join(f, "*.jpg")))
    cues = {}
    for i, (sc, ta, en) in enumerate(d["long"], 1):
        t = merge.get(i, i)
        if t in cues:
            cues[t]["ta"] += " " + ta; cues[t]["en"] += " " + en
        else:
            cues[t] = {"ta": ta, "en": en}
    new_no = {i: merge.get(i, i) for i in range(1, len(d["long"]) + 1)}
    order = sorted(cues)
    assert set(order) == set(img), (set(order) ^ set(img))
    slug = f"ayyappan-day-{n:02d}"
    out = []
    for k, t in enumerate(order):
        ta, label = cues[t]["ta"], None
        m = re.search(r"\s*\[([^\]]+)\]", ta)
        if m:
            label = m.group(1)
        ta = re.sub(r"\s*\[[^\]]*\]", "", ta).strip()
        c = {"id": f"l{k:02d}", "text": ta, "en": cues[t]["en"], "pause_after": 0.25,
             "visual": {"kind": "bg", "src": find(folder, img[t]).replace("\\", "/"), "darken": 0.0}}
        if label:
            c["tag"] = TAG.get(label, label)
        out.append(c)
    out[-1].update({"quote": {"text": OUTRO}, "pause_after": 2.5,
                    "visual": {"kind": "quote", "bg": out[-1]["visual"]["src"], "motion": "still", "scale": 0.95, "label": "SUBSCRIBE"}})
    mid = next((c["id"] for c, t in zip(out, order) if t >= 16), out[15]["id"])
    base = {"slug": slug, "config": "config_doc.json", "title": f"{d['TITLE_TA']} | Ayyappan Story Day {n} | Sabarimala", "description": "",
            "music": "music/ayyappan-01_bed.wav", "music_duck": True,
            "source": "Ayyappa traditions of Kerala and Tamil Nadu; versions differ and are labelled on screen.",
            "tags": ["ஐயப்பன்", d["TITLE_TA"], "Sabarimala", "Lord Ayyappa", "Swamiye Saranam Ayyappa"],
            "photo_credits": ["AI-generated Thanjavur-style paintings (Google Flow)."],
            "start_bumper": False, "mid_intro": {"after_cue": mid, "src": "assets/brand/ascension_bumper.mp4"},
            "thumbnail": {"image": find(folder, cover).replace("\\", "/"), "text": d["HOOK"]}, "cues": out}
    json.dump(base, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sc = []
    for k, (num, ta, en) in enumerate(d["short"]):
        src = find(folder, img[new_no[int(num)]]).replace("\\", "/")
        sc.append({"id": f"s{k:02d}", "text": re.sub(r"\s*\[[^\]]*\]", "", ta), "en": en, "pause_after": 0.2,
                   "visual": {"kind": "bg", "src": src, "darken": 0.0}})
    sb = {"slug": f"{slug}-short-1", "format": "short", "title": f"{d['HOOK']} | Ayyappan Day {n} #Shorts", "description": "",
          "music": "music/ayyappan-01_bed.wav", "music_duck": True, "tags": base["tags"], "photo_credits": base["photo_credits"],
          "source": base["source"], "thumbnail": {"image": base["thumbnail"]["image"], "text": d["HOOK"], "kicker": f"ஐயப்பன் {n}"}, "cues": sc}
    json.dump(sb, open(f"briefs/{slug}-short-1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(slug, len(out), "cues,", len(sc), "short cues")


if __name__ == "__main__":
    for n in map(int, sys.argv[1:]):
        build(n)
