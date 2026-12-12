r"""English .en.srt for Kumbakonam (OmniVoice cues): en_lines.json split into chunks over each cue's speech span, shifted by the mid-video intro."""
import json, os, re, sys
P = r"D:\Claude Project\Perumal\kumbakonam-5-divya-desams"
SLUG = "kumbakonam-5-divya-desams"
led = json.load(open(f"{P}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
en = json.load(open(f"{P}/en_lines.json", encoding="utf-8"))
info = json.load(open(f"{P}/_build_info.json", encoding="utf-8"))
intro_i = int(info["intro_after_cue"][1:]); dur = info["intro_end_s"] - info["intro_start_s"]
MAX = 84
def chunks(t):
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", t) if p.strip()]
    out = []
    for p in parts:
        while len(p) > MAX:
            cut = max(p.rfind(", ", 0, MAX), p.rfind(" ", 0, MAX))
            out.append(p[:cut].strip()); p = p[cut:].lstrip(", ")
        out.append(p)
    return out
def ts(s):
    ms = int(round(s * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"
rows = []
for i, c in enumerate(led):
    off = dur if i > intro_i else 0.0
    a, b = c["speech_start_s"] + off, c["speech_end_s"] + off
    ch = chunks(en[c["id"]]); tot = sum(len(x) for x in ch)
    t = a
    for x in ch:
        d = (b - a) * len(x) / tot
        rows.append((t, t + d, x)); t += d
with open(f"{P}/{SLUG}.en.srt", "w", encoding="utf-8") as f:
    for k, (a, b, x) in enumerate(rows, 1):
        f.write(f"{k}\n{ts(a)} --> {ts(b)}\n{x}\n\n")
print(len(rows), "subtitle lines")
