"""Standalone Palani Part 1 insert builder (voice not final -> explicit clip durations, no TTS offsets).
    python tools/palani_hf.py write                 # write HTML projects into OUT/_src/<name>
    python tools/palani_hf.py snap [name ...]       # PNG stills into OUT/_stills (needs the render gate)
    python tools/palani_hf.py render [name ...]     # mp4 into OUT/<name>.mp4 (waits for 'ALL DONE' in the voice log)
"""
import os, sys, time, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hf_inserts as H
from palani_eps.ep01 import HF

OUT = "D:/Claude Project/Ascension/palani-part1/hf"
GATE = "D:/Claude Project/VoiceTest/part1_queue_palani13.log"
KEY = {v[0]: (k, v) for k, v in HF.items()}


def items(names):
    return [(v[0], v[1], dict(v[2])) for v in HF.values() if not names or v[0] in names]


def write(names=None):
    for name, tpl, p in items(names):
        dur = p.pop("dur")
        H.stage(f"{OUT}/_src/{name}", tpl, p, dur)
        print(f"{name:20s} {tpl:16s} {dur:4.1f}s")


def gate():
    while "ALL DONE" not in open(GATE, encoding="utf-8", errors="replace").read():
        print(time.strftime("%H:%M:%S"), "waiting for ALL DONE in", GATE, flush=True)
        time.sleep(240)


def render(names=None):
    gate()
    for name, tpl, p in items(names):
        out = f"{OUT}/{name}.mp4"
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            print("skip (done):", out)
            continue
        ok, txt = H.lint_dir(f"{OUT}/_src/{name}")
        if not ok:
            print(txt[-1200:]); raise SystemExit("lint failed " + name)
        H.render_dir(f"{OUT}/_src/{name}", out, 2)
        print("rendered:", out, flush=True)


def snap(names=None):
    gate()
    for name, tpl, p in items(names):
        dur = p["dur"]
        pts = [dur * f for f in (0.35, 0.62, 0.92)]
        H.snapshot_dir(f"{OUT}/_src/{name}", pts, f"{OUT}/_stills/{name}")
        print("stills:", name, flush=True)


if __name__ == "__main__":
    cmd, names = sys.argv[1], sys.argv[2:]
    {"write": write, "render": render, "snap": snap}[cmd](names or None)
