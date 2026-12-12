r"""Original 6-second "mysterious" intro tracks for Pinnani, synthesised with numpy (no samples,
no copyright). Sync points match the intro animation: logo hit at 1.8 s, name reveal 2.6-3.6 s,
fade out 5.4-6.0 s.

    .\.venv\Scripts\python tools\pinnani_intro_music.py
Writes D:\Claude Project\Pinnani\brand\intro_music\NN_<style>.wav and 00_compare_all.mp3.
"""
import os
import subprocess

import numpy as np

SR = 44100
DUR = float(os.environ.get("INTRO_DUR", 6.0))
OUT = r"D:\Claude Project\Pinnani\brand\intro_music"
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
HIT, NAME = float(os.environ.get("INTRO_HIT", 1.8)), float(os.environ.get("INTRO_NAME", 2.6))


def note(f):  # midi-ish helper: semitones from A3
    return 220.0 * 2 ** (f / 12)


def env(t0, attack, decay, length=None):
    e = np.zeros(N)
    i0 = int(t0 * SR)
    n = int((length or decay * 6) * SR)
    k = np.arange(min(n, N - i0)) / SR
    e[i0:i0 + len(k)] = np.minimum(1, k / max(attack, 1e-4)) * np.exp(-k / decay)
    return e


def pluck(f, t0, decay=0.9, amp=0.3):
    s = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.6 for h in (1, 2, 3, 4))
    return amp * s * env(t0, 0.004, decay)


def bell(f, t0, decay=1.8, amp=0.22):
    s = sum(a * np.sin(2 * np.pi * f * r * t) for r, a in ((1, 1), (2.76, .5), (5.4, .25), (8.93, .12)))
    return amp * s * env(t0, 0.002, decay)


def boom(t0, amp=0.9):
    k = np.clip(t - t0, 0, None)
    f = 35 + 60 * np.exp(-k / 0.08)
    ph = 2 * np.pi * np.cumsum(f) / SR
    click = rng.standard_normal(N) * env(t0, 0.001, 0.015) * 0.4
    return amp * np.sin(ph) * env(t0, 0.003, 0.7) + click


def riser(t0, t1, amp=0.25):
    k = np.clip((t - t0) / (t1 - t0), 0, 1)
    noise = rng.standard_normal(N)
    # crude rising band: blend low-passed and raw noise as it rises
    lp = np.convolve(noise, np.ones(40) / 40, "same")
    s = (lp * (1 - k) + noise * k * 0.35) * k ** 2
    s[t > t1] = 0
    sweep = np.sin(2 * np.pi * np.cumsum(120 + 900 * k ** 3) / SR) * k ** 3 * 0.25
    return amp * (s + sweep)


def drone(freqs, amp=0.12, lfo=0.25):
    s = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t) for f in freqs)
    return amp * s * (0.75 + 0.25 * np.sin(2 * np.pi * lfo * t)) * np.minimum(1, t / 0.8)


def tick(t0, amp=0.25):
    n = np.diff(rng.standard_normal(N + 1))
    return amp * n * env(t0, 0.0005, 0.012)


def thump(t0, amp=0.6):
    return amp * np.sin(2 * np.pi * 55 * t) * env(t0, 0.005, 0.12)


def detective_noir():
    """Dark piano-like minor arpeggio, deep boom on the logo, low bell on the name."""
    s = drone([note(-12), note(-5)], 0.07)
    for i, (st, tt) in enumerate(((0, .2), (3, .55), (7, .9), (6, 1.25))):  # A C E Eb: the 'question'
        s += pluck(note(st), tt * HIT / 1.8, 1.1, 0.28)
    s += boom(HIT) + pluck(note(-12), HIT, 2.0, 0.35)
    s += bell(note(12), NAME, 2.2, 0.18) + bell(note(15), NAME + 0.45, 2.0, 0.12)
    return s


def riser_hit():
    """Cinematic: rising whoosh, heavy hit with a metallic shimmer, sub tail."""
    s = riser(0.0, HIT) + boom(HIT, 1.0)
    s += sum(bell(note(24 + d), HIT + 0.02, 1.4, 0.06) for d in (0, 1, 6))  # dissonant shimmer
    s += drone([note(-24), note(-23)], 0.09) * (t > HIT)
    s += bell(note(19), NAME + 0.3, 1.8, 0.1)
    return s


def ticking_clock():
    """Suspense: clock ticks over a heartbeat, ticks stop dead on the logo hit."""
    s = drone([note(-12), note(-11)], 0.06)
    for k in np.arange(0.1, HIT, 0.3):
        s += tick(k, 0.3)
    for k in (0.3, 1.1):
        s += thump(k) + thump(k + 0.22, 0.4)
    s += boom(HIT, 0.85) + bell(note(7), NAME, 2.4, 0.16) + bell(note(6), NAME + 0.6, 2.2, 0.12)
    return s


def music_box():
    """Eerie music box melody in a minor key over a low drone; soft hit."""
    s = drone([note(-12), note(-5)], 0.06)
    mel = [(12, .15), (15, .45), (19, .75), (18, 1.05), (15, 1.35)]
    for st, tt in mel:
        s += bell(note(st), tt, 1.2, 0.14)
    s += boom(HIT, 0.6) + bell(note(24), NAME, 2.5, 0.1) + bell(note(22), NAME + 0.5, 2.2, 0.08)
    return s


def veena_mystery():
    """Tamil flavour: plucked string with a slide (veena-like) on a tanpura-style drone, deep hit."""
    s = drone([note(-12), note(-5), note(0)], 0.06, lfo=0.5)
    for st, tt in ((0, .2), (1, .6), (4, 1.0), (5, 1.3)):  # a darker Indian scale: Sa Ri1 Ga2 Ma
        s += pluck(note(st + 3), tt, 0.8, 0.25)
    s += boom(HIT, 0.85) + pluck(note(3 - 12), HIT, 2.2, 0.3)
    s += pluck(note(10), NAME, 1.8, 0.2) + pluck(note(8), NAME + 0.35, 1.8, 0.18)
    return s


STYLES = [("01_detective_noir", "Track 1. Detective noir.", detective_noir),
          ("02_riser_hit", "Track 2. Cinematic riser and hit.", riser_hit),
          ("03_ticking_clock", "Track 3. Ticking clock suspense.", ticking_clock),
          ("04_music_box", "Track 4. Eerie music box.", music_box),
          ("05_veena_mystery", "Track 5. Tamil veena mystery.", veena_mystery)]


def main():
    import asyncio
    import edge_tts
    os.makedirs(OUT, exist_ok=True)
    seq = []
    for name, label, fn in STYLES:
        s = fn()
        fade = np.clip((DUR - t) / 0.6, 0, 1)
        s = s * fade / (np.max(np.abs(s)) + 1e-9) * 0.9
        raw = os.path.join(OUT, f"{name}_dry.wav")
        import wave
        with wave.open(raw, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((s * 32767).astype(np.int16).tobytes())
        out = os.path.join(OUT, f"{name}.wav")
        # room: a dark hall reverb, then loudness
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                        "aecho=0.8:0.7:60|130|210:0.35|0.22|0.12,lowpass=f=9000,loudnorm=I=-14:TP=-1.0",
                        "-ar", "44100", "-ac", "2", out], check=True)
        os.remove(raw)
        lab = os.path.join(OUT, f"{name}_label.mp3")
        asyncio.run(edge_tts.Communicate(label, "en-IN-PrabhatNeural").save(lab))
        seq += [lab, out]
        print(out)
    inputs, filt = [], ""
    for i, f in enumerate(seq):
        inputs += ["-i", f]
        filt += f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad=pad_dur=0.8[s{i}];"
    filt += "".join(f"[s{i}]" for i in range(len(seq))) + f"concat=n={len(seq)}:v=0:a=1[out]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", filt, "-map", "[out]", "-b:a", "192k",
                    os.path.join(OUT, "00_compare_all.mp3")], check=True)
    for f in os.listdir(OUT):
        if f.endswith("_label.mp3"):
            os.remove(os.path.join(OUT, f))


if __name__ == "__main__":
    main()
