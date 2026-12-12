r"""Steady G-D drone/pad bed (reference Thirukkadaiyur style): partials 74, 97, 148, 392, 587 Hz, tiny slow breathing, no melody/swells.
    .venv\Scripts\python tools\make_drone_bed.py [minutes=25] -> music\drone_G.wav (stereo 48k, ~ -20 dBFS RMS before the mixer lowers it)"""
import sys, wave
import numpy as np
mins = float(sys.argv[1]) if len(sys.argv) > 1 else 25
sr = 48000; n = int(mins * 60 * sr); t = np.arange(n) / sr
parts = [(73.42, 1.0), (97.99, 0.8), (146.83, 0.55), (196.0, 0.3), (392.0, 0.12), (587.33, 0.07)]   # D2 G2 D3 G3 G4 D5
def chan(det, ph):
    y = np.zeros(n, np.float32)
    for i, (f, a) in enumerate(parts):
        lfo = 1 + 0.06 * np.sin(2 * np.pi * (0.04 + 0.013 * i) * t + ph + i)       # +-0.5 dB breathing
        y += (a * lfo * np.sin(2 * np.pi * f * (1 + det * (i % 3 - 1)) * t + ph * i)).astype(np.float32)
    return y
L, R = chan(0.0006, 0.0), chan(-0.0006, 1.3)
m = max(np.abs(L).max(), np.abs(R).max()); k = 10 ** (-20 / 20) / (np.sqrt((L ** 2).mean()) + 1e-9)
L, R = np.clip(L * k, -1, 1), np.clip(R * k, -1, 1)
f = int(sr * 3); env = np.ones(n, np.float32); env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)   # soft ends only
pcm = (np.stack([L * env, R * env], 1) * 32767).astype("<i2")
with wave.open("music/drone_G.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print("music/drone_G.wav", mins, "min")
