r"""Voice auditions for the new Tamil case-study channel.

Same ~35s business case-study hook (Nokia) in every Tamil edge-tts voice, read in
an explainer rhythm (per-sentence rate/pitch shifts + pauses), over a quiet
documentary pulse bed synthesized with ffmpeg.

    .venv\Scripts\python tools\cs_voice_samples.py
Writes D:\Claude Project\Case Study Channel\voice_samples\NN_<voice>.mp3 and 00_compare_all.mp3.
"""
import asyncio
import os
import subprocess

import edge_tts

OUT = r"D:\Claude Project\Case Study Channel\voice_samples"
WORK = "work/cs_voice_samples"
BED = f"{WORK}/pulse_bed.mp3"

# (text, rate delta %, pitch delta Hz, pause after ms)
SCRIPT = [
    ("2007.", -10, -2, 450),
    ("உலகில் விற்கப்பட்ட ஒவ்வொரு பத்து மொபைல் போன்களில், கிட்டத்தட்ட நான்கு நோக்கியா.", 0, 0, 450),
    ("யாராலும் தொட முடியாத ராஜா.", -6, -3, 600),
    ("ஆனால் வெறும் ஆறு வருடங்களில், அதே நிறுவனம் தன் போன் வியாபாரத்தையே விற்க வேண்டிய நிலைக்கு வந்தது!", 8, 3, 650),
    ("எப்படி?", -5, 6, 800),
    ("தவறு தொழில்நுட்பத்தில் இல்லை... முடிவுகளில் இருந்தது.", -8, -3, 550),
    ("இன்றைய கேஸ் ஸ்டடியில், அந்த முடிவுகளை ஒவ்வொன்றாகப் பிரித்துப் பார்ப்போம்.", -2, -1, 0),
]

CLEAR = "highpass=f=70,bass=g=2:f=150,treble=g=1.5:f=4000"
STUDIO = "highpass=f=70,bass=g=3:f=130,treble=g=1:f=5000,aecho=0.8:0.4:25:0.05"

# (file, English label, voice, base rate %, base pitch Hz, fx)
STYLES = [
    ("01_valluvar_anchor", "Sample 1. Valluvar, India, confident anchor.", "ta-IN-ValluvarNeural", +2, -2, CLEAR),
    ("02_valluvar_deep", "Sample 2. Valluvar, India, deep documentary.", "ta-IN-ValluvarNeural", -6, -8, STUDIO),
    ("03_pallavi", "Sample 3. Pallavi, India, female explainer.", "ta-IN-PallaviNeural", -2, 0, CLEAR),
    ("04_kumar", "Sample 4. Kumar, Sri Lanka, storyteller.", "ta-LK-KumarNeural", -5, -4, STUDIO),
    ("05_saranya", "Sample 5. Saranya, Sri Lanka, female.", "ta-LK-SaranyaNeural", -3, 0, CLEAR),
    ("06_surya", "Sample 6. Surya, Malaysia, male.", "ta-MY-SuryaNeural", -4, -3, STUDIO),
    ("07_kani", "Sample 7. Kani, Malaysia, female.", "ta-MY-KaniNeural", -3, 0, CLEAR),
    ("08_anbu", "Sample 8. Anbu, Singapore, male.", "ta-SG-AnbuNeural", -4, -3, STUDIO),
    ("09_venba", "Sample 9. Venba, Singapore, female.", "ta-SG-VenbaNeural", -3, 0, CLEAR),
]


async def _say(text, voice, rate, pitch, path):
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)


def _run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def make_bed():
    # low A pulse + soft fifth, gently throbbing: neutral "documentary tension" bed
    _run(["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=f=55:d=60", "-f", "lavfi", "-i", "sine=f=82.4:d=60",
          "-f", "lavfi", "-i", "sine=f=220:d=60", "-filter_complex",
          "[0][1][2]amix=inputs=3:weights=1 0.6 0.15,tremolo=f=1.6:d=0.5,lowpass=f=900,"
          "afade=t=in:d=2[out]", "-map", "[out]", "-ac", "2", "-b:a", "192k", BED])


def render(name, voice, rate, pitch, fx):
    parts = []
    for i, (text, dr, dp, pause) in enumerate(SCRIPT):
        mp3 = f"{WORK}/{name}_{i}.mp3"
        asyncio.run(_say(text, voice, f"{rate + dr:+d}%", f"{pitch + dp:+d}Hz", mp3))
        parts.append((mp3, pause))
    inputs, filt = [], ""
    for i, (mp3, pause) in enumerate(parts):
        inputs += ["-i", mp3]
        filt += f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur={pause / 1000}[s{i}];"
    filt += "".join(f"[s{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[v];"
    filt += (f"[v]{fx},apad=pad_dur=1.5[n];[{len(parts)}:a]volume=-22dB[m];"
             f"[n][m]amix=inputs=2:duration=first:dropout_transition=2,"
             f"afade=t=in:d=0.3,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    out = os.path.join(OUT, f"{name}.mp3")
    _run(["ffmpeg", "-y", *inputs, "-stream_loop", "-1", "-i", BED, "-filter_complex", filt,
          "-map", "[out]", "-ar", "44100", "-ac", "2", "-b:a", "192k", out])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    make_bed()
    seq = []
    for name, label, voice, rate, pitch, fx in STYLES:
        out = render(name, voice, rate, pitch, fx)
        lab = f"{WORK}/{name}_label.mp3"
        asyncio.run(_say(label, "en-IN-PrabhatNeural", "+0%", "+0Hz", lab))
        seq += [lab, out]
        print(out)
    inputs, filt = [], ""
    for i, f in enumerate(seq):
        inputs += ["-i", f]
        filt += f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad=pad_dur=0.8[s{i}];"
    filt += "".join(f"[s{i}]" for i in range(len(seq))) + f"concat=n={len(seq)}:v=0:a=1[out]"
    _run(["ffmpeg", "-y", *inputs, "-filter_complex", filt, "-map", "[out]", "-b:a", "192k",
          os.path.join(OUT, "00_compare_all.mp3")])
    print("compare:", os.path.join(OUT, "00_compare_all.mp3"))


if __name__ == "__main__":
    main()
