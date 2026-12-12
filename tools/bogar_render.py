"""Render a Bogar 7000 video: one Flow clip ping-pong looped behind the whole Kumar narration, a music bed for the first N seconds
(ducked by the voice, starting together with it at 0:00), subtitles come from videos\\vNN\\bogar-NN.{ta,en}.srt (built by subs\\build_srt.py).

usage: python bogar_render.py 03 "<clip.mp4>" "<music.mp3>" [music_seconds=120] [out_dir]
env:   BED_ECHO=1  fills quiet gaps in the first seconds of the music with a bell echo (used for 'Bells in the Dark')"""
import json, math, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
vn = sys.argv[1]
clip = sys.argv[2]
music = sys.argv[3]
MS = float(sys.argv[4]) if len(sys.argv) > 4 else 120.0
OUT = sys.argv[5] if len(sys.argv) > 5 else rf"C:\Users\Radhika\Bogar_v{vn}"
V = rf"D:\Claude Project\Bogar\videos\v{vn}"
os.makedirs(OUT, exist_ok=True)


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise RuntimeError(" ".join(map(str, cmd))[:300] + "\n" + r.stderr[-1500:])
    return r


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout)


def loudnorm(src, dst, extra=""):
    j = run(["ffmpeg", "-hide_banner", "-i", src, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    g = lambda key: re.search(rf'"{key}"\s*:\s*"([-\d.]+)"', j).group(1)
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af",
         f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={g('input_i')}:measured_TP={g('input_tp')}:measured_LRA={g('input_lra')}:"
         f"measured_thresh={g('input_thresh')}:offset={g('target_offset')}:linear=true{extra}", dst])


led = json.load(open(V + r"\voice\timing_ledger.json", encoding="utf-8"))
TOTAL = float(led["total_s"])
narr = V + r"\voice\narration.wav"
print("narration", TOTAL, "s")

# 1) the clip without the Flow sparkle (crop mode), then a 1080p/24 ping-pong loop (forward + reverse = no jump)
STILL = clip.lower().endswith((".png", ".jpg", ".jpeg"))
loop = OUT + r"\loop_pingpong.mp4"
if STILL:
    # a Flow still: remove the mark (box from env STILL_BOX = WxH+X+Y), then a very slow 36 s push-in followed by a 36 s push-out = no jump
    clean = OUT + r"\still_clean.png"
    if not os.path.exists(clean):
        import shutil, tempfile
        tmpd = tempfile.mkdtemp()
        run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fast_inpaint.py"), tmpd, os.environ["STILL_BOX"], clip])
        shutil.copy(os.path.join(tmpd, os.path.basename(clip)), clean)
    if not os.path.exists(loop):
        N = 36 * 24
        segs = []
        for name, zexpr in (("zin", f"1+0.10*on/{N}"), ("zout", f"1.10-0.10*on/{N}")):
            seg = OUT + rf"\{name}.mp4"
            run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", clean, "-vf",
                 f"scale=3840:2160:flags=lanczos,zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s=1920x1080:fps=24,format=yuv420p",
                 "-frames:v", str(N), "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-maxrate", "6M", "-bufsize", "12M", seg])
            segs.append(seg)
        open(OUT + r"\seg.txt", "w", encoding="utf-8").write("".join("file '" + x.replace(chr(92), "/") + "'" + chr(10) for x in segs))
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", OUT + r"\seg.txt", "-c", "copy", "-movflags", "+faststart", loop])
else:
    # the clip without the Flow sparkle (crop mode), then a 1080p/24 ping-pong loop (forward + reverse = no jump)
    clean = OUT + r"\clip_clean.mp4"
    if not os.path.exists(clean):
        run(["flow-auto", "clean", clip, "--mark", "flow", "-o", clean], shell=True)
    if not os.path.exists(loop):
        run(["ffmpeg", "-y", "-v", "error", "-i", clean, "-filter_complex",
             "[0:v]scale=1920:1080:flags=lanczos,fps=24,format=yuv420p,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0[v]",
             "-map", "[v]", "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-maxrate", "5M", "-bufsize", "10M",
             "-movflags", "+faststart", loop])
ld = dur(loop)
n = math.ceil((TOTAL + 2) / ld)
open(OUT + r"\loops.txt", "w", encoding="utf-8").write("".join(f"file '{loop.replace(chr(92), '/')}'\n" for _ in range(n)))
video = OUT + r"\video_loops.mp4"
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", OUT + r"\loops.txt", "-c", "copy", video])
print("loop", round(ld, 2), "s x", n)

# 2) the music bed: cut any silent lead-in so the music starts at 0:00, optional bell-echo gap filler, loop with crossfades if it is
#    shorter than the bed length, fade out at the end, normalise to -16 LUFS
raw = OUT + r"\bed_raw.wav"
if os.environ.get("BED_ECHO"):
    run(["ffmpeg", "-y", "-v", "error", "-ss", "1.55", "-i", music, "-filter_complex",
         "[0:a]aresample=44100,aformat=channel_layouts=stereo,asplit[d][e];[e]aecho=0.8:0.88:500|900|1400:0.6|0.45|0.3,afade=t=out:st=4:d=3.5[ee];"
         "[d][ee]amix=inputs=2:normalize=0:duration=first[m]", "-map", "[m]", raw])
else:
    run(["ffmpeg", "-y", "-v", "error", "-i", music, "-af",
         "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,aresample=44100,aformat=channel_layouts=stereo", raw])
rd = dur(raw)
looped = OUT + r"\bed_loop.wav"
if rd >= MS - 0.5:
    run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-t", str(MS), looped])
else:
    k = math.ceil((MS + 6) / (rd - 2)) + 1
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for _ in range(k):
        cmd += ["-i", raw]
    parts, prev = [], "[0:a]"
    for i in range(1, k):
        parts.append(f"{prev}[{i}:a]acrossfade=d=2:c1=tri:c2=tri[x{i}]")
        prev = f"[x{i}]"
    cmd += ["-filter_complex", ";".join(parts), "-map", prev, "-t", str(MS), looped]
    run(cmd)
bed = OUT + r"\bed_120s.wav"
loudnorm(looped, bed, f",afade=t=out:st={MS - 8}:d=8,aresample=44100")
print("music", os.path.basename(music), "raw", round(rd, 1), "s ->", MS, "s")

# 3) voice normalised to -16 LUFS (two pass), music ducked by the voice, both start at 0:00
voice = OUT + r"\voice_norm.wav"
loudnorm(narr, voice, ",aresample=44100,aformat=channel_layouts=stereo")
mix = OUT + r"\audio.m4a"
run(["ffmpeg", "-y", "-v", "error", "-i", voice, "-i", bed, "-filter_complex",
     "[0:a]asplit=2[n][sc];[1:a]aformat=channel_layouts=stereo[b];"
     "[b][sc]sidechaincompress=threshold=0.02:ratio=4:attack=30:release=400:makeup=1[m];[n][m]amix=inputs=2:normalize=0:duration=first[a]",
     "-map", "[a]", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", mix])

# 4) mux
final = OUT + rf"\bogar-{vn}-final.mp4"
run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", mix, "-map", "0:v", "-map", "1:a", "-c", "copy", "-t", f"{TOTAL:.3f}",
     "-movflags", "+faststart", final])
for lang in ("ta", "en"):
    s = V + rf"\bogar-{vn}.{lang}.srt"
    if os.path.exists(s):
        open(OUT + rf"\bogar-{vn}.{lang}.srt", "wb").write(open(s, "rb").read())
print("FINAL", final, round(dur(final), 2), "s;", round(os.path.getsize(final) / 1e6), "MB")
