"""Narration for Unsolved Universe "What Would an Alien Even Be?" (Part 1 / Part 2).

Same architecture and voice as tools/cosmic_ep03_audio.py: every cue is synthesised on its own
(en-US-ChristopherNeural, -8%, -2Hz, mastered), placed at HEAD + running offset, and the word timings
are saved so shots and captions can be cut to the real voice.

    .venv\\Scripts\\python tools\\alien_audio.py 1      # Part 1  (use 2 for Part 2)
Source text: the "## CUE" blocks of PARTn_NARRATION_AND_FLOW.md (the paragraph before PROMPT:/REAL:).
Outputs (in <project>/partN/audio): lineNNN.mp3, narration.mp3, beats.json, words.json.
"""
import asyncio, json, os, re, shutil, subprocess, sys
import edge_tts

PROJ = r"D:\Claude Project\Unsolved Universe\what-is-an-alien"
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"
VOICE, RATE, PITCH = "en-US-ChristopherNeural", "-8%", "-2Hz"
MASTER = ("highpass=f=75,equalizer=f=130:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=2:g=1.5,"
          "acompressor=threshold=-18dB:ratio=3:attack=10:release=180:makeup=2")
GAP, HEAD, TAIL = 0.38, 1.2, 1.5


def cues(part):
    f = os.path.join(PROJ, f"PART{part}_NARRATION_AND_FLOW.md")
    if not os.path.exists(f):
        f = os.path.join(PROJ, f"PART{part}_NARRATION.md")
    t = open(f, encoding="utf-8").read()
    out = []
    for m in re.finditer(r"## (CUE [^\n]*)\n(.*?)\n(?:PROMPT|REAL|MUSIC):", t, re.S):
        out.append((m.group(1).strip(), " ".join(m.group(2).split())))
    return out


async def say(text, path):
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    words = []
    with open(path, "wb") as fh:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                fh.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"text": ch["text"], "offset_s": ch["offset"] / 1e7, "duration_s": ch["duration"] / 1e7})
    return words


def dur(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


async def main(part):
    out = os.path.join(PROJ, f"part{part}", "audio")
    os.makedirs(out, exist_ok=True)
    items = cues(part)
    parts, all_words, starts, t = [], [], [], HEAD
    print(f"{'#':>3} {'start':>7} {'len':>6}  cue")
    for i, (label, text) in enumerate(items):
        p = os.path.join(out, f"line{i:03d}.mp3")
        words = await say(text, p)
        d = dur(p)
        starts.append(round(t, 3))
        print(f"{i:>3} {t:>7.2f} {d:>6.2f}  {label}: {text[:50]}")
        parts.append((p, t))
        all_words += [{**w, "offset_s": round(w["offset_s"] + t, 3), "line": i} for w in words]
        t += d + GAP
    total = round(t - GAP + TAIL, 2)
    inputs, filt, labels = [], "", []
    for i, (p, s) in enumerate(parts):
        inputs += ["-i", p]
        filt += f"[{i}:a]aresample=24000,adelay={int(s*1000)}|{int(s*1000)}[d{i}];"
        labels.append(f"[d{i}]")
    filt += ("".join(labels) + f"amix=inputs={len(parts)}:duration=longest:normalize=0,{MASTER},apad,atrim=0:{total},"
             "loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    nar = os.path.join(out, "narration.mp3")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", filt,
                    "-map", "[out]", "-b:a", "192k", nar], check=True)
    json.dump({"dur": total, "S": starts, "labels": [l for l, _ in items]}, open(os.path.join(out, "beats.json"), "w"), indent=1)
    json.dump(all_words, open(os.path.join(out, "words.json"), "w", encoding="utf-8"), indent=1)
    n = sum(len(x.split()) for _, x in items)
    print(f"\nnarration: {nar} ({dur(nar):.2f}s)\nwords: {n}  pace: {n/(total-HEAD-TAIL)*60:.0f} wpm\nlength: {total/60:.2f} min")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        PROJ = sys.argv[2]          # another project folder, e.g. D:/Claude Project/Unsolved Universe/warp-drive-ledger
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 1))
