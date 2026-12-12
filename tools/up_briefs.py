"""Uppiliappan 12-min video brief from the master narration (tools/uppiliappan_script.py).
Same cue ids (l001…) and voices as the narration MP3, so the TTS cache is reused.
Per-cue voice for the old man / Markandeya, pause_after for the dramatic beats.

Visuals: the 5 real Uppiliappan photos (output/Photos of Uppiliappan/01_temple) + HD
assets already in the project; NO Markandeya paintings (user, 2026-10-01). Big text
cards carry the dramatic lines. User will request swaps later.

    .venv\\Scripts\\python tools\\up_briefs.py
    .\\mv.cmd --config config_doc.json all briefs\\uppiliappan-temple.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uppiliappan_script as U  # noqa: E402

SLUG = "uppiliappan"  # same work/ dir as the narration MP3 -> TTS cache reused
IMG = "assets/images/"
UPD = "output/Photos of Uppiliappan/01_temple/"
UP = {"E": UPD + "01_001_Temple_Elephant_oppiliappan_temple.jpg", "H": UPD + "01_002_Pillared_hall_at_the_Oppiliappan_temple_in_Thirunageswaram.jpg",
      "G": UPD + "01_003_Uppiliappan_koil2.jpg", "GS": UPD + "01_004_Uppiliappan_koil3.jpg", "T": UPD + "01_005_Uppiliappan_koil1.jpg"}
TRAD = "கோயில் மரபு"
ILL = "ILLUSTRATIVE"


def ph(path, **kw):
    return {"kind": "bg", "src": path, "darken": 0.06, **kw}


def a(name, **kw):
    return ph(IMG + name, **kw)


def card(text, bg, scale=1.0, label=None):
    v = {"kind": "quote", "bg": bg, "motion": "still", "_text": text}
    if scale != 1.0:
        v["scale"] = scale
    if label:
        v["label"] = label
    return v


# per-line visual (+ optional tag). Lines without an entry use their chapter's rotation.
LINE = {
    1: (ph(UP["G"], bias_y=0.2), None),
    2: (a("nk_l_lamp1.jpg"), None),
    3: (card("சாதம், குழம்பு, காய்கறிகள், இனிப்புகள்…", IMG + "nk_l_lamp3.jpg", 1.1), None),
    4: (card("ஆனால்…", IMG + "gen_candle_flame.png", 2.0), None),
    5: (card("ஒரு பொருள் மட்டும் இல்லை…", IMG + "gen_candle_flame.png", 1.3), None),
    6: (card("உப்பு!", IMG + "nk_l_lamp1.jpg", 4.5), None),
    9: (card("தாயாருக்குத் தனி கருவறை இல்லை!", UP["H"], 1.2), None),
    11: (card("ஏன்?", UP["GS"], 4.5), None),
    13: (card("ஒரு முனிவர், ஒரு சிறுமி, ஒரு முதியவர்…", IMG + "gen_lotus_pond_dawn.png", 1.1), None),
    14: (card("அந்த முதியவர்… யார்?", IMG + "gen_open_sky_dawn.png", 1.6), None),
    15: ({"kind": "chapter", "bg": UP["G"], "label": "WHY IS THERE NO SALT?", "motion": "still", "_text": "உப்பிலியப்பன் கோவில்"}, None),
    22: (card("அவருடைய விருப்பம் என்ன?", IMG + "gen_ashram_courtyard.png", 1.3), TRAD),
    26: (card("துளசி செடியின் அடியில்… ஒரு குழந்தை!", IMG + "gen_dewdrop_macro.png", 1.2), TRAD),
    32: (card("என் மகளுக்கு… நாராயணன்தான்!", IMG + "gen_ashram_courtyard.png", 1.3), TRAD),
    37: (card("உங்கள் மகளை நான் மணக்க விரும்புகிறேன்", IMG + "gen_open_sky_dawn.png", 1.2), TRAD),
    39: (card("என் மகளையா?!", IMG + "gen_ashram_courtyard.png", 2.0), TRAD),
    42: (card("உப்பு கூட போடத் தெரியாது!", IMG + "nk_l_lamp3.jpg", 1.3), TRAD),
    44: (card("உப்பு இல்லாமல் சமைத்தாலும்… சாப்பிடுவேன்!", IMG + "gen_open_sky_dawn.png", 1.2), TRAD),
    49: (card("நாராயணா…", IMG + "gen_temple_bell.png", 2.4), TRAD),
    51: (a("nk_g_alagar_vishnu.jpg", bias_y=0.3), ILL),
    55: (a("nk_g_lakshmi_narayan.jpg", bias_y=0.3), ILL),
    58: (card("தனி கருவறையில் அல்ல… ஒரே கருவறையில்.", UP["G"], 1.2), None),
    62: (card("உப்பு கூட போடத் தெரியாது…", IMG + "nk_l_lamp3.jpg", 1.3), None),
    64: (card("அதையே நான் சாப்பிடுவேன்.", IMG + "nk_l_lamp1.jpg", 1.5), None),
    67: (card("உப்பிலியப்பன்!", UP["G"], 2.4, "UPPU ILLATHA APPAN · OPPILLATHA APPAN"), None),
    69: (card("உப்பு இல்லாமல் சுவை வருமா?", IMG + "nk_l_lamp1.jpg", 1.3), None),
    71: (card("இனிப்பு, புளிப்பு, கசப்பு, உமாமி", IMG + "gen_dewdrop_macro.png", 1.1), None),
    76: (card("இன்னொரு கேள்வி…", UP["H"], 1.6), None),
    79: (card("ஏன்?", UP["G"], 4.5), None),
    85: (card("பக்தியா? பழக்கமா? அறிவியலா?", UP["E"], 1.2), None),
    92: (card("ஏன் இங்கே உப்பு இல்லை?", UP["G"], 1.4), None),
    98: (card("ஒரு தலைமுறை சொன்ன கதை… அடுத்த தலைமுறை வாழ்கிறது", IMG + "gen_temple_ridge_distant.png", 1.1), None),
    101: (card("அந்த முதியவர் வரவில்லையென்றால்…?", IMG + "gen_open_sky_dawn.png", 1.3), None),
    102: (card("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.",
                UP["G"], 0.95, "SUBSCRIBE"), None),
}

# per-chapter rotation for the remaining lines: (visual, tag)
ROT = {
    0: [(ph(UP["H"]), None), (ph(UP["GS"], bias_y=0.3), None), (a("nk_v_samasthanaka.jpg", bias_y=0.25), ILL),
        (ph(UP["T"]), None)],
    1: [(ph(UP["GS"], bias_y=0.25), None), (ph(UP["G"], bias_y=0.15, motion="zoom_out"), None), (ph(UP["H"]), None),
        (ph(UP["T"], motion="zoom_out"), None), (a("kg_u_37.jpg"), ILL)],
    2: [(a("gen_ashram_courtyard.png"), TRAD), (a("nk_k_river.jpg", bias_x=0.4), TRAD), (a("gen_lotus_pond_dawn.png"), TRAD),
        (a("gen_dewdrop_macro.png", motion="zoom_out"), TRAD), (a("gen_hall_empty_dawn.png"), TRAD)],
    3: [(a("gen_open_sky_dawn.png"), TRAD), (a("gen_ashram_courtyard.png", motion="zoom_out"), TRAD),
        (ph(UP["H"], darken=0.25), TRAD), (a("gen_temple_ridge_distant.png"), TRAD)],
    4: [(a("gen_ashram_courtyard.png", darken=0.2), TRAD), (a("gen_temple_bell.png"), TRAD),
        (a("nk_v_ananta.jpg"), ILL), (a("nk_v_chola.jpg", bias_y=0.25), ILL), (a("kg_u_37.jpg", motion="zoom_out"), ILL)],
    5: [(a("nk_g_lakshmi_narayan.jpg", bias_y=0.5, motion="zoom_out"), ILL), (a("gen_lotus_pond_dawn.png"), TRAD),
        (ph(UP["G"], bias_y=0.2), None), (a("nk_v_samasthanaka.jpg", bias_y=0.3), ILL)],
    6: [(a("nk_l_lamp1.jpg", bias_x=0.3), None), (a("nk_l_lamp3.jpg"), None), (ph(UP["H"]), None), (ph(UP["T"]), None),
        (ph(UP["GS"], motion="zoom_out"), None)],
    7: [(a("gen_dewdrop_macro.png"), None), (a("nk_l_lamp3.jpg", motion="zoom_out"), None), (a("gen_candle_flame.png"), None),
        (a("nk_l_lamp1.jpg", bias_x=0.7), None)],
    8: [(a("sp_gopuram_golden.jpg"), "ANOTHER VISHNU TEMPLE"), (a("sp_shrine_lamps.jpg"), "ANOTHER VISHNU TEMPLE"),
        (ph(UP["G"], bias_y=0.3), None), (ph(UP["H"], motion="zoom_out"), None), (a("nk_g_lakshmi_narayan.jpg", bias_y=0.35), ILL)],
    9: [(ph(UP["E"], bias_x=0.35), "UPPILIAPPAN TEMPLE ELEPHANT"), (ph(UP["E"], bias_x=0.6, motion="zoom_out"), None),
        (ph(UP["H"]), None)],
    10: [(ph(UP["E"], bias_x=0.5), None), (ph(UP["H"], motion="zoom_out"), None), (ph(UP["E"], bias_x=0.25, motion="zoom_out"), None)],
    11: [(ph(UP["G"], bias_y=0.15, motion="zoom_out"), None), (ph(UP["T"]), None), (a("nk_l_lamp1.jpg"), None),
         (ph(UP["E"], bias_x=0.4), None), (a("nk_g_lakshmi_narayan.jpg", bias_y=0.3), ILL), (ph(UP["GS"]), None),
         (a("gen_temple_bell.png"), None)],
}

TIMELINE = None
CHAPTER_END_PAUSE = 1.2


def build():
    cues, n = [], 0
    rot_i = {k: 0 for k in ROT}
    for ci, (_, _, lines) in enumerate(U.CHAPTERS):
        for li, (spk, text) in enumerate(lines):
            if spk == U.P:
                cues[-1]["pause_after"] = round(cues[-1].get("pause_after", 0) + text, 2)
                continue
            n += 1
            if n in LINE:
                vis, tag = LINE[n]
            else:
                rot = ROT[ci]
                vis, tag = rot[rot_i[ci] % len(rot)]
                rot_i[ci] += 1
            vis = json.loads(json.dumps(vis))
            c = {"id": f"l{n:03d}", "text": text}
            if "_text" in vis:
                c["quote"] = {"text": vis.pop("_text")}
            c["visual"] = vis
            if tag:
                c["tag"] = tag
            if spk != "N":
                v = U.VOICES[spk]
                c.update({"voice": v["voice"], "rate": v["rate"], "pitch": v["pitch"]})
            c["pause_after"] = 0.2  # breath between lines, like the narration MP3
            cues.append(c)
        cues[-1]["pause_after"] = round(cues[-1].get("pause_after", 0) + CHAPTER_END_PAUSE, 2)
    cues[-1]["pause_after"] += 1.5  # hold the subscribe card
    return cues


def main():
    cues = build()
    b = {
        "slug": SLUG,
        "title": "உப்பு இல்லாத பெருமாள்… ஏன்? 😱 உப்பிலியப்பன் கோவில் ரகசியம் | Uppiliappan Temple Mystery",
        "description": "உப்பிலியப்பன் கோவில் (திருவிண்ணகர்) – உப்பு இல்லாத நைவேத்யம், ஒரே கருவறையில் தாயார், மார்க்கண்டேயரின் மகள் பூமிதேவி, வாசலில் வந்த வயதான மனிதர்.",
        "source": "Oppiliappan / Uppiliappan Temple (Thiruvinnagar), near Kumbakonam: 60th Divya Desam; Markandeya, Bhumi Devi found under a tulasi plant, the Lord as an old man, salt-free naivedyam (Wikipedia 'Oppiliappan Temple'; ecoheritage.cpreec.org). Legends narrated as temple tradition.",
        "music_credit": "No music bed (voice only).",
        "music": "none",
        "tags": ["உப்பிலியப்பன் கோவில்", "ஒப்பிலியப்பன்", "திருவிண்ணகர்", "உப்பு இல்லாத நைவேத்யம்", "மார்க்கண்டேயர்", "பூமிதேவி",
                 "கும்பகோணம் கோயில்கள்", "திவ்ய தேசம்", "Uppiliappan Temple", "Oppiliappan Temple", "Thiruvinnagar",
                 "Kumbakonam temples", "Divya Desam", "Tamil temple history"],
        "photo_credits": ["Photos via Wikimedia Commons (licences in output/Photos of Uppiliappan/credits.csv and assets/images credits); "
                          "dawn/ashram/bell/lamp-flame scenes are AI-generated art; non-temple images are labelled on screen."],
        "thumbnail": {"image": UP["G"], "text": "உப்பு இல்லாத பெருமாள்!", "kicker": "உப்பிலியப்பன் கோவில் ரகசியம்",
                      "bias_x": 0.5, "bias_y": 0.2},
        "cues": cues,
    }
    with open(f"briefs/{SLUG}.json", "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=2)
    miss = sorted({c["visual"].get("src") or c["visual"].get("bg") for c in cues} - {p for p in
                  {c["visual"].get("src") or c["visual"].get("bg") for c in cues} if os.path.exists(p)})
    print(f"briefs/{SLUG}.json: {len(cues)} cues; missing images: {miss}")


if __name__ == "__main__":
    main()
