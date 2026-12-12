r"""Sabarimala 9 secrets: final long video.
map shots (long_map/out) + Commons footage (footage/prep, footage/video) with slow zoom + Omni female narration
+ quiet spiritual pad + burned Tamil captions + 5.2 s channel bumper after the map section (before secret 1).
Writes final_long/sabarimala-routes-long.mp4, .ta.srt, .en.srt (English per tag from LONG_EN.md), work/shot_plan.json.

    .venv\Scripts\python tools\sabari_long_final.py --plan     print the shot plan + pool check only
    .venv\Scripts\python tools\sabari_long_final.py            render (resumable: finished segments are kept)
Rules: every photo/clip used once; a hold longer than MAXHOLD becomes 2 crops of the same photo; stops on a shortfall.
"""
import glob
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.stdout.reconfigure(encoding="utf-8")
FF = glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))
os.environ["PATH"] = os.pathsep.join(FF) + os.pathsep + os.environ["PATH"]
from PIL import Image, ImageFilter

P = r"D:\Claude Project\Ayyappan\sabarimala-routes"
SLUG = "sabarimala-routes-long"
OUT = os.path.join(P, "final_long")
WORK = os.path.join(P, "work_long")
SEG = os.path.join(WORK, "seg")
LED = os.path.join(P, "voice", "long", "timing_ledger.json")
CUEMAP = os.path.join(P, "voice", "long", "cue_map.json")
VOICE = os.path.join(P, "voice", "long", "narration.wav")
MAPS = os.path.join(P, "long_map", "out")
PHOTO = os.path.join(P, "footage", "prep")
VID = os.path.join(P, "footage", "video")
MUSIC = os.path.join(ROOT, "music", "spiritual_pad.mp3")
BUMPER = os.path.join(ROOT, "assets", "brand", "ascension_bumper.mp4")
W, H, FPS = 1920, 1080, 30
HOLD, MAXHOLD = 4.0, 8.5
PLAN = "--plan" in sys.argv

# per tag: ordered pool. "v:" = video clip (footage/video/<name>.webm, start offset), others = footage/prep/<name>.jpg
POOLS = {
    "V01": ["S0_crowd-sannidhanam-makarajyothi", "S6_pampa-snanaghat-1", "S0_pilgrims-walking", "S0_pampa-pathway"],
    "V02": ["v:B_forest-mist-aerial:1", "S0_old-tree-pilgrim-path", "S0_pilgrims-forest-path"],
    "V03": ["S1_vavar-mosque-petta", "S2_azhuthayar-peerumedu-bridge", "S4_travancore-map-1924", "S10_sreekovil", "S10_18-steps"],
    "V10": ["S1_vavar-masjid", "S1_vavar-darga", "S1_petta-sastha-temple"],
    "V11": ["S1_vavar-mosque-3", "S1_vavar-palli", "S1_vavar-mosque-pd", "S1_erumely-temple", "S1_petta-sastha-temple-2"],
    "V13": ["S2_stream-bed-trek-periyar", "S2_kalaketti-temple-traditional-path", "v:S2_forest-stream-wayanad:3", "S2_azhuthayar-old-bridge-1904",
            "S2_azhuthayar-peerumedu-bridge#2", "S2_forest-stream-adukkam", "S2_stream-achankovil", "S2_stream-wayanad"],
    "V15": ["S3_rainforest-trail", "S3_thekkady-forest-trek", "S3_dense-forest-around-sabarimala"],
    "V17": ["S4_travancore-map-1936", "S4_travancore-plate-1893", "S4_travancore-transport-map-1936", "S4_travancore-state-1940", "S4_travancore-durbar", "S4_travancore-map"],
    "V18": ["S0_pilgrims-tamilwiki-9", "S3_inside-periyar-forest", "S0_pilgrims-tamilwiki-11", "S3_periyar-reserve", "S3_forest-pampa", "S3_stone-tree-sabarimala",
            "S3_periyar-reserve-2"],
    "V19": ["S5_sabarigiri-plaque", "S5_sabarigiri-penstock", "S5_kakki-dam", "S5_kakki-reservoir", "S5_pamba-dam", "S5_moozhiyar-dam", "S5_sabarigiri-penstock-2",
            "S5_anathode-dam"],
    "V20": ["S5_kerala-ghat-road-hairpin", "S5_ksrtc-ghat-road", "S5_misty-kakki", "S5_moozhiyar-reservoir", "S5_kochupamba-weir"],
    "V21": ["S6_pamba-near-sabarimala", "S6_pampa-snanaghat-2", "B_chuttuvilakku", "v:B_diyas:2", "S6_pamba-vadasserikkara", "S7_pathway-appachimedu", "S7_appachimedu",
            "S7_pampa-from-appachimedu", "S7_sabaripeedam-1", "S7_sabaripeedam-2", "S7_sabaripeedam-3", "S6_pampa-river-kozhencherry"],
    "V24": ["S8_gavi-misty-grassland", "S8_mist-covered-hills", "B_hills-mist"],
    "V25": ["S8_panchalimedu-grassland", "B_oil-lamp", "B_nilavilakku"],
    "V26": ["S8_sathram-hills-viewpoint", "S8_vandiperiyar-tea", "S8_idukki-grassland-0887", "S8_vagamon-hills", "S8_gavi-grassland"],
    "V27": ["S9_pandalam-palace", "S9_thiruvabharanam-aranmula"],
    "V29": ["S10_18-steps-2", "S10_sannidhanam-cc0", "S10_sannidhanam", "S10_sannidhanam-temple-view"],
    "V30": ["S10_sabarimala-lamps", "S10_sannidhanam-night-courtyard", "v:B_fire-burning:5", "S10_aazhi-fire", "S10_temple-2014-1"],
    "V31": ["S10_18-steps-3", "S10_nadappanthal", "S9_ayyappan-vilakku-lamps", "S10_sabarimala-temple", "S10_sannidhanam-2", "S10_temple-2014-5"],
    "V33": ["B_western-ghats-valley", "B_wild-elephants-thekkady"],
    "V34": ["S10_sannidhanam-from-aazhi", "S10_pilgrimage-center", "B_elephants-periyar"],
}
SPARE = ["B_gavi-elephants", "S8_peermade-summer-palace", "S3_periyar-forest", "v:B_kerala-temple-ritual:2", "v:B_rain-tvm:1"]
CARDS = {"V33": ("⚠ செல்லும் முன்", "நுழைவு நேரம் • அனுமதி • உடல்நலப் பரிசோதனை"),
         "V34": ("சுவாமியே சரணம் ஐயப்பா!", "நீங்கள் எந்த வழியில் மலை ஏறினீர்கள்? கமெண்டில் சொல்லுங்கள்")}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stderr[-2500:])
        raise SystemExit(f"ffmpeg failed: {' '.join(cmd[:6])}")


def probe_dur(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
    return float(r.stdout.strip())


def ts(t, sep=","):
    t = max(t, 0)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    ms = int(round((s - int(s)) * 1000))
    if ms == 1000:
        s, ms = int(s) + 1, 0
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{ms:03d}"


def ass_ts(t):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


# ---------------------------------------------------------------- timeline
led = json.load(open(LED, encoding="utf-8"))
cues = led["cues"]
TOTAL = led["total_s"]
cmap = json.load(open(CUEMAP, encoding="utf-8"))
assert len(cmap) == len(cues), (len(cmap), len(cues))
tags = []
for i, m in enumerate(cmap):
    if not tags or tags[-1]["tag"] != m["tag"]:
        tags.append({"tag": m["tag"], "cues": []})
    tags[-1]["cues"].append(i)
for k, t in enumerate(tags):
    t["start"] = 0.0 if k == 0 else cues[t["cues"][0]]["start_s"]
for k, t in enumerate(tags):
    t["end"] = tags[k + 1]["start"] if k + 1 < len(tags) else TOTAL
    t["sp0"] = cues[t["cues"][0]]["speech_start_s"]
    t["sp1"] = cues[t["cues"][-1]]["speech_end_s"]
TAG = {t["tag"]: t for t in tags}
TAGORDER = {t["tag"]: k for k, t in enumerate(tags)}
T_INT = TAG["V10"]["start"]          # bumper goes here (after the map section + subscribe ask)
shots = json.load(open(os.path.join(MAPS, "SHOTS.json"), encoding="utf-8"))["shots"]


def item_path(name):
    if name.startswith("v:"):
        _, n, off = name.split(":")
        return os.path.join(VID, n + ".webm"), float(off)
    return os.path.join(PHOTO, name.split("#")[0] + ".jpg"), 0.0


def plan():
    segs = []          # dicts: kind map|photo|video, src, dur, off, zoom idx, tag
    used = set()
    missing = []
    for t in tags:
        tag, a, b = t["tag"], t["start"], t["end"]
        maps = sorted([s for s in shots if s["tag"] == tag], key=lambda s: s["start_s"])
        # intervals not covered by map shots
        free, cur = [], a
        for s in maps:
            s0 = max(a, s["start_s"])
            s1 = min(b, s["start_s"] + s["dur_s"])
            if s0 - cur > 0.05:
                free.append((cur, s0))
            free.append(("MAP", s, s0, s1))
            cur = s1
        if b - cur > 0.05:
            free.append((cur, b))
        pool = [x for x in POOLS.get(tag, []) if x not in used]
        for f in free:
            if f[0] == "MAP":
                _, s, s0, s1 = f
                segs.append({"kind": "map", "src": os.path.join(MAPS, s["id"] + ".mp4"), "dur": s1 - s0, "off": 0.0, "tag": tag, "id": s["id"]})
                continue
            f0, f1 = f
            L = f1 - f0
            if L < 1.2 and segs:                  # tiny gap: extend the previous shot
                segs[-1]["dur"] += L
                continue
            n = max(1, round(L / HOLD))
            take = []
            while len(take) < n and pool:
                take.append(pool.pop(0))
            while len(take) < n and len(take) * MAXHOLD < L:
                nxt = next((x for x in SPARE if x not in used and x not in take), None)
                if not nxt:
                    break
                take.append(nxt)
            if not take:
                if segs and L < 3.0:
                    segs[-1]["dur"] += L
                    continue
                missing.append((tag, round(L, 1)))
                continue
            d = L / len(take)
            for x in take:
                used.add(x)
                pth, off = item_path(x)
                parts = 2 if (d > MAXHOLD and not x.startswith("v:")) else 1
                for p in range(parts):
                    segs.append({"kind": "video" if x.startswith("v:") else "photo", "src": pth, "dur": d / parts, "off": off, "tag": tag, "id": x, "crop": p})
    # put leftover pool photos nowhere (used once rule) and report
    leftovers = {k: [x for x in v if x not in used] for k, v in POOLS.items()}
    return segs, missing, {k: v for k, v in leftovers.items() if v}


def kb_filter(n, k, crop):
    """slow zoom on a 2560x1440 canvas; direction alternates; crop 1 = tighter second framing of the same photo"""
    z0, z1 = (1.0, 1.08) if k % 2 == 0 else (1.08, 1.0)
    if crop:
        z0, z1 = z0 + 0.18, z1 + 0.18
    dx = [0, -1, 1, 0][k % 4] * 0.04
    return (f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)/2+{dx}*iw*on/{n}':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={FPS}")


def canvas(src, dst):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if w / h >= 1.3:                         # landscape: cover-crop to 16:9
        sc = max(2560 / w, 1440 / h)
        im = im.resize((math.ceil(w * sc), math.ceil(h * sc)), Image.LANCZOS)
        x, y = (im.width - 2560) // 2, (im.height - 1440) // 2
        im = im.crop((x, y, x + 2560, y + 1440))
    else:                                     # portrait / squarish: blurred fill + whole photo
        bg = im.resize((2560, int(2560 * h / w)), Image.LANCZOS)
        y = max(0, (bg.height - 1440) // 2)
        bg = bg.crop((0, y, 2560, y + 1440)).filter(ImageFilter.GaussianBlur(40))
        bg = Image.blend(bg, Image.new("RGB", bg.size, (0, 0, 0)), 0.35)
        fg = im.resize((int(w * 1440 / h), 1440), Image.LANCZOS)
        bg.paste(fg, ((2560 - fg.width) // 2, 0))
        im = bg
    im.save(dst, quality=93)


def kb_smooth(cv, n, k, crop, enc):
    """sub-pixel slow zoom (cv2 warpAffine, float maths every frame) -> no jitter. zoompan rounds the crop to whole pixels,
    which made the photos shake. Eased in/out so cuts land on a still-ish frame."""
    import cv2
    import numpy as np
    img = cv2.imread(cv)
    ch, cw = img.shape[:2]
    z0, z1 = (1.0, 1.08) if k % 2 == 0 else (1.08, 1.0)
    if crop:
        z0, z1 = z0 + 0.18, z1 + 0.18
    dx = [0, -1, 1, 0][k % 4] * 0.03
    tw = int(round(W * max(z0, z1)))                    # pre-shrink so the per-frame scale is ~1 (no shimmer on fine detail)
    img = cv2.resize(img, (tw, int(round(tw * ch / cw))), interpolation=cv2.INTER_AREA)
    ch, cw = img.shape[:2]
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + enc,
                         stdin=subprocess.PIPE)
    for f in range(n):
        u = f / max(1, n - 1)
        e = u * u * (3 - 2 * u) * 0.35 + u * 0.65          # gentle ease, never fully stops
        z = z0 + (z1 - z0) * e
        vw, vh = cw / z, ch / z
        x0 = (cw - vw) / 2 + dx * cw * e
        y0 = (ch - vh) / 2
        sc = W / vw
        M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
        p.stdin.write(cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed (kb_smooth)")


def render_seg(i, s, n):
    out = os.path.join(SEG, f"s{i:03d}.mp4")
    key = f"{s['src']}|{n}|{s.get('crop', 0)}|{s['off']}" + ("|smooth2" if s["kind"] == "photo" else "")
    if os.path.exists(out) and os.path.exists(out + ".key") and open(out + ".key", encoding="utf-8").read() == key:
        return out
    enc = ["-r", str(FPS), "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"]
    norm = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"
    if s["kind"] == "map":
        run(["ffmpeg", "-y", "-v", "error", "-i", s["src"], "-vf", f"{norm},tpad=stop_mode=clone:stop_duration=3"] + enc)
    elif s["kind"] == "video":
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(s["off"]), "-i", s["src"], "-vf", f"{norm},tpad=stop_mode=clone:stop_duration=10"] + enc)
    else:
        cv = os.path.join(WORK, "canvas", os.path.basename(s["src"]))
        if not os.path.exists(cv):
            canvas(s["src"], cv)
        kb_smooth(cv, n, i, s.get("crop", 0), enc)
    os.replace(out + ".tmp.mp4", out)
    open(out + ".key", "w", encoding="utf-8").write(key)
    return out


# ---------------------------------------------------------------- captions
MAXC = 34


def phrases(cue):
    out, cur = [], []

    def flush():
        if cur:
            out.append({"words": [w["text"] for w in cur], "start": cur[0]["offset_s"], "end": cur[-1]["offset_s"] + cur[-1]["duration_s"]})
            cur.clear()
    for w in cue["word_timings"]:
        if cur and len(" ".join([x["text"] for x in cur] + [w["text"]])) > 2 * MAXC:
            flush()
        cur.append(w)
        t = w["text"]
        if t.endswith(("?", "!", ".")) or (t.endswith(",") and len(" ".join(x["text"] for x in cur)) > MAXC):
            flush()
    flush()
    for p in out:
        s = " ".join(p["words"])
        if len(s) > MAXC and len(p["words"]) > 1:
            k = min(range(1, len(p["words"])), key=lambda k: abs(len(" ".join(p["words"][:k])) - len(" ".join(p["words"][k:]))))
            p["lines"] = [" ".join(p["words"][:k]), " ".join(p["words"][k:])]
        else:
            p["lines"] = [s]
    return out


def shift(t, db):
    return t + db if t >= T_INT - 1e-6 else t


def main():
    segs, missing, left = plan()
    tot = sum(s["dur"] for s in segs)
    print(f"tags {len(tags)}  segments {len(segs)}  photos/clips {len({s['id'] for s in segs if s['kind'] != 'map'})}  maps {sum(s['kind'] == 'map' for s in segs)}")
    print(f"timeline {tot:.2f} s vs voice {TOTAL:.2f} s   bumper at {T_INT:.2f} s")
    for t in tags:
        ss = [s for s in segs if s["tag"] == t["tag"]]
        print(f"  {t['tag']} {t['start']:7.2f}-{t['end']:7.2f}  " + ", ".join(f"{s['id']}{'(c)' if s.get('crop') else ''} {s['dur']:.1f}" for s in ss))
    if left:
        print("unused pool items:", left)
    if missing:
        raise SystemExit(f"SHORTFALL (no picture for): {missing}")
    missing_files = [s["src"] for s in segs if not os.path.exists(s["src"])]
    if missing_files:
        raise SystemExit(f"missing files: {sorted(set(missing_files))}")
    assert abs(tot - TOTAL) < 0.1, (tot, TOTAL)
    os.makedirs(WORK, exist_ok=True)
    json.dump(segs, open(os.path.join(WORK, "shot_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if PLAN:
        return
    os.makedirs(SEG, exist_ok=True)
    os.makedirs(os.path.join(WORK, "canvas"), exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    # segments, split into part A (before the bumper) and part B
    lists = {"A": [], "B": []}
    t = 0.0
    for i, s in enumerate(segs):
        n = max(1, round((t + s["dur"]) * FPS) - round(t * FPS))     # cumulative clock: no rounding drift
        f = render_seg(i, s, n)
        lists["A" if TAGORDER[s["tag"]] < TAGORDER["V10"] else "B"].append(f)     # split on the tag, never on float time
        t += s["dur"]
        if i % 10 == 0:
            print(f"  seg {i + 1}/{len(segs)}", flush=True)
    if "--segs" in sys.argv:
        print("segments done", flush=True)
        return
    for k, fl in lists.items():
        with open(os.path.join(WORK, f"part{k}.txt"), "w", encoding="utf-8") as fh:
            fh.writelines(f"file '{x}'\n" for x in fl)
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, f"part{k}.txt"), "-c", "copy", os.path.join(WORK, f"part{k}.mp4")])
    DA = probe_dur(os.path.join(WORK, "partA.mp4"))
    DB = probe_dur(BUMPER)
    print(f"partA {DA:.2f} s (T_INT {T_INT:.2f})  bumper {DB:.2f} s")
    if abs(DA - T_INT) > 0.1:
        raise SystemExit("part A length does not match the bumper point")
    global T_INT_A
    T_INT_A = DA
    # captions (Tamil, burned + .ta.srt)
    caps = [p for c in cues for p in phrases(c)]
    for a, b in zip(caps, caps[1:]):
        a["end"] = min(b["start"] - 0.02, a["end"] + 0.6)
    caps[-1]["end"] += 0.6
    for p in caps:
        p["s"], p["e"] = shift(p["start"], DB), shift(p["end"], DB)
    with open(os.path.join(OUT, SLUG + ".ta.srt"), "w", encoding="utf-8") as f:
        for i, p in enumerate(caps, 1):
            f.write(f"{i}\n{ts(p['s'])} --> {ts(p['e'])}\n" + "\n".join(p["lines"]) + "\n\n")
    en = dict(re.findall(r"^(V\d+) (.+)$", open(os.path.join(P, "LONG_EN.md"), encoding="utf-8").read(), re.M))
    n = 0
    with open(os.path.join(OUT, SLUG + ".en.srt"), "w", encoding="utf-8") as f:
        for t in tags:
            sents = [s.strip() for s in re.findall(r"[^.!?]+[.!?\"]*", en[t["tag"]]) if s.strip()]
            chunks, cur = [], ""
            for s in sents:
                if cur and len(cur) + len(s) > 80:
                    chunks.append(cur)
                    cur = s
                else:
                    cur = (cur + " " + s).strip()
            chunks.append(cur)
            a, b = t["sp0"], t["sp1"]
            tot_c = sum(len(x) for x in chunks)
            x0 = a
            for ch in chunks:
                d = (b - a) * len(ch) / tot_c
                n += 1
                f.write(f"{n}\n{ts(shift(x0, DB))} --> {ts(shift(x0 + d - 0.02, DB))}\n{ch}\n\n")
                x0 += d
    ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,2,120,120,58,1",
           "Style: Card,Noto Sans Tamil,86,&H0040C8FF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,3,5,100,100,0,1",
           "Style: Card2,Noto Sans Tamil,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,5,100,100,0,1",
           "Style: Sub,Noto Sans Tamil,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,1,0,0,0,100,100,0,0,3,10,0,9,0,60,60,1", "",
           "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in caps:
        ass.append(f"Dialogue: 0,{ass_ts(p['s'])},{ass_ts(p['e'])},Cap,,0,0,0,,{(chr(92) + 'N').join(p['lines'])}")
    # subscribe card during V09's subscribe sentence
    v9 = TAG["V09"]
    c9 = cues[v9["cues"][0]]
    ass.append(f"Dialogue: 1,{ass_ts(c9['speech_start_s'])},{ass_ts(c9['speech_end_s'] + 0.5)},Sub,,0,0,0,{{\\fad(250,250)}},"
               "{\\c&H0000FF&}▶{\\c&HFFFFFF&} சப்ஸ்கிரைப் செய்யுங்கள்")
    for tag, (l1, l2) in CARDS.items():
        t = TAG[tag]
        a, b = shift(t["start"] + 0.3, DB), shift(t["end"] - 0.2, DB)
        ass.append(f"Dialogue: 1,{ass_ts(a)},{ass_ts(b)},Card,,0,0,0,,{{\\fad(400,400)\\pos({W // 2},{H // 2 - 90})}}{l1}")
        ass.append(f"Dialogue: 1,{ass_ts(a)},{ass_ts(b)},Card2,,0,0,0,,{{\\fad(400,400)\\pos({W // 2},{H // 2 + 20})}}{l2}")
    open(os.path.join(WORK, "cap.ass"), "w", encoding="utf-8").write("\n".join(ass) + "\n")
    # final, in 3 simple passes: (1) bumper conformed like the segments, (2) full audio track, (3) concat video + burn captions + mux
    import shutil
    dst = os.path.join(OUT, SLUG + ".mp4")
    bnorm = os.path.join(WORK, "bumper_v.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", BUMPER, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1",
         "-an", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", bnorm])
    DBV = probe_dur(bnorm)
    af = "aformat=sample_rates=48000:channel_layouts=stereo"
    full = DA + DBV + (TOTAL - DA)
    wav = os.path.join(WORK, "final_audio.wav")
    fc = (f"[0:a]{af},atrim=0:{DA:.3f},asetpts=N/SR/TB[na];"
          f"[1:a]{af},volume=-6dB,apad,atrim=0:{DBV:.3f},asetpts=N/SR/TB[bm];"
          f"[2:a]{af},atrim=start={DA:.3f},asetpts=N/SR/TB[nb];"
          f"[na][bm][nb]concat=n=3:v=0:a=1[vo];"
          f"[3:a]{af},volume=-22dB,atrim=0:{full:.3f},asetpts=N/SR/TB,afade=t=in:d=1.5,afade=t=out:st={full - 3:.2f}:d=3[m];"
          f"[vo][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]")
    run(["ffmpeg", "-y", "-v", "error", "-i", VOICE, "-i", BUMPER, "-i", VOICE, "-stream_loop", "-1", "-i", MUSIC,
         "-filter_complex", fc, "-map", "[ao]", "-c:a", "pcm_s16le", wav])
    print(f"audio {probe_dur(wav):.2f} s (expected {full:.2f})", flush=True)
    with open(os.path.join(WORK, "all.txt"), "w", encoding="utf-8") as fh:
        for x in (os.path.join(WORK, "partA.mp4"), bnorm, os.path.join(WORK, "partB.mp4")):
            fh.write(f"file '{x}'\n")
    shutil.copy(os.path.join(WORK, "cap.ass"), os.path.join(ROOT, "work_long_cap.ass"))   # relative path keeps the ass filter happy on Windows
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "all.txt"), "-i", wav,
           "-vf", "ass=work_long_cap.ass:fontsdir=fonts", "-map", "0:v", "-map", "1:a", "-shortest",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", dst + ".tmp.mp4"]
    print("final encode ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stderr[-3000:])
        sys.exit(1)
    os.replace(dst + ".tmp.mp4", dst)
    print(f"done: {dst}  {probe_dur(dst):.2f} s (expected {full:.2f})  captions {len(caps)}  en cues {n}")


if __name__ == "__main__":
    main()
