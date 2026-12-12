import hashlib, json, os, re, sys, wave
A = r"D:\Claude Project\Ascension\Viral_200k_Plan"
CACHE = r"D:\Claude Project\VoiceTest\omni_cache"
SPEED = 0.90
h = lambda t: hashlib.sha1((t + f"|speed{SPEED}").encode("utf8")).hexdigest()[:16]
def lines_of(proj):
    raw = open(os.path.join(A, proj + ".md"), encoding="utf8").read().splitlines()
    i = next(k for k, l in enumerate(raw) if l.startswith("## "))
    out = [l.strip() for l in raw[i:] if l.strip() and not l.startswith(("#", ">"))]
    return [l.replace("\u201c", "").replace("\u201d", "").replace('"', "") for l in out]
if __name__ == "__main__":
    for proj, dst in (("V2_arupadai_NARRATION", r"D:\Claude Project\Ascension\arupadai-long\V2_arupadai_CUT.json"),
                      ("V1_meenakshi_NARRATION", r"D:\Claude Project\Ascension\meenakshi-long\V1_meenakshi_CUT.json")):
        L = lines_of(proj); miss = 0; tot = 0.0
        for t in L:
            p = os.path.join(CACHE, h(t) + ".wav")
            if not os.path.exists(p): miss += 1; continue
            with wave.open(p) as w: tot += w.getnframes() / w.getframerate()
        json.dump([{"text": t, "hash": h(t)} for t in L], open(dst, "w", encoding="utf8"), ensure_ascii=False, indent=0)
        print(proj, len(L), "lines, missing wavs", miss, f"raw sum {tot:.1f}s")
