r"""Overnight chain for Kumbakonam 5 Divya Desams. Runs every heavy step ONE AT A TIME, retries each failed step once (after 5 min),
and logs to D:\...\OVERNIGHT.log.  Resumable: every step skips work that is already done, so re-running is safe.

    .venv\Scripts\python tools\kdd_overnight.py
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
SLUG = "kumbakonam-5-divya-desams"
P = r"D:\Claude Project\Perumal\kumbakonam-5-divya-desams"
VT = r"D:\Claude Project\VoiceTest"
LOG = os.path.join(P, "OVERNIGHT.log")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", HF_WORKERS="1")


def log(*a):
    line = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def sh(cmd, tag, timeout=None):
    log("RUN", tag)
    r = subprocess.run(cmd, cwd=ROOT, env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    open(os.path.join(P, f"_log_{tag}.txt"), "w", encoding="utf-8").write((r.stdout or "") + "\n--- stderr ---\n" + (r.stderr or ""))
    log(f"  {tag} rc={r.returncode}")
    return r.returncode == 0


def step(tag, cmd, tries=2, wait=300):
    for k in range(tries):
        if sh(cmd, tag):
            return True
        log(f"  {tag} failed (try {k + 1}/{tries})")
        if k + 1 < tries:
            time.sleep(wait)
    log(f"STEP FAILED: {tag} -- chain continues only if later steps do not need it")
    return False


def voice_done():
    try:
        return "KB VOICE DONE" in open(os.path.join(VT, "kb.log"), encoding="utf-8", errors="replace").read()
    except OSError:
        return False


def clean_all():
    fmap = json.load(open(os.path.join(P, "FLOW_MAP.json"), encoding="utf-8"))
    jobs = []
    for v in [x for x in fmap.values() if isinstance(x, dict) and x.get("file")]:
        jobs.append((os.path.join(P, "Flow", v["file"]), os.path.join(P, "flow_clean", v["file"])))
    for f in glob.glob(os.path.join(P, "flow_b", "kdd_*_cue.jpg")):
        jobs.append((f, os.path.join(P, "flow_b_clean", os.path.basename(f))))
    for f in glob.glob(os.path.join(P, "Flow", "Vishnu_standing*.jpg")):
        jobs.append((f, os.path.join(P, "flow_clean", os.path.basename(f))))
    for f in glob.glob(os.path.join(P, "Flow", "Figure_walking*.mp4")):
        jobs.append((f, os.path.join(P, "clips_clean", os.path.basename(f))))
    ok = True
    for src, dst in jobs:
        if os.path.exists(dst) and os.path.getsize(dst) > 10000:
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        good = False
        for _ in range(2):
            r = subprocess.run(["flow-auto", "clean", src, "-o", dst, "--mark", "flow"], capture_output=True, text=True, encoding="utf-8", errors="replace", shell=True)
            if r.returncode == 0 and os.path.exists(dst):
                good = True
                break
            time.sleep(20)
        if not good:
            log("  clean FAILED", os.path.basename(src), (r.stderr or r.stdout)[-200:])
            ok = False
    log(f"clean: {len(jobs)} files, ok={ok}")
    return ok


def main():
    log("overnight chain start; waiting for the long voice")
    while not voice_done():
        time.sleep(120)
    log("voice done")
    time.sleep(30)
    step("voice_finalize", [PY, "tools/kb_voice_finalize.py"])
    for k in range(2):
        if clean_all():
            break
        time.sleep(120)
    # thumbnail base = the hook still (cue 1)
    fmap = json.load(open(os.path.join(P, "FLOW_MAP.json"), encoding="utf-8"))
    src = os.path.join(P, "flow_clean", fmap["1"]["file"])
    if os.path.exists(src):
        shutil.copyfile(src, os.path.join(P, "thumb_base.jpg"))
    step("hf_render", [PY, os.path.join(P, "hf_build_all.py"), "render"], tries=3, wait=600)
    ok = step("build_slots", [PY, "tools/kdd_build.py"], tries=3, wait=600)
    if ok:
        step("render_long", [PY, "run.py", "render", f"briefs/{SLUG}.json"], tries=3, wait=600)
        step("thumbnail", [PY, "run.py", "thumbnail", f"briefs/{SLUG}.json"], tries=2, wait=120)
        step("describe", [PY, "run.py", "describe", f"briefs/{SLUG}.json"], tries=2, wait=60)
        step("en_srt", [PY, "tools/make_en_srt.py", SLUG], tries=2, wait=60)
    # Shorts
    if os.path.exists(os.path.join(ROOT, "tools", "kdd_short_voice.py")):
        step("short_voice", [PY, "tools/kdd_short_voice.py"], tries=3, wait=300)
        for n in (1, 2, 3):
            step(f"short{n}_render", [PY, "tools/kdd_short_render.py", str(n)], tries=3, wait=300)
    log("OVERNIGHT CHAIN DONE")


if __name__ == "__main__":
    main()
