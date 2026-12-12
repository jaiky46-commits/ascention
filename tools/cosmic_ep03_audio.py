"""Full narration for Cosmic History Ep.3 -- "The Planet Still Inside You".

Same architecture as tools/ep01_open_audio.py: each line is synthesised on its
own and placed at a computed start time (HEAD + running offset), so later the
Remotion picture is cut to the real voice track instead of the voice being
squeezed into guessed slots. Voice is the user's locked choice (2026-10-13):
en-US-ChristopherNeural, mastered.

    .venv\\Scripts\\python tools\\cosmic_ep03_audio.py
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "new-explainer-channel", "cosmic-history", "ep03-the-planet-inside-you")
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"

VOICE, RATE, PITCH = "en-US-ChristopherNeural", "-8%", "-2Hz"
MASTER = ("highpass=f=75,"
          "equalizer=f=130:t=q:w=1.2:g=2.5,"
          "equalizer=f=3200:t=q:w=2:g=1.5,"
          "acompressor=threshold=-18dB:ratio=3:attack=10:release=180:makeup=2")

GAP = 0.38
HEAD = 1.2
TAIL = 1.5

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cosmic_ep03_lines_v2 import LINES  # v2: more engaging script, same voice
BREATH = 0.55  # extra pause before a line marked with a leading |

ANNOUNCER = ("en-US-GuyNeural", "+6%", "+0Hz")  # separate news-reader voice for the radio clip
# AM-radio sound: narrow band, squashed dynamics, light distortion (static is mixed in separately)
RADIO_FX = ("highpass=f=420,lowpass=f=3100,equalizer=f=1700:t=q:w=1:g=5,"
            "acompressor=threshold=-22dB:ratio=8:attack=3:release=60:makeup=4,"
            "acrusher=bits=9:mode=log:aa=1:samples=2:mix=0.5")


async def say(text, path, voice=None, rate=None, pitch=None):
    comm = edge_tts.Communicate(text, voice or VOICE, rate=rate or RATE, pitch=pitch or PITCH, boundary="WordBoundary")
    words = []
    with open(path, "wb") as fh:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                fh.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"text": ch["text"],
                              "offset_s": ch["offset"] / 1e7,
                              "duration_s": ch["duration"] / 1e7})
    return words


def dur(path):
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


async def main():
    os.makedirs(OUT, exist_ok=True)
    parts, all_words, starts = [], [], []
    t = HEAD

    print(f"{'#':>3} {'start':>7} {'len':>6}  line")
    for i, item in enumerate(LINES):
        p = os.path.join(OUT, f"line{i:03d}.mp3")
        breath = isinstance(item, str) and item.startswith("|")
        if breath: item = item[1:]; t += BREATH
        segs = item if isinstance(item, list) else [("norm", item)]
        text = " ".join(s[1] for s in segs)
        if len(segs) == 1 and segs[0][0] == "norm":
            words = await say(text, p)
        else:
            words, seg_files, off = [], [], 0.0
            for k, (fx, stext) in enumerate(segs):
                sp = os.path.join(OUT, f"line{i:03d}_s{k}.mp3")
                raw = sp.replace(".mp3", "_raw.mp3")
                if fx == "announcer":
                    sw = await say(stext, raw, *ANNOUNCER)
                else:
                    sw = await say(stext, raw)
                if fx in ("radio", "announcer"):
                    # static bed + squelch click at the start, then the band-limited voice
                    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", raw,
                                    "-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.05:sample_rate=24000",
                                    "-filter_complex",
                                    f"[0:a]aresample=24000,adelay=220|220,{RADIO_FX}[v];"
                                    "[1:a]highpass=f=700,lowpass=f=5500,volume=0.9[n];"
                                    "[v][n]amix=inputs=2:duration=first:weights='1 0.42':normalize=0,"
                                    "afade=t=in:d=0.04,apad=pad_dur=0.25[o]",
                                    "-map", "[o]", "-b:a", "192k", sp], check=True)
                    lead = 0.22
                else:
                    shutil.copy(raw, sp)
                    lead = 0.0
                sd = dur(sp)
                words += [{**w, "offset_s": w["offset_s"] + off + lead} for w in sw]
                seg_files.append(sp)
                off += sd + 0.12
            fl = []
            for k, sp in enumerate(seg_files):
                fl += ["-i", sp]
            cf = "".join(f"[{k}:a]aresample=24000,apad=pad_dur=0.12[a{k}];" for k in range(len(seg_files)))
            cf += "".join(f"[a{k}]" for k in range(len(seg_files))) + f"concat=n={len(seg_files)}:v=0:a=1[o]"
            subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *fl, "-filter_complex", cf,
                            "-map", "[o]", "-b:a", "192k", p], check=True)
        d = dur(p)
        starts.append(round(t, 3))
        print(f"{i:>3} {t:>7.2f} {d:>6.2f}  {text[:58]}")
        parts.append((p, t))
        all_words += [{**w, "offset_s": round(w["offset_s"] + t, 3), "line": i} for w in words]
        t += d + GAP

    total = round(t - GAP + TAIL, 2)

    inputs, filt, labels = [], "", []
    for i, (p, start) in enumerate(parts):
        inputs += ["-i", p]
        filt += f"[{i}:a]aresample=24000,adelay={int(start*1000)}|{int(start*1000)}[d{i}];"
        labels.append(f"[d{i}]")
    filt += ("".join(labels) + f"amix=inputs={len(parts)}:duration=longest:normalize=0,"
             f"{MASTER},apad,atrim=0:{total},"
             "loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    narration = os.path.join(OUT, "narration.mp3")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *inputs,
                    "-filter_complex", filt, "-map", "[out]", "-b:a", "192k", narration],
                   check=True)

    beats = {"dur": total, "S": starts}
    with open(os.path.join(OUT, "beats.json"), "w", encoding="utf-8") as fh:
        json.dump(beats, fh, indent=1)
    with open(os.path.join(OUT, "words.json"), "w", encoding="utf-8") as fh:
        json.dump(all_words, fh, indent=1)

    words_n = sum(len((" ".join(s[1] for s in l) if isinstance(l, list) else l).split()) for l in LINES)
    print(f"\nnarration: {narration}  ({dur(narration):.2f}s)")
    print(f"beats:     dur={total}s  S={starts}")
    print(f"words:     {words_n} spoken, {len(all_words)} word timings")
    print(f"pace:      {words_n / (total - HEAD - TAIL) * 60:.0f} wpm of actual speech")
    print(f"length:    {total/60:.2f} minutes")


if __name__ == "__main__":
    asyncio.run(main())
