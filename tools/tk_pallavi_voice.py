"""Murugan Thirukalyanam - Pallavi (ta-IN-PallaviNeural, -6%) narration. One mp3 per spoken line, cached; then
narration.wav + timing.json. Run: PYTHONPATH=<edge73 7.3.1> python tools/tk_pallavi_voice.py"""
import asyncio, hashlib, json, os, re, subprocess, sys
import edge_tts

A = r"D:\Claude Project\Ascension"
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe")
VOICE, RATE, PITCH = "ta-IN-PallaviNeural", "-6%", "+0Hz"
GAP = 0.45  # seconds between lines


def lines_of(proj):
    raw = open(os.path.join(A, proj, "NARRATION.md"), encoding="utf8").read().splitlines()
    if "-short-" not in proj:
        raw = raw[next(k for k, l in enumerate(raw) if l.startswith("## ")):]
    return [l.strip() for l in raw if l.strip() and not l.startswith("#")]


async def one(text, path):
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH).save(path + ".tmp")
            os.replace(path + ".tmp", path); return
        except Exception as e:
            print("retry", attempt, e, flush=True); await asyncio.sleep(3)
    raise SystemExit("failed: " + text[:40])


def dur(p):
    o = subprocess.run([FF, "-i", p], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", o)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])


async def main():
    for proj in ["murugan-thirukalyanam-short-1", "murugan-thirukalyanam"]:
        out = os.path.join(A, proj, "voice_pallavi"); cues = os.path.join(out, "cues"); os.makedirs(cues, exist_ok=True)
        L = lines_of(proj); items = []
        for i, t in enumerate(L):
            p = os.path.join(cues, f"c{i:03d}_{hashlib.sha1((t+RATE).encode()).hexdigest()[:8]}.mp3")
            if not os.path.exists(p):
                await one(t, p)
            items.append((t, p))
        # concat with gaps
        lst = os.path.join(out, "list.txt"); sil = os.path.join(out, "gap.wav")
        subprocess.run([FF, "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(GAP), sil], capture_output=True)
        t0, led = 0.0, []
        with open(lst, "w") as f:
            for t, p in items:
                d = dur(p); led.append({"text": t, "start": round(t0, 2), "dur": round(d, 2)}); t0 += d + GAP
                f.write(f"file '{p.replace(chr(92), '/')}'\nfile '{sil.replace(chr(92), '/')}'\n")
        wav = os.path.join(out, "narration.wav")
        subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "24000", "-ac", "1", wav], capture_output=True)
        json.dump(led, open(os.path.join(out, "timing.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
        print(f"DONE {proj}: {len(L)} lines, {t0:.0f}s ({t0/60:.1f} min) -> {wav}", flush=True)

asyncio.run(main())
