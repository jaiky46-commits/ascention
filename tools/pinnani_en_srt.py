r"""Pinnani English subtitles: <ep>\narration_en.txt (one line per narrated sentence, same order as
audio\timings.json) -> <ep>\render\pinnani-<slug>.en.srt, timed to each Tamil sentence. Long lines split at
commas/spaces (<= 84 chars) and share the sentence's time by length. pinnani_prepend_intro.py then shifts it.

    .\.venv\Scripts\python tools\pinnani_en_srt.py "D:\Claude Project\Pinnani\ep02-nokia"
"""
import json
import os
import sys

MAX = 84


def split(text):
    out = []
    while len(text) > MAX:
        cut = max(text.rfind(", ", 0, MAX), text.rfind(": ", 0, MAX), text.rfind("… ", 0, MAX))
        if cut < MAX // 3:
            cut = text.rfind(" ", 0, MAX)
        out.append(text[:cut + 1].strip())
        text = text[cut + 1:].strip()
    return out + [text]


def ts(s):
    ms = round(s * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    ep = sys.argv[1].rstrip("/\\")
    t = json.load(open(os.path.join(ep, "audio", "timings.json"), encoding="utf-8"))
    en = [l.strip() for l in open(os.path.join(ep, "narration_en.txt"), encoding="utf-8") if l.strip()]
    sents = t["sentences"]
    assert len(en) == len(sents), f"{len(en)} English lines vs {len(sents)} sentences"
    rows = []
    for s, line in zip(sents, en):
        parts = split(line)
        total = sum(len(p) for p in parts)
        a = s["start"]
        for p in parts:
            b = a + (s["end"] - s["start"]) * len(p) / total
            rows.append((a, b, p))
            a = b
    out = os.path.join(ep, "render", f"pinnani-{os.path.basename(ep)}.en.srt")
    with open(out, "w", encoding="utf-8") as f:
        for i, (a, b, p) in enumerate(rows, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{p}\n\n")
    print(out, len(rows), "subtitles, ends", ts(rows[-1][1]))


if __name__ == "__main__":
    main()
