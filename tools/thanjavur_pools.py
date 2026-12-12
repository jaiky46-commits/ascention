# -*- coding: utf-8 -*-
"""thanjavur-big-temple: ordered picture pools per chapter for ascension_render.py (keys = 8-hex of the th_NN number)."""
CHAP_KEYS = ["HOOK", "ஒன்று", "இரண்டு", "மூன்று", "நான்கு", "ஐந்து", "ஆறு", "ஏழு", "எட்டு", "ஒன்பது", "பத்து", "பதினொன்று", "துப்புகளின்", "பன்னிரண்டு"]
GAP_SAME, GAP_CHAP, SPLIT_AT, SPLIT3_AT, MAX_HOLD = 0.45, 0.6, 4.6, 9.5, 34
SEC = {"HOOK": (1, 9), "ஒன்று": (10, 18), "இரண்டு": (19, 26), "மூன்று": (27, 34), "நான்கு": (35, 45), "ஐந்து": (46, 52), "ஆறு": (53, 58),
       "ஏழு": (59, 62), "எட்டு": (63, 71), "ஒன்பது": (72, 80), "பத்து": (81, 88), "பதினொன்று": (89, 95), "பன்னிரண்டு": (96, 100)}
CLUES = [29, 37, 55, 63, 77]           # one picture per clue, taken out of their own chapters so nothing repeats
def hx(n): return "%08x" % n
pool = {}
for k, (a, b) in SEC.items():
    pool[k] = [hx(n) for n in range(a, b + 1) if n not in CLUES]
pool["துப்புகளின்"] = [hx(n) for n in CLUES]
pool["பதினொன்று"].append(hx(1092))      # spare second gifts picture
import glob, os
_C = {"HOOK": [12, 48], "ஒன்று": [13, 15, 14, 16], "இரண்டு": [18, 19, 20, 4, 9], "மூன்று": [24, 26, 27], "நான்கு": [7, 3],
      "ஐந்து": [21, 22, 23], "ஆறு": [28, 29, 25, 6], "ஏழு": [10, 11], "எட்டு": [1], "ஒன்பது": [8],
      "பத்து": [31, 32, 33, 34, 35, 38, 40, 39, 2, 36, 37], "பதினொன்று": [5, 42, 43, 44, 45], "பன்னிரண்டு": [47, 49, 41]}
_CF = {}
for _f in glob.glob("D:/Claude Project/Ascension/thanjavur-big-temple/commons/*/*.jpg"):
    _b = os.path.basename(_f)
    if _b[:2].isdigit() and "_rejected" not in _f: _CF[int(_b[:2])] = _b[:6]
def _mix(a, b):
    out, n, m = [], len(a), len(b)
    i = j = 0
    while i < n or j < m:
        if j < m and (i >= n or j * n <= i * m): out.append(b[j]); j += 1
        else: out.append(a[i]); i += 1
    return out
for k, nums in _C.items():
    pool[k] = _mix(pool[k], [_CF[n] for n in nums if n in _CF])
POOLS = {"thanjavur-big-temple": pool}
CHIPS = {}
