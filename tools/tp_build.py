"""Thiruparankundram long video: builds briefs/thiruparankundram.json from output/thiruparankundram/thiruparankundram_tamil_script.md
and the line-for-line English subtitles (cue `en` -> .en.srt only; no dub, no other languages).

Images: output/thiruparankundram/flow/<scene>.*, then the Tuesday Short's flow folder (the shared tp_* images),
then a stand-in from images we already have. Re-run after new images arrive; the render only redraws
the scenes whose picture changed.

    .venv\\Scripts\\python tools\\tp_build.py
    .\\mv.cmd --config config_doc.json all briefs\\thiruparankundram.json
    tools\\make_en_srt.py --config config_doc.json thiruparankundram
"""
import json
import os
import re

DIR = "output/thiruparankundram/"
FLOWS = [DIR + "flow/", "output/thiruparankundram-short/flow/"]
PF = "output/Puratasi illustrations/flow/"
SG = "output/sarangapani-gates/flow/"
FALLBACK = {"tpl_nakkeerar": DIR + "flow/tpl_pond_leaf.jpg"}  # not made in Flow: the pond scene already shows the sage
TAG = {"புராணம்": "புராணம்", "மரபு": "கோயில் மரபு", "வரலாறு": "வரலாறு", "உண்மைச் சோதனை": "உண்மைச் சோதனை"}
OUTRO_CARD = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
              "எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
NUM_TA = ["", "ஒன்று", "இரண்டு", "மூன்று", "நான்கு", "ஐந்து", "ஆறு", "ஏழு", "எட்டு"]


def image(scene):
    for d in FLOWS:
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            if os.path.exists(d + scene + ext):
                return d + scene + ext, True
    return FALLBACK[scene], False


def parse(path, tag):
    chapters, lines = [], []
    for ln in open(path, encoding="utf-8").read().splitlines():
        if ln.startswith("## "):
            chapters.append((len(lines), ln[3:].strip()))
            continue
        m = re.match(r"\[" + tag + r": ([a-z_]+)\] (.+)$", ln)
        if m:
            text, label = m.group(2).strip(), None
            lm = re.search(r"\s*\[([^\]]+)\]\s*$", text)
            if lm:
                text, label = text[:lm.start()].strip(), lm.group(1)
            lines.append((m.group(1), text, label))
    return chapters, lines


def build():
    ch_ta, ta = parse(DIR + "thiruparankundram_tamil_script.md", "படம்")
    ch_en, en = parse(DIR + "thiruparankundram_english_subtitles.md", "image")
    assert len(ta) == len(en), (len(ta), len(en))
    assert [s for s, _, _ in ta] == [s for s, _, _ in en], "scene lists differ"
    starts_ta, starts_en = dict(ch_ta), dict(ch_en)
    cues, used, stand_in = [], set(), set()
    for i, ((scene, t_ta, label), (_, t_en, _)) in enumerate(zip(ta, en)):
        if i in starts_ta and i > 0:
            n = sum(1 for k in starts_ta if 0 < k <= i)
            title = re.sub(r"^அங்கம் \d+: ", "", starts_ta[i])
            title_en = re.sub(r"^Chapter \d+: ", "", starts_en[i])
            assert not re.search(r"[A-Za-z&·]", title), title  # the Tamil card font has no Latin glyphs
            cues.append({"id": f"c{n}", "text": f"அங்கம் {NUM_TA[n]}. {title}.", "chapter": title,
                         "quote": {"text": title}, "en": f"Chapter {n}: {title_en}",
                         "visual": {"kind": "chapter", "bg": image(scene)[0], "motion": "still", "label": f"அங்கம் {n}"},
                         "pause_after": 0.4})
        img, ok = image(scene)
        (used if ok else stand_in).add(scene)
        c = {"id": f"l{i:02d}", "text": t_ta, "en": t_en, "pause_after": 0.25}
        if i == len(ta) - 1:
            c.update({"quote": {"text": OUTRO_CARD}, "pause_after": 2.5,
                      "visual": {"kind": "quote", "bg": img, "motion": "still", "scale": 0.95, "label": "SUBSCRIBE"}})
        else:
            c["visual"] = {"kind": "bg", "src": img, "darken": 0.0}
            if label:
                c["tag"] = TAG[label]
        cues.append(c)
    return cues, used, stand_in


def main():
    cues, used, stand_in = build()
    brief = {
        "slug": "thiruparankundram", "title": "திருப்பரங்குன்றம் – மலைக்குள் ஒளிந்த முருகனின் ரகசியங்கள்", "description": "",
        "music": "none", "music_credit": "No music bed (voice only).",
        "source": "Thiruparankundram Murugan temple: Thirumurugatruppadai and Paripadal (Sangam); Pandya rock-cut cave (8th-century "
                  "inscriptions); Kanda Puranam (Saravana Poigai, Soorapadman, Deivanai); Nakkeerar tradition; six abodes and six "
                  "chakras as devotional interpretation; Jain beds / Tamil-Brahmi inscriptions as noted by archaeologists.",
        "tags": ["திருப்பரங்குன்றம்", "ஆறுபடை வீடு", "முருகன்", "Thiruparankundram", "Murugan"],
        "photo_credits": ["AI-generated images (Google Flow)."],
        "thumbnail": {"image": image("tp_vel_abhishekam")[0], "text": "அபிஷேகம் இல்லை?!", "kicker": "திருப்பரங்குன்றம்",
                      "bias_x": 0.5, "bias_y": 0.4},
        "cues": cues,
    }
    json.dump(brief, open("briefs/thiruparankundram.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(len(cues), "cues,", sum(len(c["text"].split()) for c in cues), "words")
    print("Flow images used:", len(used), "| stand-ins for:", sorted(stand_in))


if __name__ == "__main__":
    main()
