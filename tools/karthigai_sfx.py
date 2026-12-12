# -*- coding: utf-8 -*-
r"""Karthigai Deepam: synthesize scene-matched sound effects and mix them (ducked under the voice) into the finished video.

    .venv\Scripts\python tools\karthigai_sfx.py synth    -> D:\Claude Project\Ascension\karthigai-deepam\work\sfx\sfx_track.wav
    .venv\Scripts\python tools\karthigai_sfx.py mix      -> karthigai-deepam.mp4 (video copied, audio = master + SFX)

Needs work/shot_plan.json (written by ascension_render.py) for the chapter times. Every sound is generated from sine / noise maths (no downloads, no licences).
Sound design per chapter: fire crackle + hearth roar for the fire scenes, wind for the cosmic flight, rumble/boom for the quarrel and the pillar,
temple bells for the temple scenes, crowd murmur and pops for the festival, soft chimes for the close. The effects bus is ducked by the voice.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
PROJ = r"D:\Claude Project\Ascension\karthigai-deepam"
WORK = os.path.join(PROJ, "work")
SFXD = os.path.join(WORK, "sfx")
SR = 44100
rng = np.random.default_rng(1124)

# reuse the proven bell / conch / whoosh / boom / thud / chime / drone synths from the Parthasarathy tool
_src = open(os.path.join(ROOT, "tools", "pt1_sfx.py"), encoding="utf8").read()
exec(_src[_src.index("def env_exp"):_src.index("def load_ledger")])


def fire_crackle(dur, gain=1.0):
    n = int(dur * SR)
    out = lowpass(rng.normal(0, 1, n), 700) * 0.18                         # hearth roar
    for _ in range(int(dur * 14)):                                          # crackles / pops
        k = rng.integers(0, max(1, n - 3000)); L = int(rng.uniform(0.002, 0.02) * SR)
        out[k:k + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4)) * rng.uniform(0.3, 1.0)
    return gain * out / (np.max(np.abs(out)) + 1e-9)


def roar(dur, gain=1.0):
    n = int(dur * SR)
    x = lowpass(rng.normal(0, 1, n), 420)
    t = np.arange(n) / SR
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t + 1.0)
    return gain * x / (np.max(np.abs(x)) + 1e-9)


def wind(dur, gain=1.0):
    n = int(dur * SR)
    x = bandpass(rng.normal(0, 1, n), 300, 1800)
    t = np.arange(n) / SR
    x *= 0.45 + 0.55 * (np.sin(2 * np.pi * 0.12 * t + 0.5) * 0.5 + 0.5) ** 1.5
    return gain * x / (np.max(np.abs(x)) + 1e-9)


def crowd(dur, gain=1.0):
    n = int(dur * SR)
    x = bandpass(rng.normal(0, 1, n), 250, 1400)
    t = np.arange(n) / SR
    x *= 0.55 + 0.45 * np.sin(2 * np.pi * 0.2 * t) * np.sin(2 * np.pi * 0.07 * t + 2)
    return gain * x / (np.max(np.abs(x)) + 1e-9)


def pops(dur, rate=1.6, gain=1.0):
    n = int(dur * SR); out = np.zeros(n)
    for _ in range(int(dur * rate)):
        k = rng.integers(0, max(1, n - 4000)); L = int(rng.uniform(0.01, 0.05) * SR)
        out[k:k + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 5)) * rng.uniform(0.5, 1.0)
    return gain * out / (np.max(np.abs(out)) + 1e-9)


def put(track, x, t, gain=1.0, fade=1.5):
    i = int(t * SR)
    if i < 0:
        x = x[-i:]; i = 0
    if i >= len(track) or len(x) == 0:
        return
    x = x[: len(track) - i].copy() * gain
    f = min(len(x) // 2, int(fade * SR))
    if f > 0:
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    track[i:i + len(x)] += x


# chapter -> list of (kind, gain)  ("bed" sounds loop over the whole chapter; "hit" sounds sit at the chapter start)
DESIGN = {
    "HOOK": [("fire", 0.35), ("drone", 0.5), ("boom", 0.5)],
    "INTRO": [("crowd", 0.12), ("bell", 0.4), ("chime", 0.25)],
    "SANGAM": [("wind", 0.10), ("chime", 0.3), ("bell", 0.3)],
    "TRANSITION": [("whoosh", 0.8), ("drone", 0.7), ("wind", 0.25)],
    "DEBATE": [("roar", 0.30), ("wind", 0.22), ("boom", 0.8)],
    "PILLAR": [("boom", 1.0), ("fire", 0.55), ("roar", 0.30), ("whoosh", 0.7)],
    "SEARCH": [("roar", 0.25), ("wind", 0.30), ("whoosh", 0.6)],
    "BRAHMA": [("wind", 0.40), ("whoosh", 0.5), ("chime", 0.3)],
    "REVEAL": [("boom", 1.0), ("fire", 0.45), ("whoosh", 0.8), ("bell", 0.5)],
    "LINGO": [("bell", 0.55), ("drone", 0.5), ("chime", 0.4), ("fire", 0.15)],
    "MURUGAN": [("whoosh", 0.7), ("chime", 0.45), ("fire", 0.20), ("wind", 0.15), ("conch", 0.35)],
    "FESTIVAL": [("bell", 0.6), ("crowd", 0.28), ("fire", 0.35), ("pops", 0.35), ("conch", 0.4)],
    "BEYOND": [("bell", 0.4), ("chime", 0.35), ("crowd", 0.12), ("wind", 0.08)],
    "CLOSE": [("chime", 0.5), ("fire", 0.15), ("bell", 0.4), ("drone", 0.4)],
}


def synth():
    plan = json.load(open(os.path.join(WORK, "shot_plan.json"), encoding="utf8"))
    total = max(s["t1"] for s in plan) + 3
    track = np.zeros(int(total * SR))
    chap = {}
    for s in plan:
        a, b = chap.get(s["chapter"], (s["t0"], s["t1"])); chap[s["chapter"]] = (min(a, s["t0"]), max(b, s["t1"]))
    events = []
    for k, (a, b) in chap.items():
        d = b - a
        for kind, g in DESIGN.get(k, []):
            if kind == "fire":
                put(track, fire_crackle(d + 2), a - 1, g)
            elif kind == "roar":
                put(track, roar(d + 2), a - 1, g)
            elif kind == "wind":
                put(track, wind(d + 2), a - 1, g)
            elif kind == "crowd":
                put(track, crowd(d + 2), a - 1, g)
            elif kind == "pops":
                put(track, pops(d, 1.4), a, g, 0.2)
            elif kind == "drone":
                put(track, drone_swell(min(d + 2, 12)), a - 0.5, g, 2.5)
            elif kind == "boom":
                put(track, boom(5.0), a - 0.2, g, 0.05)
            elif kind == "whoosh":
                put(track, whoosh(1.4), a - 0.8, g, 0.1)
            elif kind == "bell":
                for i in range(max(1, int(d // 28) + 1)):
                    put(track, bell(5.0, rng.choice([392.0, 330.0, 440.0])), a + 1 + i * 28, g, 0.05)
            elif kind == "chime":
                for i in range(max(1, int(d // 22) + 1)):
                    put(track, chime(3.0), a + 3 + i * 22, g, 0.05)
            elif kind == "conch":
                put(track, conch(4.2), a + 0.5, g, 0.1)
            events.append({"chapter": k, "kind": kind, "t": round(a, 1), "gain": g})
    for k, (a, b) in chap.items():                                    # a soft whoosh at every chapter change
        put(track, whoosh(0.9, 600, 2500), max(0, a - 0.5), 0.35, 0.1)
    track = np.clip(track / (np.max(np.abs(track)) + 1e-9) * 0.9, -1, 1)
    os.makedirs(SFXD, exist_ok=True)
    out = os.path.join(SFXD, "sfx_track.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((track * 32767).astype(np.int16).tobytes())
    json.dump(events, open(os.path.join(SFXD, "sfx_events.json"), "w"), indent=1)
    print("wrote", out, f"{total:.0f}s,", len(events), "events")


def mix():
    master = os.path.join(PROJ, "karthigai-deepam.mp4")
    nosfx = os.path.join(PROJ, "karthigai-deepam_nosfx.mp4")
    assert os.path.exists(master), master
    if not os.path.exists(nosfx):
        shutil.copy(master, nosfx)                                      # keep the silent-of-SFX master
    flt = ("[1:a]volume=3.0[fx];[0:a]asplit=2[m][k];"
           "[fx][k]sidechaincompress=threshold=0.05:ratio=7:attack=15:release=300:makeup=1[fxd];"
           "[m][fxd]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
    tmp = master + ".sfx.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", nosfx, "-i", os.path.join(SFXD, "sfx_track.wav"), "-filter_complex", flt,
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", tmp], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    os.replace(tmp, master)
    print("mixed", master)


if __name__ == "__main__":
    {"synth": synth, "mix": mix}[sys.argv[1]]()
