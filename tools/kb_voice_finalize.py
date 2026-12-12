r"""Kumbakonam voice, last step (light, no synthesis). Run only after D:\Claude Project\VoiceTest\kb.log says KB VOICE DONE.

    .venv\Scripts\python tools\kb_voice_finalize.py

1 merges the ASR / clipped-end / pace / risky-word results (work/kumbakonam-5-divya-desams/qa_scan.json) into qa_report.json
2 writes voice/timecodes.json: real [INTRO BUMPER HERE] time (= start of cue 16, after cue 15's pad) and each chapter start
3 checks no cue holds a still for more than 40 s
Writes to the D: voice dir and the output\Ascention mirror. Prints the summary for the report.
"""
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
D_VOICE = r"D:\Claude Project\Perumal\kumbakonam-5-divya-desams\voice"
MIRROR = os.path.join(ROOT, "output", "Ascention", "kumbakonam-5-divya-desams", "voice")
SCAN = os.path.join(ROOT, "work", "kumbakonam-5-divya-desams", "qa_scan.json")


def tc(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


led = json.load(open(os.path.join(D_VOICE, "timing_ledger.json"), encoding="utf-8"))
rep = json.load(open(os.path.join(D_VOICE, "qa_report.json"), encoding="utf-8"))
cues = led["cues"]
assert len(cues) == 135, len(cues)

chapters, seen = [], set()
for c in cues:
    if c["chapter"] not in seen:
        seen.add(c["chapter"])
        chapters.append({"chapter": c["chapter"], "first_cue": int(c["id"][1:]) + 1, "start_s": c["start_s"], "tc": tc(c["start_s"])})
c15, c16 = cues[14], cues[15]
bumper = {"after_cue": 15, "before_cue": 16, "insert_at_s": c16["start_s"], "tc": tc(c16["start_s"]),
          "cue15_speech_end_s": c15["speech_end_s"]}
long_cues = [(c["id"], c["duration_s"]) for c in cues if c["duration_s"] > 40]
tcs = {"total_s": led["total_s"], "total_tc": tc(led["total_s"]), "intro_bumper": bumper, "chapters": chapters,
       "cues_over_40s": long_cues}

if os.path.exists(SCAN):
    scan = json.load(open(SCAN, encoding="utf-8"))
    rows = [scan["cues"][str(n)] for n in range(1, 136) if str(n) in scan["cues"]]
    rep["asr_check"] = {
        "method": "faster-whisper small (ta), greedy; CER judged relative to the median, a proxy - native ear still needed",
        "summary": scan.get("summary"),
        "residual_flags": {f"c{r['num'] - 1:03d}": r["flags"] for r in rows if r.get("flags")},
        "per_cue": {f"c{r['num'] - 1:03d}": {"cer": r["cer"], "wps": r["wps"], "end_gap_s": r["end_gap_s"],
                                              "risky": r["risky"], "asr": r["asr"]} for r in rows},
        "takes_tried": sorted({os.path.basename(p) for p in scan.get("takes", {})}),
    }
rep["timecodes"] = tcs
rep["cues_over_40s"] = long_cues
json.dump(rep, open(os.path.join(D_VOICE, "qa_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(tcs, open(os.path.join(D_VOICE, "timecodes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for f in ("qa_report.json", "timecodes.json"):
    os.makedirs(MIRROR, exist_ok=True)
    shutil.copy2(os.path.join(D_VOICE, f), os.path.join(MIRROR, f))

print(f"total {led['total_s']:.1f} s = {tc(led['total_s'])} ({led['total_s'] / 60:.2f} min)  LUFS {rep.get('integrated_LUFS')}")
print(f"INTRO BUMPER at {bumper['tc']} ({bumper['insert_at_s']} s), between cue 15 and 16")
for ch in chapters:
    print(f"{ch['tc']}  cue {ch['first_cue']:>3}  {ch['chapter']}")
print("cues over 40 s:", long_cues or "none")
print("fast:", rep.get("fast_cues(>1.35x)"), "slow:", rep.get("slow_cues(<0.65x)"))
print("residual ASR/clip/pace flags:", json.dumps(rep.get("asr_check", {}).get("residual_flags", {}), ensure_ascii=False))
