"""Assemble an Omni-voiced Short: manifests/<slug>.json + omni_cache wavs -> <short>/voice_omni/{narration.wav,timing.json}
(silence-trimmed cues, 0.35 s gaps, same trimming as ascension_render.build_ledger).   python tools/omni_short_assemble.py yali-part1-short-1"""
import json, os, sys, wave
import numpy as np
A = r"D:\Claude Project\Ascension"; VT = r"D:\Claude Project\VoiceTest"; SR = 24000
def rw(p):
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        assert w.getframerate() == SR; return a.reshape(-1, w.getnchannels()).mean(1)
slug = sys.argv[1]; out = os.path.join(A, slug, "voice_omni"); os.makedirs(out, exist_ok=True)
man = json.load(open(os.path.join(VT, "manifests", slug + ".json"), encoding="utf8"))
parts, t, led = [], 0.0, []
for i, m in enumerate(man):
    a = rw(os.path.join(VT, "omni_cache", m["hash"] + ".wav")); h = SR // 100
    rms = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12); idx = np.where(20 * np.log10(rms) > -45)[0]
    a = a[max(0, idx[0] * h - int(0.06 * SR)): min(len(a), (idx[-1] + 1) * h + int(0.10 * SR))]
    g = 0.0 if i == 0 else 0.35; parts.append(np.zeros(int(g * SR), np.float32)); t += g
    led.append({"text": m["text"], "start": round(t, 3), "dur": round(len(a) / SR, 3)}); parts.append(a); t += len(a) / SR
w = np.concatenate(parts)
with wave.open(os.path.join(out, "narration.wav"), "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(w, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump(led, open(os.path.join(out, "timing.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(slug, len(led), "lines", round(len(w) / SR, 1), "s")
