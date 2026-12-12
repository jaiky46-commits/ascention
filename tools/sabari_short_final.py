r"""Sabarimala 3 Routes Short: final upload file.
map video (short_map/out/sabarimala_routes_map.mp4) + Omni female narration + quiet spiritual pad bed
+ burned Tamil captions (word timings from the voice ledger) -> final_short/sabarimala-routes-short-1.mp4
Also writes .ta.srt (same phrases) and .en.srt (English per cue from SHORT_NARRATION_ELEVENLABS.md), and copies cover + pack.

    .venv\Scripts\python tools\sabari_short_final.py
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.stdout.reconfigure(encoding="utf-8")
FF = glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))
os.environ["PATH"] = os.pathsep.join(FF) + os.pathsep + os.environ["PATH"]
P = r"D:\Claude Project\Ayyappan\sabarimala-routes"
SLUG = "sabarimala-routes-short-1"
OUT = os.path.join(P, "final_short")
LED = os.path.join(ROOT, "output", "Ascention", SLUG, "voice", "timing_ledger.json")
MAP = os.path.join(P, "short_map", "out", "sabarimala_routes_map.mp4")
VOICE = os.path.join(P, "voice", "short", "narration.wav")
MUSIC = os.path.join(ROOT, "music", "spiritual_pad.mp3")
MAXC = 20          # chars per caption line (Tamil), 2 lines max


def ts(t, sep=","):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{int(round((s - int(s)) * 1000)):03d}"


def ass_ts(t):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def phrases(cue):
    """Group the cue's words into caption phrases (<= 2 lines of MAXC chars); break after . ! ? and prefer after commas."""
    ws = cue["word_timings"]
    base = 0.0     # ledger word offsets are absolute seconds
    out, cur = [], []

    def flush():
        if cur:
            out.append({"words": [w["text"] for w in cur], "start": base + cur[0]["offset_s"],
                        "end": base + cur[-1]["offset_s"] + cur[-1]["duration_s"]})
            cur.clear()

    for w in ws:
        trial = " ".join([x["text"] for x in cur] + [w["text"]])
        if cur and len(trial) > 2 * MAXC:
            flush()
        cur.append(w)
        t = w["text"]
        if t.endswith(("?", "!", ".", "?!")) or (t.endswith(",") and len(" ".join(x["text"] for x in cur)) > MAXC):
            flush()
    flush()
    for p in out:     # two balanced lines when long
        s = " ".join(p["words"])
        if len(s) > MAXC and len(p["words"]) > 1:
            best = min(range(1, len(p["words"])), key=lambda k: abs(len(" ".join(p["words"][:k])) - len(" ".join(p["words"][k:]))))
            p["lines"] = [" ".join(p["words"][:best]), " ".join(p["words"][best:])]
        else:
            p["lines"] = [s]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    led = json.load(open(LED, encoding="utf-8"))
    cues = led["cues"]
    # word offsets: relative to cue start or absolute? detect on the second cue
    assert cues[1]["word_timings"][0]["offset_s"] >= cues[1]["start_s"] - 0.01, "expected absolute word offsets"
    caps = [p for c in cues for p in phrases(c)]
    for a, b in zip(caps, caps[1:]):           # hold each caption until the next one (max +0.6 s), never overlap
        a["end"] = min(b["start"] - 0.02, a["end"] + 0.6)
    caps[-1]["end"] += 0.6
    # Tamil SRT
    with open(os.path.join(OUT, SLUG + ".ta.srt"), "w", encoding="utf-8") as f:
        for i, p in enumerate(caps, 1):
            f.write(f"{i}\n{ts(p['start'])} --> {ts(p['end'])}\n" + "\n".join(p["lines"]) + "\n\n")
    # English SRT: one cue line, split into <=70-char chunks across the cue's speech span
    md = open(os.path.join(P, "SHORT_NARRATION_ELEVENLABS.md"), encoding="utf-8").read().split("## English")[1]
    en = dict(re.findall(r"^(M\d+) (.+)$", md, re.M))
    assert len(en) == 21, len(en)
    n = 0
    with open(os.path.join(OUT, SLUG + ".en.srt"), "w", encoding="utf-8") as f:
        for k, c in enumerate(cues):
            text = en[f"M{k + 1:02d}"]
            sents = re.findall(r"[^.!?]+[.!?]*", text)
            chunks, cur = [], ""
            for s in sents:
                s = s.strip()
                if cur and len(cur) + len(s) > 70:
                    chunks.append(cur)
                    cur = s
                else:
                    cur = (cur + " " + s).strip()
            chunks.append(cur)
            a, b = c["speech_start_s"], c["speech_end_s"]      # absolute
            tot = sum(len(x) for x in chunks)
            t = a
            for ch in chunks:
                d = (b - a) * len(ch) / tot
                n += 1
                f.write(f"{n}\n{ts(t)} --> {ts(t + d - 0.02)}\n{ch}\n\n")
                t += d
    # burned Tamil captions (ASS at real frame size)
    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           "Style: Cap,Noto Sans Tamil,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,2,60,60,205,1", "",
           "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for p in caps:
        ass.append(f"Dialogue: 0,{ass_ts(p['start'])},{ass_ts(p['end'])},Cap,,0,0,0,,{(chr(92) + 'N').join(p['lines'])}")
    work = os.path.join(ROOT, "work", SLUG)
    os.makedirs(work, exist_ok=True)
    open(os.path.join(work, "cap.ass"), "w", encoding="utf-8").write("\n".join(ass) + "\n")
    total = led["total_s"]
    dst = os.path.join(OUT, SLUG + ".mp4")
    fc = (f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo[v];"
          f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-22dB,afade=t=in:d=1.5,afade=t=out:st={total - 3:.2f}:d=3[m];"
          f"[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a];"
          f"[0:v]ass=work/{SLUG}/cap.ass:fontsdir=fonts[vo]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", MAP, "-i", VOICE, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex", fc,
           "-map", "[vo]", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", dst + ".tmp.mp4"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-2000:])
        sys.exit(1)
    os.replace(dst + ".tmp.mp4", dst)
    for src in (os.path.join(P, "covers", f"cover_{SLUG}_1080x1920.jpg"), os.path.join(P, "UPLOAD_PACK_SHORT.txt")):
        shutil.copy2(src, OUT)
    print(f"done: {dst}  captions {len(caps)}  en cues {n}")


if __name__ == "__main__":
    main()
