"""Narration for the 60-second Antarctica cold-open test.

Each line is synthesised on its own and placed at an explicit start time, so the
voice lands on the animation beats in src/Ep01Open.tsx rather than being timed
by luck. Prints a fit table -- if a line overruns its slot it says so, loudly.

Voice is the user's locked choice (2026-10-13): en-US-ChristopherNeural, mastered.

    .venv\\Scripts\\python tools\\ep01_open_audio.py
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "new-explainer-channel", "ep01-antarctica", "open_test")
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"

VOICE, RATE, PITCH = "en-US-ChristopherNeural", "-8%", "-2Hz"
# render.py applies loudnorm to the final mix, so the voice chain stops short of it
MASTER = ("highpass=f=75,"
          "equalizer=f=130:t=q:w=1.2:g=2.5,"
          "equalizer=f=3200:t=q:w=2:g=1.5,"
          "acompressor=threshold=-18dB:ratio=3:attack=10:release=180:makeup=2")

# Narration lines, in order. Start times are NOT hand-authored: they are computed
# sequentially from each line's real synthesised length plus GAP, then written to
# beats.json and passed into the Remotion composition as props -- so the picture
# is cut to the voice instead of the voice being squeezed into guessed slots.
GAP = 0.38
LINES = [
    "You know this shape. The white continent on every map.",
    "Almost none of it is land.",
    "It is ice. On average, nearly two kilometres of it. In places, more than four.",
    "Enough to bury mountain ranges whole.",
    "Now take the ice away.",
    "In the east, what you expected. Rock, highlands, mountains nobody has ever seen.",
    "But in the west, the ground keeps going down. Past the shoreline. Past sea level.",
    "Hundreds of metres below. In one trough, deeper than any land on Earth.",
    "The weight of the ice has pressed the crust of the planet down beneath it.",
    "So the shape you have known all your life is not a coastline. It is the shape of the ice.",
]
HEAD = 1.2   # beat of silence before the first word
TAIL = 1.2   # after the last word


async def say(text, path):
    """Synthesize one line. Asks for WordBoundary so captions can be word-exact later."""
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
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
    for i, text in enumerate(LINES):
        p = os.path.join(OUT, f"line{i:02d}.mp3")
        words = await say(text, p)
        d = dur(p)
        starts.append(round(t, 3))
        print(f"{i:>3} {t:>7.2f} {d:>6.2f}  {text[:58]}")
        parts.append((p, t))
        all_words += [{**w, "offset_s": round(w["offset_s"] + t, 3), "line": i} for w in words]
        t += d + GAP

    total = round(t - GAP + TAIL, 2)

    # place every line on one silent bed at its computed start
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

    # what the picture is cut to: one start per line, plus the total runtime
    beats = {"dur": total, "S": starts}
    with open(os.path.join(OUT, "beats.json"), "w", encoding="utf-8") as fh:
        json.dump(beats, fh, indent=1)
    with open(os.path.join(OUT, "words.json"), "w", encoding="utf-8") as fh:
        json.dump(all_words, fh, indent=1)

    words_n = sum(len(l.split()) for l in LINES)
    print(f"\nnarration: {narration}  ({dur(narration):.2f}s)")
    print(f"beats:     dur={total}s  S={starts}")
    print(f"words:     {words_n} spoken, {len(all_words)} word timings")
    print(f"pace:      {words_n / (total - HEAD - TAIL) * 60:.0f} wpm of actual speech")
    if total > 66:
        print(f"\nWARNING: {total:.1f}s is well past the 60s target; trim LINES.")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
