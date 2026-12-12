r"""Shot planner for the Thirukkadaiyur edit style (plan flickering-hatching-grove). Turns timed cues into a shot table.
    .venv\Scripts\python tools\shot_planner.py <timing_ledger.json> [out.md] [--kinds kinds.json]
Input : voice/timing_ledger.json  (list of cues with start/end seconds; field names tried: start,end / t0,t1 / s,e)
Output: SHOT_TABLE.md + shots.json  -> one row per shot: no, cue, start, dur, kind, crop, motion, chip.
Rules : target shots/min follows config_doc_ref.json shot_style.curve_per_min; a shot is 1.8-6 s (hard max 8); one new picture per
        sentence, long cues are split into 2-4 s shots; consecutive shots never share the same motion; the same picture may appear
        in 2 shots only with different crops (crop A/B), motif reuse only for ids listed in kinds.json 'motifs'.
kinds.json (optional): {"<cue id>": {"kind":"card|map|photo|painting|still","chip":"கல்வெட்டு","pic":"name"}}"""
import json, os, sys

CFG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config_doc_ref.json")
MOTIONS = ["zoom_in", "pan_left", "zoom_out", "pan_right", "zoom_in_up", "pan_down"]

def cue_times(c):
    for a, b in (("start", "end"), ("t0", "t1"), ("s", "e"), ("start_s", "end_s")):
        if a in c and b in c: return float(c[a]), float(c[b])
    raise KeyError(list(c))

def plan(cues, kinds=None, cfg=None):
    cfg = cfg or json.load(open(CFG, encoding="utf-8")); st = cfg["shot_style"]; curve = st["curve_per_min"]; mx = st["max_shot_s"]
    kinds = kinds or {}; shots = []; last_motion = None; used = {}
    for i, c in enumerate(cues):
        a, b = cue_times(c); d = b - a
        per_min = curve[min(int(a // 60), len(curve) - 1)]
        target = 60.0 / per_min                       # seconds per shot at this point of the video
        n = max(1, round(d / target)); n = min(n, max(1, int(d // 1.8)))
        while d / n > mx: n += 1
        k = kinds.get(c.get("id", f"c{i:03d}"), {})
        for j in range(n):
            m = next(x for x in MOTIONS if x != last_motion) if j == 0 else MOTIONS[(MOTIONS.index(last_motion) + 1 + j) % 6]
            if m == last_motion: m = MOTIONS[(MOTIONS.index(m) + 2) % 6]
            last_motion = m
            pic = k.get("pic") or f"cue{i:03d}"
            crop = "A" if used.get(pic, 0) == 0 else "B"; used[pic] = used.get(pic, 0) + 1
            if used[pic] > 2 and pic not in (kinds.get("motifs") or []): crop = "NEEDS-NEW-PICTURE"
            shots.append({"cue": c.get("id", f"c{i:03d}"), "start": round(a + j * d / n, 2), "dur": round(d / n, 2), "kind": k.get("kind", "still"),
                          "pic": pic, "crop": crop, "motion": m, "chip": k.get("chip", ""), "text": (c.get("text") or "")[:50]})
    return shots

def report(shots):
    D = shots[-1]["start"] + shots[-1]["dur"]; pics = {s["pic"] for s in shots}
    by = {}
    for s in shots: by[s["kind"]] = by.get(s["kind"], 0) + 1
    return (f"{len(shots)} shots in {D/60:.1f} min = {len(shots)/(D/60):.1f}/min; ~{len(pics)} pictures ({len(pics)/(D/60):.1f}/min); kinds {by}; "
            f"longest {max(s['dur'] for s in shots):.1f}s; needs-new-picture {sum(s['crop']=='NEEDS-NEW-PICTURE' for s in shots)}")

if __name__ == "__main__":
    led = json.load(open(sys.argv[1], encoding="utf-8")); cues = led["cues"] if isinstance(led, dict) and "cues" in led else led
    kinds = json.load(open(sys.argv[sys.argv.index("--kinds") + 1], encoding="utf-8")) if "--kinds" in sys.argv else None
    sh = plan(cues, kinds); print(report(sh))
    out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "SHOT_TABLE.md"
    json.dump(sh, open(os.path.splitext(out)[0] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["# SHOT TABLE", "", report(sh), "", "| # | cue | start | dur | kind | pic | crop | motion | chip |", "|---|---|---|---|---|---|---|---|---|"]
    for i, s in enumerate(sh, 1): L.append(f"| {i} | {s['cue']} | {s['start']:.1f} | {s['dur']:.1f} | {s['kind']} | {s['pic']} | {s['crop']} | {s['motion']} | {s['chip']} |")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
