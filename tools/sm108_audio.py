"""Shiva 108 meditation -- voice-first QA audio (narration + tanpura drone + temple bells), and the cue clock the
video will reuse. Script: tools/sm108_script.py.

    .venv\\Scripts\\python tools\\sm108_audio.py            -> output/shiva-108-meditation/audio/shiva-108-meditation_narration.mp3
                                                            + work/shiva-108-meditation/timeline.json

Silences are scaled (never below the written value) so the whole piece lands on TARGET_S.
The 108 chants: 3 TTS takes rotated for a natural feel; the recorded voice fades after 54 so the listener's inner
voice carries on (the script says so); a bell after every 27 (a quarter mala).
"""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline import ledger, tts  # noqa: E402
from female_voice_samples import SR, DRONE, MOHANAM_D, _pcm, _env, pluck, write_wav  # noqa: E402
import importlib  # noqa: E402
S = importlib.import_module(os.environ.get('SM_SCRIPT', 'sm108_script'))

TARGET_S = getattr(S, 'TARGET_S', 30 * 60)
LEAD_IN = 2.0
CHANT_TAKES = getattr(S, "CHANT_TAKES", [("-20%", "-2Hz"), ("-18%", "-4Hz"), ("-22%", "+0Hz")])
CHANT_PERIOD = getattr(S, 'CHANT_PERIOD', 4.4)    # seconds from one chant's start to the next
QUARTER_GAP = getattr(S, 'QUARTER_GAP', 7.0)     # extra room for the bell after 27 / 54 / 81
WORK = f"work/{S.SLUG}/"
OUT = f"output/{S.SLUG}/audio/"


def temple_bell(dur=9.0, f0=415.3):
    """Heavier, longer bronze bell than the Shorts one: inharmonic partials + slow beating hum."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for ratio, amp, dec in [(0.5, .6, 5.5), (1, 1, 3.8), (1.19, .45, 3.0), (2.0, .45, 2.2), (2.74, .3, 1.5),
                            (3.76, .18, 1.0), (5.4, .1, .6)]:
        beat = 1 + 0.08 * np.sin(2 * np.pi * (1.3 + ratio * .2) * t)
        out += amp * beat * np.sin(2 * np.pi * f0 * ratio * t) * np.exp(-t / dec)
    return out * _env(n, 0.003, dur) * 0.30


def chant_volume(k):  # k = 1..108
    if not getattr(S, 'CHANT_FADE', True):
        return 1.0
    if k <= 54:
        return 1.0
    if k <= 81:
        return 1.0 - 0.45 * (k - 54) / 27
    return 0.55 - 0.27 * (k - 81) / 27


def synth_all():
    L = ledger.Ledger(WORK + "tts_index.json")
    lines = {}
    for i, item in enumerate(S.SCRIPT):
        if item[0].startswith("__"):
            continue
        r = tts.synth_cue(f"l{i:03d}", item[0], S.VOICE, S.RATE, S.PITCH, WORK + "tts", L)
        lines[i] = r
    takes = [tts.synth_cue(f"chant{j}", S.CHANT_TEXT, S.VOICE, rate, pitch, WORK + "tts", L)
             for j, (rate, pitch) in enumerate(CHANT_TAKES)]
    return lines, takes


def layout(lines, takes, scale):
    """Returns (events, total). events: dicts with t, kind (line/bell/chant), and path/volume/text."""
    ev, t = [], LEAD_IN
    for i, item in enumerate(S.SCRIPT):
        kind, pause = item[0], item[1]
        if kind == "__BELL__":
            ev.append({"t": t, "kind": "bell"})
            t += pause * scale
        elif kind == "__CHANT108__":
            for k in range(1, 109):
                tk = takes[(k - 1) % len(takes)]
                ev.append({"t": t, "kind": "chant", "n": k, "path": tk["path"], "vol": chant_volume(k),
                           "dur": tk["duration_s"], "text": S.CHANT_TEXT, "en": "Om Namah Shivaya."})
                t += CHANT_PERIOD
                if k in (27, 54, 81):
                    ev.append({"t": t - 0.6, "kind": "bell", "quarter": k})
                    t += QUARTER_GAP
            t += pause * scale
        else:
            r = lines[i]
            ev.append({"t": t, "kind": "line", "i": i, "path": r["path"], "dur": r["duration_s"], "text": kind,
                       "en": item[2], "words": r.get("words")})
            t += r["duration_s"] + pause * scale
    return ev, t


def main():
    lines, takes = synth_all()
    _, base = layout(lines, takes, 1.0)
    silence = sum(it[1] for it in S.SCRIPT)
    scale = max(1.0, 1.0 + (TARGET_S - base) / silence) if TARGET_S else 1.0
    ev, total = layout(lines, takes, scale)
    n = int((total + 1) * SR)
    v, fx = np.zeros(n), np.zeros(n)
    cache = {}
    for e in ev:
        i = int(e["t"] * SR)
        if e["kind"] == "bell":
            b = temple_bell()
            fx[i:i + len(b)] += b[:n - i]
            continue
        a = cache.setdefault(e["path"], _pcm(e["path"]))
        v[i:i + len(a)] += a[:n - i] * e.get("vol", 1.0)
    # very sparse Mohanam plucks: one every 6-10 s, quiet -- "light music only"
    rng = np.random.default_rng(108)
    mel, tm, idx = np.zeros(n), 6.0, 2
    while tm < total - 8:
        idx = int(np.clip(idx + rng.choice([-1, 1, 2, -2]), 0, 5))
        p = pluck(MOHANAM_D[idx], 3.5) * 0.5
        j = int(tm * SR)
        mel[j:j + len(p)] += p[:n - j]
        tm += rng.choice([6.0, 8.0, 10.0])
    os.makedirs(OUT, exist_ok=True)
    write_wav(WORK + "qa_voice.wav", v)
    write_wav(WORK + "qa_bells.wav", fx)
    write_wav(WORK + "qa_mel.wav", mel)
    out = OUT + f"{S.SLUG}_narration.mp3"
    filt = (f"[0:a]asplit=2[v][vsc];"
            f"[1:a]aloop=loop=-1:size=2646000,atrim=0:{total:.2f},volume=0.6[drone];"
            f"[3:a]aecho=0.8:0.7:80|160:0.3|0.2[mel];"
            f"[drone][mel]amix=inputs=2:normalize=0,afade=t=in:d=4,afade=t=out:st={total - 6:.2f}:d=6,volume=0.30[music];"
            f"[music][vsc]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=700[ducked];"
            f"[2:a]aecho=0.8:0.85:120|260|420:0.35|0.22|0.12[bell];"
            f"[v]aecho=0.8:0.6:45|90:0.18|0.10[vv];"
            f"[vv][ducked][bell]amix=inputs=3:normalize=0,alimiter=limit=0.95[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", WORK + "qa_voice.wav", "-i", DRONE, "-i", WORK + "qa_bells.wav",
                    "-i", WORK + "qa_mel.wav", "-filter_complex", filt, "-map", "[out]", "-b:a", "192k", out], check=True)
    json.dump({"total_s": total, "silence_scale": scale, "events": ev},
              open(WORK + "timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chant = [e for e in ev if e["kind"] == "chant"]
    print(f"total {total / 60:.2f} min | speech-only base {base / 60:.2f} min | silence x{scale:.2f} | "
          f"108 chants {chant[0]['t'] / 60:.2f}-{(chant[-1]['t'] + 3) / 60:.2f} min")
    print(out)


if __name__ == "__main__":
    main()
