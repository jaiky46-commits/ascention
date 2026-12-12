"""Synthesised score for Unsolved Universe videos (numpy only, no downloads, no licences).

    make_music(duration_s, out_wav, hits=[(t, 'riser'|'impact'|'sting'), ...], sections=[(t0, t1, level), ...], bpm=84, seed=1)

Layers: slow chord pads (Dm9 - Bbmaj7 - Fmaj7 - Csus4, detuned stereo), a sub bass root, a soft echoing arpeggio pulse that
only plays when the section level >= 0.5, tension drone when level < 0.35 (cold opens), plus risers/impacts/stings at `hits`.
level: 0.2 = tense/sparse, 0.5 = steady, 0.8 = full. Output: 44.1 kHz 16-bit stereo wav, peak about -3 dB.
"""
import wave
import numpy as np

SR = 44100
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


CHORDS = [  # (root midi, chord tones midi)
    (38, [50, 53, 57, 60, 64]),    # Dm9
    (34, [46, 50, 53, 57, 62]),    # Bbmaj7(9)
    (41, [53, 57, 60, 64, 67]),    # Fmaj7(9)
    (36, [48, 55, 60, 65, 67]),    # Csus4
]


def _lvl(sections, t, default=0.5):
    for a, b, v in sections:
        if a <= t < b:
            return v
    return default


def _pad(freq, n, rng):
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    for ch, det in ((0, 0.997), (1, 1.003)):
        s = np.zeros(n)
        for h in range(1, 6):
            s += np.sin(2 * np.pi * freq * det * h * t + rng.uniform(0, 6.28)) / (h ** 1.4)
        out[ch] = s
    return out


def make_music(duration, out_wav, hits=(), sections=(), bpm=84, seed=1):
    rng = np.random.default_rng(seed)
    n = int(duration * SR)
    mix = np.zeros((2, n))
    bar = 8.0                                            # seconds per chord
    nb = int(duration / bar) + 2
    for b in range(nb):
        t0 = b * bar
        lv = _lvl(sections, t0 + bar / 2)
        root, tones = CHORDS[b % 4]
        seg = int((bar + 2.5) * SR)
        i0 = int(t0 * SR)
        e = np.ones(seg)
        a, r = int(2.0 * SR), int(2.5 * SR)
        e[:a] = np.linspace(0, 1, a) ** 2
        e[-r:] = np.linspace(1, 0, r) ** 2
        gain = 0.10 + 0.16 * lv
        layer = np.zeros((2, seg))
        for f in tones:
            layer += _pad(hz(f), seg, rng) / len(tones)
        layer *= e * gain
        # sub bass
        tt = np.arange(seg) / SR
        sub = np.sin(2 * np.pi * hz(root - 12) * tt) * e * (0.10 + 0.10 * lv)
        layer += sub
        if lv < 0.35:                                    # tension drone: low fifth with slow beating
            dr = (np.sin(2 * np.pi * hz(root) * tt) + np.sin(2 * np.pi * hz(root) * 1.5 * 1.004 * tt)) * e * 0.10
            layer += dr
        j = min(seg, n - i0)
        if j > 0:
            mix[:, i0:i0 + j] += layer[:, :j]
    # arpeggio pulse
    step = 60.0 / bpm / 2
    k = 0
    t = 0.0
    while t < duration - 1:
        lv = _lvl(sections, t)
        if lv >= 0.5:
            root, tones = CHORDS[int(t // bar) % 4]
            pat = [0, 2, 4, 3, 1, 3, 2, 4]
            f = hz(tones[pat[k % 8]] + 12)
            m = int(1.6 * SR)
            tt = np.arange(m) / SR
            pl = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 5.5) * (0.035 + 0.05 * lv)
            i0 = int(t * SR)
            j = min(m, n - i0)
            pan = 0.35 + 0.3 * ((k % 4) / 3)
            mix[0, i0:i0 + j] += pl[:j] * (1 - pan)
            mix[1, i0:i0 + j] += pl[:j] * pan
        t += step
        k += 1
    # echo on everything (cheap space): two taps
    for d, g in ((int(0.375 * SR), 0.28), (int(0.75 * SR), 0.16), (int(1.5 * SR), 0.08)):
        mix[:, d:] += mix[:, :-d] * g
    # hits
    for ht, kind in hits:
        i0 = int(ht * SR)
        if kind == "riser":
            m = int(4.0 * SR); tt = np.arange(m) / SR; ramp = (tt / 4.0)
            ph = 2 * np.pi * np.cumsum(180 * (12 ** ramp)) / SR
            r_ = (np.sin(ph) + 0.5 * np.sin(2 * ph)) * ramp ** 2 * 0.10
            nz = rng.standard_normal(m); nz = np.diff(nz, prepend=0) * ramp ** 3 * 0.05
            i0 = max(0, i0 - m)
            sig = r_ + nz
        elif kind == "impact":
            m = int(2.5 * SR); tt = np.arange(m) / SR
            sig = np.sin(2 * np.pi * (60 - 20 * np.minimum(tt, 1)) * tt) * np.exp(-tt * 2.2) * 0.45
            sig += np.diff(rng.standard_normal(m), prepend=0) * np.exp(-tt * 14) * 0.12
        else:                                            # sting: bright bell-ish tone
            m = int(2.5 * SR); tt = np.arange(m) / SR
            sig = (np.sin(2 * np.pi * hz(86) * tt) + 0.5 * np.sin(2 * np.pi * hz(93) * tt)) * np.exp(-tt * 2.0) * 0.12
        j = min(len(sig), n - i0)
        if j > 0 and i0 >= 0:
            mix[0, i0:i0 + j] += sig[:j]
            mix[1, i0:i0 + j] += sig[:j]
    fade = int(3.0 * SR)
    mix[:, :int(1.0 * SR)] *= np.linspace(0, 1, int(1.0 * SR))
    mix[:, -fade:] *= np.linspace(1, 0, fade)
    pk = np.abs(mix).max()
    mix *= (10 ** (-3 / 20)) / pk
    pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2").T.copy()
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return out_wav


if __name__ == "__main__":
    import sys
    make_music(40, sys.argv[1] if len(sys.argv) > 1 else "music_test.wav",
               hits=[(12, "riser"), (14, "impact"), (30, "sting")], sections=[(0, 12, 0.2), (12, 40, 0.7)])
