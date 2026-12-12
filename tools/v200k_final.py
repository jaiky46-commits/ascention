# -*- coding: utf-8 -*-
"""Build V1_final / V2_final (Viral_200k_Plan): one cleaned (LaMa, sparkle erased) picture per image cue + CUE_FILES.json.
Run with .venv3d python (torch).   python tools/v200k_final.py v1|v2
Originals are never renamed or deleted; every output is a new file in <X>_final.  Resumable: finished outputs are skipped."""
import glob, json, os, re, shutil, sys
import numpy as np
from PIL import Image
P = r"D:\Claude Project\Ascension\Viral_200k_Plan"
which = sys.argv[1].lower()
V = which.upper()
FINAL = os.path.join(P, V + "_final")
os.makedirs(FINAL, exist_ok=True)
FLOW = os.path.join(P, "Meenakshi Flow" if which == "v1" else "Flow")

V1_NEW = {  # cue -> (final name, Flow download prefix)
    "V1-014": ("v1_c016_distant_flame.png", "Lamp_glowing_in_dark_colonnade_64a6a94c"),
    "V1-024": ("v1_c026_wedding_hall.png", "Stone_wedding_mandapam_decorated_5408cc96"),
    "V1-030": ("v1_c019_madurai_aerial.png", "Temple_city_at_golden_hour_e18567df"),
    "V1-032": ("v1_n40.png", "Bronze_Nataraja_statue_on_platform_b0622fa9"),
    "V1-033": ("v1_n41.png", "King_watching_classical_dancer_4fa8efe3"),
    "V1-035": ("v1_c032_dusty_road_turn.png", "Bullock-cart_track_near_temple_g"),
    "V1-039": ("v1_c036_gate_ajar.png", "Iron_gate_standing_ajar_ddeeba6a"),
    "V1-044": ("v1_n54.png", "Army_crossing_plain_toward_fort_4c45e702"),
    "V1-059": ("v1_c055_tribute_hall.png", "Official_receiving_bags_in_hall_4a461ed6"),
    "V1-060": ("v1_n72.png", "Sentry_near_old_fort_gateway_5d7e033f"),
    "V1-061": ("v1_c056_coin_chest_ledger.png", "Wooden_chest_with_coins_6c7b262a"),
    "V1-062": ("v1_n75.png", "Traveller_walking_on_dusty_road_76c7007c"),
    "V1-063": ("v1_n76.png", "Traveller_writing_in_notebook_ecc2dd5e"),
    "V1-064": ("v1_c058_cold_lamp_stands.png", "Brass_lamp_stands_in_prakara_f1f39e54"),
    "V1-067": ("v1_n81.png", "Man_and_boy_sitting_together_00c7af2c"),
    "V1-068": ("v1_c060_masons_tools.png", "Mason_tools_on_granite_ledge_483e2ee9"),
    "V1-075": ("v1_c009_palm_leaf_note.png", "Palm_leaf_manuscript_with_lamp_6538e431"),
    "V1-078": ("v1_c069_locked_temple_gate.png", "Locked_South_Indian_temple_steps_79f1a06d"),
    "V1-080": ("v1_c073_two_calendar_leaves.png", "Palm-leaf_strips_on_wood_fb141a6b"),
    "V1-083": ("v1_n101.png", "Wooden_cupboard_with_manuscripts"),
    "V1-088": ("v1_c081_three_stone_steps.png", "Stone_steps_leading_to_doorway_cca33b3a"),
    "V1-106": ("v1_c100_scaffolded_tower_dawn.png", "Workers_climbing_temple_scaffolding_e28ae57b"),
    "V1-116": ("v1_c112_charred_beams.png", "Charred_timber_beams_in_temple_5fe4eec0"),
    "V1-117": ("v1_c113_restoration_scaffold.png", "Craftsmen_restoring_painted_temp"),
    "V1-121": ("v1_spare03_priest_hands_flowers.png", "Priest_stringing_jasmine_flowers_512b2287"),
    "V1-128": ("v1_c122_bronze_icons_returning.png", "Bearers_carrying_icon_through_ga"),
    "V1-130": ("v1_spare02_lamp_on_ledge.png", "Clay_lamps_on_stone_ledge_58580d86"),
    "V1-131": ("v1_spare05_stone_wall_texture.png", "Granite_wall_with_light_beam_e896de5b"),
    "V1-133": ("v1_alt2_hook_echo.png", "Oil_lamp_flame_between_granite_f410e485"),
    "V1-135": ("v1_spare06_temple_bell.png", "Brass_temple_bell_hanging_601849c5"),
    "V1-137": ("v1_c127_grandmother_verandah.png", "Grandmother_telling_story_to_child_cc8bd06c"),
    "V1-129": ("v1_c123_hundred_lamps_steps.png", "Placing_clay_lamps_at_night_9dd52e8f"),   # redo of the flagged jackets-and-gloves picture
}


V2_REGEN = {  # cue id -> Flow regenerate download chosen by eye (ARUPADAI_FLOW_PROMPTS_12_REGENERATE_optional.txt)
    "001": "Bound_men_inside_dark_cave_70fb285d", "022": "Light_shafts_merging_in_room_549f4fb9",
    "028": "Pilgrim_at_forking_stone_path_e65c45ff", "038": "Envoy_walking_on_sea_causeway_fde13135",
    "050": "Figures_climbing_mountain_path_fa1b42d8", "059": "Figure_behind_stone_lattice_window_0e8a3af6",
    "061": "Figures_facing_each_other_in_127be682", "073": "Sheathed_sword_on_flower_petals_3cb75995",
    "076": "Pilgrim_climbing_dark_hill_path_6324bf6c", "080": "Cattle_walking_near_rural_shrine_9611a179",
    "105": "Two_poets_on_dusty_road_08166009", "115": "Manuscript_lit_by_oil_lamp_c3769b29",
}


V2_NEW = {
    "v2_c015_feather_on_scroll.png": "Peacock_feather_on_palm-leaf_scroll_def1add2",
    "v2_c070_millet_field_watchtower.png": "Birds_lifting_from_millet_field_7786e3a4",
    "v2_c074_elephant_faces_east_dawn.png": "White_elephant_facing_rising_sun_d02a03ac",
    "v2_spare04_brass_lamp_row.png": "Brass_lamps_flickering_on_platform_8ea808a1",
    "v2_spare01_peacock_feather_macro.png": "Peacock_feather_eye_catching_sun_4789f13a",
    "v2_c013_hill_and_sea_diptych.png": "Rock_hill_and_ocean_surf_e118e617",
    "v2_c097_palmleaves_on_mat.png": "Palm-leaf_strips_with_clay_lamps_17180883",
    "v2_c101_night_path_of_lights.png": "Lights_on_landscape_at_night_43f3b472",
    "v2_c111_valley_six_landscapes.png": "Aerial_view_of_valley_landscape_c4c7b0c5",
    "v2_c112_six_stone_stairs.png": "Stone_staircase_climbing_hillside_86b21f45",
    "v2_spare06_rocky_cave_light.png": "Sunlight_illuminating_rock_cave",
}

def flowfile(prefix):
    c = [f for f in glob.glob(os.path.join(FLOW, prefix + "*.jpg")) if "(1)" not in f and "_2K" not in f]
    assert len(c) == 1, (prefix, c)
    return c[0]


_model = None
def lama(src, dst):
    global _model
    import torch
    if _model is None:
        _model = torch.jit.load(os.path.expanduser("~/.cache/lama/big-lama.pt"), map_location="cpu"); _model.eval()
    img = Image.open(src).convert("RGB"); W, H = img.size
    s = W / 1376.0
    x, y, w, h = int(1250 * s), int(642 * s), int(58 * s), int(58 * s)
    def tt(a):
        a = a.astype(np.float32) / 255
        a = a[None] if a.ndim == 2 else np.transpose(a, (2, 0, 1))
        ph, pw = (-a.shape[1]) % 8, (-a.shape[2]) % 8
        return torch.from_numpy(np.pad(a, ((0, 0), (0, ph), (0, pw)), mode="symmetric")).unsqueeze(0)
    m = np.zeros((H, W), np.uint8); m[y:y + h, x:x + w] = 255
    it, mt = tt(np.array(img)), (tt(m) > 0) * 1
    with torch.inference_mode():
        out = _model(it, mt)
    res = np.clip(out[0].permute(1, 2, 0).cpu().numpy() * 255, 0, 255).astype(np.uint8)
    fin = np.array(img); fin[y:y + h, x:x + w] = res[y:y + h, x:x + w]
    Image.fromarray(fin).save(dst + ".tmp.png"); os.replace(dst + ".tmp.png", dst)


def main():
    rows = []
    txt = open(os.path.join(P, V + "_CUE_MAP.md"), encoding="utf8").read().splitlines()
    for l in txt:
        m = re.match(r"\|\s*(V1-\d+|\d+[a-z]?)\s*\|(.+)\|\s*$", l)
        if m:
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) >= 7: rows.append(c)
    out = {}
    jobs = []
    for c in rows:
        cid = c[0] if which == "v1" else c[0]
        img = (c[5] if which == "v1" else c[4]).strip("`").strip()
        img = img.replace("`", "")
        if img.startswith("(HF"):
            out[cid] = {"kind": "hf", "file": re.search(r"(v\d_\w+\.mp4)", img).group(1)}; continue
        if which == "v1" and img.endswith(".mp4"):
            out[cid] = {"kind": "hf", "file": img}; continue
        if which == "v1" and cid in V1_NEW:
            name, pre = V1_NEW[cid]
            dst = os.path.join(FINAL, name); jobs.append((flowfile(pre), dst)); out[cid] = {"kind": "flow_new", "file": dst, "src": flowfile(pre)}; continue
        if which == "v2" and re.match(r"V2_images", img):
            name = img.replace("\\", "/").split("/")[-1]
            dst = os.path.join(FINAL, name)
            src = flowfile(V2_REGEN[cid]) if cid in V2_REGEN else os.path.join(P, "V2_images", name)
            assert os.path.exists(src), src
            jobs.append((src, dst)); out[cid] = {"kind": "flow_regen" if cid in V2_REGEN else "flow_old", "file": dst}; continue
        if which == "v2" and img.startswith("(Flow needed)"):
            nm = img.split(")")[1].strip()
            pre = V2_NEW[nm]
            src = [f for f in glob.glob(os.path.join(FLOW, pre + "*_2K.jpg"))]
            assert len(src) == 1, (pre, src)
            dst = os.path.join(FINAL, nm); jobs.append((src[0], dst))
            out[cid] = {"kind": "flow_new", "file": dst}; continue
        if "commons" in img.lower().replace("\\", "/").split("/")[0]:
            d = img.replace("\\", "/").split("/")[-1]; src = os.path.join(P, V + "_commons", d)
            dst = os.path.join(FINAL, d); out[cid] = {"kind": "commons", "file": dst, "src": src}
            if not os.path.exists(dst): shutil.copy(src, dst)
            continue
        if which == "v1" and re.match(r"V1_(lama|clean)", img):
            name = img.split("\\")[-1]
            dst = os.path.join(FINAL, name)
            lm = os.path.join(P, "V1_lama", name)
            if os.path.exists(lm):
                if not os.path.exists(dst): shutil.copy(lm, dst)
            else:
                raw = os.path.join(P, "V1_images", name)
                assert os.path.exists(raw), raw
                jobs.append((raw, dst))
            out[cid] = {"kind": "flow_old", "file": dst}; continue
        out[cid] = {"kind": "MISSING", "file": img}
    if which == "v2":   # cues 001-010 are replaced by the animated first minute (one insert)
        for k in ["001", "002", "003", "004", "005", "006", "007", "008", "009", "010"]:
            for j in [x for x in jobs if False]: pass
            out.pop(k, None)
        jobs = [(s_, d_) for s_, d_ in jobs if not any(os.path.basename(d_).startswith(f"v2_c{k}_") for k in ["001", "002", "003", "004", "005", "006", "007", "009"])]
        out["001-010"] = {"kind": "hf", "file": os.path.join(P, "Arupadi", "arupadai_first_minute.mp4")}
    json.dump(out, open(os.path.join(FINAL, "CUE_FILES.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    todo = [(s, d) for s, d in jobs if not os.path.exists(d)]
    print(V, len(out), "cues,", len(jobs), "to clean,", len(todo), "not yet done", flush=True)
    for i, (s, d) in enumerate(todo, 1):
        lama(s, d); print(i, len(todo), os.path.basename(d), flush=True)
    print("DONE", flush=True)


main()
