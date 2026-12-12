"""Align the Kapaleeswarar script sentences to the merged ElevenLabs voice (silence segments + anchors).
Output: D:\\Claude Project\\63 Nayanmars\\kapaleeswarar\\_units_aligned.json  [{text,start,end,kind}]"""
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
D = r"D:\Claude Project\63 Nayanmars\kapaleeswarar"
SIL = sys.argv[1] if len(sys.argv) > 1 else "_sil_raw.txt"
OUT = sys.argv[2] if len(sys.argv) > 2 else "_units_aligned.json"
raw = open(D + "\\" + SIL).read()
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", raw)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", raw)]
segs = []; cur = 0.0
for a, b in zip(st, en):
    if a - cur > 0.15:
        segs.append((cur, a))
    cur = b
segs.append((cur, 643.7))
t = open(r"C:\Users\Radhika\Kapaleeswarar_Tamil_Narration.txt", encoding="utf-8").read()
cutkey = "அவர்கள் யார் தெரியுமா?"
cut = t.index(cutkey) + len(cutkey)


def units(s):
    s = re.sub(r"\.\.\.", "…", s)
    parts = re.split(r"(?<=[.?!…])\s+|\n+", s)
    return [p.strip() for p in parts if p.strip()]


U1 = units(t[:cut]); U2 = units(t[cut:])
U = U1 + U2; n1 = len(U1)


def L(u):
    return max(1, len(re.sub(r"[\s….,?!]", "", u)))


tot = sum(L(u) for u in U); speech = sum(b - a for a, b in segs); r = speech / tot


def align(Us, ss):
    n, m = len(Us), len(ss); INF = 1e18
    dp = [[INF] * (m + 1) for _ in range(n + 1)]; bk = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if dp[i][j] >= INF:
                continue
            for k in (1, 2, 3, 4):
                if i < n and j + k <= m:
                    dur = sum(b - a for a, b in ss[j:j + k]); pred = L(Us[i]) * r
                    c = dp[i][j] + abs(dur - pred) / (pred ** 0.5 + 0.5) + 0.4 * (k - 1)
                    if c < dp[i + 1][j + k]:
                        dp[i + 1][j + k] = c; bk[i + 1][j + k] = ("u", 1, k)
            for q in (2, 3, 4):
                if i + q <= n and j + 1 <= m:
                    dur = ss[j][1] - ss[j][0]; pred = sum(L(u) for u in Us[i:i + q]) * r
                    c = dp[i][j] + abs(dur - pred) / (pred ** 0.5 + 0.5) + 0.6 * (q - 1)
                    if c < dp[i + q][j + 1]:
                        dp[i + q][j + 1] = c; bk[i + q][j + 1] = ("m", q, 1)
    i, j = n, m; ops = []
    while i > 0 or j > 0:
        kind, q, k = bk[i][j]; ops.append((kind, q, k, i, j)); i -= q; j -= k
    ops.reverse()
    out = [None] * n
    for kind, q, k, i1, j1 in ops:
        i0 = i1 - q; j0 = j1 - k
        if kind == "u":
            out[i0] = (ss[j0][0], ss[j1 - 1][1], "seg")
        else:
            a, b = ss[j0]; chars = [L(u) for u in Us[i0:i1]]; s = sum(chars); cs = a
            for idx, c in zip(range(i0, i1), chars):
                d = (b - a) * c / s; out[idx] = (cs, cs + d, "split"); cs += d
    return out


def unit_idx(prefix):
    return [i for i, u in enumerate(U) if u.startswith(prefix)][0]


def seg_idx(tm):
    return min(range(len(segs)), key=lambda j: abs(segs[j][0] - tm))


k1 = [i for i, s in enumerate(segs) if abs(s[1] - 369.7) < 0.3][0] + 1
# hard anchors verified by listening-check (speech model) : (unit starts with, segment starts near t)
ANCH = [("ஏன் கபாலீஸ்வரர்?", 36.2), ("கபாலம் என்றால்", 38.0), ("அடுத்த கேள்வி.", 78.4), ("அவர்கள் யார் தெரியுமா?", 368.5)]
extra = json.load(open(D + r"\_extra_anchors.json", encoding="utf-8")) if __import__("os").path.exists(D + r"\_extra_anchors.json") else []
anch = [(0, 0)] + [(unit_idx(p), seg_idx(tm)) for p, tm in ANCH + [tuple(e) for e in extra]] + [(n1, k1), (len(U), len(segs))]
anch = sorted(set(anch))
out = []
for (ia, ja), (ib, jb) in zip(anch, anch[1:]):
    if ib > ia:
        out += align(U[ia:ib], segs[ja:jb])
res = [{"text": u, "start": round(a, 2), "end": round(b, 2), "kind": kd} for u, (a, b, kd) in zip(U, out)]
json.dump(res, open(D + "\\" + OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("units", len(U), "segments", len(segs), "rate", round(r, 4))
bad = [(i, x["start"], x["end"], round((x["end"] - x["start"]) / L(x["text"]), 3), x["text"][:30]) for i, x in enumerate(res)
       if abs((x["end"] - x["start"]) / L(x["text"]) - r) / r > 0.7]
print("outliers", len(bad))
for b in bad: print(b)
for i, x in enumerate(res):
    if any(k in x["text"] for k in ["ஏன் கபாலீஸ்வரர்", "அடுத்த கேள்வி", "ஏன் மயிலாப்பூர்?", "ஆண்டுகள் கடந்தன", "எட்டுப் பாடல்கள்", "வெடித்தது"]):
        print(i, x["start"], x["end"], x["kind"], x["text"][:34])

