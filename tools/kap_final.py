"""Final assembly for kapaleeswarar-poompavai: 31.7 s animated intro + rendered story; the 56.8 s Suno bed starts at 0:00,
carries the whole intro, then ducks under the narration and fades out. Subtitles (.ta/.en) shifted by the intro length.
Outputs go to C:\\Users\\Radhika\\Kapaleeswarar_final (D: is full)."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kap_en import EN
sys.stdout.reconfigure(encoding="utf-8")
EP = r"D:\Claude Project\63 Nayanmars\kapaleeswarar"
SLUG = sys.argv[1] if len(sys.argv) > 1 else "kapaleeswarar-poompavai"
TRIM = float(sys.argv[2]) if len(sys.argv) > 2 else None      # preview: cut the finished file at this many seconds
R = EP + r"\render"
OUTD = r"C:\Users\Radhika\Kapaleeswarar_final"
os.makedirs(OUTD, exist_ok=True)
story = f"{R}\\{SLUG}.mp4"
intro = EP + r"\intro_final_32s.mp4"
bed = EP + r"\music\bells_bed_full.wav"
out = f"{OUTD}\\{SLUG}-final.mp4" if not TRIM else f"{OUTD}\\{SLUG}-first{int(TRIM)}s.mp4"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


idur = dur(intro)          # 31.72
tmp = OUTD + r"\_tmp"
os.makedirs(tmp, exist_ok=True)
run(["ffmpeg", "-y", "-v", "error", "-i", intro, "-an", "-c:v", "copy", tmp + r"\intro_v.mp4"])
run(["ffmpeg", "-y", "-v", "error", "-i", story, "-an", "-c:v", "copy", tmp + r"\story_v.mp4"])
open(tmp + r"\v.txt", "w").write(f"file '{tmp}\\intro_v.mp4'\nfile '{tmp}\\story_v.mp4'\n".replace("\\", "/"))
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", tmp + r"\v.txt", "-c", "copy", tmp + r"\video.mp4"])
ms = int(round(idur * 1000))
bdur = dur(bed)
# music: full level through the intro, ducked to 0.3 under the narration after it, fading out over the last 8 s
DUCK = float(os.environ.get("KAP_DUCK", "0.65"))       # music level under the narration (was 0.3: too quiet to hear)
mfilt = (f"[1:a]volume='if(lt(t,{idur}),1,if(lt(t,{idur + 1.5}),1-{1 - DUCK}*(t-{idur})/1.5,{DUCK}))':eval=frame,"
         f"afade=t=out:st={bdur - 6:.2f}:d=6,aformat=channel_layouts=stereo[m];"
         f"[0:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[n];"
         f"[n][m]amix=inputs=2:normalize=0:duration=longest[a]")
run(["ffmpeg", "-y", "-v", "error", "-i", story, "-i", bed, "-filter_complex", mfilt, "-map", "[a]", "-ar", "44100",
     "-c:a", "aac", "-b:a", "192k", tmp + r"\audio.m4a"])
run(["ffmpeg", "-y", "-v", "error", "-i", tmp + r"\video.mp4", "-i", tmp + r"\audio.m4a", "-map", "0:v", "-map", "1:a",
     "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart"] + (["-t", str(TRIM)] if TRIM else []) + [out])
print("final", out, round(dur(out), 2), "s")


def fmt(t):
    t = max(0.0, t)
    return "%02d:%02d:%02d,%03d" % (int(t // 3600), int(t % 3600 // 60), int(t % 60), int(round((t % 1) * 1000)) % 1000)


def shift_srt(src, dst, off):
    def f(m):
        h, mi, s, ms_ = (int(x) for x in m.groups())
        return fmt(h * 3600 + mi * 60 + s + ms_ / 1000 + off)
    open(dst, "w", encoding="utf-8").write(re.sub(r"(\d+):(\d+):(\d+),(\d+)", f, open(src, encoding="utf-8").read()))


# Tamil: the pipeline's .ta.srt (already holds the mid-video channel-intro offset) + the intro length
ta = f"{ROOT}\\output\\{SLUG}\\{SLUG}.ta.srt"
if not os.path.exists(ta):
    ta = f"{R}\\{SLUG}.ta.srt"
if os.path.exists(ta):
    shift_srt(ta, f"{OUTD}\\{SLUG}-final.ta.srt", idur)
    print("tamil subtitles ok")
else:
    print("MISSING tamil srt")

# English: one line per spoken sentence, on the same clock as the Tamil captions
if SLUG == "kapaleeswarar-poompavai" and not TRIM:
    U = json.load(open(EP + r"\_units_aligned.json", encoding="utf-8"))
    brief = json.load(open(f"{ROOT}\\briefs\\{SLUG}.json", encoding="utf-8"))
    mid = brief.get("mid_intro")
    mid_t, bump = 1e9, 0.0
    if mid:
        acc = 0.0
        for c in brief["cues"]:
            acc += dur(c["audio_file"])
            if c["id"] == mid["after_cue"]:
                mid_t = acc
                break
        bump = dur(os.path.join(ROOT, mid["src"]))
    items = []
    for u, en in zip(U, EN):
        s, e = u["start"], u["end"] + 0.15
        sh = idur + (bump if s >= mid_t else 0.0)
        items.append([s + sh, e + sh, re.sub(r",$", "...", en)])
    merged = []
    for it in items:      # very short lines join the next one so no subtitle flashes by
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
    print("english subtitles ok:", len(merged), "lines")
