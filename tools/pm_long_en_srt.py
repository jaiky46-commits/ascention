"""English .srt for a Padmanabhaswamy long video from the CURRENT voice ledger (any voice, incl. OmniVoice) + <proj>/en_lines.json.
usage: pm_long_en_srt.py <part>      -> D:/Claude Project/Perumal/padmanabhaswamy-part<part>/padmanabhaswamy-part<part>.en.srt
English sentence i sits on Tamil sentence i when the counts match (word timings), else spread by character share over the cue's speech."""
import json, re, sys, textwrap

part = sys.argv[1]
P = f"D:/Claude Project/Perumal/padmanabhaswamy-part{part}/"
L = json.load(open(P + "voice/timing_ledger.json", encoding="utf8"))["cues"]
EN = json.load(open(P + "en_lines.json", encoding="utf8"))


def sents(t):
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", t) if p.strip()]


def ta_spans(c):
    toks = c["text"].split()
    wt = c["word_timings"]
    spans, a = [], 0
    if len(wt) != len(toks):
        return None
    for i, tk in enumerate(toks):
        if re.search(r"[.!?]['\"”’]*$", tk) and not tk.endswith("...") or i == len(toks) - 1:
            if a <= i:
                spans.append((wt[a]["offset_s"], wt[i]["offset_s"] + wt[i]["duration_s"]))
                a = i + 1
    return spans


def chunks(s, mx=84):
    out = []
    while len(s) > mx:
        cut = max(s.rfind(", ", 0, mx), s.rfind("; ", 0, mx), s.rfind(": ", 0, mx))
        if cut < mx // 3:
            cut = s.rfind(" ", 0, mx)
        out.append(s[:cut + 1].strip())
        s = s[cut + 1:].strip()
    return out + [s] if s else out


ent = []
for c in L:
    en = sents(EN[c["id"]])
    sp = ta_spans(c)
    if not sp or len(sp) != len(en):
        a, b = c["speech_start_s"], c["speech_end_s"]
        tot = sum(len(x) for x in en) or 1
        sp, s = [], a
        for x in en:
            e = s + (b - a) * len(x) / tot
            sp.append((s, e))
            s = e
    for x, (a, b) in zip(en, sp):
        ch = chunks(x)
        tot = sum(len(y) for y in ch) or 1
        s = a
        for y in ch:
            e = s + (b - a) * len(y) / tot
            ent.append([s, e, y])
            s = e
for k in range(len(ent) - 1):
    ent[k][1] = min(ent[k][1] + 0.5, ent[k + 1][0] - 0.02)


def ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


out = []
for i, (a, b, t) in enumerate(ent, 1):
    out.append(f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(textwrap.wrap(t, 42)) + "\n")
open(P + f"padmanabhaswamy-part{part}.en.srt", "w", encoding="utf-8").write("\n".join(out))
print(len(ent), "lines; last ends", ts(ent[-1][1]))
