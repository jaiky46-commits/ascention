# -*- coding: utf-8 -*-
"""English subtitle track for palani-part1: one hand-translated English line per narration cue (work/en_lines.txt, same order as
NARRATION.md), timed from the SAME cue clock the renderer uses (ascension_render.build_ledger). Long cues are split at sentence
breaks and timed by character share.
    .venv\\Scripts\\python tools\\palani_en_srt.py palani-part1"""
import os, re, sys
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else "palani-part1"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascension_render as R

cues, _, total = R.build_ledger()
en = [l.strip() for l in open(os.path.join(R.PROJ, "work", "en_lines.txt"), encoding="utf8").read().splitlines() if l.strip()]
assert len(en) == len(cues), (len(en), len(cues))
out = []
for c, t in zip(cues, en):
    parts = [p for p in re.split(r"(?<=[.?!])\s+", t) if p]
    chunks, cur = [], ""
    for p in parts:
        if cur and len(cur) + len(p) > 84:
            chunks.append(cur); cur = p
        else:
            cur = (cur + " " + p).strip()
    if cur:
        chunks.append(cur)
    tot = sum(len(x) for x in chunks)
    a, dur, acc = c["start_s"], c["end_s"] - c["start_s"], 0
    for x in chunks:
        s0 = a + dur * acc / tot; acc += len(x); s1 = a + dur * acc / tot
        out.append((s0, s1, x))
with open(os.path.join(R.PROJ, R.SLUG + ".en.srt"), "w", encoding="utf8") as f:
    for i, (s0, s1, x) in enumerate(out, 1):
        f.write(f"{i}\n{R.srt_time(s0)} --> {R.srt_time(s1 + 0.05)}\n{x}\n\n")
print("wrote", len(out), "English captions for", len(cues), "cues; ends", round(out[-1][1], 2), "s")
