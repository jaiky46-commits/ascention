# -*- coding: utf-8 -*-
r"""English subtitles timed from the SHIPPED Tamil .ta.srt (so they always match the burned captions of the rendered video).
Each narration cue = consecutive Tamil phrases whose words add up to the cue's words; the English line for that cue is split at
sentence breaks and spread over [first phrase start, last phrase end] by character share.
    .venv\Scripts\python tools\en_srt_from_ta.py <slug>        (needs <project>\work\en_lines.txt, one line per cue, same order as NARRATION.md)"""
import os, re, sys
A = r"D:\Claude Project\Ascension"
slug = sys.argv[1]; P = os.path.join(A, slug)
raw = open(os.path.join(P, "NARRATION.md"), encoding="utf8").read().splitlines()
raw = raw if "-short-" in slug else raw[next(k for k, l in enumerate(raw) if l.startswith("## ")):]
cues = [l.strip().replace("\u201c", "").replace("\u201d", "").replace('"', "") for l in raw if l.strip() and not l.startswith("#")]
en = [l.strip() for l in open(os.path.join(P, "work", "en_lines.txt"), encoding="utf8").read().splitlines() if l.strip()]
assert len(en) == len(cues), (len(en), len(cues))
def tsec(s):
    h, m, r = s.split(":"); sec, ms = r.split(","); return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
ph = []
for blk in open(os.path.join(P, slug + ".ta.srt"), encoding="utf8").read().strip().split("\n\n"):
    ln = blk.split("\n"); a, b = ln[1].split(" --> "); ph.append((tsec(a), tsec(b), " ".join(ln[2:])))
i, out = 0, []
for c, t in zip(cues, en):
    need = len(c.split()); got = 0; first = i
    while got < need:
        got += len(ph[i][2].split()); i += 1
    assert got == need, ("phrase/cue word mismatch", c[:30])
    s, e = ph[first][0], ph[i - 1][1]
    parts = [p for p in re.split(r"(?<=[.?!])\s+", t) if p]; chunks, cur = [], ""
    for p in parts:
        if cur and len(cur) + len(p) > 84: chunks.append(cur); cur = p
        else: cur = (cur + " " + p).strip()
    if cur: chunks.append(cur)
    tot = sum(len(x) for x in chunks); acc = 0
    for x in chunks:
        a0 = s + (e - s) * acc / tot; acc += len(x); a1 = s + (e - s) * acc / tot; out.append((a0, a1, x))
assert i == len(ph), (i, len(ph))
with open(os.path.join(P, slug + ".en.srt"), "w", encoding="utf8") as f:
    for k, (a, b, x) in enumerate(out, 1):
        f.write(f"{k}\n{srt_time(a)} --> {srt_time(b)}\n{x}\n\n")
print(slug, "wrote", len(out), "English captions; ends", round(out[-1][1], 1), "s")
