"""Sarangapani 6-month gates: builds the Tamil film brief and the English film brief from
output/sarangapani-gates/sarangapani_gates_{tamil,english}_script.md (line-for-line,
same [image] scenes). The Tamil film carries each line's English as `en` -> English .srt.

Images: output/sarangapani-gates/flow/<scene>.(png|jpg) when the user has made it in
Google Flow, else a fallback from images we already own (real Sarangapani photos first).

    .venv\\Scripts\\python tools\\sg_build.py
    .\\mv.cmd --config config_doc.json    all briefs\\sarangapani-gates.json
    .\\mv.cmd --config config_doc_en.json all briefs\\sarangapani-gates-english.json
"""
import json
import os
import re

from sg_subs import LINES as SUBS, chapter_line

DIR = "output/sarangapani-gates/"
FLOW = DIR + "flow/"
IMG = "assets/images/"
PF = "output/Puratasi illustrations/flow/"
FALLBACK = {
    "sunset_gopuram": IMG + "sp_gopuram_golden.jpg", "kumbakonam_dawn": IMG + "wm_mm_panorama.jpg",
    "locked_gate": IMG + "sp_temple_door.jpg", "two_gates": IMG + "sp_entrance_kolam.jpg",
    "chariot_sanctum": IMG + "sp_chariot_sanctum_side.jpg", "stone_wheel": IMG + "sp_stone_wheel.jpg",
    "sunlight_mandapam": IMG + "sp_pillared_hall.jpg", "gate_festival": IMG + "sp_kumbabishekam_2015.jpg",
    "closing_light": IMG + "sp_shrine_lamps.jpg", "aravamudhan": IMG + "nk_v_ananta.jpg",
    "ghee_lamps": PF + "diyas.jpg", "margazhi_dawn": PF + "kolam.jpg", "lamp_vratham": PF + "maavilakku.jpg",
    "makara_sankranti": PF + "pongal.jpg", "monsoon_fields": PF + "rain.jpg", "tamil_month_wheel": PF + "month_wheel.jpg",
    "sun_path_south": PF + "hills_sunrise.jpg", "sun_path_north": PF + "hills_sunrise.jpg", "sun_arc_sky": PF + "kanni_stars.jpg",
    "earth_tilt": PF + "kanni_stars.jpg", "devas_night": PF + "hills_night.jpg", "devas_day": PF + "garuda_wings.jpg",
    "ancient_astronomer": PF + "japa_mala.jpg", "sthapathi": IMG + "sp_relief_a.jpg", "surya_siddhanta": PF + "month_wheel.jpg",
    "south_gate_rain": PF + "rain.jpg", "north_gate_summer": IMG + "sp_gopuram_tall_bright.jpg",
    "bhishma_arrows": PF + "procession.jpg", "bhishma_dawn": PF + "hills_sunrise.jpg", "two_paths": PF + "kanni_stars.jpg",
    "gita_chariot": PF + "garuda_wings.jpg", "pitru_yana": PF + "crow_offering.jpg", "deva_yana": PF + "lotus.jpg",
}
# honesty chips: (Tamil, English)
TAG = {"sthapathi": ("ஒரு விளக்கம்", "ONE EXPLANATION"), "south_gate_rain": ("ஒரு விளக்கம்", "ONE EXPLANATION"),
       "north_gate_summer": ("ஒரு விளக்கம்", "ONE EXPLANATION"), "devas_night": ("புராண மரபு", "PURANIC TRADITION"),
       "devas_day": ("புராண மரபு", "PURANIC TRADITION"), "bhishma_arrows": ("மகாபாரதம்", "MAHABHARATA"),
       "bhishma_dawn": ("மகாபாரதம்", "MAHABHARATA"), "pitru_yana": ("உபநிடதம், கீதை", "UPANISHADS · GITA"),
       "deva_yana": ("உபநிடதம், கீதை", "UPANISHADS · GITA")}
OUTRO_CARD = {"ta": "இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.",
              "en": "For more temple histories, fascinating facts and truths… subscribe to our channel! Every temple has a story."}
NUM_TA = ["", "ஒன்று", "இரண்டு", "மூன்று", "நான்கு", "ஐந்து", "ஆறு"]


def image(scene):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        if os.path.exists(FLOW + scene + ext):
            return FLOW + scene + ext, True
    return FALLBACK[scene], False


def parse(path, tag):
    chapters, lines = [], []
    for ln in open(path, encoding="utf-8").read().splitlines():
        m = re.match(r"## (?:🔶 )?(.+)$", ln)
        if m and not ln.startswith("###"):
            chapters.append((len(lines), m.group(1).strip()))
            continue
        m = re.match(r"(?:🔶 )?\[" + tag + r": ([a-z_]+)\] (.+)$", ln)
        if m:
            lines.append((m.group(1), m.group(2).replace("🔶", "").strip()))
    return chapters, lines


def build():
    ch_ta, ta = parse(DIR + "sarangapani_gates_tamil_script.md", "படம்")
    ch_en, en = parse(DIR + "sarangapani_gates_english_script.md", "image")
    assert len(ta) == len(en), (len(ta), len(en))
    assert [s for s, _ in ta] == [s for s, _ in en], "scene lists differ"
    starts_ta = dict(ch_ta)
    starts_en = dict(ch_en)
    films = {"ta": [], "en": []}
    used_flow = set()
    for i, ((scene, t_ta), (_, t_en)) in enumerate(zip(ta, en)):
        if i in starts_ta and i > 0:  # chapter card (not before the hook)
            n = sum(1 for k in starts_ta if 0 < k <= i)
            # the Tamil card font has no Latin glyphs ("&", "vs" draw as boxes): join the two names with a comma
            title_ta = re.sub(r"\s+(?:&|vs)\s+", ", ", re.sub(r"^அங்கம் \d+: ", "", starts_ta[i]))
            title_en = re.sub(r"^Chapter \d+: ", "", starts_en[i])
            img, _ = image(scene)
            for lang, spoken, card, label in (("ta", f"அங்கம் {NUM_TA[n]}. {title_ta}.", title_ta, f"அங்கம் {n}"),
                                              ("en", f"Chapter {n}. {title_en}.", title_en, f"CHAPTER {n}")):
                subs = {l: chapter_line(l, n) for l in SUBS} if lang == "ta" else {}
                films[lang].append({"id": f"c{n}", "text": spoken, "chapter": card, "quote": {"text": card},
                                    "en": f"Chapter {n}: {title_en}", **subs,
                                    "visual": {"kind": "chapter", "bg": img, "motion": "still", "label": label},
                                    "pause_after": 0.4})
        img, is_flow = image(scene)
        if is_flow:
            used_flow.add(scene)
        last = i == len(ta) - 1
        for lang, text in (("ta", t_ta), ("en", t_en)):
            c = {"id": f"l{i:02d}", "text": text, "en": t_en, "pause_after": 0.25}
            if lang == "ta":  # Hindi / Kannada / Telugu subtitle tracks for the Tamil film
                c.update({l: SUBS[l][i] for l in SUBS})
            if last:  # the channel outro: full text on the end card, held a little longer
                c.update({"quote": {"text": OUTRO_CARD[lang]}, "pause_after": 2.5,
                          "visual": {"kind": "quote", "bg": img, "motion": "still", "scale": 0.95, "label": "SUBSCRIBE"}})
            else:
                c["visual"] = {"kind": "bg", "src": img, "darken": 0.0}
                if scene in TAG:
                    c["tag"] = TAG[scene][0 if lang == "ta" else 1]
            films[lang].append(c)
    return films, used_flow, len(ta)


def main():
    films, used_flow, n = build()
    common = {"music": "none", "music_credit": "No music bed (voice only).",
              "source": "Sri Sarangapani temple, Kumbakonam: Uttarayana / Dakshinayana gates (each open ~6 months); chariot-shaped sanctum. "
                        "Ayana astronomy; Surya Siddhanta / Puranic deva day-night; Mahabharata (Bhishma); Chandogya Upanishad & Gita 8 "
                        "(two paths). Architectural climate explanations are presented as interpretation.",
              "photo_credits": ["AI-generated images (Google Flow) and Wikimedia Commons photos of the Sarangapani temple."]}
    ta = {"slug": "sarangapani-gates", "title": "சாரங்கபாணி கோயிலின் 6 மாத ரகசிய வாசல்கள்", "description": "", **common,
          "tags": ["சாரங்கபாணி கோயில்", "உத்தராயண வாசல்", "தக்ஷிணாயண வாசல்", "கும்பகோணம்", "திவ்ய தேசம்"],
          "thumbnail": {"image": image("two_gates")[0], "text": "6 மாத ரகசிய வாசல்!", "kicker": "சாரங்கபாணி கோயில்", "bias_x": 0.5, "bias_y": 0.4},
          "cues": films["ta"]}
    en = {"slug": "sarangapani-gates-english", "title": "The 6-Month Secret Gates of Sarangapani Temple", "description": "", **common,
          "tags": ["Sarangapani temple", "Uttarayana gate", "Dakshinayana", "Kumbakonam", "Divya Desam"],
          "thumbnail": {"image": image("two_gates")[0], "text": "Gates That Open Only 6 Months!", "kicker": "SARANGAPANI TEMPLE", "bias_x": 0.5, "bias_y": 0.4},
          "cues": films["en"]}
    for b in (ta, en):
        json.dump(b, open(f"briefs/{b['slug']}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(b["slug"], len(b["cues"]), "cues,", sum(len(c["text"].split()) for c in b["cues"]), "words")
    print(f"scenes with Flow images: {len(used_flow)} / 33 -> {sorted(used_flow)}")


if __name__ == "__main__":
    main()
