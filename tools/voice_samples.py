"""Renders the same ~30s Tamil hook in several voice styles (with the channel's
drone underneath) so the user can pick the narration voice for upcoming videos.

"flat" = one rate/pitch for the whole passage (how videos were made so far).
"dynamic" = per-sentence rate/pitch changes + deliberate pauses: faster on the
surprise, a lift on the question, slower on the reveal -- a storyteller's rhythm.

    .venv\\Scripts\\python tools\\voice_samples.py
Writes output/voice_samples/NN_<style>.mp3 and 00_compare_all.mp3.
"""
import asyncio
import os
import subprocess

import edge_tts

OUT = "output/voice_samples"
WORK = "work/voice_samples"
DRONE = "music/spiritual_pad.mp3"

# (text, rate delta %, pitch delta Hz, pause after ms)
SCRIPT = [
    ("ஒரு கோயில்.", -10, -2, 500),
    ("ஆயிரத்து நூறு ஆண்டுகளாக, கும்பகோணத்தின் நடுவில், அமைதியாக நிற்கிறது.", 0, 0, 450),
    ("ஆனால், தினமும் ஆயிரக்கணக்கான மக்கள் அதைக் கவனிக்காமலே கடந்து போகிறார்கள்!", 8, 3, 600),
    ("ஏன் தெரியுமா?", -5, 6, 900),
    ("இந்தக் கோயிலின் சுவர்களில்... மனித உயரத்தில்... சிற்பங்கள் நிற்கின்றன.", -8, -3, 550),
    ("அவர்கள் யார்? அவர்களைச் செதுக்கியது யார்? எதற்காக?", 3, 4, 800),
    ("வாருங்கள்... அந்த ரகசியத்தை இன்று ஒன்றாகப் பார்ப்போம்.", -5, -2, 0),
]

HEAVY_ECHO = "bass=g=3:f=120,aecho=0.8:0.75:45|85|140:0.28|0.18|0.10"
LIGHT_HALL = "bass=g=2:f=120,aecho=0.8:0.6:40|75:0.14|0.07"
CLEAR_WARM = "bass=g=2:f=150,treble=g=1.5:f=4000,aecho=0.8:0.5:30:0.07"

# (file name, English label, voice, base rate %, base pitch Hz, dynamic?, fx)
STYLES = [
    ("01_current_divine", "Sample 1. The current divine voice.", "ta-IN-ValluvarNeural", -20, -14, False, HEAVY_ECHO),
    ("02_valluvar_storyteller", "Sample 2. Valluvar, storyteller.", "ta-IN-ValluvarNeural", -8, -6, True, LIGHT_HALL),
    ("03_valluvar_documentary", "Sample 3. Valluvar, clear documentary.", "ta-IN-ValluvarNeural", -3, -2, True, CLEAR_WARM),
    ("04_kumar_storyteller", "Sample 4. Kumar, Sri Lankan Tamil.", "ta-LK-KumarNeural", -8, -4, True, LIGHT_HALL),
    ("05_surya_storyteller", "Sample 5. Surya, Malaysian Tamil.", "ta-MY-SuryaNeural", -8, -4, True, LIGHT_HALL),
    ("06_anbu_storyteller", "Sample 6. Anbu, Singapore Tamil.", "ta-SG-AnbuNeural", -8, -4, True, LIGHT_HALL),
    ("07_pallavi_female", "Sample 7. Pallavi, female storyteller.", "ta-IN-PallaviNeural", -5, 0, True, CLEAR_WARM),
]


def _pct(n):
    return f"{n:+d}%"


def _hz(n):
    return f"{n:+d}Hz"


async def _say(text, voice, rate, pitch, path):
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)


def _run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def render(name, voice, rate, pitch, dynamic, fx):
    parts = []
    for i, (text, dr, dp, pause) in enumerate(SCRIPT):
        r, p = (rate + dr, pitch + dp) if dynamic else (rate, pitch)
        mp3 = f"{WORK}/{name}_{i}.mp3"
        asyncio.run(_say(text, voice, _pct(r), _hz(p), mp3))
        # flat style keeps the TTS's own short gaps, like the videos so far
        parts.append((mp3, pause if dynamic else 250))
    inputs, filt = [], ""
    for i, (mp3, pause) in enumerate(parts):
        inputs += ["-i", mp3]
        filt += f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur={pause / 1000}[s{i}];"
    filt += "".join(f"[s{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[v];"
    filt += (f"[v]{fx},apad=pad_dur=1.5[n];[{len(parts)}:a]volume=-24dB[m];"
             f"[n][m]amix=inputs=2:duration=first:dropout_transition=2,"
             f"afade=t=in:d=0.5,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    out = f"{OUT}/{name}.mp3"
    _run(["ffmpeg", "-y", *inputs, "-stream_loop", "-1", "-i", DRONE, "-filter_complex", filt,
          "-map", "[out]", "-ar", "44100", "-ac", "2", "-b:a", "192k", out])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    seq = []
    for name, label, voice, rate, pitch, dynamic, fx in STYLES:
        out = render(name, voice, rate, pitch, dynamic, fx)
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
          f"{OUT}/00_compare_all.mp3"])
    print(f"{OUT}/00_compare_all.mp3")


if __name__ == "__main__":
    main()
