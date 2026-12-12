r"""Round 2 voice auditions ("more professional"): assembles the Indic Parler-TTS
sentences from tools/cs_parler_samples.py and renders Microsoft multilingual
voices reading Tamil, with the same pauses, pulse bed and loudness as round 1.

    .\.venv\Scripts\python tools\cs_parler_mix.py   (ffmpeg on PATH, as mv.cmd sets)
Writes D:\Claude Project\Case Study Channel\voice_samples_round2\.
"""
import asyncio
import os

import cs_voice_samples as cs

OUT = r"D:\Claude Project\Case Study Channel\voice_samples_round2"
PARLER = "work/cs_parler"
POLISH = "highpass=f=70,afftdn=nf=-30,bass=g=2:f=140,treble=g=1.5:f=4500,acompressor=threshold=-20dB:ratio=3"

PARLER_STYLES = [
    ("p1_jaya_anchor", "Sample P1. Jaya, professional anchor."),
    ("p2_kavitha_presenter", "Sample P2. Kavitha, documentary presenter."),
    ("p3_male_deep", "Sample P3. Male, deep documentary."),
    ("p4_male_anchor", "Sample P4. Male, business news anchor."),
]
# (file, label, voice, rate, pitch, fx) -- same tuple shape as cs.STYLES
MULTI_STYLES = [
    ("m1_andrew", "Sample M1. Andrew, multilingual male.", "en-US-AndrewMultilingualNeural", -4, -2, POLISH),
    ("m2_brian", "Sample M2. Brian, multilingual male.", "en-US-BrianMultilingualNeural", -4, -2, POLISH),
    ("m3_ava", "Sample M3. Ava, multilingual female.", "en-US-AvaMultilingualNeural", -3, 0, POLISH),
    ("m4_emma", "Sample M4. Emma, multilingual female.", "en-US-EmmaMultilingualNeural", -3, 0, POLISH),
]


def mix_parler(key, src=PARLER, ext="wav"):
    inputs, filt = [], ""
    for i, (_text, _r, _p, pause) in enumerate(cs.SCRIPT):
        inputs += ["-i", f"{src}/{key}/{i}.{ext}"]
        # trim Parler's trailing silence so our own pauses set the rhythm
        filt += (f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,areverse,"
                 f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                 f"apad=pad_dur={pause / 1000}[s{i}];")
    n = len(cs.SCRIPT)
    filt += "".join(f"[s{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[v];"
    filt += (f"[v]{POLISH},apad=pad_dur=1.5[n];[{n}:a]volume=-22dB[m];"
             f"[n][m]amix=inputs=2:duration=first:dropout_transition=2,"
             f"afade=t=in:d=0.3,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    out = os.path.join(OUT, f"{key}.mp3")
    cs._run(["ffmpeg", "-y", *inputs, "-stream_loop", "-1", "-i", cs.BED, "-filter_complex", filt,
             "-map", "[out]", "-ar", "44100", "-ac", "2", "-b:a", "192k", out])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(cs.WORK, exist_ok=True)
    cs.OUT = OUT
    cs.make_bed()
    seq = []
    for key, label in PARLER_STYLES:
        if not os.path.exists(f"{PARLER}/{key}/{len(cs.SCRIPT) - 1}.wav"):
            print("skip (not generated):", key)
            continue
        seq.append((key, label, mix_parler(key)))
    for name, label, voice, rate, pitch, fx in MULTI_STYLES:
        seq.append((name, label, cs.render(name, voice, rate, pitch, fx)))
    files = []
    for name, label, out in seq:
        lab = f"{cs.WORK}/{name}_label.mp3"
        asyncio.run(cs._say(label, "en-IN-PrabhatNeural", "+0%", "+0Hz", lab))
        files += [lab, out]
        print(out)
    inputs, filt = [], ""
    for i, f in enumerate(files):
        inputs += ["-i", f]
        filt += f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad=pad_dur=0.8[s{i}];"
    filt += "".join(f"[s{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1[out]"
    cs._run(["ffmpeg", "-y", *inputs, "-filter_complex", filt, "-map", "[out]", "-b:a", "192k",
             os.path.join(OUT, "00_compare_all.mp3")])
    print("compare:", os.path.join(OUT, "00_compare_all.mp3"))


if __name__ == "__main__":
    main()
