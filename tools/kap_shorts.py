"""Two teaser Shorts cut from the long video's ElevenLabs voice (no new TTS, no new Flow images).
briefs/kapaleeswarar-short-1.json  (pot of ashes)   briefs/kapaleeswarar-short-2.json  (the skull)"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kap_en import EN
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
EP = r"D:\Claude Project\63 Nayanmars\kapaleeswarar"
CLEAN = EP + r"\Flow\clean"
VOICE = EP + r"\kapaleeswarar_voice_merged.mp3"
U = json.load(open(EP + r"\_units_aligned.json", encoding="utf-8"))
imgs = sorted(f for f in os.listdir(CLEAN) if f.lower().endswith(".png"))
def im(n): return CLEAN + "\\" + imgs[n - 1]
GAP = 0.30

# each cue: (picture, [(first_unit, last_unit), ...], bias_x)   -- ranges are played in order, with a short pause between
SHORTS = {
 "kapaleeswarar-short-1": {
  "title": "ஒரு பாடல்... கலயம் வெடித்தது?! | The Pot of Ashes at Kapaleeswarar Temple, Mylapore #shorts",
  "cover": 5, "cover_text": "கலயத்தில் என்ன?!", "cover_kicker": "KAPALEESWARAR TEMPLE",
  "cues": [(5, [(11, 12)], .5), (50, [(83, 88)], .5), (6, [(93, 94)], .5), (1, [(95, 96)], .5), (44, [(116, 119)], .5),
           (17, [(160, 162)], .5), (45, [(166, 167), (170, 170)], .5)],
  "cta_bg": 5},
 "kapaleeswarar-short-2": {
  "title": "கையில் மண்டை ஓடு?! | Why Is Shiva Called Kapaleeswarar? Mylapore Temple #shorts",
  "cover": 32, "cover_text": "கையில் மண்டை ஓடு?!", "cover_kicker": "KAPALEESWARAR TEMPLE",
  "cues": [(25, [(6, 6)], .5), (39, [(7, 9)], .5), (26, [(13, 14)], .5), (28, [(15, 17)], .5), (31, [(18, 18)], .5),
           (32, [(19, 21)], .5)],
  "cta_bg": 32},
}
CTA_TEXT = "முழுக் கதை — இணைக்கப்பட்ட வீடியோவில்"
CTA_EN = "The full story is in the linked video."
bed = EP + r"\music\bells_bed_full.wav"
short_bed = "music/kap_short_bed.wav"
if not os.path.exists(short_bed):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", bed, "-af", "volume=-13dB", "-ar", "44100", short_bed], check=True)

for slug, S in SHORTS.items():
    seg_dir = f"{EP}\\audio\\{slug}"
    os.makedirs(seg_dir, exist_ok=True)
    cues = []
    for n, (pic, ranges, bx) in enumerate(S["cues"]):
        parts, sents, en_lines, off = [], [], [], 0.0
        for ri, (a, b) in enumerate(ranges):
            # cut on the pauses either side of the lines, never inside speech
            s0 = (U[a - 1]["end"] + U[a]["start"]) / 2 if a > 0 else 0.0
            s1 = (U[b]["end"] + U[b + 1]["start"]) / 2 if b + 1 < len(U) else U[b]["end"] + 0.1
            if ri > 0:
                off += GAP
            piece = f"{seg_dir}\\c{n + 1:02d}_{ri}.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", VOICE, "-ss", f"{s0:.3f}", "-to", f"{s1:.3f}", "-ar", "44100", "-ac", "1",
                            "-c:a", "pcm_s16le", piece], check=True)
            parts.append(piece)
            for i in range(a, b + 1):
                sents.append({"text": U[i]["text"], "offset_s": round(off + U[i]["start"] - s0, 3),
                              "duration_s": round(U[i]["end"] - U[i]["start"], 3)})
                en_lines.append(re.sub(r",$", "...", EN[i]))
            off += s1 - s0
        wav = f"{seg_dir}\\c{n + 1:02d}.wav"
        # join the pieces with a short silence between and a short tail pause after the cue
        inputs, filt = [], ""
        for i, p in enumerate(parts):
            inputs += ["-i", p]
        fl = []
        for i in range(len(parts)):
            fl.append(f"[{i}:a]apad=pad_dur={GAP}[p{i}]")
        fl.append("".join(f"[p{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[o]")
        subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(fl), "-map", "[o]", "-ar", "44100", "-ac", "1",
                       "-c:a", "pcm_s16le", wav], check=True)
        # sentence offsets assumed pieces[i] gap before; the tail pad keeps cuts breathable
        cues.append({"id": f"s{n + 1:02d}", "text": " ".join(x["text"] for x in sents), "en": " ".join(en_lines), "audio_file": wav,
                     "sentences": sents,
                     "visual": {"kind": "bg", "src": im(pic), "darken": 0.0, "bias_x": bx, "bias_y": 0.5,
                                "motion": "zoom_in" if n % 2 == 0 else "zoom_out"}})
    cta = f"{seg_dir}\\cta.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "3.5", "-c:a", "pcm_s16le", cta], check=True)
    cues.append({"id": "s99", "text": CTA_TEXT, "en": CTA_EN, "audio_file": cta,
                 "sentences": [{"text": CTA_TEXT, "offset_s": 0.0, "duration_s": 3.2}],
                 "visual": {"kind": "quote", "bg": im(S["cta_bg"]), "label": ""}, "quote": {"text": CTA_TEXT}})
    brief = {"slug": slug, "config": "config_shorts.json", "format": "short", "title": S["title"], "description": "",
             "source": "Tamil Shaiva tradition: Sambandar's Poompavai Pathigam and Mylapore temple legends (labelled 'tradition' in the narration).",
             "tags": ["Kapaleeswarar", "Mylapore", "Poompavai", "Nayanmars"],
             "photo_credits": ["AI-generated Thanjavur-style paintings (Google Flow)."],
             "voice_fx": "anull", "music": short_bed, "music_duck": True,
             "thumbnail": {"image": im(S["cover"]), "text": S["cover_text"], "kicker": S["cover_kicker"]},
             "cues": cues}
    json.dump(brief, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    render = f"{EP}\\render_{slug}"
    os.makedirs(render, exist_ok=True)
    link = os.path.join("output", slug)
    if not os.path.exists(link):
        subprocess.run(["cmd", "/c", "mklink", "/J", os.path.abspath(link), render], check=True, capture_output=True)
    total = sum(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", c["audio_file"]],
                                     capture_output=True, text=True).stdout) for c in cues)
    print(slug, len(cues), "cues,", round(total, 1), "s")
