"""Build briefs/kapaleeswarar-poompavai.json from the merged ElevenLabs voice + aligned sentences + cleaned Flow images.
Each cue = one picture + the exact slice of the real voice (audio_file), with sentence offsets for Tamil captions
and a line-for-line English translation for the .en.srt."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kap_en import EN
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
EP = r"D:\Claude Project\63 Nayanmars\kapaleeswarar"
CLEAN = EP + r"\Flow\clean"
VOICE = EP + r"\kapaleeswarar_voice_merged.mp3"
SLUG = "kapaleeswarar-poompavai"
U = json.load(open(EP + r"\_units_aligned.json", encoding="utf-8"))
imgs = sorted(f for f in os.listdir(CLEAN) if f.lower().endswith(".png"))
def im(n): return CLEAN + "\\" + imgs[n - 1]
MIRACLE = CLEAN + r"\Girl_rises_from_clay_pot_136ccd33.mp4"
# (first unit, picture number or "clip")
SCENES = [(0, 25), (4, 16), (6, 5), (13, 28), (18, 31), (19, 32), (22, 48), (24, 27), (26, 38), (30, 37), (33, 47), (36, 39),
          (37, 29), (39, 35), (41, 40), (43, 54), (47, 34), (54, 22), (57, 2), (62, 33), (70, 53), (74, 20), (82, 50), (87, 6),
          (95, 55), (97, 1), (101, 51), (111, 11), (116, 44), (120, 46), (125, 14), (128, 19), (130, 30), (134, 13), (143, 52),
          (149, 10), (151, 12), (157, 17), (163, 45), (170, "clip"), (178, 23), (186, 7), (191, 21), (192, 49), (196, 43),
          (202, 41), (206, 42), (208, 15), (214, 26), (219, 36), (229, 8)]
# cue boundaries must sit on a real pause: move a boundary that falls inside a merged speech run back to the previous true boundary
starts = []
for u0, pic in SCENES:
    k = u0
    if U[k]["kind"] == "split" and k > 0:
        # nearest true pause, looking both ways
        back = k
        while back > 0 and U[back]["kind"] == "split":
            back -= 1
        fwd = k
        while fwd < len(U) - 1 and U[fwd]["kind"] == "split":
            fwd += 1
        k = back if abs(U[k]["start"] - U[back]["start"]) <= abs(U[fwd]["start"] - U[k]["start"]) else fwd
        print(f"boundary unit {u0} sat inside a speech run -> moved to {k}")
    if starts and k <= starts[-1][0]:
        print(f"scene at unit {u0} collapsed into the previous scene -> its picture is dropped")
        continue
    starts.append((k, pic))
total = U[-1]["end"] + 0.01
bound = [0.0]
for k, _ in starts[1:]:
    bound.append(round((U[k - 1]["end"] + U[k]["start"]) / 2, 3))
bound.append(round(total, 3))
seg_dir = EP + r"\audio\cues"
os.makedirs(seg_dir, exist_ok=True)
cues = []
for n, ((k0, pic), c0, c1) in enumerate(zip(starts, bound, bound[1:])):
    k1 = starts[n + 1][0] if n + 1 < len(starts) else len(U)
    wav = f"{seg_dir}\\c{n + 1:03d}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", VOICE, "-ss", f"{c0:.3f}", "-to", f"{c1:.3f}", "-ar", "44100", "-ac", "1",
                    "-c:a", "pcm_s16le", wav], check=True)
    sents = [{"text": U[i]["text"], "offset_s": round(U[i]["start"] - c0, 3), "duration_s": round(U[i]["end"] - U[i]["start"], 3)}
             for i in range(k0, k1)]
    en = " ".join(re.sub(r",$", "...", EN[i]) for i in range(k0, k1))
    if pic == "clip":
        visual = {"kind": "clip", "src": MIRACLE, "darken": 0.0}
    else:
        visual = {"kind": "bg", "src": im(pic), "darken": 0.0, "bias_x": 0.5, "bias_y": 0.5,
                  "motion": "zoom_in" if n % 2 == 0 else "zoom_out"}
    cues.append({"id": f"k{n + 1:03d}", "text": " ".join(s["text"] for s in sents), "en": en, "audio_file": wav,
                 "sentences": sents, "visual": visual})
# channel intro after about two minutes (house rule): after the first cue that ends past 120 s
acc = 0.0; mid_after = None
for c, a, b in zip(cues, bound, bound[1:]):
    if b >= 120 and mid_after is None:
        mid_after = c["id"]
brief = {
    "slug": SLUG, "config": "config_doc.json",
    "title": "கபாலீஸ்வரர் கோயில் ரகசியம்: சாம்பல் கலயம் | Kapaleeswarar Temple Mylapore: The Pot of Ashes",
    "description": "", "source": "Tamil Shaiva tradition: Sambandar's Poompavai Pathigam (Tevaram) and Mylapore temple legends; legends are labelled 'tradition' (marabu) in the narration.",
    "tags": ["Kapaleeswarar", "Mylapore", "Poompavai", "Thirugnanasambandar", "Nayanmars", "Arubathumoovar"],
    "photo_credits": ["AI-generated Thanjavur-style paintings (Google Flow)."],
    "voice_fx": "anull", "music": "none.wav", "start_bumper": False,
    "mid_intro": {"after_cue": mid_after, "src": "assets/brand/ascension_bumper.mp4"},
    "thumbnail": {"image": im(4), "text": "கலயத்தில் என்ன?!"},
    "cues": cues,
}
os.makedirs("briefs", exist_ok=True)
json.dump(brief, open(f"briefs/{SLUG}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
render = EP + r"\render"
os.makedirs(render, exist_ok=True)
link = os.path.join("output", SLUG)
if not os.path.exists(link):
    subprocess.run(["cmd", "/c", "mklink", "/J", os.path.abspath(link), render], check=True, capture_output=True)
durs = [round(b - a, 1) for a, b in zip(bound, bound[1:])]
print(f"{len(cues)} cues, {total / 60:.2f} min; mid_intro after {mid_after}; cue seconds min {min(durs)} max {max(durs)}")
print("long cues:", [(f"k{i + 1:03d}", d) for i, d in enumerate(durs) if d > 22])
print("short cues:", [(f"k{i + 1:03d}", d) for i, d in enumerate(durs) if d < 5])
