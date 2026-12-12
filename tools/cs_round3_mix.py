r"""Assembles round 3 (tools/cs_round3_samples.py) into
D:\Claude Project\Case Study Channel\voice_samples_round3\ with the round-1/2 pauses, bed and loudness.
    .\.venv\Scripts\python tools\cs_round3_mix.py   (ffmpeg on PATH)
"""
import asyncio
import os

import cs_parler_mix as pm
import cs_voice_samples as cs

pm.OUT = r"D:\Claude Project\Case Study Channel\voice_samples_round3"
SRC = "work/cs_round3"
STYLES = [
    ("i1_indic_male", "Sample R1. AI4Bharat, male studio voice.", "wav"),
    ("i2_indic_female", "Sample R2. AI4Bharat, female studio voice.", "wav"),
    ("g1_google", "Sample R3. Google, female.", "mp3"),
    ("s1_mms", "Sample R4. Meta, male. Non commercial only.", "wav"),
]


def main():
    os.makedirs(pm.OUT, exist_ok=True)
    os.makedirs(cs.WORK, exist_ok=True)
    cs.make_bed()
    files = []
    for key, label, ext in STYLES:
        out = pm.mix_parler(key, SRC, ext)
        lab = f"{cs.WORK}/{key}_label.mp3"
        asyncio.run(cs._say(label, "en-IN-PrabhatNeural", "+0%", "+0Hz", lab))
        files += [lab, out]
        print(out)
    inputs, filt = [], ""
    for i, f in enumerate(files):
        inputs += ["-i", f]
        filt += f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad=pad_dur=0.8[s{i}];"
    filt += "".join(f"[s{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1[out]"
    cs._run(["ffmpeg", "-y", *inputs, "-filter_complex", filt, "-map", "[out]", "-b:a", "192k",
             os.path.join(pm.OUT, "00_compare_all.mp3")])
    print("compare:", os.path.join(pm.OUT, "00_compare_all.mp3"))


if __name__ == "__main__":
    main()
