r"""Parthasarathy Part 2: synthesize light sound effects and mix them (ducked under Kumar) into a second master.

    .venv\Scripts\python tools\pt1_sfx.py synth      write work/parthasarathy-part2/sfx/sfx_track.wav (+ sfx_events.json) - cheap, numpy only
    .venv\Scripts\python tools\pt1_sfx.py mix        mux master (no SFX) + SFX track -> final mp4 (video stream copied, audio re-encoded)

Every sound is generated here from sine / noise maths (no downloads).  Event times come from Kumar's word timings (ledger), so an effect
sits in a pause (end of a sentence / chapter pad), never on a word's start; a sidechain compressor keyed by the master audio ducks the
effects further whenever he speaks.  Times in the final video include the 53.2 s intro inserted after c028.
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")

SLUG = "parthasarathy-part2"
PROJ = r"D:\Claude Project\Perumal\parthasarathy-part2"
SR = 44100
SFX_DIR = f"work/{SLUG}/sfx"
INTRO_AFTER = "c019"
INTRO_DUR = 53.2
rng = np.random.default_rng(1030)


def env_exp(n, tau, attack=0.004):
    t = np.arange(n) / SR
    a = np.minimum(1, t / attack)
    return a * np.exp(-t / tau)


def bell(dur=4.5, f0=392.0, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for ratio, amp, tau in [(1, 1.0, 2.4), (2.0, 0.55, 1.6), (2.76, 0.45, 1.2), (4.07, 0.25, 0.8), (5.4, 0.18, 0.55), (8.9, 0.08, 0.3)]:
        out += amp * np.sin(2 * np.pi * f0 * ratio * t + rng.uniform(0, 6.28)) * env_exp(n, tau)
    strike = rng.normal(0, 1, n) * env_exp(n, 0.02, 0.001) * 0.15
    out += strike
    return gain * out / np.max(np.abs(out))


def lowpass(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def bandpass(x, f1, f2):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (f1 / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / f2) ** 4))
    return np.fft.irfft(X, len(x))


def conch(dur=4.2, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 233.0 * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(a * np.sin(k * ph) for k, a in [(1, 1.0), (2, 0.6), (3, 0.5), (4, 0.3), (5, 0.2), (6, 0.1)])
    env = np.clip(t / 1.3, 0, 1) ** 1.5 * np.clip((dur - t) / 1.6, 0, 1)
    x = lowpass(x * env, 1400)
    # a little room: two soft echoes
    for d, g in [(0.28, 0.35), (0.55, 0.2)]:
        k = int(d * SR)
        x[k:] += g * x[:-k]
    return gain * x / np.max(np.abs(x))


def whoosh(dur=1.0, f1=800, f2=3500, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    y = np.zeros(n)
    segs = 8
    for i in range(segs):
        a, b = i * n // segs, (i + 1) * n // segs
        c = f1 + (f2 - f1) * (i / (segs - 1))
        y[a:b] = bandpass(x[a:b], c * 0.6, c * 1.4)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    y *= env
    return gain * y / np.max(np.abs(y))


def drone_swell(dur=5.0, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 73.4 * t) + 0.6 * np.sin(2 * np.pi * 110.0 * t) + 0.3 * np.sin(2 * np.pi * 146.8 * t + 1)
    x *= np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return gain * x / np.max(np.abs(x))


def chime(dur=3.0, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for i, (f, amp) in enumerate([(880, 1.0), (1320, 0.6), (1760, 0.4), (2637, 0.2)]):
        x += amp * np.sin(2 * np.pi * f * t) * env_exp(n, 1.3 - 0.2 * i)
    return gain * x / np.max(np.abs(x))


def air_swing(dur=1.1, gain=1.0):
    """A bell swung with NO ring: only low air movement, no tone, no strike."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = lowpass(rng.normal(0, 1, n), 700)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 3
    x *= env
    return gain * x / np.max(np.abs(x))


def boom(dur=5.0, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 55 * t) * env_exp(n, 1.9, 0.01) + 0.7 * np.sin(2 * np.pi * 82.4 * t) * env_exp(n, 1.4, 0.01) \
        + 0.4 * np.sin(2 * np.pi * 110 * t + 0.5) * env_exp(n, 1.0, 0.01)
    x += lowpass(rng.normal(0, 1, n), 300) * env_exp(n, 0.12, 0.002) * 0.7
    return gain * x / np.max(np.abs(x))


def thud(dur=0.5, gain=1.0):
    n = int(dur * SR)
    x = lowpass(rng.normal(0, 1, n), 420) * env_exp(n, 0.07, 0.001)
    x += np.sin(2 * np.pi * 70 * np.arange(n) / SR) * env_exp(n, 0.12, 0.001)
    return gain * x / np.max(np.abs(x))


def load_ledger():
    led = json.load(open(f"{PROJ}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
    return {c["id"]: c for c in led}


def final_t(t):
    return t + (INTRO_DUR if t >= LED[INTRO_AFTER]["end_s"] - 1e-6 else 0.0)


def sentence_end(cid, which=1):
    """Time right after the `which`-th sentence-ending word of the cue (the pause that follows it)."""
    c = LED[cid]
    toks = c["text"].split()
    ws = c["word_timings"]
    assert len(toks) == len(ws), (cid, len(toks), len(ws))
    k = 0
    for tk, w in zip(toks, ws):
        if re.search(r"[.!?]$", tk):
            k += 1
            if k == which:
                return w["offset_s"] + w["duration_s"]
    return c["speech_end_s"]


def build_events():
    ev = []     # (narration time, name, sound array, gain_db)
    add = lambda t, name, snd, db: ev.append({"t": t, "name": name, "snd": snd, "db": db})
    # hook: soft temple bell in the pause after the first sentence of c000
    add(sentence_end("c000", 1) + 0.12, "hook_bell", bell(4.5, 392.0), -4)
    # chapter starts (c020 follows the intro: skipped): quiet bell in the pad after the last cue of the previous chapter
    for prev in ("c007", "c030", "c043", "c050", "c056"):
        add(LED[prev]["speech_end_s"] + 0.1, f"chapter_bell_after_{prev}", bell(3.8, 330.0), -9)
    # Narasimha's fury: soft low swell c009-c011
    add(LED["c009"]["start_s"] + 0.5, "fury_swell", drone_swell(6.5), -11)
    add(LED["c011"]["start_s"] + 0.3, "fury_swell_2", drone_swell(6.0), -12)
    # deep calm tone at c016 ("his anger became meditation")
    add(LED["c016"]["start_s"] + 0.2, "calm_tone", drone_swell(4.0, 1.0), -12)
    add(sentence_end("c016", 1) + 0.1, "calm_chime", chime(3.0), -15)
    # c017: bell swing with NO ring, air only, in the pause after the first sentence
    add(sentence_end("c017", 1) + 0.05, "no_bell_air_swing", air_swing(1.0), -13)
    # water splash / struggle ambience c023-c024
    add(LED["c023"]["start_s"] + 0.2, "water_splash_1", whoosh(0.8, 300, 1800), -15)
    add(sentence_end("c023", 1) + 0.1, "water_splash_2", whoosh(1.4, 250, 1500), -14)
    add(LED["c024"]["start_s"] + 0.1, "water_struggle", whoosh(2.0, 300, 1400), -17)
    # rising swoosh at c026
    add(LED["c026"]["end_s"] - 1.6, "rising_swoosh", whoosh(1.5, 500, 5000), -14)
    # Garuda wing whoosh at c027 (clip starts with the cue)
    add(LED["c027"]["start_s"] + 0.2, "garuda_whoosh_1", whoosh(1.2, 400, 2800), -13)
    add(LED["c027"]["start_s"] + 1.5, "garuda_whoosh_2", whoosh(1.0, 600, 3200), -15)
    # soft chime c035-c037
    add(sentence_end("c035", 1) + 0.1, "chime_c035", chime(3.0), -14)
    add(LED["c036"]["speech_end_s"] + 0.05, "chime_c036", chime(3.0), -14)
    add(sentence_end("c037", 1) + 0.1, "chime_c037", chime(3.0), -13)
    # end boom after the last word
    add(LED["c066"]["speech_end_s"] + 0.2, "end_boom", boom(5.0), -7)
    return ev


def synth():
    os.makedirs(SFX_DIR, exist_ok=True)
    total = LED["c066"]["end_s"] + INTRO_DUR + 2.0
    out = np.zeros(int(total * SR))
    info = []
    for e in build_events():
        t = final_t(e["t"])
        s = e["snd"] * (10 ** (e["db"] / 20.0)) * 0.5
        a = int(t * SR)
        out[a:a + len(s)] += s[:len(out) - a]
        info.append({"name": e["name"], "narration_s": round(e["t"], 2), "final_s": round(t, 2), "db": e["db"], "dur_s": round(len(s) / SR, 2)})
    out = np.clip(out, -0.95, 0.95)
    with wave.open(f"{SFX_DIR}/sfx_track.wav", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    json.dump(info, open(f"{PROJ}/_sfx_events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for i in info:
        print(i)
    print("sfx_track.wav", round(total, 1), "s")


def mix():
    master = f"{PROJ}/parthasarathy-part2_nosfx.mp4"
    final = f"{PROJ}/parthasarathy-part2.mp4"
    assert os.path.exists(master), master
    # the effects are ducked by the master (voice + bed): compress the effects bus whenever the master is loud
    flt = ("[1:a]volume=4.0[fx];[0:a]asplit=2[m][k];"
           "[fx][k]sidechaincompress=threshold=0.06:ratio=6:attack=15:release=300:makeup=1[fxd];"
           "[m][fxd]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", master, "-i", f"{SFX_DIR}/sfx_track.wav", "-filter_complex", flt,
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", final],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    print("wrote", final)


LED = load_ledger()
if __name__ == "__main__":
    {"synth": synth, "mix": mix}[sys.argv[1]]()
