r"""Parthasarathy Part 2 Shorts audio: Kumar voice + music bed + ffmpeg-synthesised SFX (ducked under the voice).
usage: pt2_short_audio.py <1|2>   -> <proj>/audio/mix_sfx.wav (final), mix_nosfx.wav, sfx/*.wav
"""
import glob, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
os.environ["PATH"] = os.pathsep.join(glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))) + os.pathsep + os.environ["PATH"]
SID = "3"; D = "output/Ascention/parthasarathy-part2-short-3"
A = f"{D}/audio"; S = f"{A}/sfx"; os.makedirs(S, exist_ok=True)
L = json.load(open(f"{D}/voice/timing_ledger.json", encoding="utf-8"))
cues = L["cues"]; total = L["total_s"]
cfg = json.load(open("config_shorts.json", encoding="utf-8"))
def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])

def synth(name, expr, dur, post="anull"):
    out = f"{S}/{name}.wav"
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"aevalsrc={expr}:d={dur}:s=44100:c=mono", "-af", post, out]); return out
def noise(name, dur, post):
    out = f"{S}/{name}.wav"
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anoisesrc=d={dur}:c=pink:r=44100:a=0.5", "-af", post, out]); return out

EV = []   # Short 3: NO sound effects at all (voice + music bed only)
vfx = cfg["tts"]["voice_fx"]; bed = cfg["music"]["bed_db"]
def mix(events, out):
    ins = ["-i", f"{D}/voice/narration.wav", "-stream_loop", "-1", "-i", "music/spiritual_pad.mp3"]
    fc = [f"[0:a]{vfx},asplit=2[v][k]" if events else f"[0:a]{vfx}[v]", f"[1:a]volume={bed}dB,atrim=0:{total},afade=t=in:d=1.5,afade=t=out:st={total-2.5}:d=2.5[m]"]
    labels = []
    for i, (n, t, g) in enumerate(events):
        ins += ["-i", f"{S}/{n}.wav"]
        fc.append(f"[{i+2}:a]volume={g},adelay={int(t*1000)}|{int(t*1000)}[s{i}]"); labels.append(f"[s{i}]")
    if events:
        fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,apad,atrim=0:{total}[sf]")
        fc.append("[sf][k]sidechaincompress=threshold=0.03:ratio=4:attack=15:release=500[sd]")
        fc.append("[v][m][sd]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[o]")
    else:
        fc.append("[v][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[o]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "44100", "-ac", "1", "-t", str(total), out])
mix([], f"{A}/mix_nosfx.wav")
json.dump(EV, open(f"{A}/sfx_events.json", "w"), indent=1)
print("audio ok", total, EV)

