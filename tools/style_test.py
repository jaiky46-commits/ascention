"""Pronunciation test for the Nathamuni narration: the same passage in spoken Tamil (A) and formal Tamil (B),
both in Pallavi's voice with the same light music and SFX, so the user can hear which reads correctly
before the full 13-minute narration is redone.

    .venv\\Scripts\\python tools\\style_test.py      (needs ffmpeg on PATH)
Writes output/nathamuni/audio/style_test_A_spoken_Pallavi.mp3 and style_test_B_formal_Pallavi.mp3
"""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline import ledger, tts  # noqa: E402
from female_voice_samples import SR, DRONE, _pcm, bell, impact, rustle, write_wav  # noqa: E402
from story_audio import melody  # noqa: E402

VOICE, RATE, PITCH, STYLE = "ta-IN-PallaviNeural", "-6%", "+0Hz", "storyteller"
USE_SFX = False  # user 2026-10-04: "dont make with effects" (voice + light music only)
OUT = "output/nathamuni/audio/"
WORK = "work/_style_test/"
PASSAGES = {
    "A_spoken": [
        ("ஒரு நிமிஷம் யோசிச்சுப் பாருங்க…", "bell"),
        ("இன்னைக்கு ஆயிரக்கணக்கான கோயில்கள்ல ஒலிக்குற 4000 தமிழ்ப் பாசுரங்கள்… ஒரு காலத்துல முழுசா காணாம போயிருந்தா?", None),
        ("ஒரு பாட்டும் இல்ல. ஒரு ஓலைச்சுவடியும் இல்ல. அந்தப் பாட்டு தெரிஞ்ச ஒரு ஆள் கூட இல்ல.", "rustle"),
        ("அப்போ… இன்னைக்கு நாம கேக்குற அந்த 4000 பாசுரங்கள், மறுபடியும் நம்மகிட்ட எப்படி வந்துச்சு?", None),
        ("இருந்தது… சில வரிகள் மட்டும்தான்.", "impact"),
        ("அந்தக் கடைசி வரியில என்ன இருந்துச்சு தெரியுமா? \"ஓராயிரத்துள் இப்பத்தும்\"னு வருது.", None),
        ("பராங்குச தாசர் ஒரு வழியைச் சொல்றாரு. மதுரகவி ஆழ்வார் தன் குரு நம்மாழ்வார் மேல பாடுன \"கண்ணிநுண் சிறுத்தாம்பு\".", None),
    ],
    "B_formal": [
        ("ஒரு நிமிடம் யோசித்துப் பாருங்கள்…", "bell"),
        ("இன்று ஆயிரக்கணக்கான கோயில்களில் ஒலிக்கும் 4000 தமிழ்ப் பாசுரங்கள்… ஒருகாலத்தில் முழுவதுமாக மறைந்து போயிருந்தால்?", None),
        ("ஒரு பாடலும் இல்லை. ஒரு ஓலைச்சுவடியும் இல்லை. அந்தப் பாடல்களை அறிந்த ஒருவர் கூட இல்லை.", "rustle"),
        ("அப்படியென்றால்… இன்று நாம் கேட்கும் அந்த 4000 பாசுரங்கள், மீண்டும் நம்மிடம் எப்படி வந்தன?", None),
        ("இருந்தது… சில வரிகள் மட்டுமே.", "impact"),
        ("அந்தக் கடைசி வரியில் என்ன இருந்தது தெரியுமா? \"ஓராயிரத்துள் இப்பத்தும்\" என்று வருகிறது.", None),
        ("பராங்குச தாசர் ஒரு வழியைச் சொல்கிறார். மதுரகவி ஆழ்வார் தன் குரு நம்மாழ்வார் மீது பாடிய \"கண்ணிநுண் சிறுத்தாம்பு\".", None),
    ],
}


def build(name, lines):
    L = ledger.Ledger(WORK + "tts_index.json")
    t, track, marks = 2.0, [], []
    for i, (text, fx) in enumerate(lines):
        r = tts.synth_cue(f"{name}_{i}", text, VOICE, RATE, PITCH, WORK + "tts", L, STYLE)
        a = _pcm(r["path"])
        track.append((t, a))
        marks.append((t, fx))
        t += len(a) / SR + 0.35
    if USE_SFX:
        marks.append((t + 0.4, "bell"))  # closing bell
    total = t + 4.0
    n = int(total * SR)
    v, fxs = np.zeros(n), np.zeros(n)
    for s, a in track:
        i = int(s * SR)
        v[i:i + len(a)] += a[:n - i]
    gen = {"bell": bell, "impact": impact, "rustle": rustle}
    for s, k in marks:
        if k and USE_SFX:
            x = gen[k]()
            i = max(0, int((s - 0.05) * SR))
            fxs[i:i + len(x)] += x[:n - i]
    write_wav(WORK + f"{name}_v.wav", v)
    write_wav(WORK + f"{name}_fx.wav", fxs)
    write_wav(WORK + f"{name}_m.wav", melody(total))
    out = OUT + f"style_test_{name}_Pallavi.mp3"
    filt = (f"[0:a]asplit=2[v][vsc];[1:a]aloop=loop=-1:size=2646000,atrim=0:{total:.2f},volume=0.55[d];"
            f"[2:a]volume=0.9,aecho=0.8:0.7:60|120:0.25|0.15[m];"
            f"[d][m]amix=inputs=2:normalize=0,afade=t=in:d=1.5,afade=t=out:st={total - 3:.2f}:d=3,volume=0.32[mu];"
            f"[mu][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[du];"
            f"[v]bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08[vw];[3:a]volume=0.7[fx];"
            f"[vw][du][fx]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[o]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", WORK + f"{name}_v.wav", "-i", DRONE, "-i", WORK + f"{name}_m.wav",
                    "-i", WORK + f"{name}_fx.wav", "-filter_complex", filt, "-map", "[o]", "-ar", "44100", "-ac", "2",
                    "-b:a", "192k", out], check=True)
    print(f"{out}  ({total:.0f}s)")


if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for name, lines in PASSAGES.items():
        build(name, lines)
