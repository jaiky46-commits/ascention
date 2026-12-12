"""Four Tamil female narrator samples for the Nathamuni story, each with a light music bed and SFX,
so the user can pick a voice (voice only: no video).

Voices: the four edge-tts Tamil female voices. Same passage for all (the Nathamuni hook).
Music: the channel's own tanpura drone (music/spiritual_pad.mp3, D Sa-Pa) plus a soft synthesized
veena-like pluck melody in Mohanam (D E F# A B), ducked under the voice. SFX are synthesized here
(temple bell, palm-leaf rustle, whoosh, low impact): no third-party recordings.

    .venv\\Scripts\\python tools\\female_voice_samples.py      (needs ffmpeg on PATH)
Writes output/nathamuni/voice_samples/<n>_<voice>.mp3
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline import ledger, tts  # noqa: E402

SR = 44100
OUT = "output/nathamuni/voice_samples/"
WORK = "work/_female_samples/"
DRONE = "music/spiritual_pad.mp3"
VOICES = [  # (file label, voice, rate, pitch)
    ("1_Pallavi_India", "ta-IN-PallaviNeural", "-6%", "+0Hz"),
    ("2_Saranya_SriLanka", "ta-LK-SaranyaNeural", "-6%", "+0Hz"),
    ("3_Kani_Malaysia", "ta-MY-KaniNeural", "-6%", "+0Hz"),
    ("4_Venba_Singapore", "ta-SG-VenbaNeural", "-6%", "+0Hz"),
]
# the Nathamuni hook, line by line; sfx fires at the start of its line
LINES = [
    ("ஒரு நிமிடம் யோசித்துப் பாருங்கள்…", "bell"),
    ("இன்று ஆயிரக்கணக்கான கோயில்களில் ஒலிக்கும்… 4000 தமிழ் பாசுரங்கள்…", None),
    ("ஒருகாலத்தில்… முழுவதுமாக மறைந்து போயிருந்தால்?", "whoosh"),
    ("ஒரு பாடலும் கிடைக்காமல்… ஒரு ஓலைச்சுவடியும் இல்லாமல்… அந்தப் பாடல்களை அறிந்தவர்கள் கூட இல்லாமல் போயிருந்தால்?", "rustle"),
    ("அப்படியென்றால்… இன்று நாம் கேட்கும் அந்த 4000 பாசுரங்கள்… மீண்டும் நம்மிடம் எப்படி வந்தது?", None),
    ("யார் அந்த மனிதர்? தொலைந்து போன ஒரு மிகப்பெரிய தமிழ் ஆன்மீகப் பொக்கிஷத்தைத் தேடி… ஊர் ஊராகச் சென்றவர்?", "whoosh"),
    ("அவரிடம் இருந்தது… எந்தப் புத்தகமும் இல்லை. எந்த நூலகமும் இல்லை. முழுமையான சுவடியும் இல்லை.", None),
    ("இருந்தது… சில வரிகள் மட்டுமே!", "impact"),
    ("அந்த சில வரிகளிலிருந்து… 4000 பாசுரங்களுக்குச் சென்ற பயணம் எப்படி நடந்தது?", "bell"),
]
LEAD_IN, GAP, TAIL = 2.2, 0.45, 3.5  # seconds of music before the voice, between lines, after
MOHANAM_D = [146.83, 164.81, 185.00, 220.00, 246.94, 293.66, 329.63, 369.99]  # D E F# A B D' E' F#'


def _pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768


def _env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / max(attack, 1e-4), 1) * np.exp(-t / decay)


def bell(dur=4.0, f0=523.25):
    # inharmonic temple-bell partials with long decays
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for ratio, amp, dec in [(1, 1, 2.2), (2.0, .5, 1.6), (2.76, .35, 1.2), (5.4, .2, .7), (8.93, .1, .4)]:
        out += amp * np.sin(2 * np.pi * f0 * ratio * t) * np.exp(-t / dec)
    return out * _env(n, 0.002, 10) * 0.35


def whoosh(dur=1.4):
    n = int(dur * SR)
    noise = np.random.default_rng(7).standard_normal(n)
    # sweep a simple one-pole low-pass cutoff upward, swell then fade
    out, y = np.zeros(n), 0.0
    for i in range(n):
        a = 0.02 + 0.25 * (i / n)
        y += a * (noise[i] - y)
        out[i] = y
    shape = np.sin(np.pi * np.arange(n) / n) ** 2
    return out * shape * 0.5


def rustle(dur=1.2):
    n = int(dur * SR)
    rng = np.random.default_rng(3)
    noise = rng.standard_normal(n)
    hp = np.diff(noise, prepend=0)  # crude high-pass: papery hiss
    bursts = np.zeros(n)
    for start in rng.integers(0, n - 4000, 9):
        bursts[start:start + 4000] += np.hanning(4000) * rng.uniform(.4, 1)
    return hp * bursts * 0.12


def impact(dur=2.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (55 * t - 8 * t * t)) * np.exp(-t / 0.7)
    click = np.random.default_rng(1).standard_normal(n) * np.exp(-t / 0.02) * 0.3
    return (boom + click) * 0.6


def pluck(f, dur=2.6):
    # Karplus-Strong string: a soft veena-like pluck
    n = int(dur * SR)
    period = int(SR / f)
    buf = np.random.default_rng(int(f)).uniform(-1, 1, period)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % period]
        buf[i % period] = 0.996 * 0.5 * (buf[i % period] + buf[(i + 1) % period])
    return out * 0.25


def melody(total_s):
    rng = np.random.default_rng(11)
    out = np.zeros(int(total_s * SR) + SR * 3)
    t, idx = 0.8, 2
    while t < total_s - 1:
        idx = int(np.clip(idx + rng.choice([-2, -1, 1, 2]), 0, len(MOHANAM_D) - 1))
        p = pluck(MOHANAM_D[idx])
        i = int(t * SR)
        out[i:i + len(p)] += p
        t += rng.choice([1.6, 2.4, 3.2])
    return out[:int(total_s * SR)]


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", path],
                   input=x.astype(np.float32).tobytes(), check=True)


def build(label, voice, rate, pitch):
    L = ledger.Ledger(WORK + "tts_index.json")
    voice_track, cues, t = [], [], LEAD_IN
    for i, (text, sfx) in enumerate(LINES):
        r = tts.synth_cue(f"{label}_{i}", text, voice, rate, pitch, WORK + "tts", L, "storyteller")
        a = _pcm(r["path"])
        cues.append((t, sfx))
        voice_track.append((t, a))
        t += len(a) / SR + GAP
    total = t + TAIL
    n = int(total * SR)
    v = np.zeros(n)
    for start, a in voice_track:
        i = int(start * SR)
        v[i:i + len(a)] += a[:n - i]
    fx = np.zeros(n)
    gen = {"bell": bell, "whoosh": whoosh, "rustle": rustle, "impact": impact}
    for start, sfx in cues:
        if sfx:
            s = gen[sfx]()
            i = max(0, int((start - (1.0 if sfx == "whoosh" else 0.05)) * SR))  # the whoosh rises into its line
            fx[i:i + len(s)] += s[:n - i]
    fx[-int(TAIL * SR):][: len(bell())] += bell()[: int(TAIL * SR)] * 0.6  # a soft closing bell
    mel = melody(total)
    write_wav(WORK + f"{label}_voice.wav", v)
    write_wav(WORK + f"{label}_fx.wav", fx)
    write_wav(WORK + f"{label}_mel.wav", mel)
    out = OUT + f"{label}.mp3"
    # music = drone + melody, faded in/out and ducked under the voice (sidechain); voice gets a little warmth
    filt = (f"[0:a]asplit=2[v][vsc];"
            f"[1:a]aloop=loop=-1:size=2646000,atrim=0:{total:.2f},volume=0.55[drone];"
            f"[2:a]volume=0.9,aecho=0.8:0.7:60|120:0.25|0.15[mel];"
            f"[drone][mel]amix=inputs=2:normalize=0,afade=t=in:d=1.5,afade=t=out:st={total - 2.5:.2f}:d=2.5,volume=0.32[music];"
            f"[music][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[ducked];"
            f"[v]bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08[vw];"
            f"[3:a]volume=0.7[fx];"
            f"[vw][ducked][fx]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", WORK + f"{label}_voice.wav", "-i", DRONE,
                    "-i", WORK + f"{label}_mel.wav", "-i", WORK + f"{label}_fx.wav",
                    "-filter_complex", filt, "-map", "[out]", "-ar", "44100", "-ac", "2", "-b:a", "192k", out], check=True)
    print(f"{out}  ({total:.1f}s)")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    for args in VOICES:
        build(*args)
