r"""Voice for the viral Shorts (OmniVoice FEMALE clone, resumable). Reuses ns_short_voice machinery.
    .venv\Scripts\python tools\viral_short_voice.py <project_dir> [<project_dir> ...]
project_dir contains narration_data.py with ENTRY {slug, cover, lines[(tamil, english, slow)]}.
Raw wavs -> <project_dir>\voice\raw ; pm_voice_omni -> output\Ascention\<slug>\voice ; mirrored to <project_dir>\voice."""
import hashlib, importlib.util, json, os, shutil, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import ns_short_voice as V
sys.stdout.reconfigure(encoding="utf-8")

def load(pd):
    f = os.path.join(pd, "narration_data.py")
    while not os.path.exists(f):
        print(f"waiting for {f}", flush=True); time.sleep(120)
    time.sleep(5)
    spec = importlib.util.spec_from_file_location("nd_" + os.path.basename(pd).replace("-", "_"), f)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.ENTRY

def run(pd):
    s = load(pd); slug = s["slug"]
    lines = [V.spoken(t) for t, _, _ in s["lines"]]
    mv = os.path.join(V.ROOT, "output", "Ascention", slug); os.makedirs(mv, exist_ok=True)
    open(os.path.join(mv, "NARRATION.md"), "w", encoding="utf-8").write(f"# {s['cover']}\n\n" + "\n".join(lines) + "\n")
    json.dump([e for _, e, _ in s["lines"]], open(os.path.join(pd, "en_short.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{slug}: {len(lines)} lines, {sum(len(x.split()) for x in lines)} words", flush=True)
    open(V.GEN, "w", encoding="utf-8").write(V.GEN_SRC.replace('"male"', '"female"'))
    raw = os.path.join(pd, "voice", "raw"); os.makedirs(raw, exist_ok=True)
    jobs = [{"wav": os.path.join(raw, f"c{i:03d}.wav"), "text": t, "seed": 100 + i, "speed": 0.85 if sl else 0.90}
            for i, (t, (_, _, sl)) in enumerate(zip(lines, s["lines"]), 1)]
    cache = os.path.join(V.VT, "omni_cache_female")          # reuse already-voiced identical lines (the two CTAs), same female voice + speed 0.90
    for j in jobs:
        c = os.path.join(cache, hashlib.sha1((j["text"] + "|speed0.9").encode("utf8")).hexdigest()[:16] + ".wav")
        if j["speed"] == 0.90 and os.path.exists(c) and not os.path.exists(j["wav"]):
            shutil.copy2(c, j["wav"]); print("  reused cached line", os.path.basename(j["wav"]), flush=True)
    for attempt in (1, 2, 3):
        todo = [j for j in jobs if not os.path.exists(j["wav"])]
        if not todo: break
        jf = os.path.join(raw, "_jobs.json"); json.dump(jobs, open(jf, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"{slug}: synthesising {len(todo)} line(s), pass {attempt} at {time.strftime('%H:%M:%S')}", flush=True)
        r = subprocess.run([V.VPY, V.GEN, jf], cwd=V.VT); print(f"  rc={r.returncode}", flush=True)
    miss = [j["wav"] for j in jobs if not os.path.exists(j["wav"])]
    if miss: print("STOP: failed lines", miss); sys.exit(1)
    led = os.path.join(mv, "voice", "timing_ledger.json")
    if not os.path.exists(led) or os.path.getmtime(led) < max(os.path.getmtime(j["wav"]) for j in jobs):
        r = subprocess.run([V.MVPY, os.path.join(V.ROOT, "tools", "pm_voice_omni.py"), slug, raw, "omnivoice-female"], cwd=V.ROOT)
        if r.returncode: print("STOP: pm_voice_omni failed"); sys.exit(1)
    dv = os.path.join(pd, "voice")
    for f in ("timing_ledger.json", "timing_ledger.csv", "narration.wav", "narration.mp3", "qa_report.json"):
        if os.path.exists(os.path.join(mv, "voice", f)): shutil.copy2(os.path.join(mv, "voice", f), dv)
    tot = json.load(open(led, encoding="utf-8"))["total_s"]
    print(f"{slug}: narration {tot:.1f} s" + ("  WARNING over 65 s" if tot > 65 else "  ok"), flush=True)

if __name__ == "__main__":
    for pd in sys.argv[1:]: run(pd)
    print("VIRAL SHORT VOICES DONE", flush=True)
