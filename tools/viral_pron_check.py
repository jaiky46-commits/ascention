r"""Keeps D:\Claude Project\Ascension\PRONUNCIATION_CHECK up to date: every finished voice line of the two viral Shorts becomes an mp3 named
<short>_lineNN.mp3 (+ combined <short>_ALL_so_far.mp3), and PRONUNCIATION_CHECK.txt lists each line's Tamil text and the words to listen for."""
import importlib.util, glob, os, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8")
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe")
OUT = r"D:\Claude Project\Ascension\PRONUNCIATION_CHECK"
SH = {"Thanjavur": r"D:\Claude Project\Ascension\viral-short-thanjavur-sand", "Thiruvannamalai": r"D:\Claude Project\Ascension\viral-short-thiruvannamalai-eight-lingams"}
WATCH = ["குடமுழுக்கு", "அகலமாகப்", "பரப்புகிறது", "உள்வாங்கும்", "தலையணை", "நினைச்சுப்", "நடக்கறாங்க", "கடிகாரச்", "யார்னு", "இருக்கு", "சாந்து", "நிலநடுக்கத்தின்"]
os.makedirs(OUT, exist_ok=True)
def entry(pd):
    f = os.path.join(pd, "narration_data.py")
    if not os.path.exists(f): return None
    spec = importlib.util.spec_from_file_location("x" + str(abs(hash(pd))), f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.ENTRY
def once():
    rep = []
    for name, pd in SH.items():
        e = entry(pd)
        if not e: continue
        done = []
        for i, (t, en, _) in enumerate(e["lines"], 1):
            w = os.path.join(pd, "voice", "raw", f"c{i:03d}.wav"); mp = os.path.join(OUT, f"{name}_line{i:02d}.mp3")
            if os.path.exists(w):
                if not os.path.exists(mp) or os.path.getmtime(mp) < os.path.getmtime(w):
                    subprocess.run([FF, "-y", "-loglevel", "error", "-i", w, "-b:a", "128k", mp])
                done.append(mp)
            watch = [x for x in WATCH if x in t]
            rep.append(f"{name} line {i:02d} [{'READY' if os.path.exists(w) else 'not yet'}]  {t}" + (f"\n      listen for: {', '.join(watch)}" if watch else ""))
        if done:
            lst = os.path.join(OUT, f"_{name}.txt")
            open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\nfile '{os.path.join(OUT,'_gap.mp3')}'\n" for p in done))
            gap = os.path.join(OUT, "_gap.mp3")
            if not os.path.exists(gap): subprocess.run([FF, "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.6", gap])
            subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "libmp3lame", "-b:a", "128k", os.path.join(OUT, f"{name}_ALL_so_far.mp3")])
    open(os.path.join(OUT, "PRONUNCIATION_CHECK.txt"), "w", encoding="utf-8").write("Omni FEMALE voice - lines ready are mp3s in this folder. 'listen for' = words I was unsure about.\n\n" + "\n".join(rep) + "\n")
if __name__ == "__main__":
    loop = "--loop" in sys.argv
    while True:
        once()
        if not loop: break
        time.sleep(60)
