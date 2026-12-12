# -*- coding: utf-8 -*-
r"""Render "How did they get enlightened" Part 1 / Part 2.
   python tools\enlightened_render.py 1|2 [--plan]
Uses stills in <ep>\Flow (by filename prefix per chapter), line timings from voice\timing.json,
slow zoom, burned Tamil captions, spiritual_pad bed, Ascension intro bumper after ~2 min.
Output: <ep>\<slug>.mp4 and <slug>.ta.srt
"""
import glob, hashlib, json, os, re, subprocess, sys, shutil
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
A = r"D:\Claude Project\Ascension"
PART = sys.argv[1]
PLAN = "--plan" in sys.argv
EP = {"1": ("enlightened-part1-ramakrishnar", "enlightened-part1-ramakrishnar"),
      "2": ("enlightened-part2-vivekanandar", "enlightened-part2-vivekanandar")}[PART]
DIR = os.path.join(A, EP[0]); SLUG = EP[1]
OUTD = os.path.join(r"C:\Users\Radhika\Ascension_render", SLUG); WORK = os.path.join(OUTD, "work"); os.makedirs(WORK, exist_ok=True)
FLOW = os.path.join(r"C:\Users\Radhika\Ascension_render\clean", EP[0])   # sparkle/AI badge removed (clean_marks.py)
W, H, FPS = 1920, 1080, 30

IMG = {
"1": {
 "தொடக்கம்": ["Man_kneeling_before_temple", "Hands_pressed_on_temple_stone", "Black_stone_idol_with_garland", "Curved_sword_hanging", "Riverside_temple_complex_on_Ganga", "Golden_light_swallowing_temple"],
 "காமார்புகூர் சிறுவன்": ["1830s_Bengal_village", "Boy_walking_paddy_ridge", "White_cranes_flying", "Boy_fallen_in_rice_field", "Actor_portraying_Shiva", "Shiva_trident", "Villagers_watching_stage"],
 "தட்சிணேஸ்வரம்": ["Boats_arriving", "Priest_offering_rice", "Priest_singing_in_temple", "Figure_rolling", "Bare_feet", "Villagers_whispering", "Man_meditating_by_river", "Close-up_of_Kali_idol_eyes"],
 "வாள்": ["Hand_raising_sword", "Sword_dropping", "Temple_walls_dissolving", "Golden_waves", "Silhouette_dissolving", "Cosmic_golden_being", "Body_lying", "Birds_flying_over_riverside"],
 "பைரவி பிராமணி": ["Woman_standing_on_river_bank", "Sacred_fire_ritual", "Devotee_praying_before_shrine", "Flute_on_Yamuna"],
 "தோதாபுரி": ["Ascetic_arriving", "Silhouettes_sitting_by_fire", "Hand_pressing_glass_shard", "Glowing_form_seen", "White_light_slicing", "Seated_meditator_watching_suns", "Ascetic_holding_lamp", "Ascetic_wading", "Ascetic_standing_in_river"],
 "எல்லா வழிகளும்": ["Sunlight_through_mosque", "Candlelit_church", "Rivers_flowing", "Woman_lighting_lamp"],
 "குருவின் பார்வை": ["Oil_lamps_in_banyan_grove", "Devotees_watching_saint", "Hand_touching_chest", "Man_standing_at_temple_gate"],
},
"2": {
 "தொடக்கம்": ["Man_questioning_elder", "Young_man_eyes_searching", "Seated_saint_in_1880s", "Lotus_floating"],
 "சந்தேகப்படும் இளைஞன்": ["Horse_carriages", "Boy_playing_tanpura", "Man_wrestling", "Student_desk", "People_singing_in_prayer_hall", "Young_man_standing_on_rooftop"],
 "முதல் தொடுதல்": ["No_watermark", "Saint_touching_young_man", "Room_walls_spinning", "Figure_watching_swirling", "Man_recoiling", "Coin_hidden"],
 "வறுமை": ["Hungry_family", "Young_man_walking_on_road", "Unemployed_men", "Young_man_praying_before_idol", "Close-up_of_Kali_idol_eyes", "Three_oil_lamps", "Man_silhouette_at_dawn"],
 "ஞானம்": ["Cossipore_garden_house", "Young_man_at_bedside", "Meditator_on_garden_veranda", "Body_dissolving", "Blue_and_gold_void", "Guru_and_disciple", "Funeral_pyre"],
 "பயணம்": ["Disciples_gathering", "Monk_walking_Himalayan", "Palace_and_hut", "Hungry_children", "Sunrise_at_Kanyakumari", "Figure_swimming", "Meditating_silhouette"],
 "சிகாகோ": ["Steamship", "Chicago_World", "Crowd_in_grand_hall", "Silhouette_stepping", "People_applauding", "Stacks_of_old_newspapers"],
 "உலகுக்குத் தந்தது": ["Monks_walking_near_riverside", "Montage_showing_children", "Youth_running_on_beach"],
 "முடிவு": ["Empty_meditation_seat", "Hand_reaching_with_golden_light"],
}}[PART]


def find(prefix):
    for f in sorted(glob.glob(os.path.join(FLOW, "*.png"))):
        if os.path.basename(f).startswith(prefix):
            return f
    raise SystemExit("no image for prefix " + prefix)

# --- lines per chapter -------------------------------------------------------
timing = json.load(open(os.path.join(DIR, "voice", "timing.json"), encoding="utf8"))
chapters, cur, nlines = [], None, 0
for ln in open(os.path.join(DIR, "NARRATION.md"), encoding="utf8").read().split("\n"):
    s = ln.strip()
    if not s or (s.startswith("#") and not s.startswith("## ")): continue
    if s.startswith("## "):
        cur = {"name": s[3:].strip(), "idx": []}; chapters.append(cur); continue
    cur["idx"].append(nlines); nlines += 1
assert nlines == len(timing), (nlines, len(timing))
total = timing[-1]["start"] + timing[-1]["dur"] + 0.6
for i, c in enumerate(chapters):
    c["t0"] = 0.0 if i == 0 else timing[c["idx"][0]]["start"] - 0.2
    c["t1"] = total if i == len(chapters) - 1 else timing[chapters[i + 1]["idx"][0]]["start"] - 0.2 if False else None
for i, c in enumerate(chapters):
    c["t1"] = chapters[i + 1]["t0"] if i + 1 < len(chapters) else total

# --- shot plan ---------------------------------------------------------------
shots = []   # (img, dur, mode)
for c in chapters:
    imgs = [find(p) for p in IMG[c["name"]]]
    d = c["t1"] - c["t0"]
    per = d / len(imgs)
    for im in imgs:
        k = max(1, int(-(-per // 5.2)))
        for j in range(k):
            shots.append((im, round(per / k, 3), j % 3))
    c["n"] = len(imgs)
if PLAN:
    for c in chapters: print(c["name"], round(c["t0"]), round(c["t1"]), c["n"], round((c["t1"] - c["t0"]) / c["n"], 1))
    print(len(shots), "shots", round(total))
    sys.exit()

# --- render shots ------------------------------------------------------------
def shot_clip(i, im, dur, mode):
    out = os.path.join(WORK, "s%03d.mp4" % i)
    if os.path.exists(out): return out
    n = max(1, int(round(dur * FPS)))
    z = ["1.00+0.07*on/%d" % n, "1.14+0.07*on/%d" % n, "1.22-0.08*on/%d" % n][mode]
    vf = ("scale=7680:4320:force_original_aspect_ratio=increase,crop=7680:4320,"
          "zoompan=z='%s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=%dx%d:fps=%d,format=yuv420p" % (z, W, H, FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-loop", "1", "-i", im, "-frames:v", str(n),
           "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out + ".tmp.mp4"]
    subprocess.run(cmd, check=True)
    os.replace(out + ".tmp.mp4", out)
    return out

with ThreadPoolExecutor(3) as ex:
    clips = list(ex.map(lambda a: shot_clip(a[0], *a[1]), enumerate(shots)))
print("shots done", len(clips), flush=True)

# --- bumper at ~2 min (line boundary) ------------------------------------------
BUMP = 5.2
bl = next(i for i, t in enumerate(timing) if t["start"] >= 120)
tb = timing[bl]["start"] - 0.2      # cut point in narration time
# build video list: cumulative
acc, vlist, cut_done = 0.0, [], False
bump_v = os.path.join(WORK, "bump.mp4")
if not os.path.exists(bump_v):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "assets/brand/ascension_bumper.mp4", "-an", "-vf",
                    "scale=%d:%d,fps=%d,format=yuv420p" % (W, H, FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", bump_v], check=True)
# split the shot that spans tb
lst = []
for (im, dur, mode), clip in zip(shots, clips):
    if not cut_done and acc + dur > tb + 0.01:
        a = tb - acc
        if a > 0.15:
            p1 = os.path.join(WORK, "split_a.mp4"); p2 = os.path.join(WORK, "split_b.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", clip, "-t", "%.3f" % a, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", p1], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.3f" % a, "-i", clip, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", p2], check=True)
            lst += [p1, bump_v, p2]
        else:
            lst += [bump_v, clip]
        cut_done = True
    else:
        lst.append(clip)
    acc += dur
with open(os.path.join(WORK, "list.txt"), "w", encoding="utf8") as f:
    for p in lst: f.write("file '%s'\n" % p.replace("\\", "/"))
concat = os.path.join(WORK, "video_nocap.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "list.txt"), "-c", "copy", concat], check=True)

# --- audio -------------------------------------------------------------------
voice = os.path.join(OUTD, "voice_fixed", "narration.wav")
audio = os.path.join(WORK, "audio.m4a")
fc = ("[0:a]aresample=44100,atrim=0:%.3f,asetpts=PTS-STARTPTS[a1];[0:a]aresample=44100,atrim=start=%.3f,asetpts=PTS-STARTPTS[a2];"
      "[1:a]aresample=44100,aformat=channel_layouts=stereo[b];[a1]aformat=channel_layouts=stereo[a1s];[a2]aformat=channel_layouts=stereo[a2s];"
      "[a1s][b][a2s]concat=n=3:v=0:a=1[v];[2:a]aformat=channel_layouts=stereo,volume=0.09[m];[v][m]amix=inputs=2:duration=first:normalize=0[o]") % (tb, tb)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-i", "assets/brand/ascension_bumper.mp4", "-stream_loop", "-1", "-i", "music/spiritual_pad.mp3",
                "-filter_complex", fc, "-map", "[o]", "-c:a", "aac", "-b:a", "192k", "-t", "%.3f" % (total + BUMP), audio], check=True)

# --- captions ------------------------------------------------------------------
def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return "%02d:%02d:%06.3f" % (h, m, s)
srt, n = [], 0
for i, t in enumerate(timing):
    off = BUMP if i >= bl else 0.0
    words = t["text"].split()
    parts = [words]
    if len(t["text"]) > 46 and len(words) > 3:
        k = len(words) // 2; parts = [words[:k], words[k:]]
    tot = sum(len(" ".join(p)) for p in parts); x = t["start"] + off
    for p in parts:
        d = t["dur"] * len(" ".join(p)) / tot
        n += 1; srt.append("%d\n%s --> %s\n%s\n" % (n, ts(x), ts(x + d), " ".join(p))); x += d
cap_rel = "cap_%s.srt" % PART
open(cap_rel, "w", encoding="utf8").write("\n".join(srt))
shutil.copy(cap_rel, os.path.join(OUTD, SLUG + ".ta.srt"))

out = os.path.join(OUTD, SLUG + ".mp4")
style = "Fontname=Noto Sans Tamil,Bold=1,Fontsize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2.5,Shadow=1,MarginV=46,Alignment=2"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", concat, "-i", audio, "-vf",
                "subtitles=%s:fontsdir=fonts:force_style='%s'" % (cap_rel, style), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", out], check=True)
print("DONE", out)
