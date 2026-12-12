# -*- coding: utf-8 -*-
r"""Ramayana-south long-video renderer (Flow stills wired by FLOW_PROMPTS.md section B, OmniVoice FEMALE narration, hard cuts + slow zoom,
burned Tamil captions, tradition/record honesty chips, HyperFrames inserts, light drone bed, NO SFX, channel bumper after ~2 min, not at t=0).
Adapted from tools/ascension_render.py.

    .venv\Scripts\python tools\ramayana_render.py ramayana-south-part1 --plan          ledger + shot plan + subtitles only (light, no video)
    .venv\Scripts\python tools\ramayana_render.py ramayana-south-part1 --limit 40      render only the first 40 s (layout test)
    .venv\Scripts\python tools\ramayana_render.py ramayana-south-part1                 full render (heavy: never next to the voice job)
    options: --no-intro (skip the bumper splice)

Outputs (in D:\Claude Project\Ascension\<slug>\): voice\narration.wav, voice\ledger.json, work\words.json, work\shot_plan.json,
<slug>.ta.srt, <slug>.en.srt (these two include the bumper offset), and on a full render <slug>.mp4.
HARD RULES enforced here: every still appears once (distinct images == image slots, else STOP); a missing file, a missing voice wav, or a
cue-map image that cannot be found STOPS the run with an error.  An image held >7 s is shown as 2-3 hard-cut crops of the SAME picture.
"""
import glob, hashlib, json, math, os, re, subprocess, sys, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
import numpy as np

SLUG = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "ramayana-south-part1"
PLAN = "--plan" in sys.argv
NO_INTRO = "--no-intro" in sys.argv
LIMIT = float(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0.0
A = r"D:\Claude Project\Ascension"
VT = r"D:\Claude Project\VoiceTest"
MAN_DIR, CACHE_DIR = os.path.join(VT, "manifests_female"), os.path.join(VT, "omni_cache_female")
PROJ = os.path.join(A, SLUG)
WORK = os.path.join(PROJ, "work")
os.makedirs(WORK, exist_ok=True); os.makedirs(os.path.join(PROJ, "voice"), exist_ok=True)
W, H, FPS = 1920, 1080, 30
FONT = "fonts/NotoSansTamil-Bold.ttf"
SR = 24000
BUMPER = "assets/brand/ascension_bumper.mp4"
BUMPER_S = 5.2
INTRO_AFTER_S = 120.0
SPLIT_OVER_S = 7.0          # a still held longer than this is cut into 2-3 crops of the same picture
MAX_HOLD_S = 25.0

# ------------------------------------------------------------------ cue map (FLOW_PROMPTS.md "B. Image key -> cue map")
# (image key, first NARRATION.md line, last line, start_word)   start_word = start on that word of the first line (two stills share L11)
CUE_MAP = {
    "ramayana-south-part1": [
        ("ram1_01_jatayu_falls", 8, 10), ("ram1_02_feather_andhra", 11, 11), ("ram1_03_rice_town_tamil", 11, 11, 3),
        ("ram1_04_prince_looks_south", 14, 14), ("ram1_05_loss_and_waiting", 15, 15), ("ram1_06_ten_gopurams_dawn", 16, 18), ("Coastal_temple_at_golden_dawn_75edba72", 19, 20),
        ("ram1_07_forest_entry", 23, 24), ("ram1_62_palm_leaf_bundle", 25, 26), ("ram1_08_old_stone_young", 27, 28),
        ("ram1_09_elders_telling", 29, 30), ("ram1_10_old_pilgrim_road", 31, 31),
        ("ram1_11_godavari_tower", 34, 35), ("ram1_12_leaf_hut", 36, 36), ("ram1_13_bhadra_penance", 39, 39),
        ("ram1_14_tammakka_pavilion", 40, 40), ("ram1_15_revenue_official", 42, 44), ("ram1_16_dungeon_light", 46, 48),
        ("ram1_17_release_story", 49, 50), ("ram1_18_singer_at_steps", 52, 53), ("Priest_lighting_lamp_at_temple_192b41ea", 54, 55), ("ram1_19_ramanavami_crowd", 57, 57),
        ("ram1_20_pearls_tray", 58, 58), ("ram1_63_riverbank_chorus", 59, 59),
        ("ram1_64_tortoise_hill_road", 62, 63), ("ram1_21_lepakshi_dawn", 64, 65), ("ram1_22_sky_battle", 67, 67),
        ("ram1_23_fallen_bird_princes", 68, 68), ("ram1_24_rise_o_bird", 69, 69), ("ram1_25_shadow_puppets", 70, 72),
        ("ram1_26_stone_masons", 74, 75), ("ram1_27_treasury_chamber", 77, 77), ("ram1_28_red_marks_wall", 79, 80),
        ("ram1_65_two_ledgers", 81, 82), ("ram1_29_jatayu_rock_statue", 83, 83), ("ram1_30_monolith_nandi", 84, 84),
        ("ram1_31_hanging_pillar", 85, 86), ("ram1_66_shiva_pillar_bird", 87, 88),
        ("ram1_32_tamil_gopuram_mist", 91, 93), ("ram1_67_name_in_four_parts", 94, 96), ("ram1_33_last_rites", 97, 97),
        ("ram1_34_jatayu_kundam", 98, 98), ("ram1_35_devaram_singers", 100, 101), ("ram1_36_healing_herbs", 103, 103),
        ("ram1_37_mars_red_dawn", 104, 105), ("ram1_38_jaggery_tank", 106, 106), ("ram1_68_doctor_and_lamp", 107, 107),
        ("ram1_39_one_bird_two_towers", 108, 109), ("ram1_61_one_flame_two_lamps", 113, 115),
        ("ram1_40_hampi_boulders", 119, 120), ("ram1_41_river_coracle", 121, 121), ("ram1_42_matanga_hill", 123, 123),
        ("ram1_43_anjanadri_steps", 124, 124), ("ram1_44_rain_shelter", 125, 125), ("ram1_45_water_cleft", 127, 128),
        ("ram1_46_ruined_bazaar", 130, 130), ("ram1_47_war_frieze", 131, 131), ("ram1_48_path_between_boulders", 137, 137), ("Boulders_in_ruined_landscape_0769bb4b", 138, 138),
        ("ram1_49_royal_parade", 139, 141),
        ("ram1_50_seashore_town", 144, 145), ("ram1_51_army_at_sea", 147, 150), ("ram1_52_bed_of_grass", 153, 153),
        ("ram1_53_sea_stays_silent", 154, 155), ("ram1_54_darbha_macro", 157, 158), ("ram1_55_reclining_shrine", 160, 162),
        ("ram1_56_gate_to_the_sea", 163, 163), ("ram1_57_bow_laid_down", 164, 165), ("ram1_58_alvar_corridor", 167, 169),
        ("ram1_69_hands_with_darbha", 170, 173),
        ("ram1_59_five_lamps_river", 180, 180), ("ram1_60_sea_still_stands", 181, 183), ("Stone_temple_gateway_facing_ocean_329f8250", 184, 187),
    ],
}
# SPARE: covered by a HyperFrames insert -> never placed.  ram1_11 is placed only if the real voice leaves it >= 2 s outside H1.
SPARE = {"ram1_10_old_pilgrim_road", "ram1_15_revenue_official", "ram1_26_stone_masons", "ram1_35_devaram_singers",
         "ram1_46_ruined_bazaar", "ram1_58_alvar_corridor"}
SPARE_IF_SHORT = {"ram1_11_godavari_tower": 2.0, "ram1_47_war_frieze": 2.0}   # placed only when the real voice leaves a gap >= 2 s next to its insert
# picture = tradition shown as illustration (FLOW_PROMPTS "Honesty chips needed"); every other still gets the plain painting caption
TRAD_ART = {1, 2, 4, 5, 7, 12, 13, 14, 16, 17, 18, 22, 23, 24, 27, 28, 33, 35, 39, 43, 44, 45, 51, 52, 53, 57, 59, 65}
HONESTY = "ஓவியம் – கலைஞரின் கற்பனை"
HONESTY_TRAD = "மரபுக் காட்சி – கலைஞரின் கற்பனை"

# chips by NARRATION.md line (lo, hi, kind).  Never shown over an insert.  Kinds: trad (amber), rec (green), unsure (grey), expl (name explanation)
CHIP_TXT = {"trad": ("மரபு", "#c9822b"), "rec": ("பதிவு", "#2f8f5b"), "unsure": ("நம்பிக்கை – உறுதி இல்லை", "#8a6a8a"),
            "expl": ("ஒரு விளக்கம்", "#5b7fa8")}
CHIPS = {
    "ramayana-south-part1": [
        (38, 40, "trad"), (41, 45, "rec"), (46, 48, "trad"), (49, 50, "unsure"), (51, 55, "rec"),
        (66, 69, "trad"), (70, 72, "expl"), (73, 75, "rec"), (76, 80, "trad"),
        (93, 95, "expl"), (96, 98, "trad"), (99, 101, "rec"), (102, 102, "unsure"), (104, 106, "trad"),
        (120, 128, "trad"), (129, 132, "rec"), (134, 135, "unsure"), (137, 138, "trad"),
        (148, 157, "trad"), (158, 158, "expl"), (165, 165, "trad"), (166, 167, "rec"), (168, 169, "unsure"),
    ],
}


# voice QC patches keyed by NARRATION.md line number (the cached wav is never edited)
VOICE_PATCH = {"ramayana-south-part1": {15: ("trim_start", 1.70), 157: ("trim_end", 0.80), 47: ("replace", "D:/Claude Project/Ascension/ramayana-south-part1/voice/retakes/L47_s22.wav"), 186: ("replace", "D:/Claude Project/Ascension/ramayana-south-part1/voice/retakes/L186_s11.wav")}}   # L15 false start; L157 trailing babble; L186 garbled mid-line -> retake


# ------------------------------------------------------------------ lines + chapters + audio
def lines_with_chapters():
    """[(file_line_no, chapter_key, text)] - one entry per spoken cue."""
    raw = open(os.path.join(PROJ, "NARRATION.md"), encoding="utf8").read().splitlines()
    i = next(k for k, l in enumerate(raw) if l.startswith("## "))
    out, chap = [], None
    for n, l in enumerate(raw[i:], start=i + 1):
        l = l.strip().replace("\u201c", "").replace("\u201d", "").replace('"', "")
        if l.startswith("## "):
            m = re.match(r"(HOOK|WHERE|TEMPLE \d|CLOSING)", l[3:].strip())
            chap = m.group(1) if m else l[3:].strip()
        elif l and not l.startswith("#"):
            out.append((n, chap, l))
    return out


def read_wav(p):
    with wave.open(p) as w:
        n, ch = w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        assert w.getframerate() == SR, p
    return a.reshape(-1, ch).mean(1) if ch > 1 else a


def build_ledger():
    """(cues, audio, total) - same join as ascension_render.build_ledger, but the female manifest/cache."""
    man = json.load(open(os.path.join(MAN_DIR, SLUG + ".json"), encoding="utf8"))
    L = lines_with_chapters()
    assert len(L) == len(man) and all(m["text"] == t for m, (_, _, t) in zip(man, L)), "manifest and NARRATION.md differ - voice must be regenerated"
    cues, parts, t, prev = [], [], 0.0, None
    for i, ((ln, k, text), m) in enumerate(zip(L, man)):
        p = os.path.join(CACHE_DIR, m["hash"] + ".wav")
        if not os.path.exists(p):
            raise SystemExit(f"STOP: line {ln} not voiced yet: {text[:40]}")
        a = read_wav(p)
        pt = VOICE_PATCH.get(SLUG, {}).get(ln)                     # voice QC fixes: ("trim_start", s) / ("trim_end", s) / ("cut", s0, s1)
        if pt:
            if pt[0] == "trim_start":
                a = a[int(pt[1] * SR):]
            elif pt[0] == "trim_end":
                a = a[:len(a) - int(pt[1] * SR)]
            elif pt[0] == "replace":                              # a better retake chosen by the voice QC (voice\retakes\*.wav)
                a = read_wav(pt[1])
            elif pt[0] == "cut":
                a = np.concatenate([a[:int(pt[1] * SR)], a[int(pt[2] * SR):]])
        h = SR // 100
        rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
        idx = np.where(20 * np.log10(rms) > -45)[0]
        s0 = max(0, (idx[0] * h) - int(0.06 * SR)); s1 = min(len(a), (idx[-1] + 1) * h + int(0.10 * SR))
        a = a[s0:s1]
        gap = 0.5 if prev is None else (0.25 if prev == k else 0.75)    # longer breath at a chapter change
        parts.append(np.zeros(int(gap * SR), np.float32)); t += gap
        dur = len(a) / SR
        ws = text.split()
        wt = np.array([len(w) + (4 if re.search(r"[.?!,:]$", w) else 0) for w in ws], float)
        edges = t + np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * dur
        cues.append({"cue": i, "line": ln, "chapter": k, "text": text, "start_s": t, "end_s": t + dur,
                     "words": [{"text": w, "t0": float(edges[j]), "t1": float(edges[j + 1])} for j, w in enumerate(ws)]})
        parts.append(a); t += dur; prev = k
    parts.append(np.zeros(int(1.5 * SR), np.float32)); t += 1.5
    return cues, np.concatenate(parts), t


def write_wav(path, a):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------ images + shot plan
def load_images(keys):
    """{key: path}.  STOPS if any key is missing, or if two keys are the same picture (hash)."""
    out, missing, seen = {}, [], {}
    for k in keys:
        f = os.path.join(PROJ, "Flow", k + ".jpg")
        if not os.path.exists(f):
            f = os.path.join(PROJ, "Flow", "extras", k + ".jpg")          # the four added stills (user-approved extras)
        if not os.path.exists(f):
            missing.append(k); continue
        md = hashlib.md5(open(f, "rb").read()).hexdigest()
        if md in seen:
            raise SystemExit(f"STOP: {k} is the same picture as {seen[md]} (no picture twice)")
        seen[md] = k; out[k] = f
    if missing:
        raise SystemExit(f"STOP: image shortfall - {len(missing)} cue-map stills missing in Flow\\: {', '.join(missing)}. The render waits; never fill with a repeat.")
    return out


def minus(a, b, wins):
    """[(a, b)] minus the insert windows."""
    segs = [(a, b)]
    for w in wins:
        nxt = []
        for x, y in segs:
            if w["t1"] <= x or w["t0"] >= y:
                nxt.append((x, y)); continue
            if w["t0"] > x:
                nxt.append((x, w["t0"]))
            if w["t1"] < y:
                nxt.append((w["t1"], y))
        segs = nxt
    return [(x, y) for x, y in segs if y - x > 0.2]


def load_inserts():
    f = os.path.join(PROJ, "inserts", "plan.json")
    if "--no-inserts" in sys.argv or not os.path.exists(f):
        return []
    return json.load(open(f, encoding="utf8"))


long_holds = []


def plan_shots(cues, total, ins, notes):
    """Hard-cut shots [t0, t1, chapter, key, crop_index] + stats.  Every still once; cut up long holds into crops of the same picture."""
    rows = CUE_MAP[SLUG]
    by_line = {c["line"]: c for c in cues}
    lines_sorted = sorted(by_line)

    def cue_at(line):
        n = next((l for l in lines_sorted if l >= line), None)
        if n is None:
            raise SystemExit(f"STOP: no cue at or after line {line}")
        return by_line[n]

    slots = []
    for r in rows:
        key, lo, hi = r[0], r[1], r[2]
        if key in SPARE:
            continue
        c = cue_at(lo)
        t = c["words"][r[3]]["t0"] if len(r) > 3 else c["start_s"]
        slots.append({"key": key, "start": t, "chapter": c["chapter"], "lo": lo, "hi": hi})
    slots.sort(key=lambda s: s["start"])
    slots[0]["start"] = 0.0
    wins = sorted(ins, key=lambda x: x["t0"])
    # an insert pulls the first still after it forward to (insert end - dissolve); stills that start and finish inside it are dropped (spare)
    for w in wins:
        inside = [s for s in slots if w["t0"] <= s["start"] < w["t1"] and s["start"] > 0]
        later = [s for s in slots if s["start"] >= w["t1"]]
        if inside:
            for s in inside[:-1]:
                s["drop"] = "inside " + w["id"]
            inside[-1]["start"] = w["t1"] - 0.35
        elif later and later[0]["start"] - w["t1"] > 0.05 and later[0]["start"] - w["t1"] < 15.0:
            notes.append(f"{later[0]['key']} pulled forward {later[0]['start'] - w['t1'] + 0.35:.1f}s to {w['id']} end")
            later[0]["start"] = w["t1"] - 0.35
    slots = [s for s in slots if not s.get("drop")]
    slots.sort(key=lambda s: s["start"])
    out = []
    for i, s in enumerate(slots):
        a = s["start"]
        b = slots[i + 1]["start"] if i + 1 < len(slots) else total
        for w in wins:                                   # the picture before an insert is held 0.35 s into it for the dissolve
            if a < w["t0"] < b:
                b = w["t0"] + 0.35
        if s["key"] in SPARE_IF_SHORT:
            vis = sum(y - x for x, y in minus(a, b, wins))
            if vis < SPARE_IF_SHORT[s["key"]]:
                s["drop"] = f"only {vis:.1f}s outside inserts"
                continue
            notes.append(f"{s['key']} UN-SPARED (visible {vis:.1f}s)")
        s["shown"] = (a, b)
        d = b - a
        if sum(y - x for x, y in minus(a, b, wins)) > MAX_HOLD_S:
            long_holds.append((s["key"], round(sum(y - x for x, y in minus(a, b, wins)), 1)))
        n = 1 if d <= SPLIT_OVER_S else min(3, math.ceil(d / SPLIT_OVER_S))
        for j in range(n):
            out.append([a + d * j / n, a + d * (j + 1) / n, s["chapter"], s["key"], j])
    out.sort(key=lambda x: x[0])
    for i in range(len(out) - 1):                       # a shot that ended under an insert is held (hidden) until the next one starts
        if out[i + 1][0] - out[i][1] > 1e-6 and out[i][3] != out[i + 1][3]:
            gap = out[i + 1][0] - out[i][1]
            if gap > 0.4:
                ws = [w["id"] for w in wins if w["t0"] <= out[i][1] + 0.4 and w["t1"] >= out[i + 1][0] - 0.4]
                if not ws:
                    notes.append(f"HOLE {out[i][1]:.1f}-{out[i + 1][0]:.1f}s after {out[i][3]} (no insert) - previous picture held")
    dropped = [s for s in slots if s.get("drop")]
    return out, dropped


def check_pictures(shots, need_keys):
    keys = []
    for s in shots:
        if not keys or keys[-1] != s[3]:
            keys.append(s[3])
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup:
        raise SystemExit(f"STOP: picture used twice (non-contiguous): {dup}")
    if len(set(keys)) != len(keys):
        raise SystemExit("STOP: picture repeated")
    missing = [k for k in need_keys if k not in keys]
    return keys, missing


# ------------------------------------------------------------------ drawing / video
def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


VIG = None
FOCI = [(0.5, 0.5), (0.30, 0.45), (0.70, 0.45)]


def prep_canvas(path):
    import cv2
    from PIL import Image
    global VIG
    cw, ch = 2112, 1188
    im = Image.open(path).convert("RGB")
    sc = max(cw / im.width, ch / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x0, y0 = (im.width - cw) // 2, (im.height - ch) // 2
    a = np.asarray(im.crop((x0, y0, x0 + cw, y0 + ch))).astype(np.float32)
    a = (a - 128) * 1.05 + 128
    if VIG is None:
        yy, xx = np.mgrid[0:ch, 0:cw]
        r = np.sqrt(((xx - cw / 2) / (cw / 2)) ** 2 + ((yy - ch / 2) / (ch / 2)) ** 2)
        VIG = (1 - 0.20 * np.clip(r - 0.35, 0, 1) ** 1.5).astype(np.float32)[:, :, None]
    return np.clip(a * VIG, 0, 255).astype(np.uint8)[:, :, ::-1].copy()


def zoom_frame(can, p, crop, idx):
    """Crop 0 = wide, slow push in/out; crop 1/2 = closer on a different focal point (hard-cut feel)."""
    import cv2
    if crop == 0:
        s0, s1 = (1.0, 1.08) if idx % 2 == 0 else (1.08, 1.0)
    else:
        s0, s1 = (1.30, 1.40) if crop % 2 == 1 else (1.42, 1.32)
    s = s0 + (s1 - s0) * p
    fx, fy = FOCI[crop % 3]
    cx = 1056 + (fx - 0.5) * 2112 * (1 - 1 / s)
    cy = 594 + (fy - 0.5) * 1188 * (1 - 1 / s)
    k = (W / 2112.0) * s
    M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
    return cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_LINEAR)


# ------------------------------------------------------------------ captions + subtitles
def phrases(cues):
    out = []
    for c in cues:
        cur, chars = [], 0
        ws = c["words"]
        for k, w in enumerate(ws):
            cur.append(w); chars += len(w["text"]) + 1
            if k == len(ws) - 1 or chars > 44 or (re.search(r"[.?!…,:]$", w["text"]) and chars > 20):
                out.append({"t0": cur[0]["t0"], "t1": cur[-1]["t1"], "text": " ".join(x["text"] for x in cur)})
                cur, chars = [], 0
    for a, b in zip(out, out[1:]):
        if 0 < b["t0"] - a["t1"] < 0.5:
            a["t1"] = b["t0"]
    return out


def en_phrases(cues, en):
    """English subtitle chunks (<= ~80 chars, split at sentence/clause ends) timed by character share of the cue's spoken span."""
    out = []
    for c in cues:
        txt = en[str(c["line"])].strip()
        parts = [p for p in re.split(r"(?<=[.?!])\s+", txt) if p]
        chunks, cur = [], ""
        for p in parts:
            if cur and len(cur) + len(p) + 1 > 80:
                chunks.append(cur); cur = p
            else:
                cur = (cur + " " + p).strip()
        if cur:
            chunks.append(cur)
        tot = sum(len(x) for x in chunks)
        t = c["start_s"]
        for x in chunks:
            d = (c["end_s"] - c["start_s"]) * len(x) / tot
            out.append({"t0": t, "t1": t + d, "text": x}); t += d
    return out


def wrap2(s, width=42):
    if len(s) <= width:
        return s
    mid = len(s) // 2
    cut = min((m.start() for m in re.finditer(" ", s)), key=lambda i: abs(i - mid))
    return s[:cut] + "\n" + s[cut + 1:]


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(path, phr, wrap=False, splice_at=None):
    sh = (lambda t: t + (BUMPER_S if splice_at is not None and t >= splice_at - 1e-6 else 0.0))
    with open(path, "w", encoding="utf8") as f:
        for i, p in enumerate(phr, 1):
            f.write(f"{i}\n{srt_time(sh(p['t0']))} --> {srt_time(sh(p['t1'] + 0.05))}\n{wrap2(p['text']) if wrap else p['text']}\n\n")


def ass_t(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def bgr(hexc, a="00"):
    r, g, b = hexc[1:3], hexc[3:5], hexc[5:7]
    return f"&H{a}{b}{g}{r}".upper()


def chip_windows(cues, ins):
    """[(t0, t1, kind)] from the NARRATION.md line ranges, minus insert windows."""
    out = []
    for lo, hi, kind in CHIPS[SLUG]:
        cs = [c for c in cues if lo <= c["line"] <= hi]
        if not cs:
            continue
        out += [(x, y, kind) for x, y in minus(cs[0]["start_s"] - 0.1, cs[-1]["end_s"] + 0.2, ins)]
    return out


def write_ass(phr, cues, shots, run_total, ins=()):
    kinds = list(CHIP_TXT)
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,46,&H00FFFFFF,&H00FFFFFF,&HD00C0A0A,&HD00C0A0A,-1,0,0,0,100,100,0,0,3,14,0,2,60,60,52,1",
           "Style: Honest,Noto Sans Tamil,30,&H00FFFFFF,&H00FFFFFF,&HAA0C0A0A,&HAA0C0A0A,-1,0,0,0,100,100,0,0,3,8,0,1,40,40,168,1"]
    for k in kinds:
        c = bgr(CHIP_TXT[k][1], "14")
        hdr.append(f"Style: Chip_{k},Noto Sans Tamil,34,&H00FFFFFF,&H00FFFFFF,{c},{c},-1,0,0,0,100,100,0,0,3,10,0,7,40,40,36,1")
    ev = ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in phr:
        if p["t0"] < run_total:
            ev.append(f"Dialogue: 0,{ass_t(p['t0'] - 0.02)},{ass_t(min(run_total, p['t1'] + 0.05))},Cap,,0,0,0,,{p['text']}")
    # painting caption under every still (not over a graphic); the longer tradition caption on the rows listed in FLOW_PROMPTS
    segs = {}
    for s in shots:
        mm = re.match(r"ram1_(\d+)", s[3])
        n = int(mm.group(1)) if mm else -1
        segs.setdefault(s[3], [s[0], s[1], n])[1] = s[1]
    for key, (a, b, n) in segs.items():
        for x, y in minus(a, min(b, run_total), ins):
            if x < run_total:
                ev.append(f"Dialogue: 0,{ass_t(x)},{ass_t(y)},Honest,,0,0,0,,{HONESTY_TRAD if n in TRAD_ART else HONESTY}")
    for x, y, kind in chip_windows(cues, ins):
        if x < run_total:
            ev.append(f"Dialogue: 1,{ass_t(x)},{ass_t(min(y, run_total))},Chip_{kind},,0,0,0,,{CHIP_TXT[kind][0]}")
    os.makedirs(os.path.join(WORK, "fonts"), exist_ok=True)
    import shutil
    shutil.copy(FONT, os.path.join(WORK, "fonts", "NotoSansTamil-Bold.ttf"))
    open(os.path.join(WORK, "subs.ass"), "w", encoding="utf-8-sig").write(chr(10).join(hdr + ev) + chr(10))


def lufs(p):
    e = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def splice_time(cues, ins):
    """First cue start >= ~120 s that is not inside an insert (bumper goes here; nothing before it)."""
    for c in cues:
        if c["start_s"] >= INTRO_AFTER_S - 5 and not any(w["t0"] - 0.5 <= c["start_s"] < w["t1"] + 0.1 for w in ins):
            return c["start_s"] - 0.1
    return None


# ------------------------------------------------------------------ main
def main():
    cues, audio, total = build_ledger()
    narr = os.path.join(PROJ, "voice", "narration.wav")
    write_wav(narr, audio)
    ins = load_inserts()
    rows = CUE_MAP[SLUG]
    need = [r[0] for r in rows if r[0] not in SPARE]
    imgs = load_images(need)
    notes = []
    shots, dropped = plan_shots(cues, total, ins, notes)
    if long_holds:
        msg = "; ".join(f"{k} {d}s" for k, d in long_holds)
        if PLAN or "--allow-long-hold" in sys.argv:
            notes.append(f"WARNING long holds > {MAX_HOLD_S:.0f}s ({len(long_holds)}): {msg}")
        else:
            raise SystemExit(f"STOP: a still is held longer than {MAX_HOLD_S:.0f}s ({msg}). More pictures are needed for those cues (or pass --allow-long-hold on the user's say-so).")
    keys, missing = check_pictures(shots, [k for k in need if k not in SPARE_IF_SHORT])
    if missing:
        raise SystemExit(f"STOP: cue-map stills not placed: {missing}")
    for s in shots:
        s[3] = s[3]
    # ledger + words
    json.dump([{"cue": c["cue"], "line": c["line"], "chapter": c["chapter"], "text": c["text"], "start_s": round(c["start_s"], 3), "end_s": round(c["end_s"], 3)} for c in cues],
              open(os.path.join(PROJ, "voice", "ledger.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    json.dump({"total_s": round(total, 3), "cues": cues}, open(os.path.join(WORK, "words.json"), "w", encoding="utf8"), ensure_ascii=False)
    sp = None if NO_INTRO else splice_time(cues, ins)
    plan = [{"t0": round(s[0], 2), "t1": round(s[1], 2), "chapter": s[2], "kind": "still", "image": imgs[s[3]], "key": s[3], "crop": s[4]} for s in shots]
    plan += [{"t0": w["t0"], "t1": w["t1"], "kind": "insert", "id": w["id"], "file": w["file"]} for w in ins]
    plan.sort(key=lambda x: (x["t0"], x["kind"] != "still"))
    json.dump({"total_s": round(total, 2), "bumper_at_s": None if sp is None else round(sp, 2), "bumper_s": BUMPER_S, "items": plan},
              open(os.path.join(WORK, "shot_plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    # subtitles (bumper offset applied)
    en_f = os.path.join(ROOT, "tools", f"{SLUG}_en_lines.json")
    write_srt(os.path.join(PROJ, SLUG + ".ta.srt"), phrases(cues), splice_at=sp)
    if os.path.exists(en_f):
        en = json.load(open(en_f, encoding="utf8"))
        miss = [c["line"] for c in cues if str(c["line"]) not in en]
        if miss:
            raise SystemExit(f"STOP: English lines missing for {miss}")
        write_srt(os.path.join(PROJ, SLUG + ".en.srt"), en_phrases(cues, en), wrap=True, splice_at=sp)
    else:
        print("WARNING: no English lines file", en_f)
    # report
    nst = len(set(s[3] for s in shots))
    print(f"{len(cues)} cues, {total:.1f} s ({total / 60:.2f} min), {nst} distinct stills = {len(keys)} image slots, {len(shots)} shots, {len(ins)} inserts", flush=True)
    for n in notes:
        print("  note:", n)
    for s in dropped:
        print("  spare/dropped:", s["key"], s["drop"])
    for k in dict.fromkeys(c["chapter"] for c in cues):
        cs = [c for c in cues if c["chapter"] == k]
        print(f"  {k:10s} {cs[0]['start_s']:6.1f}-{cs[-1]['end_s']:6.1f}s  {cs[-1]['end_s'] - cs[0]['start_s']:5.1f}s  {len(cs)} cues  {len(set(s[3] for s in shots if s[2] == k))} stills", flush=True)
    per = {}
    for s in shots:
        per[s[3]] = per.get(s[3], 0.0) + sum(y - x for x, y in minus(s[0], s[1], ins))
    top = sorted(per.items(), key=lambda kv: -kv[1])[:8]
    print("  longest visible holds:", ", ".join(f"{k[:7]} {v:.0f}s" for k, v in top))
    print("bumper splice at", None if sp is None else f"{sp:.1f}s", flush=True)
    if PLAN:
        return
    import cv2
    phr = phrases(cues)
    run_total = min(total, LIMIT) if LIMIT else total
    write_ass(phr, cues, shots, run_total, ins)
    nfr = int(round(run_total * FPS))
    out = os.path.join(WORK, "video_only.mp4" if not LIMIT else "video_test.mp4")
    tmp = out + ".tmp.mp4"
    pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    si, can, cur_img = -1, None, None
    cur_w, cap, last = None, None, None
    for fi in range(nfr):
        t = fi / FPS
        while si + 1 < len(shots) and t >= shots[si + 1][0] - 1e-6:
            si += 1
        if si < 0:
            si = 0
        if shots[si][3] != cur_img:
            can = prep_canvas(imgs[shots[si][3]]); cur_img = shots[si][3]
        s0, s1, ck, _, crop = shots[si]
        fr = zoom_frame(can, min(1, max(0, (t - s0) / max(0.1, s1 - s0))), crop, si)
        w = next((x for x in ins if x["t0"] <= t < x["t1"]), None)
        if w is not cur_w:
            if cap is not None:
                cap.release()
            cap, last, cur_w = (cv2.VideoCapture(w["file"]) if w else None), None, w
        if w:
            ok, f2 = cap.read()
            if ok:
                last = f2 if f2.shape[1] == W else cv2.resize(f2, (W, H), interpolation=cv2.INTER_AREA)
            if last is not None:
                a = max(0.0, min(1.0, (t - w["t0"]) / 0.35, (w["t1"] - t) / 0.35))
                fr = last if a >= 1 else cv2.addWeighted(fr, 1 - a, last, a, 0)
        if t > run_total - 1.5:
            fr = (fr.astype(np.float32) * max(0, (run_total - t) / 1.5)).astype(np.uint8)
        pipe.stdin.write(fr.tobytes())
        if fi % 900 == 0:
            print(f"frame {fi}/{nfr} ({t:.0f}s of {run_total:.0f}s)", flush=True)
    pipe.stdin.close(); pipe.wait()
    assert pipe.returncode == 0
    os.replace(tmp, out)
    print("video_only done", out, flush=True)
    bed = "music/drone_G.wav"                                   # light music bed only, no SFX
    gain = lufs(narr) - 17.0 - lufs(bed)
    final = os.path.join(PROJ, SLUG + (".mp4" if not LIMIT else "_TEST.mp4"))
    ftmp = final + ".tmp.mp4"
    mix = (f"[1:a]volume={gain:.2f}dB,atrim=0:{run_total:.2f},afade=t=in:st=0:d=3,afade=t=out:st={max(0, run_total - 4):.2f}:d=4[bed];"
           f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[am];")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", narr, "-stream_loop", "-1", "-i", os.path.join(ROOT, bed), "-i", out]
    if sp is not None and sp < run_total - 5:
        cmd += ["-i", os.path.join(ROOT, BUMPER)]
        fc = (mix + f"[am]aresample=48000,aformat=channel_layouts=stereo,asplit[a1][a2];"
              f"[a1]atrim=0:{sp:.3f},asetpts=PTS-STARTPTS[aA];[a2]atrim={sp:.3f},asetpts=PTS-STARTPTS[aC];"
              f"[3:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[aB];"
              f"[2:v]ass=subs.ass:fontsdir=fonts,fps={FPS},split[v1][v2];"
              f"[v1]trim=0:{sp:.3f},setpts=PTS-STARTPTS[vA];[v2]trim={sp:.3f},setpts=PTS-STARTPTS[vC];"
              f"[3:v]scale={W}:{H},fps={FPS},setsar=1,format=yuv420p,setpts=PTS-STARTPTS[vB];"
              f"[vA]format=yuv420p[vA2];[vC]format=yuv420p[vC2];"
              f"[vA2][aA][vB][aB][vC2][aC]concat=n=3:v=1:a=1[v][a]")
        maps = ["-map", "[v]", "-map", "[a]"]
    else:
        fc = mix + f"[2:v]ass=subs.ass:fontsdir=fonts[v];[am]anull[a]"
        maps = ["-map", "[v]", "-map", "[a]"]
    cmd += ["-filter_complex", fc] + maps + ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                                              "-c:a", "aac", "-b:a", "192k", ftmp]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=WORK)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    os.replace(ftmp, final)
    print("FINAL", final, flush=True)


if __name__ == "__main__":
    main()
