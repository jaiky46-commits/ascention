"""Writes output/<slug>/<slug>.<lang>.srt -- a translated subtitle track (default English) timed
to the Tamil narration. Each cue's "<lang>" text (en / hi / kn / te ...) is split into short subtitle chunks (sentence /
comma boundaries, <= ~84 chars) and spread over that cue's spoken duration in
proportion to chunk length. Long-form briefs get the intro-bumper offset, exactly
like the Tamil .ta.srt (render.py shifts the uploaded .srt by the bumper length).

    .venv\\Scripts\\python tools\\make_en_srt.py [--config config_doc.json] [--lang en,hi,kn,te] <slug> [<slug> ...]
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.ledger import Ledger  # noqa: E402
from pipeline import config_select  # noqa: E402

MAX_CHARS = 84


def _chunks(text):
    parts = [p.strip() for p in re.split(r"(?<=[.!?।])\s+", text) if p.strip()]
    out = []
    for p in parts:
        while len(p) > MAX_CHARS:
            cut = max(p.rfind(", ", 0, MAX_CHARS), p.rfind(": ", 0, MAX_CHARS), p.rfind("; ", 0, MAX_CHARS))
            if cut < MAX_CHARS // 3:
                cut = p.rfind(" ", 0, MAX_CHARS)
            out.append(p[:cut + 1].strip())
            p = p[cut + 1:].strip()
        if p:
            out.append(p)
    return out


def _wrap(line, width=42):
    if len(line) <= width:
        return line
    mid = line.rfind(" ", 0, len(line) // 2 + 6)
    return line[:mid] + "\n" + line[mid + 1:] if mid > 0 else line


def _sentences(text):
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]


def _timed(text, meta, t0):
    """Translated text placed on the Tamil voice's real speech, not on the cue's whole length.
    The Tamil cue's sentences carry their spoken span (first word -> last word, from the voice's
    WordBoundary timing). When the translation has the same number of sentences (it is written
    line-for-line), each English sentence sits exactly on its Tamil sentence; otherwise the whole
    translation spreads over the cue's speech. Within a sentence, chunks split by length."""
    ta = [x for x in meta.get("sentences", []) if x.get("duration_s", 0) > 0]
    en = _sentences(text)
    if not en or not ta:
        return []
    if len(en) == len(ta):
        spans = [(x["offset_s"], x["offset_s"] + x["duration_s"]) for x in ta]
    else:
        a, b = ta[0]["offset_s"], ta[-1]["offset_s"] + ta[-1]["duration_s"]
        total = sum(len(x) for x in en) or 1
        spans, s = [], a
        for x in en:
            e = s + (b - a) * len(x) / total
            spans.append((s, e))
            s = e
    # English has no word timing of its own: every line starts on the nearest Tamil word onset, so a
    # line never appears inside one of Kumar's pauses (a linear split once landed 0.26 s into one)
    onsets = [w["offset_s"] for w in meta.get("words", [])]

    def snap(x, lo, hi):
        near = [o for o in onsets if lo - 0.01 <= o <= hi]
        return min(near, key=lambda o: abs(o - x)) if near else x

    lines = []  # (linear start, linear end, text) across the whole cue
    for sent, (a, b) in zip(en, spans):
        chunks = _chunks(sent)
        total = sum(len(x) for x in chunks) or 1
        s = a
        for x in chunks:
            e = s + (b - a) * len(x) / total
            lines.append((s, e, x))
            s = e
    # every line after the first starts on the Tamil word onset nearest its estimate (never inside a pause)
    out, prev = [], None
    for k, (s, e, x) in enumerate(lines):
        if k:
            s = snap(s, prev + 0.3, lines[k + 1][0] if k + 1 < len(lines) else e)
        out.append([t0 + s, t0 + e, x])
        prev = s
    for k in range(len(out) - 1):
        out[k][1] = out[k + 1][0]  # a line runs until the next one starts
    out = [tuple(o) for o in out]
    # hold each line a little past its last word, but never into the next line
    held = []
    for i, (s, e, x) in enumerate(out):
        nxt = out[i + 1][0] if i + 1 < len(out) else e + 0.6
        held.append((s, min(e + 0.6, nxt), x))
    return held


def _ts(s):
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def _bumper_offset(brief, config):
    if brief.get("format") == "short" or brief.get("start_bumper") is False:
        return 0.0
    cfg = json.load(open(config, encoding="utf-8"))
    bumper = cfg["render"].get("bumper")
    if not bumper or not os.path.exists(bumper):
        return 0.0
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", bumper],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def build(slug, lang="en", config=None):
    b = json.load(open(f"briefs/{slug}.json", encoding="utf-8"))
    L = Ledger(f"work/{slug}/tts_index.json")
    config = config_select.resolve(b, config)   # follows the brief; never silently config.json
    t = _bumper_offset(b, config)
    # same voice resolution as render.py: brief keys win, else the config's tts block
    tts = json.load(open(config, encoding="utf-8"))["tts"]
    spec = {k: b.get(k, tts.get(k)) for k in ("voice", "rate", "pitch")}
    style = b.get("style", tts.get("style"))
    if style:
        spec["style"] = style
    entries = []
    mid = b.get("mid_intro")  # channel intro spliced in after a cue: later subtitles move by its length
    mid_dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mid["src"]],
                                   capture_output=True, text=True).stdout.strip()) if mid else 0.0
    for c in b["cues"]:
        cue_spec = {**spec, **{k: c[k] for k in ("voice", "rate", "pitch") if k in c}}
        meta = L.get({"kind": "tts", "id": c["id"], "text": c["text"], **cue_spec})["meta"]
        d = meta["duration_s"]
        entries += _timed(c.get(lang, ""), meta, t)
        t += d + c.get("pause_after", 0)  # render.py pads the cue's audio by pause_after
        if mid and c["id"] == mid["after_cue"]:
            t += mid_dur
    path = f"output/{slug}/{slug}.{lang}.srt"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for i, (s, e, x) in enumerate(entries, 1):
            f.write(f"{i}\n{_ts(s)} --> {_ts(e)}\n{_wrap(x)}\n\n")
    print(f"{path}: {len(entries)} subtitles, ends {_ts(t)}")


if __name__ == "__main__":
    args, config, langs = sys.argv[1:], None, ["en"]
    while args and args[0].startswith("--"):
        flag, val, args = args[0], args[1], args[2:]
        if flag == "--config":
            config = val
        elif flag == "--lang":
            langs = val.split(",")
    for slug in args:
        for lang in langs:
            build(slug, lang, config)
