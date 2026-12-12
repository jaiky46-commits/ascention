"""English documentary narrator samples for the new explainer channel.

Renders the same real narration passage through every candidate edge-tts English
voice at documentary pacing, plus a lightly mastered variant of the strongest
few, and builds one 00_compare_all.mp3 with a spoken label before each sample --
that compare file is what the user actually listens to.

Also reports, per voice, whether it emits WordBoundary events. The Tamil voices
(ta-LK-Kumar, ta-IN-Pallavi, ta-IN-Valluvar) emit SentenceBoundary only, which
is why captions on the Tamil channels are sentence-level. If these English
voices emit WordBoundary, this channel can have genuinely word-accurate
captions -- a real upgrade, not a workaround.

    .venv\\Scripts\\python tools\\en_voice_samples.py

Writes output/voice_samples/english/.
"""
import asyncio
import os
import shutil
import subprocess
import sys

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "voice_samples", "english")
FFMPEG = shutil.which("ffmpeg") or os.path.expandvars(
    r"%LOCALAPPDATA%\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe")

# A real passage, not filler: an opening hook, a line dense with numbers, a
# proper noun, a question, and a withheld reveal -- the four things that
# actually break a TTS narrator.
PASSAGE = (
    "In the second century, somewhere on the Kaveri river, someone solved a problem "
    "that still has not been improved on. "
    "Eighteen hundred years later, three hundred and twenty metres of uncut stone are "
    "still standing, and still feeding two and a half million acres of farmland. "
    "It should have failed. Every modern dam built on a sediment-heavy river eventually does. "
    "So why didn't this one? "
    "The answer isn't ancient genius. It's that this structure was never trying to hold "
    "the river back at all."
)

ANNOUNCER = "en-US-JennyNeural"

# (key, voice, rate, pitch, note) -- documentary pacing: slightly slower than
# default, pitch nudged down for weight. Microsoft's own category metadata is in
# the note; "News, Novel" voices are the long-form read voices.
VOICES = [
    ("01_christopher", "en-US-ChristopherNeural",        "-8%",  "-2Hz", "US, News/Novel, Reliable + Authority"),
    ("02_ryan_gb",     "en-GB-RyanNeural",               "-8%",  "-2Hz", "British, the BBC-style read"),
    ("03_andrew",      "en-US-AndrewMultilingualNeural",  "-6%",  "-2Hz", "US, Warm + Confident + Authentic, newest model"),
    ("04_steffan",     "en-US-SteffanNeural",            "-8%",  "-2Hz", "US, News/Novel, Rational"),
    ("05_guy",         "en-US-GuyNeural",                "-10%", "-3Hz", "US, News/Novel, Passion"),
    ("06_thomas_gb",   "en-GB-ThomasNeural",             "-8%",  "-2Hz", "British, formal and precise"),
    ("07_eric",        "en-US-EricNeural",               "-8%",  "-2Hz", "US, News/Novel, Rational"),
    ("08_brian",       "en-US-BrianMultilingualNeural",  "-6%",  "-2Hz", "US, Approachable + Sincere, newest model"),
]

# Light documentary mastering: trim rumble, add chest warmth and a touch of
# presence, even out the dynamics, normalise to a broadcast-ish target. Kept
# subtle on purpose -- the channel standard is no heavy voice FX.
MASTER = ("highpass=f=75,"
          "equalizer=f=130:t=q:w=1.2:g=2.5,"
          "equalizer=f=3200:t=q:w=2:g=1.5,"
          "acompressor=threshold=-18dB:ratio=3:attack=10:release=180:makeup=2,"
          "loudnorm=I=-16:TP=-1.5:LRA=11")
MASTER_KEYS = ["01_christopher", "02_ryan_gb", "03_andrew"]


async def say(text, voice, path, rate="+0%", pitch="+0Hz"):
    """Synthesize to path. Returns (word_boundary_count, sentence_boundary_count)."""
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    words = sentences = 0
    with open(path, "wb") as fh:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fh.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words += 1
            elif chunk["type"] == "SentenceBoundary":
                sentences += 1
    return words, sentences


def ff(*args):
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


def dur(path):
    probe = (shutil.which("ffprobe")
             or os.path.join(os.path.dirname(FFMPEG), "ffprobe.exe"))
    out = subprocess.run([probe, "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


async def main():
    os.makedirs(OUT, exist_ok=True)
    rows, parts = [], []

    for key, voice, rate, pitch, note in VOICES:
        raw = os.path.join(OUT, key + ".mp3")
        words, sents = await say(PASSAGE, voice, raw, rate, pitch)
        rows.append((key, voice, rate, pitch, note, words, sents, dur(raw)))
        print(f"  {key:16s} {voice:34s} {dur(raw):5.1f}s  "
              f"WordBoundary={words:4d} SentenceBoundary={sents:3d}")

        label = os.path.join(OUT, f".label_{key}.mp3")
        spoken = key.split("_", 1)[1].replace("_", " ")
        await say(f"Sample {int(key.split('_')[0])}. {spoken}.", ANNOUNCER, label)
        parts += [label, raw]

        if key in MASTER_KEYS:
            mastered = os.path.join(OUT, key + "_mastered.mp3")
            ff("-i", raw, "-af", MASTER, "-b:a", "192k", mastered)
            mlabel = os.path.join(OUT, f".label_{key}_m.mp3")
            await say("Same voice, with documentary mastering.", ANNOUNCER, mlabel)
            parts += [mlabel, mastered]
            print(f"  {key:16s} mastered -> {os.path.basename(mastered)}")

    listfile = os.path.join(OUT, ".concat.txt")
    with open(listfile, "w", encoding="utf-8") as fh:
        for p in parts:
            fh.write("file '" + p.replace("\\", "/") + "'\n")
    compare = os.path.join(OUT, "00_compare_all.mp3")
    ff("-f", "concat", "-safe", "0", "-i", listfile, "-b:a", "192k", compare)

    with open(os.path.join(OUT, "REPORT.md"), "w", encoding="utf-8") as fh:
        fh.write("# English documentary narrator samples\n\n")
        fh.write("Listen to `00_compare_all.mp3` first.\n\n")
        fh.write(f"Passage used:\n\n> {PASSAGE}\n\n")
        fh.write("| file | voice | rate | pitch | character | secs | WordBoundary | SentenceBoundary |\n")
        fh.write("|---|---|---|---|---|---|---|---|\n")
        for key, voice, rate, pitch, note, words, sents, d in rows:
            fh.write(f"| {key}.mp3 | `{voice}` | {rate} | {pitch} | {note} | "
                     f"{d:.1f} | {words} | {sents} |\n")
        wpm = len(PASSAGE.split()) / (sum(r[7] for r in rows) / len(rows)) * 60
        fh.write(f"\nPassage is {len(PASSAGE.split())} words; mean sample "
                 f"{sum(r[7] for r in rows)/len(rows):.1f}s = **{wpm:.0f} words/min**. "
                 f"At that pace a 16-minute episode needs **~{wpm*16:.0f} words**.\n")
        fh.write("\nMastered variants (`*_mastered.mp3`): "
                 + MASTER.replace(",", ",\n  ") + "\n")

    print(f"\ncompare file: {compare}")
    print(f"report:       {os.path.join(OUT, 'REPORT.md')}")


if __name__ == "__main__":
    if not FFMPEG or not os.path.exists(FFMPEG if os.path.isabs(FFMPEG) else shutil.which("ffmpeg") or ""):
        sys.exit("ffmpeg not found; run through mv.cmd or put ffmpeg on PATH")
    asyncio.run(main())
