"""Builds a dubbed audio track for YouTube's multi-language audio: the English narration laid
onto the Tamil film's timeline, so it can be added to the Tamil upload as a second audio track.

Each English line starts where its Tamil line starts (same cue ids in both briefs); if the English
line is longer than the room it has, it is sped up (<= MAX_TEMPO) and any remainder spills into
the next line's slack. Then the same voice_fx + loudnorm as render.py, the channel bumper's audio
in front, and padding to the Tamil video's exact length.

    .venv\\Scripts\\python tools\\dub_track.py <tamil-slug> <dub-slug> <tamil-config> <dub-config> [lang]
    e.g. sarangapani-gates sarangapani-gates-english config_doc.json config_doc_en.json en
Writes output/<tamil-slug>/<tamil-slug>.<lang>-audio.m4a (needs ffmpeg on PATH).
"""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline import tts as tts_engine  # noqa: E402
from pipeline.ledger import Ledger  # noqa: E402

SR = 44100
MAX_TEMPO = 1.2
GAP = 0.08  # minimum breath between two dubbed lines


def _probe(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip())


def _pcm(path, tempo=1.0):
    af = ["-af", f"atempo={tempo:.4f}"] if tempo > 1.0001 else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *af, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32)


def _cues(slug, config, synth=False):
    b = json.load(open(f"briefs/{slug}.json", encoding="utf-8"))
    tts = json.load(open(config, encoding="utf-8"))["tts"]
    spec = {k: b.get(k, tts.get(k)) for k in ("voice", "rate", "pitch")}
    style = b.get("style", tts.get("style"))
    if style:
        spec["style"] = style
    os.makedirs(f"work/{slug}", exist_ok=True)
    L = Ledger(f"work/{slug}/tts_index.json")
    out = []
    for c in b["cues"]:
        s = {**spec, **{k: c[k] for k in ("voice", "rate", "pitch") if k in c}}
        hit = L.get({"kind": "tts", "id": c["id"], "text": c["text"], **s})
        if hit:
            path, d = hit["path"], hit["meta"]["duration_s"]
        elif synth:  # the dub language may never have been rendered: synthesize it into its own cache
            r = tts_engine.synth_cue(c["id"], c["text"], s["voice"], s["rate"], s["pitch"], f"work/{slug}/tts", L, s.get("style"))
            path, d = r["path"], r["duration_s"]
        else:
            sys.exit(f"{slug}: no narration cached for cue {c['id']} -- render the film first")
        out.append({"id": c["id"], "path": path, "d": d, "pad": c.get("pause_after", 0)})
    return b, out


def build(ta_slug, dub_slug, ta_cfg, dub_cfg, lang="en"):
    _, ta = _cues(ta_slug, ta_cfg)
    _, dub = _cues(dub_slug, dub_cfg, synth=True)
    assert [c["id"] for c in ta] == [c["id"] for c in dub], "cue ids differ between the two briefs"

    # the Tamil film's clock, exactly as render.py builds it (padded mp3 durations)
    starts, t = [], 0.0
    for c in ta:
        starts.append(t)
        padded = c["path"][:-4] + f".pad{int(c['pad'] * 1000)}.mp3"
        t += _probe(padded) if c["pad"] and os.path.exists(padded) else c["d"] + c["pad"]
    total = t
    ends = starts[1:] + [total]

    buf = np.zeros(int(total * SR) + SR, dtype=np.float32)
    prev_end, sped, worst = 0.0, 0, 0.0
    for c, s, e in zip(dub, starts, ends):
        at = max(s, prev_end + GAP if prev_end else s)
        room = max(e - at - GAP, 0.3)
        tempo = min(max(1.0, c["d"] / room), MAX_TEMPO)
        sped += tempo > 1.0001
        a = _pcm(c["path"], tempo)
        i = int(round(at * SR))
        if i + len(a) > len(buf):
            buf = np.concatenate([buf, np.zeros(i + len(a) - len(buf), dtype=np.float32)])
        buf[i:i + len(a)] += a
        prev_end = at + len(a) / SR
        worst = max(worst, prev_end - e)
    if prev_end > total:
        print(f"WARNING: dub runs {prev_end - total:.2f}s past the film's end")
    buf = buf[:int(round(total * SR))]

    work = f"work/{ta_slug}"
    raw = f"{work}/dub_{lang}_raw.wav"
    with open(raw + ".pcm", "wb") as f:
        f.write(np.clip(buf, -32768, 32767).astype(np.int16).tobytes())
    cfg = json.load(open(ta_cfg, encoding="utf-8"))
    dcfg = json.load(open(dub_cfg, encoding="utf-8"))
    voice_fx = dcfg["tts"].get("voice_fx") or "anull"
    lufs = cfg["render"]["loudness_lufs"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", raw + ".pcm",
                    "-af", f"{voice_fx},loudnorm=I={lufs}:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1",
                    "-c:a", "pcm_s16le", raw], check=True)
    os.remove(raw + ".pcm")

    out = f"output/{ta_slug}/{ta_slug}.{lang}-audio.m4a"
    bumper = cfg["render"].get("bumper")
    if bumper and os.path.exists(bumper):
        filt = ("[0:a]aformat=sample_rates=44100:channel_layouts=mono[a0];"
                "[1:a]aformat=sample_rates=44100:channel_layouts=mono[a1];[a0][a1]concat=n=2:v=0:a=1[a]")
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", bumper, "-i", raw, "-filter_complex", filt, "-map", "[a]"]
    else:
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", raw]
    subprocess.run(cmd + ["-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", out], check=True)
    print(f"{out}: {_probe(out):.2f}s  (film content {total:.2f}s + bumper); "
          f"{sped}/{len(dub)} lines sped up (max x{MAX_TEMPO}), worst spill {max(worst, 0):.2f}s")


if __name__ == "__main__":
    build(*sys.argv[1:])
