"""Light music bed + soft chapter whooshes for Unsolved Universe "What Would an Alien Even Be?" Part 1.
Synthesised in code with numpy (no downloads). Mixed later UNDER the unchanged narration with sidechain ducking.
Brief: light music only, soft whooshes at chapter changes, no loud SFX.
Music: a slow, warm pad (A minor / F / C / G family, one chord per ~8 s), a soft sub, and a sparse glassy arpeggio,
with a wonder-lift in the final chapter. Processed in 10 s blocks (low memory)."""
import wave
import numpy as np
from cosmic2_fx import SR, whoosh

NOTE = {"A2": 110.0, "C3": 130.81, "D3": 146.83, "E3": 164.81, "F2": 87.31, "F3": 174.61, "G2": 98.0, "G3": 196.0, "A3": 220.0, "B3": 246.94,
        "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.0, "A4": 440.0, "B4": 493.88, "C5": 523.25, "E5": 659.26, "G5": 783.99, "A5": 880.0}
PROG = [("A2", ["A3", "C4", "E4"], ["A4", "C5", "E5"]), ("F2", ["F3", "A3", "C4"], ["F4", "A4", "C5"]),
        ("C3", ["G3", "C4", "E4"], ["G4", "C5", "E5"]), ("G2", ["G3", "B3", "D4"], ["G4", "B4", "D4"])]
CH_LEN = 8.0


def synth(path, dur, chapter_times):
    rng = np.random.default_rng(29)
    n = int((dur + 1) * SR)
    L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)
    t_all = np.arange(n) / SR
    # ---- pad: per chord, detuned sines with slow attack/release (crossfaded chords)
    nch = int(dur / CH_LEN) + 2
    for c in range(nch):
        bass, pad, arp = PROG[c % 4]
        a = int(max(0, (c * CH_LEN - 1.5)) * SR); b = min(n, int((c * CH_LEN + CH_LEN + 1.5) * SR))
        if a >= n: break
        t = np.arange(b - a) / SR; L_ = len(t)
        env = np.clip(t / 2.5, 0, 1) * np.clip((L_ / SR - t) / 2.5, 0, 1)
        env = env ** 1.5
        sig_l = np.zeros(L_, np.float32); sig_r = np.zeros(L_, np.float32)
        for k, nm in enumerate(pad):
            f = NOTE[nm]
            for det, pan in ((-0.25, .7), (0.0, .5), (0.3, .3)):
                ph = rng.uniform(0, 6.28)
                v = np.sin(2 * np.pi * (f + det) * t + ph) * .55 + np.sin(2 * np.pi * (2 * f + det) * t + ph) * .12
                sig_l += v * pan; sig_r += v * (1 - pan)
        sub = np.sin(2 * np.pi * NOTE[bass] * t) * .9
        L[a:b] += (sig_l * .05 + sub * .05) * env; R[a:b] += (sig_r * .05 + sub * .05) * env
        # sparse glassy arpeggio: soft sine bells, ~1 per 1.25 s, quieter during the hook
        for q in range(6):
            if rng.random() < .35: continue
            tt = c * CH_LEN + q * 1.25 + rng.uniform(-.05, .05)
            i0 = int(tt * SR)
            if i0 < 0 or i0 >= n: continue
            f = NOTE[arp[q % 3]] * (2 if rng.random() < .25 else 1)
            Lb = min(int(2.6 * SR), n - i0); tb = np.arange(Lb) / SR
            bell = (np.sin(2 * np.pi * f * tb) + .3 * np.sin(2 * np.pi * f * 2.01 * tb)) * np.exp(-tb * 1.6) * np.clip(tb / .01, 0, 1)
            pan = rng.uniform(.25, .75)
            g = .022 * (0.6 if tt < 25 else 1.0)
            L[i0:i0 + Lb] += bell * g * pan; R[i0:i0 + Lb] += bell * g * (1 - pan)
    # ---- airy shimmer layer (very low), lifts in the last chapter
    lift = np.clip((t_all - (chapter_times[-1] - 2)) / 6, 0, 1)
    air = np.sin(2 * np.pi * NOTE["E5"] * t_all) * np.sin(2 * np.pi * .11 * t_all) ** 2 * (.006 + .012 * lift)
    L += air; R += np.roll(air, 400)
    # ---- soft whoosh into every chapter change (no booms)
    for t in chapter_times:
        w = whoosh(1.4, rng, True) * .22
        i0 = int(max(0, t - 1.0) * SR); Lw = min(len(w), n - i0)
        L[i0:i0 + Lw] += w[:Lw] * .8; R[i0:i0 + Lw] += w[:Lw]
    # ---- simple stereo room (a few early reflections), master fades
    for ch in (L, R):
        wet = np.zeros_like(ch)
        for dl, g in ((.043, .3), (.071, .22), (.113, .16), (.181, .1)):
            k = int(dl * SR); wet[k:] += ch[:-k] * g
        ch += wet * .45
    fade = np.clip(t_all / 3.0, 0, 1) * np.clip((dur - t_all) / 4.0, 0, 1)
    L *= fade; R *= fade
    peak = max(np.abs(L).max(), np.abs(R).max())
    out = (np.stack([L, R], 1) / peak * .5 * 32767).astype(np.int16)      # bed peaks at -6 dBFS before ducking
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(out.tobytes())
    print("bed ->", path, f"{dur:.1f}s", "chapter whooshes:", len(chapter_times))
