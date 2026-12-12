r"""Tirumala Tirupati (Ascension long documentary, slug "tirupati") -- brief builder, VERSION 2 (slot based, 2026-10-18).

    .venv\Scripts\python tools\tirupati_build.py              (needs ffmpeg + ffprobe on PATH: use the mv.cmd PATH)
    .venv\Scripts\python tools\tirupati_build.py --slots 1-3  (partial build for a look test: no brief, no music bed)

THE RULE (user, 2026-10-18): NO PICTURE TWICE.  Every painting, photo and archival clip appears in ONE slot of the film.
There are only 50 pictures for 117 cues, so consecutive narration is merged into PICTURE SLOTS (table SLOTS below):
    slot -> where it starts / ends in the narration -> the one picture shown for it.
A slot boundary is either a cue boundary (n = 0) or, where the 30 s cap on a still makes that impossible, the n-th phrase
break inside a cue (the pause after a comma / full stop; n counts from 1; resolved from the TTS word timings).  No still is
shown longer than 30 s; a clip slot is the clip's natural length (slowed to 0.8x at most, trimmed when shorter, NEVER replayed).

Does, in order (everything is cached, so re-running resumes):
  1. reads the narration from tools/tirupati_script.py (NOT changed here), records every cue (Pallavi, -6 %, cached)
  2. places the channel intro at the first cue boundary at or after 4:00.0 of real audio (no bumper at t=0)
  3. resolves the slot table to frames on the cumulative clock, checks the rules (distinct pictures = slots, <= 30 s, clip fit)
  4. renders each slot ONCE (one continuous Ken Burns move per still, dissolve in from the previous slot; the archival
     "film" frame for a clip), written straight into per-cue pieces with the cue's label chip + the slot's note chip
  5. writes the music bed, briefs/tirupati.json (every cue = a `clip` piece), output/.../_build_info.json (the slot table)

Archival footage: NO year, film-maker or place name anywhere; labelled only "Archival film footage | source not verified".
Painted slots carry the "Illustrative painting" chip. The climber of the cold open is imagined; the opening slot says so.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import tirupati_script as S  # noqa: E402
from pipeline import ledger, tts, visuals  # noqa: E402

SLUG = "tirupati"
OUT = "output/Ascention/tirupati"          # real folder; output/tirupati is a junction to it
REF = "output/tirupati"                    # path used inside the brief
SRC = "D:/Claude Project/Perumal/tirupati-footage"
FLOW, PHOTOS, KEEP = f"{SRC}/flow", f"{SRC}/photos", f"{SRC}/candidates/KEEP"
# 48 s light-trail temple clip + the 5.2 s channel bumper (assets/brand/ascension_temple_intro.mp4); used for Ascension TEMPLE videos only
BUMPER = "assets/brand/ascension_temple_intro.mp4"
INTRO_MIN_S = 240.0                        # the intro never starts before 4:00 of the finished video
MAX_STILL_S = 30.0                         # hard rule: no still longer than this
VOICE, RATE, PITCH = "ta-IN-PallaviNeural", "-6%", "+0Hz"
VOICE_FX = "bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08"
CONFIG = json.load(open("config_doc.json", encoding="utf-8"))
FPS = CONFIG["video"]["fps"]
W, H = CONFIG["video"]["width"], CONFIG["video"]["height"]
WORK = f"work/{SLUG}"

# ---------------------------------------------------------------- the pictures (key -> file); 20 + 21 + 9 = 50
PAINT = {  # Google Flow paintings, 2752x1536 with the sparkle mark bottom-right (cropped away)
    "tp03": "tp03_ramanuja_night", "tp05": "tp05_cosmic_ocean", "tp06": "tp06_varaha", "tp07": "tp07_seven_peaks",
    "tp08": "tp08_yagna", "tp09": "tp09_vaikuntha", "tp10": "tp10_foot", "tp11": "tp11_lakshmi_leaves",
    "tp12": "tp12_descent", "tp13": "tp13_anthill", "tp14": "tp14_vakula", "tp15": "tp15_padmavati",
    "tp16": "tp16_empty_hands", "tp17": "tp17_kubera", "tp18": "tp18_tiruchanur", "tp23": "tp23_tondaiman",
    "tp25": "tp25_tondaiman_war", "tp29": "tp29_dice", "tp30": "tp30_sugarcane", "tp33": "tp33_laddu",
}
CROP = {"default": (0, 0, 2590, 1457),                              # top-left 16:9 window: the sparkle is gone with margin
        "tp18_tiruchanur": (336, 0, 336 + 2071, 1165),              # art ends ~y1184 (flat grey floor under it)
        "tp33_laddu": (354, 0, 354 + 2044, 1150)}
PH = {  # CC photos (credits in PHOTO_CREDITS.md), by unique filename fragment.  NOT used: tp28_Brahmotsavam Onset (film-set photo)
    "night": "Tirumala (4402023998)", "hills_eve": "Tirupathi Hills evening", "hills": "Tirupathi Hills.jpg",
    "pushk_a": "Swamy Pushkarini", "varaha": "Varahaswamy Temple", "pushk_b": "View of Swami Pushkarni",
    "alip1": "footsteps passage along with Tirumala ghat road (May 2019) 1", "alip2": "(May 2019) 2", "alip3": "(May 2019) 3",
    "gali": "Galigopuram", "dwaram": "Maha Dwaram", "entrance": "temple entrance 09062015",
    "anand_a": "Anand nilayam09832", "anand_b": "Anand nilayam4653", "anand_c": "Anand nilayam42",
    "chakkere": "Chakkere", "belathur": "Belathur", "krish": "Bronze statues", "vimana": "flying Garuda",
    "anna": "Annamacharya", "gaja": "Gaja Vahanam",
}
FRAMED = {"dwaram", "chakkere", "belathur", "krish"}                # portrait photos: shown whole over a blurred copy
CLIPS = {  # silent archival film clips (k08 dropped: near-black)
    "k01": "k01_ghat_road_buses", "k02": "k02_ghat_buses_hill_pilgrims_on_road", "k03": "k03_forest_waterfall",
    "k04": "k04_gopuram_namam_decorated", "k05": "k05_hundi_money_handling", "k06": "k06_white_relief_sculptures_a",
    "k07": "k07_white_relief_sculptures_b", "k09": "k09_night_illumination_chakra_gopuram", "k10": "k10_night_lit_mandapam_chariot",
}
NOTE = {
    "night": "Real photo of Tirumala | the climber is imagined (illustration)",
    "chakkere": "Chakkere inscription (a gift to Tirumala) - not on the Tirumala temple wall",
    "belathur": "Belathur inscription (a gift to Tirumala) - not on the Tirumala temple wall",
    "krish": "Bronze statues of Krishnadevaraya and his queens, Tirumala (from a 1930 report)",
}
LIFT = {"k05": "eq=gamma=1.6", "k10": "eq=gamma=1.4", "k09": "eq=gamma=1.25"}   # dark film: lift the shadows, never a black frame
GRAIN = 10
ARCHIVAL_NOTE = "Archival film footage  |  source not verified"       # no year, no film-maker, no place
PAINT_NOTE = "Illustrative painting"

# ---------------------------------------------------------------- THE SLOT TABLE
# (slot, start, end, picture, why).  start/end = (cue index, n): n = 0 the cue's start, n >= 1 the n-th phrase break inside the cue.
# A slot ends where the next begins.  Cue index = the number in the cue id (tp00 = 0).
SLOTS = [
    (1, (0, 0), (2, 0), "night", "OPENING: the strongest picture in the set - Tirumala's lit gopuram and a crowd under a night sky; "
                                 "fits the midnight climber with the repayment letter and the hook"),
    (2, (2, 0), (4, 0), "alip1", "pilgrims on the climbing road: 'he believes it is enough to tell him' / the god in debt"),
    (3, (4, 0), (5, 0), "k05", "cue 4: pilgrims' offerings into the hundi - 'richest temple' (archival)"),
    (4, (5, 0), (7, 3), "hills_eve", "the hill and its gopuram in mist: the three questions are put"),
    (5, (7, 3), (10, 0), "tp05", "cosmic ocean: 'go back to the time this hill was born' + the drowned Earth"),
    (6, (10, 0), (13, 0), "tp06", "Varaha lifts the Earth; he chooses this hill; 'Varaha settled here first'"),
    (7, (13, 0), (14, 0), "tp07", "the hill as Adisesha with seven heads (the one painting of the serpent hill)"),
    (8, (14, 0), (15, 0), "k02", "pilgrims walking the climb: 'devotees feel they walk on the serpent's back' (archival)"),
    (9, (15, 0), (18, 0), "tp08", "the yagna fire, the sages' question, Bhrigu sent (he walks in at the right)"),
    (10, (18, 0), (21, 0), "tp09", "Vaikuntha: Bhrigu strides in, ignored, the kick, Lakshmi on the chest"),
    (11, (21, 0), (23, 0), "tp10", "Vishnu holds the sage's foot (the eye of pride)"),
    (12, (23, 0), (26, 0), "tp11", "Lakshmi leaves Vaikuntha, petals falling  [CHANNEL INTRO FOLLOWS: ends at cue 26]"),
    (13, (26, 0), (27, 0), "tp12", "Vishnu descends through clouds to look for her"),
    (14, (27, 0), (30, 0), "tp13", "Srinivasa arrives; the anthill is his home; the woman who cared for him"),
    (15, (30, 0), (33, 3), "tp14", "Vakula Devi with the milk bowl; she goes to ask for the princess's hand"),
    (16, (33, 3), (36, 0), "tp15", "Padmavati (Alarmel Mangai, the lady on the lotus); the wedding cost"),
    (17, (36, 0), (39, 1), "tp16", "Srinivasa on the hill with empty hands: not a coin; the loan from Kubera"),
    (18, (39, 1), (42, 0), "tp18", "the wedding and Tiruchanur (Padmavati's temple)"),
    (19, (42, 0), (45, 1), "pushk_b", "Swami Pushkarini, the temple tank (Varaha's shrine stands on its bank)"),
    (20, (45, 1), (48, 2), "varaha", "the Adi Varaha Swami temple: first bell, first puja, first honour"),
    (21, (48, 2), (49, 2), "k04", "a gopuram with the Vaishnava mark: 'now toward the sanctum' (archival)"),
    (22, (49, 2), (52, 1), "anand_a", "Ananda Nilayam, the gilded vimana: the darshan lasts moments; jarugandi"),
    (23, (52, 1), (53, 2), "k03", "water running in a hill gorge: 'some say the sound of the sea is heard' (archival)"),
    (24, (53, 2), (56, 1), "gali", "a gopuram through the trees: the Suprabhatam dawn; the hill Venkatam"),
    (25, (56, 1), (59, 2), "alip2", "the road up the hill: Tolkappiyam, Silappadikaram, the Alvars (the hill named, not the temple dated)"),
    (26, (59, 2), (60, 1), "k06", "carved relief panel: 'the temple's walls carry about 640 inscriptions' (archival)"),
    (27, (60, 1), (63, 0), "chakkere", "an inscription (a gift to Tirumala): the Tamil on the walls; Samavai's gift"),
    (28, (63, 0), (64, 2), "belathur", "an inscription (a gift to Tirumala): 'what it proves and what it does not'"),
    (29, (64, 2), (68, 0), "tp23", "King Tondaiman dreams (the dream, then 'remember this name')"),
    (30, (68, 0), (69, 0), "k07", "carved figures face to face: who stands in the sanctum? (archival)"),
    (31, (69, 0), (72, 1), "tp03", "Ramanuja at the closed door; the conch and discus laid ready; the long wait"),
    (32, (72, 1), (73, 1), "k09", "night lights on a gopuram: the closed door, one night (archival)"),
    (33, (73, 1), (76, 1), "anand_b", "the golden vimana in warm light: the door opens at dawn"),
    (34, (76, 1), (79, 1), "tp25", "the god gives his conch and discus to King Tondaiman at war"),
    (35, (79, 1), (81, 4), "vimana", "the gateway gopuram: 'I found no independent record of this night'"),
    (36, (81, 4), (84, 2), "krish", "bronze statues of Krishnadevaraya and his queens: the gilding of the vimana"),
    (37, (84, 2), (86, 0), "pushk_a", "the golden mandapam standing in the tank: Tirumamani Mandapam and the tank renovated"),
    (38, (86, 0), (88, 2), "tp33", "the prasadam kitchen: the laddu"),
    (39, (88, 2), (91, 2), "anna", "the Annamacharya statue: the songs, the copper plates"),
    (40, (91, 2), (92, 3), "k10", "the empty chariot of the Brahmotsavam (archival)"),
    (41, (92, 3), (95, 0), "gaja", "the Brahmotsavam procession, Gaja Vahanam, at night"),
    (42, (95, 0), (97, 3), "tp29", "Hathiram Bhavaji plays dice with the god; the ornament left behind"),
    (43, (97, 3), (100, 2), "tp30", "the jail, the heap of sugarcane, the elephant"),
    (44, (100, 2), (103, 3), "tp17", "Kubera: 'now the first question - the loan from Kubera' (his second and stronger moment)"),
    (45, (103, 3), (105, 0), "k01", "a long road to the horizon: 'the Kali age has not ended' (archival)"),
    (46, (105, 0), (107, 0), "alip3", "the road the pilgrims walk: what you give is not a repayment"),
    (47, (107, 0), (109, 0), "hills", "the seven-peak ridge at first light: 'the story's true message is a promise'"),
    (48, (109, 0), (111, 4), "entrance", "the temple entrance: you need no problem to come"),
    (49, (111, 4), (114, 0), "dwaram", "the Maha Dwaram gateway: the official site, the man reaches the top"),
    (50, (114, 0), (117, 0), "anand_c", "the golden vimana in the evening glow: 'the hill that joins the two'"),
]


def log(*a):
    print(*a, flush=True)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(cmd[:6])} ... failed\n{r.stderr[-2500:]}")
    return r


def probe(path, entry="format=duration"):
    return float(run(["ffprobe", "-v", "error", "-show_entries", entry, "-of", "csv=p=0", path]).stdout.strip().split("\n")[0]
                 .split(",")[0])


def nb_frames(path):
    return int(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                    "stream=nb_read_frames", "-of", "csv=p=0", path]).stdout.strip().split("\n")[0].split(",")[0])


def sha1_file(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def find_photo(key):
    hits = [f for f in sorted(os.listdir(PHOTOS)) if PH[key] in f]
    assert len(hits) == 1, (key, hits)
    return f"{PHOTOS}/{hits[0]}"


def source_file(pic):
    if pic in PAINT:
        return f"{FLOW}/{PAINT[pic]}.jpg"
    if pic in PH:
        return find_photo(pic)
    if pic in CLIPS:
        return f"{KEEP}/{CLIPS[pic]}.mp4"
    raise KeyError(pic)


def pic_kind(pic):
    return "painting" if pic in PAINT else "photo" if pic in PH else "clip"


# ---------------------------------------------------------------- still art
def paint_art(key):
    stem = PAINT[key]
    dst, src = f"{OUT}/art/{stem}.jpg", f"{FLOW}/{stem}.jpg"
    os.makedirs(f"{OUT}/art", exist_ok=True)
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        Image.open(src).convert("RGB").crop(CROP.get(stem, CROP["default"])).save(dst, quality=95)
    return f"{OUT}/art/{stem}.jpg"


def photo_art(key):
    dst, src = f"{OUT}/art/ph_{key}.jpg", find_photo(key)
    os.makedirs(f"{OUT}/art", exist_ok=True)
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        return dst
    im = Image.open(src).convert("RGB")
    if key == "gaja":      # keep the lit gopuram and the umbrella, drop the bottom third (the crowd)
        im = im.crop((0, 0, im.width, int(im.width * 9 / 16)))
    if key in FRAMED:
        cw, ch = 2592, 1458
        s = max(cw / im.width, ch / im.height)
        back = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        back = back.crop(((back.width - cw) // 2, (back.height - ch) // 2, (back.width - cw) // 2 + cw, (back.height - ch) // 2 + ch))
        back = back.filter(ImageFilter.GaussianBlur(40))
        back = Image.blend(back, Image.new("RGB", back.size, (0, 0, 0)), 0.5)
        f = min((ch * 0.94) / im.height, (cw * 0.9) / im.width)
        fg = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
        back.paste(fg, ((cw - fg.width) // 2, (ch - fg.height) // 2))
        im = back
    elif im.width > 3000:
        im = im.resize((3000, round(im.height * 3000 / im.width)), Image.LANCZOS)
    im.save(dst, quality=93)
    return dst


# ---------------------------------------------------------------- overlays (chips)
def chip_overlay(tag, note, archival=False):
    """PNG path of a full-frame RGBA layer: the cue's label chip (top-left), the slot's note chip under it, and for archival
    slots NOTHING extra here (the archival note is part of the clip frame itself)."""
    key = hashlib.sha1(json.dumps([tag, note], ensure_ascii=False).encode("utf-8")).hexdigest()[:14]
    png = f"{WORK}/overlays/{key}.png"
    if not os.path.exists(png):
        os.makedirs(os.path.dirname(png), exist_ok=True)
        visuals.make_overlay(png, CONFIG, [], None, tag, note=note)
    return png


# ---------------------------------------------------------------- slot rendering
def open_part(path, n):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-frames:v", str(n), "-c:v", "libx264", "-preset", "fast", "-crf", "14",
                             "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)


def still_frame(canvas_png, motion, nframes, i):
    """Frame i of a still slot's move, graded, no overlay / dissolve (the previous slot's last frame for a dissolve)."""
    import cv2
    import numpy as np
    look = CONFIG["render"].get("look") or {}
    grade = visuals._grade_fn(W, H, look) if look else None
    can = cv2.imread(canvas_png, cv2.IMREAD_COLOR)
    ch, cw = can.shape[:2]
    base = cw / visuals.CANVAS_SCALE
    span = min(CONFIG["render"].get("zoom_max", 0.10), CONFIG["render"].get("zoom_rate", 0.02) * nframes / FPS)
    t = i / max(1, nframes - 1)
    t = t * t * (3 - 2 * t)
    z = 1.0 + span * (1 - t) if motion == "zoom_out" else 1.0 + span * t
    k = W / (base / z)
    m = np.float32([[k, 0, W / 2 - k * cw / 2], [0, k, H / 2 - k * ch / 2]])
    fr = cv2.warpAffine(can, m, (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    return grade(fr) if grade is not None else fr


def render_still_slot(canvas_png, motion, nframes, parts, prev):
    """One continuous Ken Burns move over the whole slot (same engine, grade, dissolve as pipeline.visuals._render_smooth),
    cut into per-cue parts as it is drawn.  parts = [(frames, overlay_png|None, out_mp4)].  Returns the last frame."""
    import cv2
    import numpy as np
    look = CONFIG["render"].get("look") or {}
    grade = visuals._grade_fn(W, H, look) if look else None
    fade_n = int(round(look.get("dissolve_s", 0) * FPS)) if (look and prev is not None) else 0
    can = cv2.imread(canvas_png, cv2.IMREAD_COLOR)
    ch, cw = can.shape[:2]
    base = cw / visuals.CANVAS_SCALE
    span = min(CONFIG["render"].get("zoom_max", 0.10), CONFIG["render"].get("zoom_rate", 0.02) * nframes / FPS)
    assert sum(p[0] for p in parts) == nframes
    pi, left = 0, parts[0][0]
    proc = open_part(parts[0][2], parts[0][0])
    ov = None

    def load_ov(png):
        if not png:
            return None
        o = cv2.imread(png, cv2.IMREAD_UNCHANGED).astype(np.float32)
        return o[:, :, :3], o[:, :, 3:4] / 255.0
    ov = load_ov(parts[0][1])
    fr = None
    for i in range(nframes):
        t = i / max(1, nframes - 1)
        t = t * t * (3 - 2 * t)
        z = 1.0 if motion == "still" else (1.0 + span * (1 - t) if motion == "zoom_out" else 1.0 + span * t)
        k = W / (base / z)
        m = np.float32([[k, 0, W / 2 - k * cw / 2], [0, k, H / 2 - k * ch / 2]])
        fr = cv2.warpAffine(can, m, (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
        if grade is not None:
            fr = grade(fr)
        if prev is not None and i < fade_n:
            a = (i + 1) / (fade_n + 1)
            a = a * a * (3 - 2 * a)
            fr = cv2.addWeighted(fr, a, prev, 1 - a, 0)
        out = fr
        if ov is not None:
            out = (fr.astype(np.float32) * (1 - ov[1]) + ov[0] * ov[1]).astype(np.uint8)
        proc.stdin.write(out.tobytes())
        left -= 1
        if left == 0:
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(f"ffmpeg failed for {parts[pi][2]}")
            pi += 1
            if pi < len(parts):
                left = parts[pi][0]
                proc = open_part(parts[pi][2], parts[pi][0])
                ov = load_ov(parts[pi][1])
    return fr


def render_clip_slot(clip_key, nframes, parts, sid):
    """The archival clip, played ONCE at its natural speed (slowed to 0.8x at most, trimmed when the slot is shorter, never
    replayed): framed at ~62 % width over a darkened blurred warm copy of itself, grain, vignette, the archival note above,
    0.3 s fades.  Sliced per cue with the cue's label chip.  Returns (speed, clip seconds, last frame)."""
    import cv2
    src = f"{KEEP}/{CLIPS[clip_key]}.mp4"
    cdur = probe(src)
    slot_s = nframes / FPS
    speed = min(1.0, max(0.8, cdur / slot_s))
    if slot_s > cdur / speed + 0.6:
        raise RuntimeError(f"slot {sid}: {slot_s:.2f}s needs more than clip {clip_key} ({cdur:.2f}s at {speed:.2f}x) - "
                           "a clip is never replayed or frozen for long")
    # archival note chip (centred, top), drawn once into a full-frame layer
    note_png = f"{WORK}/overlays/archival_note.png"
    os.makedirs(os.path.dirname(note_png), exist_ok=True)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = visuals._latin(CONFIG, 27)
    bb = d.textbbox((0, 0), ARCHIVAL_NOTE, font=f)
    x, y = (W - bb[2]) // 2, 20
    d.rounded_rectangle([x - 16, y - 4, x + bb[2] + 16, y + bb[3] + 12], radius=8, fill=(0, 0, 0, 150), outline=(212, 175, 55, 220), width=1)
    d.text((x, y), ARCHIVAL_NOTE, font=f, fill=(245, 235, 215, 255))
    layer.save(note_png)
    fo = max(0.0, (nframes - 9) / FPS)
    g = (f"[0:v]setpts=PTS/{speed:.4f},fps={FPS},tpad=stop_mode=clone:stop_duration=2,trim=end_frame={nframes},"
         f"setpts=PTS-STARTPTS,{LIFT.get(clip_key, 'null')},format=yuv420p,split=2[a][b];"
         f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=30,eq=brightness=-0.30:contrast=0.9[bg];"
         f"[b]scale=1200:-2:flags=lanczos,eq=contrast=1.06,pad=iw+10:ih+10:5:5:color=0x3a2d1c[fg];"
         f"[bg][fg]overlay=(W-w)/2:84[c];"
         f"[c]colorchannelmixer=rr=1:gg=0.94:bb=0.80,noise=alls={GRAIN}:allf=t,vignette=angle=0.55[d];"
         f"[d][1:v]overlay=0:0[e];[e]fade=t=in:st=0:d=0.3,fade=t=out:st={fo:.3f}:d=0.3,format=yuv420p[o]")
    master = f"{WORK}/slots/s{sid:02d}_master.mp4"
    os.makedirs(os.path.dirname(master), exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-loop", "1", "-framerate", str(FPS), "-i", note_png, "-filter_complex", g,
         "-map", "[o]", "-frames:v", str(nframes), "-r", str(FPS), "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "12",
         "-pix_fmt", "yuv420p", master])
    a = 0
    for n, png, out in parts:
        flt = f"[0:v]trim=start_frame={a}:end_frame={a + n},setpts=PTS-STARTPTS[v]"
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", master]
        if png:
            cmd += ["-loop", "1", "-framerate", str(FPS), "-i", png]
            flt += ";[v][1:v]overlay=0:0:shortest=1,format=yuv420p[o]"
        else:
            flt += ";[v]format=yuv420p[o]"
        run(cmd + ["-filter_complex", flt, "-map", "[o]", "-frames:v", str(n), "-r", str(FPS), "-an", "-c:v", "libx264",
                   "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", out])
        a += n
    cap = cv2.VideoCapture(master)
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, nframes - 1))
    ok, last = cap.read()
    cap.release()
    return speed, cdur, (last if ok else None)


# ---------------------------------------------------------------- main
def main():
    only = None
    if "--slots" in sys.argv:
        a, b = sys.argv[sys.argv.index("--slots") + 1].split("-")
        only = (int(a), int(b))
    cues = [c for c in S.cues() if not c.get("intro")]
    N = len(cues)
    marker_after = None
    k = -1
    for item in S.SCRIPT:       # the script's own INTRO marker: after which cue?
        if item[0] == S.INTRO:
            marker_after = k
        elif item[0] != S.H:
            k += 1
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)

    # 1: record every cue (cached), pad exactly like pipeline.render does so the durations are the render's own
    L = ledger.Ledger(f"{WORK}/tts_index.json")
    style = CONFIG["tts"].get("style")
    audio = []
    for i, c in enumerate(cues):
        r = tts.synth_cue(c["id"], c["text"], VOICE, RATE, PITCH, f"{WORK}/tts", L, style)
        c["pause_after"] = 1.0 if (i + 1 < N and cues[i + 1]["chapter"] != c["chapter"]) else 0.25
        if i == N - 1:
            c["pause_after"] = 2.5
        pad = c["pause_after"]
        padded = r["path"][:-4] + f".pad{int(pad * 1000)}.mp3"
        if not os.path.exists(padded) or os.path.getmtime(padded) < os.path.getmtime(r["path"]):
            run(["ffmpeg", "-y", "-i", r["path"], "-af", f"apad=pad_dur={pad}", "-b:a", "96k", padded])
        want = probe(r["path"]) + pad
        if abs(probe(padded) - want) > 0.06:
            run(["ffmpeg", "-y", "-i", r["path"], "-af", f"apad=pad_dur={pad}", "-b:a", "96k", padded])
        r = {**r, "path": padded, "duration_s": probe(padded)}
        audio.append(r)
        if i % 30 == 0:
            log("recorded", i, "/", N)
    starts, ends, t = [], [], 0.0
    for a in audio:
        starts.append(t)
        t += a["duration_s"]
        ends.append(t)
    total_s = ends[-1]
    cfr = [(round(starts[i] * FPS), round(ends[i] * FPS)) for i in range(N)]      # cumulative-clock frame range per cue
    F_total = cfr[-1][1]

    # 2: intro: first cue boundary at or after 4:00.0 of real audio
    intro_i = next(i for i, e in enumerate(ends) if e >= INTRO_MIN_S)
    intro_dur = probe(BUMPER)
    log(f"script marker after {cues[marker_after]['id']} at {ends[marker_after]:.2f}s; intro after {cues[intro_i]['id']} "
        f"at {ends[intro_i]:.2f}s (first cue boundary >= {INTRO_MIN_S}s)")

    # phrase breaks inside each cue (the pause after a comma / full stop), from the TTS word timings
    def break_time(ci, n):
        if n == 0:
            return starts[ci]
        toks = cues[ci]["text"].split()
        ws = audio[ci]["words"]
        assert len(toks) == len(ws), (ci, len(toks), len(ws))
        idx = [k for k in range(1, len(ws)) if toks[k - 1][-1] in ",;:.?!"]
        return starts[ci] + max(0.3, ws[idx[n - 1]]["offset_s"] - 0.12)

    def pos_frame(p):
        ci, n = p
        return F_total if ci >= N else round(break_time(ci, n) * FPS)

    # 3: resolve + check the table
    rows = []
    for sid, a, b, pic, why in SLOTS:
        f0, f1 = pos_frame(a), pos_frame(b)
        rows.append({"slot": sid, "start": a, "end": b, "f0": f0, "f1": f1, "pic": pic, "kind": pic_kind(pic), "why": why})
    assert rows[0]["f0"] == 0 and rows[-1]["f1"] == F_total
    for r1, r2 in zip(rows, rows[1:]):
        assert r1["f1"] == r2["f0"], (r1["slot"], r2["slot"])
    for r in rows:
        r["src"] = source_file(r["pic"])
        r["sha1"] = sha1_file(r["src"])
        r["s"], r["dur_s"] = r["f0"] / FPS, (r["f1"] - r["f0"]) / FPS
        if r["kind"] != "clip" and r["dur_s"] > MAX_STILL_S:
            raise SystemExit(f"slot {r['slot']} ({r['pic']}) is {r['dur_s']:.2f}s: a still may never exceed {MAX_STILL_S}s")
    assert len({r["pic"] for r in rows}) == len(rows) and len({r["sha1"] for r in rows}) == len(rows)
    # the intro must fall on a slot boundary (a picture never straddles the channel intro)
    assert any(r["f0"] == cfr[intro_i][1] for r in rows), "a slot straddles the channel intro"
    log(f"{len(rows)} slots, {len({r['sha1'] for r in rows})} distinct pictures; longest slot {max(r['dur_s'] for r in rows):.2f}s")

    if "--table" in sys.argv:
        tot_clip = 0.0
        for r in rows:
            e = r["end"]
            ce = f"{cues[e[0]]['id']}+{e[1]}" if e[0] < N else "end"
            tot_clip += r["dur_s"] if r["kind"] == "clip" else 0
            print(f"{r['slot']:2d} {cues[r['start'][0]]['id']}+{r['start'][1]} -> {ce:8s} {int(r['s']//60)}:{r['s']%60:05.2f} "
                  f"{r['dur_s']:5.1f}s {r['kind']:8s} {os.path.basename(r['src'])[:60]}")
        print("clip seconds", round(tot_clip, 1))
        return

    # 4: render slots (a worker may take a range of slots: --slots 9-21; the others are filled in by their own workers)
    pieces = f"{OUT}/slots/pieces"
    os.makedirs(pieces, exist_ok=True)
    parts_dir = f"{WORK}/parts"
    os.makedirs(parts_dir, exist_ok=True)
    os.makedirs(f"{WORK}/slots", exist_ok=True)
    for r in rows:
        r["parts"] = []
        for ci in range(N):
            a, b = max(r["f0"], cfr[ci][0]), min(r["f1"], cfr[ci][1])
            if b > a:
                r["parts"].append((ci, b - a))
        r["after_intro"] = (r["f0"] == cfr[intro_i][1])
    flip = 0
    for r in rows:      # the move of every still is fixed by its place in the table (alternate in / out), whoever draws it
        if r["kind"] != "clip":
            r["motion"] = "zoom_in" if flip % 2 == 0 else "zoom_out"
            flip += 1

    def prev_frame_for(idx):
        """What the slot dissolves in from: the previous still's last frame, black after a clip (it fades out), nothing at the
        start of the film and after the channel intro."""
        import numpy as np
        r = rows[idx]
        if idx == 0 or r["after_intro"]:
            return None
        p = rows[idx - 1]
        if p["kind"] == "clip":
            return np.zeros((H, W, 3), np.uint8)
        art = paint_art(p["pic"]) if p["kind"] == "painting" else photo_art(p["pic"])
        canvas = f"{WORK}/slots/prev_s{p['slot']:02d}.canvas.png"
        visuals.make_image_canvas(art, canvas, CONFIG, bias_y=0.35, darken=0.0)
        return still_frame(canvas, p["motion"], p["f1"] - p["f0"], p["f1"] - p["f0"] - 1)

    if "--prep" in sys.argv:        # art crops + chip overlays for every slot, so parallel workers never race on them
        for r in rows:
            if r["kind"] != "clip":
                (paint_art if r["kind"] == "painting" else photo_art)(r["pic"])
            note = None if r["kind"] == "clip" else (NOTE.get(r["pic"]) or (PAINT_NOTE if r["kind"] == "painting" else None))
            for ci, n in r["parts"]:
                if cues[ci].get("tag") or note:
                    chip_overlay(cues[ci].get("tag"), note)
        log("prep done")
        return

    for idx, r in enumerate(rows):
        in_scope = only is None or only[0] <= r["slot"] <= only[1]
        n_total = r["f1"] - r["f0"]
        note = None if r["kind"] == "clip" else (NOTE.get(r["pic"]) or (PAINT_NOTE if r["kind"] == "painting" else None))
        parts = []
        for ci, n in r["parts"]:
            tag = cues[ci].get("tag")
            png = chip_overlay(tag, note) if (tag or note) else None
            parts.append((n, png, f"{parts_dir}/s{r['slot']:02d}_{cues[ci]['id']}.mp4"))
        r["_parts"] = parts
        key = hashlib.sha1(json.dumps([r["sha1"], r["f0"], r["f1"], [(p[0], p[1]) for p in parts], r.get("motion"), r["after_intro"],
                                       CONFIG["render"], LIFT.get(r["pic"]), GRAIN, rows[idx - 1]["pic"] if idx else None],
                                      ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        keyf = f"{WORK}/slots/s{r['slot']:02d}.key"
        done = os.path.exists(keyf) and open(keyf).read() == key and all(os.path.exists(q[2]) for q in parts)
        if r["kind"] == "clip":
            r["speed"] = round(min(1.0, max(0.8, probe(f"{KEEP}/{CLIPS[r['pic']]}.mp4") / (n_total / FPS))), 3)
            r["clip_s"] = round(probe(f"{KEEP}/{CLIPS[r['pic']]}.mp4"), 2)
        if not in_scope:
            continue
        if done:
            log(f"slot {r['slot']:2d} cached")
            continue
        log(f"slot {r['slot']:2d} {r['pic']:10s} {r['dur_s']:5.1f}s ({n_total} frames, {len(parts)} cue part(s))")
        if r["kind"] == "clip":
            render_clip_slot(r["pic"], n_total, parts, r["slot"])
        else:
            art = paint_art(r["pic"]) if r["kind"] == "painting" else photo_art(r["pic"])
            canvas = f"{WORK}/slots/s{r['slot']:02d}.canvas.png"
            visuals.make_image_canvas(art, canvas, CONFIG, bias_y=0.35, darken=0.0)
            render_still_slot(canvas, r["motion"], n_total, parts, prev_frame_for(idx))
        open(keyf, "w").write(key)

    if only is not None:
        log("slot range done (pieces, brief and music bed are made by a run without --slots, after every range is done)")
        return

    # per-cue pieces (parts of one cue, in slot order, joined without re-encoding)
    cue_parts = {ci: [] for ci in range(N)}
    for r in rows:
        if "_parts" not in r:
            continue
        for (ci, n), p in zip(r["parts"], r["_parts"]):
            cue_parts[ci].append(p[2])
    for ci in range(N):
        if not cue_parts[ci]:
            continue
        out = f"{pieces}/{cues[ci]['id']}.mp4"
        want = cfr[ci][1] - cfr[ci][0]
        if len(cue_parts[ci]) == 1:
            shutil.copyfile(cue_parts[ci][0], out)
        else:
            lst = f"{WORK}/parts/{cues[ci]['id']}.txt"
            open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(p)}'\n" for p in cue_parts[ci]))
            run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
        got = nb_frames(out)
        if got != want:
            raise RuntimeError(f"{cues[ci]['id']}: piece has {got} frames, the cumulative clock wants {want}")
    # 5: music bed = narration + intro (+1 s), the same recipe as tools/music_bed.py
    from female_voice_samples import DRONE, write_wav  # noqa: E402
    from story_audio import melody  # noqa: E402
    total = total_s + intro_dur + 1.0
    bed = f"music/{SLUG}_bed.wav"
    write_wav(f"{WORK}/bed_mel.wav", melody(total))
    filt = (f"[0:a]aloop=loop=-1:size=2646000,atrim=0:{total:.2f},volume=0.55[drone];"
            f"[1:a]volume=0.9,aecho=0.8:0.7:60|120:0.25|0.15[mel];"
            f"[drone][mel]amix=inputs=2:normalize=0,afade=t=in:d=1.5,afade=t=out:st={total - 4:.2f}:d=3.5,volume=0.32[o]")
    run(["ffmpeg", "-v", "error", "-y", "-i", DRONE, "-i", f"{WORK}/bed_mel.wav", "-filter_complex", filt,
         "-map", "[o]", "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", bed])

    out_cues = []
    for ci, c in enumerate(cues):
        piece = f"{pieces}/{c['id']}.mp4"
        tick = sha1_file(piece)[:10]
        cue = {"id": c["id"], "text": c["text"], "en": c["en"], "pause_after": c["pause_after"],
               "visual": {"kind": "clip", "src": f"{REF}/slots/pieces/{c['id']}.mp4", "darken": 0.0, "v": tick}}
        if c.get("tag"):
            cue["tag"] = c["tag"]
        out_cues.append(cue)
    brief = {
        "slug": SLUG, "config": "config_doc.json", "voice": VOICE, "rate": RATE, "pitch": PITCH,
        "title": "கடனில் இருக்கும் கடவுள்? திருமலை திருப்பதி வேங்கடேஸ்வரர் | Tirumala Tirupati Venkateswara (working title)",
        "description": "", "start_bumper": False,
        "mid_intro": {"after_cue": cues[intro_i]["id"], "src": BUMPER},
        "music": bed, "music_duck": True, "voice_fx": VOICE_FX,
        "music_credit": "Original music: tanpura drone and a Mohanam melody, made for this channel.",
        "source": "Tirumala Tirupati Devasthanams, Tirupati Devasthanam Epigraphical Report, Tolkappiyam preface, Silappadikaram, "
                  "Alwar hymns and Vaishnava temple tradition as researched in output/Ascention/tirupati/01_TOPIC_RESEARCH.md. "
                  "Puranic and temple-tradition parts are labelled.",
        "tags": ["Tirumala", "Tirupati", "Venkateswara", "Tirupati Balaji", "ascension the sacred journey"],
        "thumbnail": {"image": f"{REF}/art/tp17_kubera.jpg", "text": "கடனில் இருக்கும் கடவுள்?!"},
        "cues": out_cues,
    }
    os.makedirs("briefs", exist_ok=True)
    json.dump(brief, open("briefs/tirupati.json.new", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace("briefs/tirupati.json.new", "briefs/tirupati.json")

    slot_info = [{"slot": r["slot"], "pic": r["pic"], "kind": r["kind"], "file": os.path.basename(r["src"]), "sha1": r["sha1"],
                  "start_cue": f"{cues[r['start'][0]]['id']}+{r['start'][1]}", "end_cue": (f"{cues[r['end'][0]]['id']}+{r['end'][1]}" if r["end"][0] < N else "end"),
                  "start_s": round(r["s"], 2), "dur_s": round(r["dur_s"], 2), "speed": r.get("speed"), "clip_s": r.get("clip_s"),
                  "motion": r.get("motion"), "why": r["why"]} for r in rows]
    meta = {"intro_after_cue": cues[intro_i]["id"], "intro_start_s": ends[intro_i], "intro_end_s": ends[intro_i] + intro_dur,
            "script_marker_after": cues[marker_after]["id"], "script_marker_s": ends[marker_after],
            "narration_s": total_s, "total_s": total_s + intro_dur, "slots": slot_info}
    json.dump(meta, open(f"{OUT}/_build_info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(f"narration {total_s / 60:.2f} min, with intro {(total_s + intro_dur) / 60:.2f} min; {len(rows)} slots; brief written")


if __name__ == "__main__":
    main()
