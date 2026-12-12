r"""Machine voice QA for the Kumbakonam OmniVoice cue takes (raw wavs in D:\Claude Project\VoiceTest\kb_female).

    .venv\Scripts\python tools\kb_voice_qa.py scan  [cue numbers comma list]   -> work/kumbakonam-5-divya-desams/qa_scan.json
    .venv\Scripts\python tools\kb_voice_qa.py pick                             -> for every cue with saved takes, keep the best
                                                                                 take in kb_female (others stay in kb_female_takes)
Checks per take: ASR round trip (faster-whisper small, language ta) -> character error rate vs the script line and a fuzzy
hit score for each risky name in the line; clipped ending (speech running into the end of the file / loud last 60 ms);
pace (words per second of speech vs the median of all cues); runaway length (speech far longer than the words need).
ASR is a proxy only: whisper-small is weak on Tamil, so CER is judged relative to the other cues, never as an absolute.
"""
import difflib
import json
import os
import re
import shutil
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.stdout.reconfigure(encoding="utf-8")
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
NARR = os.path.join(ROOT, "output", "Ascention", "kumbakonam-5-divya-desams", "NARRATION.md")
WAVS = r"D:\Claude Project\VoiceTest\kb_female"
TAKES = r"D:\Claude Project\VoiceTest\kb_female_takes"
WORK = os.path.join(ROOT, "work", "kumbakonam-5-divya-desams")
SCAN = os.path.join(WORK, "qa_scan.json")

# risky words the brief names (Alvar names, temple names, epithet, month names, spelled-out numbers)
RISKY = ["திருமங்கை", "நம்மாழ்வார்", "பெரியாழ்வார்", "பூதத்தாழ்வார்", "திருமழிசையாழ்வார்", "பேயாழ்வார்", "குலசேகர",
         "ஆண்டாள்", "திருநாகேஸ்வரம்", "ஒப்பிலியப்பன்", "திருவிண்ணகரப்பன்", "திருச்சேறை", "சாரநாதப்", "சாரங்கபாணி",
         "திருஆதனூர்", "ஆதனூர்", "நாச்சியார்", "திருநறையூர்", "ஆண்டளக்கும்", "ஐயன்", "பங்குனி", "தை", "பூசத்தில்",
         "கோமளவல்லி", "வஞ்சுளவல்லி", "குமுதவல்லி", "திருப்புள்ளபூதங்குடி", "கோச்செங்கட்", "பரகேசரி", "மார்க்கண்டேய",
         "தன்னொப்பார்", "இல்லப்பன்", "பஞ்ச", "சம்ஸ்காரம்", "நூற்றெட்டு", "நூற்று", "எழுபத்து", "இருபத்தைந்து", "பதினொரு",
         "பன்னிரண்டு", "தொண்ணூறு", "பதினைந்து", "பதினான்கு", "ஒன்றரை", "ஆறேழு", "எட்டிலிருந்து", "எட்டெழுத்து", "ஆயிரத்துக்கு"]


def cues():
    out = {}
    for l in open(NARR, encoding="utf8"):
        if l.startswith("| "):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) >= 8 and re.fullmatch(r"\d+", c[0]):
                out[int(c[0])] = c[4]
    return out


def norm(t):
    return re.sub(r"[\s\W_]+", "", t)


def cer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    if not r:
        return 0.0
    prev = list(range(len(h) + 1))
    for i, a in enumerate(r, 1):
        cur = [i] + [0] * len(h)
        for j, b in enumerate(h, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a != b))
        prev = cur
    return prev[-1] / len(r)


def fuzzy_hit(word, hyp):
    """best similarity of the word against any same-length window of the (space-free) transcript"""
    w, h = norm(word), norm(hyp)
    if not h:
        return 0.0
    n, best = len(w), 0.0
    for k in range(max(1, len(h) - n + 1)):
        best = max(best, difflib.SequenceMatcher(None, w, h[k:k + n]).ratio())
    return round(best, 2)


def audio_stats(p):
    with wave.open(p) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    if sw == 2:
        a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    else:
        a = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648
    if ch > 1:
        a = a.reshape(-1, ch).mean(1)
    h = sr // 100
    m = len(a) // h
    rms = 20 * np.log10(np.sqrt((a[: m * h].reshape(m, h) ** 2).mean(1) + 1e-12))
    on = np.where(rms > -42)[0]
    dur = len(a) / sr
    if not len(on):
        return dur, 0.0, 0.0, -99.0, 0.0
    s0, s1 = on[0] / 100, (on[-1] + 1) / 100
    tail_db = float(rms[-6:].max())                     # loudest 10 ms frame in the last 60 ms of the file
    peak = float(np.abs(a).max())
    return dur, s0, s1, tail_db, peak


_model = None


def asr(p):
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    import subprocess
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout          # own decode: this venv's PyAV is too new for faster-whisper
    a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
    # greedy, one temperature: Tamil costs many byte tokens, and whisper's temperature fallback looped for minutes per cue
    segs, _ = _model.transcribe(a, language="ta", beam_size=1, temperature=0.0, compression_ratio_threshold=None,
                                log_prob_threshold=None, no_speech_threshold=None, vad_filter=False,
                                condition_on_previous_text=False, without_timestamps=True)
    return " ".join(s.text.strip() for s in segs)


def scan_one(num, text, path):
    dur, s0, s1, tail_db, peak = audio_stats(path)
    hyp = asr(path)
    words = len(text.split())
    risky = {w: fuzzy_hit(w, hyp) for w in RISKY if w in text}
    return {"num": num, "file": path, "dur_s": round(dur, 2), "speech_s": round(s1 - s0, 2), "end_gap_s": round(dur - s1, 3),
            "tail_db": round(tail_db, 1), "peak": round(peak, 3), "words": words,
            "wps": round(words / max(0.1, s1 - s0), 2), "cer": round(cer(text, hyp), 3), "risky": risky, "asr": hyp}


def judge(rows):
    """add flags; thresholds relative to the median of all current takes"""
    wps = np.array([r["wps"] for r in rows])
    med_wps = float(np.median(wps))
    cers = np.array([r["cer"] for r in rows])
    med_c = float(np.median(cers))
    mad_c = float(np.median(np.abs(cers - med_c))) or 0.05
    cer_lim = max(med_c + 3 * mad_c, med_c + 0.15)
    for r in rows:
        f = []
        if r["end_gap_s"] < 0.05 or r["tail_db"] > -30:
            f.append("clipped_end")
        if r["wps"] > 1.35 * med_wps:
            f.append("fast")
        if r["wps"] < 0.65 * med_wps:
            f.append("slow")
        if r["speech_s"] > 2.2 * r["words"] / med_wps + 2:
            f.append("runaway_length")
        if r["cer"] > cer_lim:
            f.append("asr_mismatch")
        low = [w for w, s in r["risky"].items() if s < 0.5]
        if low:
            f.append("risky_word_low:" + ",".join(low))
        r["flags"] = f
        # score for best-take choice: lower is better
        r["score"] = round(r["cer"] + 0.5 * ("clipped_end" in f) + 0.5 * ("runaway_length" in f)
                           + 0.3 * (("fast" in f) or ("slow" in f)) + 0.05 * len(low), 3)
    return {"median_wps": round(med_wps, 2), "median_cer": round(med_c, 3), "cer_limit": round(cer_lim, 3)}


def main():
    mode = sys.argv[1]
    cs = cues()
    os.makedirs(WORK, exist_ok=True)
    prev = json.load(open(SCAN, encoding="utf8")) if os.path.exists(SCAN) else {"cues": {}, "takes": {}}
    if mode == "scan":
        only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 and sys.argv[2] else sorted(cs)
        for n in only:
            p = os.path.join(WAVS, f"c{n:03d}.wav")
            prev["cues"][str(n)] = scan_one(n, cs[n], p)
            print(n, prev["cues"][str(n)]["cer"], prev["cues"][str(n)]["wps"], flush=True)
            for f in sorted(os.listdir(TAKES)) if os.path.isdir(TAKES) else []:
                if f.startswith(f"c{n:03d}_try"):
                    tp = os.path.join(TAKES, f)
                    if tp not in prev["takes"]:
                        prev["takes"][tp] = scan_one(n, cs[n], tp)
        rows = [prev["cues"][str(n)] for n in sorted(cs) if str(n) in prev["cues"]]
        prev["summary"] = judge(rows)
        judge_takes(prev)
        json.dump(prev, open(SCAN, "w", encoding="utf8"), ensure_ascii=False, indent=1)
        bad = [r["num"] for r in rows if any(not x.startswith("risky_word_low") for x in r["flags"])]
        print("summary", prev["summary"])
        print("REDO", ",".join(map(str, bad)))
    elif mode == "pick":
        judge_takes(prev)
        for n in sorted(cs):
            cur = prev["cues"].get(str(n))
            alts = [t for p, t in prev["takes"].items() if t["num"] == n and os.path.exists(p)]
            if not cur or not alts:
                continue
            best = min(alts + [cur], key=lambda r: r["score"])
            if best is not cur:
                cp = os.path.join(WAVS, f"c{n:03d}.wav")
                # swap: current take goes to the takes dir under a free name, best take becomes the cue wav
                k = 0
                while os.path.exists(os.path.join(TAKES, f"c{n:03d}_try{k}.wav")):
                    k += 1
                parked = os.path.join(TAKES, f"c{n:03d}_try{k}.wav")
                shutil.move(cp, parked)
                shutil.move(best["file"], cp)
                prev["takes"].pop(best["file"])
                cur = dict(cur, file=parked)
                prev["takes"][parked] = cur
                prev["cues"][str(n)] = dict(best, file=cp)
                print(f"cue {n}: kept earlier take (score {best['score']} < {cur['score']})")
        rows = [prev["cues"][str(n)] for n in sorted(cs) if str(n) in prev["cues"]]
        prev["summary"] = judge(rows)
        json.dump(prev, open(SCAN, "w", encoding="utf8"), ensure_ascii=False, indent=1)


def judge_takes(prev):
    """score saved takes with the same thresholds as the current takes"""
    rows = [r for r in prev["cues"].values()]
    if not rows:
        return
    judge(rows)
    s = prev.get("summary") or judge(rows)
    for t in prev["takes"].values():
        judge_against(t, s)


def judge_against(r, s):
    med_wps, cer_lim = s["median_wps"], s["cer_limit"]
    f = []
    if r["end_gap_s"] < 0.05 or r["tail_db"] > -30:
        f.append("clipped_end")
    if r["wps"] > 1.35 * med_wps:
        f.append("fast")
    if r["wps"] < 0.65 * med_wps:
        f.append("slow")
    if r["speech_s"] > 2.2 * r["words"] / med_wps + 2:
        f.append("runaway_length")
    if r["cer"] > cer_lim:
        f.append("asr_mismatch")
    low = [w for w, sc in r["risky"].items() if sc < 0.5]
    if low:
        f.append("risky_word_low:" + ",".join(low))
    r["flags"] = f
    r["score"] = round(r["cer"] + 0.5 * ("clipped_end" in f) + 0.5 * ("runaway_length" in f)
                       + 0.3 * (("fast" in f) or ("slow" in f)) + 0.05 * len(low), 3)


if __name__ == "__main__":
    main()
