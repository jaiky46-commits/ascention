"""Final assembly v2 for kapaleeswarar-poompavai: the VOICE AND MUSIC START TOGETHER at 0:00.
The 31.7 s animation plays over the first lines of the narration (it ends exactly as 'ஒரு சாம்பல் கலயத்தில்' begins),
then the story pictures continue. The Suno bed runs 56.8 s under the voice, ducked by it. No time is added: the Tamil and
English subtitles are the pipeline's own timing. Output: C:\\Users\\Radhika\\Kapaleeswarar_final"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kap_en import EN
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
from pipeline import captions
EP = r"D:\Claude Project\63 Nayanmars\kapaleeswarar"
CLEAN = EP + r"\Flow\clean"
SLUG = "kapaleeswarar-poompavai"
OUTD = r"C:\Users\Radhika\Kapaleeswarar_final"
TMP = OUTD + r"\_tmp2"
os.makedirs(TMP, exist_ok=True)
story = f"{EP}\\render\\{SLUG}.mp4"
bed = EP + r"\music\bells_bed_full.wav"
ass = f"work/{SLUG}/{SLUG}.ta.ass"      # relative on purpose: a drive-letter colon breaks ffmpeg's ass filter
FINAL = f"{OUTD}\\{SLUG}-final.mp4"
BED_GAIN = float(os.environ.get("KAP_BED", "1.0"))


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)


def pick(prefix):
    return [os.path.join(CLEAN, f) for f in os.listdir(CLEAN) if f.startswith(prefix) and f.endswith(".mp4")][0]


clips = [pick("Thanjavur_painting_golden_leaf"), pick("Painted_puppets_dance"), pick("Shiva_hand_controlling"), pick("Puppeteer_performing_in_temple")]
total = sum(dur(c) for c in clips)          # 31.72
# 1) the four animation clips as one 1080p/30 stream, with the burned Tamil captions for 0..31.7 s on it
inputs = []
for c in clips:
    inputs += ["-i", c]
fc = "".join(f"[{i}:v]" for i in range(4)) + "concat=n=4:v=1:a=0,fps=30,scale=1920:1080:flags=lanczos,format=yuv420p," + captions.burn_filter(ass) + "[v]"
anim = TMP + r"\anim_cap.mp4"
run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-t", f"{total:.3f}", anim])
# 2) story video with the animation laid over its first 31.7 s (one re-encode)
vid = TMP + r"\video.mp4"
run(["ffmpeg", "-y", "-v", "error", "-i", story, "-i", anim, "-filter_complex",
     f"[0:v][1:v]overlay=enable='lt(t,{total:.3f})':eof_action=pass,format=yuv420p[v]", "-map", "[v]", "-an",
     "-c:v", "libx264", "-preset", "fast", "-crf", "16", vid])
# 3) audio: the narration, plus the Suno bed from 0:00, ducked by the voice, fading out at its end
bdur = dur(bed)
af = (f"[0:a]aformat=channel_layouts=stereo,asplit=2[n][sc];"
      f"[1:a]volume={BED_GAIN},afade=t=out:st={bdur - 6:.2f}:d=6,aformat=channel_layouts=stereo[b];"
      f"[b][sc]sidechaincompress=threshold=0.02:ratio=4:attack=30:release=400:makeup=1[m];"
      f"[n][m]amix=inputs=2:normalize=0:duration=first[a]")
aud = TMP + r"\audio.m4a"
run(["ffmpeg", "-y", "-v", "error", "-i", story, "-i", bed, "-filter_complex", af, "-map", "[a]", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", aud])
run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c", "copy", "-shortest", "-movflags", "+faststart", FINAL])
print("final", FINAL, round(dur(FINAL), 2), "s")

# subtitles: no intro offset any more
ta = f"{ROOT}\\output\\{SLUG}\\{SLUG}.ta.srt"
open(f"{OUTD}\\{SLUG}-final.ta.srt", "w", encoding="utf-8").write(open(ta, encoding="utf-8").read())


def fmt(t):
    t = max(0.0, t)
    return "%02d:%02d:%02d,%03d" % (int(t // 3600), int(t % 3600 // 60), int(t % 60), int(round((t % 1) * 1000)) % 1000)


U = json.load(open(EP + r"\_units_aligned.json", encoding="utf-8"))
brief = json.load(open(f"briefs/{SLUG}.json", encoding="utf-8"))
mid = brief["mid_intro"]; acc = 0.0; mid_t = 1e9
for c in brief["cues"]:
    acc += dur(c["audio_file"])
    if c["id"] == mid["after_cue"]:
        mid_t = acc; break
bump = dur(mid["src"])
items = []
for u, en in zip(U, EN):
    sh = bump if u["start"] >= mid_t else 0.0
    items.append([u["start"] + sh, u["end"] + 0.15 + sh, re.sub(r",$", "...", en)])
merged = []
for it in items:
    if merged and (merged[-1][1] - merged[-1][0] < 0.9) and it[0] - merged[-1][1] < 0.7:
        merged[-1][1] = it[1]; merged[-1][2] += " " + it[2]
    else:
        merged.append(it)


def wrap(t, w=42):
    if len(t) <= w:
        return t
    k = t.rfind(" ", 0, len(t) // 2 + 8)
    return t[:k] + "\n" + t[k + 1:] if k > 0 else t


lines = []
for i, (a, b, t) in enumerate(merged, 1):
    if i < len(merged):
        b = min(b, merged[i][0] - 0.02)
    lines.append(f"{i}\n{fmt(a)} --> {fmt(b)}\n{wrap(t)}\n")
open(f"{OUTD}\\{SLUG}-final.en.srt", "w", encoding="utf-8").write("\n".join(lines))
print("subtitles written (tamil + english), no offset")
