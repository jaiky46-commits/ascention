# -*- coding: utf-8 -*-
r"""Lay the Yali animated inserts on the real narration timeline -> D:\Claude Project\Ascension\yali-part1\inserts\plan.json
    .venv\Scripts\python tools\yali_inserts.py        (needs the voice finished: reads the cue times via ascension_render.build_ledger)
Inserts = the 3 Flow animation clips (first 11.8 s, in order) + 4 HyperFrames graphics placed at named narration lines."""
import json, os, sys
sys.argv = ["ascension_render.py", "yali-part1", "--plan"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascension_render as R

P = r"D:\Claude Project\Ascension\yali-part1"
CLIPS = [("Camera_pushes_toward_carved_pillar", 3.92), ("Light_sweeping_stone_sculpture_face", 3.92), ("Figure_standing_in_pillared_hall", 3.92)]
HF = [("hf_y_poems", "ஏன்னா சங்கப் பாடல்கள்ல", 14.0), ("hf_y_types", "சிம்ம வியாளம்", 20.0),
      ("hf_y_size", "ஒரு ஆசிய ஆண் யானை", 15.0), ("hf_y_know", "நமக்குத் தெரிஞ்சது", 16.0)]

cues, _, total = R.build_ledger()
plan, t = [], 0.0
for i, (n, d) in enumerate(CLIPS, 1):
    plan.append({"id": f"C{i}", "kind": "clip", "t0": round(t, 2), "t1": round(t + d, 2), "file": os.path.join(P, "clips30", n + ".mp4")}); t += d
for name, prefix, dur in HF:
    c = next((c for c in cues if c["text"].startswith(prefix)), None)
    if c is None:
        raise SystemExit(f"STOP: no narration line starts with {prefix!r}")
    t0 = c["start_s"]
    plan.append({"id": name, "kind": "hf", "t0": round(t0, 2), "t1": round(min(total - 2, t0 + dur), 2), "file": os.path.join(P, "hf", name + ".mp4")})
plan.sort(key=lambda w: w["t0"])
for a, b in zip(plan, plan[1:]):
    assert a["t1"] <= b["t0"] + 1e-6, f"inserts overlap: {a['id']} / {b['id']}"
missing = [w["file"] for w in plan if not os.path.exists(w["file"])]
os.makedirs(os.path.join(P, "inserts"), exist_ok=True)
json.dump(plan, open(os.path.join(P, "inserts", "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(f"narration {total:.1f} s ({total / 60:.2f} min); {len(plan)} inserts:")
for w in plan:
    print(f"  {w['id']:12s} {w['t0']:6.1f}-{w['t1']:6.1f}s")
if missing:
    print("NOT RENDERED YET:", [os.path.basename(m) for m in missing])
