"""Post-render sync check: every subtitle must start while Kumar is speaking, never inside a silence
(a caption that appears before its words is the "lag" the user does not accept). Checks the .ta.srt
and, when present, the .en.srt against the finished video's own audio. Exit code 1 on any problem.

    .venv\\Scripts\\python tools\\sync_check.py <slug> [<slug> ...]      (needs ffmpeg on PATH)
"""
import os
import re
import subprocess
import sys

TOLERANCE_S = 0.25  # a caption may lead its first word by at most this much


def _ts(x):
    h, m, s = x.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def check(slug):
    d = f"output/{slug}/"
    if not os.path.isdir(d):
        d = f"output/Completed/{slug}/"
    mp4 = d + f"{slug}.mp4"
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4, "-vn", "-af", "silencedetect=n=-35dB:d=0.25",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    sil = list(zip([float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)],
                   [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]))
    ok = True
    for lang in ("ta", "en"):
        srt = d + f"{slug}.{lang}.srt"
        if not os.path.exists(srt):
            continue
        starts = [_ts(a) for a in re.findall(r"(\d\d:\d\d:\d\d,\d+) -->", open(srt, encoding="utf-8").read())]
        early = [(round(s, 2), round(e - s, 2)) for s in starts for a, e in sil if a + 0.05 < s < e - TOLERANCE_S]
        print(f"{slug} {lang}: {len(starts)} subtitles, " + (f"EARLY at {early}" if early else "all start on speech"))
        ok &= not early
    return ok


if __name__ == "__main__":
    results = [check(s) for s in sys.argv[1:]]
    sys.exit(0 if all(results) else 1)
