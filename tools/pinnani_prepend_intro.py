r"""Attach the Pinnani intro to a finished episode and shift its subtitles.

    .\.venv\Scripts\python tools\pinnani_prepend_intro.py "D:\Claude Project\Pinnani\ep01-ambassador"
Reads  <ep>\render\pinnani-<slug>.mp4 (+ .ta.srt / .en.srt), brand\pinnani_intro.mp4.
Writes <ep>\final\<slug>.mp4 and <slug>.ta.srt / <slug>.en.srt shifted by the intro length (upload these).
Same encoder settings as the render, so the join is a stream copy (seconds, no quality loss). If the
two files' video/audio parameters differ, it re-encodes with the concat filter instead (~1x video length).
"""
import os
import re
import subprocess
import sys

BRAND = r"D:\Claude Project\Pinnani\brand"
INTRO = os.path.join(BRAND, "pinnani_intro.mp4")


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_name,profile,level,pix_fmt,width,height,r_frame_rate,sample_rate,channels:format=duration",
                          "-of", "compact", path], capture_output=True, text=True, check=True).stdout
    return out.strip()


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True, check=True).stdout.strip())


def shift_srt(src, dst, secs):
    def ts(m):
        h, mi, s, ms = map(int, m.groups())
        t = h * 3600 + mi * 60 + s + ms / 1000 + secs
        ms2 = int(round(t * 1000))
        return f"{ms2 // 3600000:02d}:{ms2 // 60000 % 60:02d}:{ms2 // 1000 % 60:02d},{ms2 % 1000:03d}"
    text = open(src, encoding="utf-8").read()
    text = re.sub(r"(\d\d):(\d\d):(\d\d),(\d\d\d)", ts, text)
    open(dst, "w", encoding="utf-8").write(text)


def main():
    ep = sys.argv[1].rstrip("/\\")
    base = os.path.basename(ep)
    main_mp4 = os.path.join(ep, "render", f"pinnani-{base}.mp4")
    final_dir = os.path.join(ep, "final")
    os.makedirs(final_dir, exist_ok=True)
    out = os.path.join(final_dir, f"{base}.mp4")
    d_intro = duration(INTRO)

    def sig(path):
        return [l for l in probe(path).splitlines() if l.startswith("stream")]
    a, b = sig(INTRO), sig(main_mp4)
    strip = lambda l: l  # compare the whole stream lines (codec, profile, level, size, fps, rate, channels)
    same = len(a) == len(b) and all(strip(x) == strip(y) for x, y in zip(a, b))
    print("intro  :", a)
    print("episode:", b)
    if same:
        lst = os.path.join(final_dir, "concat.txt")
        with open(lst, "w", encoding="utf-8") as f:
            f.write(f"file '{INTRO}'\nfile '{main_mp4}'\n".replace("\\", "/"))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        "-movflags", "+faststart", out], check=True)
        os.remove(lst)
        print("joined by stream copy")
    else:
        print("parameters differ -> re-encoding with the concat filter")
        filt = ("[0:a]aformat=sample_rates=44100:channel_layouts=stereo[a0];[1:a]aformat=sample_rates=44100:channel_layouts=stereo[a1];"
                "[0:v][a0][1:v][a1]concat=n=2:v=1:a=1[v][a]")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", INTRO, "-i", main_mp4, "-filter_complex", filt,
                        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", out], check=True)
    for lang in ("ta", "en"):
        src = os.path.join(ep, "render", f"pinnani-{base}.{lang}.srt")
        if os.path.exists(src):
            shift_srt(src, os.path.join(final_dir, f"{base}.{lang}.srt"), d_intro)
    print(f"final: {out}  {duration(out) / 60:.2f} min (episode {duration(main_mp4) / 60:.2f} + intro {d_intro:.2f} s)")


if __name__ == "__main__":
    main()
