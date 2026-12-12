r"""Parthasarathy Part 2 Shorts audio: Kumar voice + music bed + ffmpeg-synthesised SFX (ducked under the voice).
usage: pt2_short_audio.py <1|2>   -> <proj>/audio/mix_sfx.wav (final), mix_nosfx.wav, sfx/*.wav
"""
import glob, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
os.environ["PATH"] = os.pathsep.join(glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))) + os.pathsep + os.environ["PATH"]
SID = sys.argv[1]; D = f"output/Ascention/parthasarathy-part2-short-{SID}"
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

# temple bell: inharmonic partials, long decay
synth("bell", "(sin(2*PI*392*t)+0.55*sin(2*PI*1046*t)*exp(-0.8*t)+0.35*sin(2*PI*1568*t)*exp(-1.2*t)+0.2*sin(2*PI*2349*t)*exp(-2*t))*exp(-1.1*t)*0.30*(1-exp(-60*t))", 5.0, "lowpass=f=6000,aecho=0.8:0.5:90:0.25")
# lamp shimmer: airy high partials with slow swell and tremolo
synth("shimmer", "(sin(2*PI*2093*t)+0.7*sin(2*PI*3136*t)+0.5*sin(2*PI*4186*t))*(1+0.35*sin(2*PI*7*t))*sin(PI*t/3.2)*sin(PI*t/3.2)*0.10", 3.2, "highpass=f=1200,aecho=0.8:0.6:120:0.3")
# soft chime
synth("chime", "(sin(2*PI*1318*t)+0.4*sin(2*PI*1975*t)*exp(-2*t))*exp(-2.4*t)*0.20*(1-exp(-80*t))", 2.6, "aecho=0.8:0.5:70:0.3")
# deep hit
synth("deep", "(sin(2*PI*55*t)+0.5*sin(2*PI*110*t)*exp(-1.5*t))*exp(-1.4*t)*0.55*(1-exp(-40*t))", 4.0, "lowpass=f=400")
# war drone (slow swell)
synth("drone", "(sin(2*PI*73.4*t)+0.6*sin(2*PI*110*t)+0.3*sin(2*PI*146.8*t))*0.20*sin(PI*t/14)", 14.0, "lowpass=f=500")
# arrow whoosh: filtered noise, quick fade in/out
noise("whoosh", 1.3, "bandpass=f=2600:w=2400,tremolo=f=9:d=0.25,afade=t=in:d=0.55:curve=qsin,afade=t=out:st=0.6:d=0.7:curve=exp,volume=42dB")
noise("whoosh2", 1.0, "bandpass=f=3400:w=2800,afade=t=in:d=0.35:curve=qsin,afade=t=out:st=0.4:d=0.6:curve=exp,volume=42dB")

synth("swell", "(sin(2*PI*110*t)+0.5*sin(2*PI*165*t))*0.16*sin(PI*t/6)*sin(PI*t/6)", 6.0, "lowpass=f=500")
noise("water", 3.2, "bandpass=f=900:w=1200,tremolo=f=5:d=0.45,afade=t=in:d=0.8,afade=t=out:st=2.0:d=1.2,volume=34dB")
c = cues
def st(i): return c[i]["start_s"]
def sp(i): return c[i]["speech_start_s"]
EV = {
 "1": [("bell", 0.0, 1.0), ("whoosh2", st(1) + 0.9, 0.35), ("chime", st(2) + 1.4, 0.7), ("swell", st(4) + 0.2, 0.6), ("shimmer", st(5) + 0.1, 0.8),
       ("chime", st(6) + 0.1, 0.6), ("bell", c[-1]["speech_end_s"] - 0.4, 0.7)],
 "2": [("water", st(0) + 0.2, 0.7), ("water", st(1) + 0.1, 0.9), ("shimmer", st(2) + 3.0, 0.7), ("whoosh", st(3) + 0.15, 1.0), ("whoosh2", st(3) + 1.25, 0.8),
       ("whoosh", st(3) + 2.3, 0.7), ("bell", st(4) + 0.1, 0.8), ("chime", st(5) + 0.1, 0.7), ("deep", c[-1]["speech_end_s"] - 0.3, 0.5)],
}[SID]
EV = []  # NO SFX: user asked 2026-11-02 (shimmer rang in the ear); voice + music bed only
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
mix(EV, f"{A}/mix_sfx.wav"); mix([], f"{A}/mix_nosfx.wav")
json.dump(EV, open(f"{A}/sfx_events.json", "w"), indent=1)
print("audio ok", total, EV)
