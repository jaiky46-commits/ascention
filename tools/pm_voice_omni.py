r"""Part 1/2 narration from OmniVoice cue wavs (made by D:\Claude Project\VoiceTest\gen_cues.py) instead of edge-tts.

    .venv\Scripts\python tools\pm_voice_omni.py <slug> <wav_dir> <label> [--keep]

Writes the same files as pm_voice.py: <project>/voice/{cues/cNNN.mp3, timing_ledger.json/.csv, narration.wav/.mp3, qa_report.json}.
OmniVoice gives no word timings, so each cue's words are placed by character share over the detected speech span
(extra weight after , and . ? !).  Captions are therefore close but not frame-exact inside a cue; cue starts are exact.
Existing voice dir is copied to voice_prev (once) before anything is overwritten.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")

SLUG, WAVDIR, LABEL = sys.argv[1], sys.argv[2], sys.argv[3]
PROJ = os.path.join(ROOT, "output", "Ascention", SLUG)
VOICE_DIR = os.path.join(PROJ, "voice")
WORK = "work/" + SLUG + "/omni"
TARGET_LUFS = -22.4          # same level as the Kumar narration
LEAD, TAIL = 0.12, 0.18      # seconds of room kept around the detected speech


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(" ".join(cmd[:5]) + "\n" + r.stderr[-1500:])
    return r


def probe(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout.strip().split("\n")[0])


SHORT = "-short-" in SLUG


def parse_script():
    if SHORT:    # a Short: NARRATION.md = heading + one spoken line per cue (written by pm_short_voice.py)
        lines = [l.strip() for l in open(os.path.join(PROJ, "NARRATION.md"), encoding="utf-8").read().splitlines()
                 if l.strip() and not l.startswith("#")]
        return [{"id": f"c{n:03d}", "num": n + 1, "text": t, "chapter": None} for n, t in enumerate(lines)]
    cues, chap = [], None
    for ln in open(os.path.join(PROJ, "NARRATION.md"), encoding="utf-8").read().splitlines():
        if ln.startswith("## "):
            chap = ln[3:].strip()
            continue
        m = re.match(r"^(\d+)\. (.+)$", ln.strip())
        if m:
            cues.append({"id": f"c{len(cues):03d}", "num": int(m.group(1)), "text": m.group(2).strip(), "chapter": chap})
    return cues


def read_wav(p):
    with wave.open(p) as w:
        sr, n = w.getframerate(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() > 1:
            a = a.reshape(-1, w.getnchannels()).mean(1)
    return a, sr


def analyse(p):
    """(speech_start_s, speech_end_s, silences) of a wav; 10 ms RMS frames, speech = above -42 dBFS.
    silences = [(start_s, end_s)] of pauses >= 90 ms strictly inside the speech (the voice's comma / full-stop pauses)."""
    tmp = p + ".pcm.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", p, "-ac", "1", "-c:a", "pcm_s16le", tmp])
    a, sr = read_wav(tmp)
    os.remove(tmp)
    h = sr // 100
    n = len(a) // h
    rms = np.sqrt((a[: n * h].reshape(n, h) ** 2).mean(1) + 1e-12)
    on = 20 * np.log10(rms) > -42
    idx = np.where(on)[0]
    if not len(idx):
        return 0.0, len(a) / sr, []
    f0, f1 = idx[0], idx[-1]
    sil, i = [], f0
    while i <= f1:
        if not on[i]:
            j = i
            while j <= f1 and not on[j]:
                j += 1
            if j - i >= 9:
                sil.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    return f0 / 100, (f1 + 1) / 100, sil


def _weight(w):
    base = len(re.sub(r"[^\w]", "", w)) or 1
    if re.search(r"[.?!…:]$", w):
        base += 7
    elif re.search(r"[,;]$", w):
        base += 3
    return base


def word_timings(text, s0, s1, sil):
    """Words placed over [s0, s1]. Each punctuation break (word ending , ; . ? ! : ...) is pinned to the nearest real pause
    in the audio (within 0.7 s of where a length-share guess puts it); words between pins are spread by character share.
    Returns (words, n_breaks, n_pinned)."""
    words = text.split()
    wt = [_weight(w) for w in words]
    tot = sum(wt)
    # guess: end time of each word if everything were spread by share
    guess, t = [], s0
    for x in wt:
        t += (s1 - s0) * x / tot
        guess.append(t)
    breaks = [i for i, w in enumerate(words[:-1]) if re.search(r"[,;.?!…:]$", w)]
    used, pins = set(), {}                       # pins: word index -> (end of that word, start of next word)
    for i in breaks:
        best, bd = None, 0.7
        for k, (a, b) in enumerate(sil):
            d = abs((a + b) / 2 - guess[i])
            if k not in used and d < bd:
                best, bd = k, d
        if best is not None:
            used.add(best)
            pins[i] = sil[best]
    # keep pins in order (a pin earlier than the previous one is dropped)
    ordered, last = {}, s0
    for i in sorted(pins):
        a, b = pins[i]
        if a > last and b < s1:
            ordered[i] = (a, b)
            last = b
    out, seg_start, i0 = [], s0, 0
    for i in sorted(ordered) + [len(words) - 1]:
        seg_end = ordered[i][0] if i in ordered else s1
        seg_words = list(range(i0, i + 1))
        st = sum(wt[k] for k in seg_words)
        t = seg_start
        for k in seg_words:
            d = (seg_end - seg_start) * wt[k] / st
            out.append({"text": words[k], "offset_s": round(t, 3), "duration_s": round(d, 3)})
            t += d
        if i in ordered:
            seg_start = ordered[i][1]
        i0 = i + 1
    return out, len(breaks), len(ordered)


def lufs(p):
    e = run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def main():
    prev = VOICE_DIR + "_prev"
    if os.path.isdir(VOICE_DIR) and not os.path.exists(prev):
        shutil.copytree(VOICE_DIR, prev)
        print("backup ->", prev)
    os.makedirs(f"{VOICE_DIR}/cues", exist_ok=True)
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK + "/pad", exist_ok=True)
    cues = parse_script()
    N = len(cues)
    raw = []
    for c in cues:
        src = os.path.join(WAVDIR, f"c{c['num']:03d}.wav")     # wavs are numbered from 1 (c001.wav = cue c000)
        s0, s1, sil = analyse(src)
        a, b = max(0.0, s0 - LEAD), s1 + TAIL
        raw.append((src, s0, s1, a, b, sil))
    pin_stats = {}

    def build(gain_db, tag):
        rows, t = [], 0.0
        for i, c in enumerate(cues):
            src, s0, s1, a, b, sil = raw[i]
            pad = (1.2 if SHORT else 2.5) if i == N - 1 else (1.0 if cues[i + 1]["chapter"] != c["chapter"] else 0.25)
            wav = f"{WORK}/pad/{c['id']}.{tag}.wav"
            run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af",
                 f"atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,aresample=24000,aformat=channel_layouts=mono,"
                 f"volume={gain_db:.2f}dB,alimiter=limit=0.89,apad=pad_dur={pad}", "-c:a", "pcm_s16le", wav])
            dur = probe(wav)
            w0, w1 = s0 - a, s1 - a                      # speech span inside the trimmed cue
            wt, nb, npin = word_timings(c["text"], w0, w1, [(x - a, y - a) for x, y in sil])
            pin_stats[c["id"]] = (nb, npin, len(sil))
            assert all(x["offset_s"] >= -1e-6 for x in wt) and wt[-1]["offset_s"] + wt[-1]["duration_s"] <= dur + 0.01, c["id"]
            assert all(q["offset_s"] <= z["offset_s"] for q, z in zip(wt, wt[1:])), c["id"]
            rows.append({"id": c["id"], "chapter": c["chapter"], "start_s": round(t, 3), "end_s": round(t + dur, 3),
                         "duration_s": round(dur, 3), "speech_start_s": round(t + w0, 3), "speech_end_s": round(t + w1, 3),
                         "pad_after_s": pad, "words": len(c["text"].split()), "tts_words": len(wt), "text": c["text"],
                         "tts_text": c["text"], "wav": wav,
                         "word_timings": [{**w, "offset_s": round(w["offset_s"] + t, 3)} for w in wt]})
            t += dur
        return rows, t

    def concat(rows, out):
        lst = f"{WORK}/concat.txt"
        open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(r['wav']).replace(os.sep, '/')}'\n" for r in rows))
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])

    rows, total = build(0.0, "g0")
    concat(rows, f"{WORK}/probe.wav")
    gain = TARGET_LUFS - lufs(f"{WORK}/probe.wav")
    print(f"raw {lufs(f'{WORK}/probe.wav'):.1f} LUFS -> gain {gain:+.1f} dB")
    rows, total = build(gain, "g1")

    for r in rows:
        run(["ffmpeg", "-y", "-v", "error", "-i", r["wav"], "-b:a", "96k", f"{VOICE_DIR}/cues/{r['id']}.mp3"])
    slim = [{k: v for k, v in r.items() if k != "wav"} for r in rows]
    json.dump({"voice": LABEL, "rate": "n/a", "pitch": "n/a", "style": "omnivoice-clone", "total_s": round(total, 3), "cues": slim},
              open(f"{VOICE_DIR}/timing_ledger.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(f"{VOICE_DIR}/timing_ledger.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue_id", "chapter", "start_s", "end_s", "duration_s", "speech_start_s", "speech_end_s", "pad_after_s", "words"])
        for r in rows:
            w.writerow([r["id"], r["chapter"], r["start_s"], r["end_s"], r["duration_s"], r["speech_start_s"], r["speech_end_s"],
                        r["pad_after_s"], r["words"]])
    concat(rows, f"{VOICE_DIR}/narration.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{VOICE_DIR}/narration.wav", "-b:a", "128k", f"{VOICE_DIR}/narration.mp3"])
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{VOICE_DIR}/narration.wav", "-t", "60", "-af", "afade=t=out:st=58:d=2", "-b:a", "128k",
         f"{VOICE_DIR}/sample_opening_60s.mp3"])
    rates = [r["words"] / max(0.1, r["speech_end_s"] - r["speech_start_s"]) for r in rows]
    med = float(np.median(rates))
    rep = {"voice": LABEL, "total_s": round(total, 2), "total_min": round(total / 60, 2), "cues": N,
           "integrated_LUFS": lufs(f"{VOICE_DIR}/narration.wav"), "median_words_per_s": round(med, 2),
           "fast_cues(>1.35x)": [(r["id"], round(x, 2)) for x, r in zip(rates, rows) if x > 1.35 * med],
           "slow_cues(<0.65x)": [(r["id"], round(x, 2)) for x, r in zip(rates, rows) if x < 0.65 * med],
           "caption_anchoring(breaks, pinned_to_real_pause, pauses_found)": pin_stats,
           "cues_with_unpinned_breaks": [k for k, (nb, npin, _) in pin_stats.items() if npin < nb],
           "cue_seconds": [(r["id"], r["duration_s"]) for r in rows]}
    json.dump(rep, open(f"{VOICE_DIR}/qa_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != "cue_seconds"}, ensure_ascii=False, indent=1))
    print(f"narration {total:.1f}s = {total / 60:.2f} min")


if __name__ == "__main__":
    main()
