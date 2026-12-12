r"""Pinnani narration, one TTS request per sentence. Voice from channel_voice.json:
provider "edge" (Microsoft edge-tts, e.g. ta-MY-SuryaNeural) or "sarvam" (bulbul:v3).

    .\.venv\Scripts\python tools\pinnani_tts.py "D:\Claude Project\Pinnani\ep01-toyota"
Reads <ep>\narration_ta.txt ("## id | title" chapters, blank line = paragraph, "!" = emotional peak).
Writes <ep>\audio\narration.wav, <ep>\audio\timings.json (sentence start/end, chapter starts)
and <ep>\<slug>.ta.srt. Sentences are cached in <ep>\audio\sent\ so re-runs only re-voice
changed lines. Per-sentence synthesis gives exact caption timing (no lag).
"""
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

VOICE = json.load(open(os.environ.get("PINNANI_VOICE_FILE", r"D:\Claude Project\Pinnani\channel_voice.json"), encoding="utf-8"))
PROVIDER = VOICE.get("provider", "sarvam")

PAUSE_SENT, PAUSE_ELLIPSIS, PAUSE_PARA, PAUSE_PEAK, PAUSE_CHAPTER = 0.30, 0.45, 0.70, 0.90, 1.60
PACE_NORMAL, PACE_PEAK = 1.0, 0.88
# leading/trailing TTS silence is trimmed so our own pauses set the rhythm
TRIM = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-50dB,areverse")


def parse(path):
    """-> list of chapters {id, title, paras: [[(text, peak)]]}"""
    chapters, para = [], []
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if line.startswith("# ") or line == "#":
            continue
        if line.startswith("## "):
            if para:
                chapters[-1]["paras"].append(para)
                para = []
            cid, title = [s.strip() for s in line[3:].split("|", 1)]
            chapters.append({"id": cid, "title": title, "paras": []})
        elif not line:
            if para:
                chapters[-1]["paras"].append(para)
                para = []
        else:
            peak = line.startswith("!")
            for s in re.split(r"(?<=[.?!])\s+", line.lstrip("!").strip()):
                if s:
                    para.append((s, peak))
    if para:
        chapters[-1]["paras"].append(para)
    return chapters


def edge_params(text, peak):
    """(rate, pitch) for one sentence: peaks slower and a touch lower, questions lifted."""
    rate = VOICE["peak_rate"] if peak else VOICE["rate"]
    pitch = int(VOICE["pitch"].replace("Hz", "")) + (-2 if peak else 0) + (4 if text.rstrip("\"'” ").endswith("?") else 0)
    return rate, f"{pitch:+d}Hz"


def tts_edge(text, peak, path):
    import asyncio
    import edge_tts
    rate, pitch = edge_params(text, peak)
    for attempt in range(10):  # online service: retry network drops
        try:
            asyncio.run(edge_tts.Communicate(text, VOICE["voice"], rate=rate, pitch=pitch).save(path))
            return
        except Exception as e:
            if attempt == 9:
                raise RuntimeError(f"edge-tts failed ({e}) :: {text}")
            time.sleep(10)


def tts(text, peak, path):
    if PROVIDER == "edge":
        return tts_edge(text, peak, path)
    key = open(VOICE["key_file"]).read().strip()
    body = {"text": text, "target_language_code": VOICE["target_language_code"], "speaker": VOICE["speaker"],
            "model": VOICE["model"], "speech_sample_rate": VOICE["speech_sample_rate"],
            "pace": PACE_PEAK if peak else PACE_NORMAL}
    # Sarvam's starter plan rate-limits (429) at 4 parallel requests; back off up to ~1.5 min
    for attempt in range(10):
        req = urllib.request.Request(VOICE["endpoint"], data=json.dumps(body).encode(),
                                     headers={"api-subscription-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code in (429, 500, 502, 503) and attempt < 9:
                time.sleep(min(90, 5 * 2 ** attempt / 2))
                continue
            raise RuntimeError(f"{e.code} {msg} :: {text}")
    with open(path, "wb") as f:
        f.write(base64.b64decode("".join(data["audios"])))


def cache_key(text, peak):
    if PROVIDER == "edge":
        rate, pitch = edge_params(text, peak)
        return f"edge|{VOICE['voice']}|{rate}|{pitch}|{text}"
    return f"{VOICE['speaker']}|{PACE_PEAK if peak else PACE_NORMAL}|{text}"  # pre-Surya Sarvam cache format


def voice(text, peak, sent_dir):
    """Voiced, silence-trimmed sentence (cached by voice settings + text). Written via a temp
    file and renamed, so a run that is stopped halfway never leaves a truncated take."""
    h = hashlib.sha1(cache_key(text, peak).encode()).hexdigest()[:12]
    clean = os.path.join(sent_dir, f"{h}_t.wav")
    if os.path.exists(clean):
        return clean, False
    raw = os.path.join(sent_dir, f"{h}.raw")
    tmp = os.path.join(sent_dir, f"{h}_tmp.wav")
    tts(text, peak, raw)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", TRIM, "-ar", "44100", "-ac", "1", tmp], check=True)
    os.replace(tmp, clean)
    return clean, True


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    ep = sys.argv[1]
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None  # e.g. "hook,ch1" for a preview
    slug = os.path.basename(ep.rstrip("/\\"))
    sent_dir = os.path.join(ep, "audio", "sent")
    os.makedirs(sent_dir, exist_ok=True)
    chapters = parse(os.path.join(ep, "narration_ta.txt"))
    if only:
        chapters = [c for c in chapters if c["id"] in only]
    tag = "_" + "-".join(only) if only else ""
    # voice every sentence first, 2 at a time (one request takes ~5 s; 4 hit Sarvam's rate limit)
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(text, peak) for c in chapters for p in c["paras"] for text, peak in p]
    done = [0]

    def work(job):
        _path, new = voice(job[0], job[1], sent_dir)
        done[0] += 1
        if new:
            print(f"[{done[0]}/{len(jobs)}] {job[0][:60]}", flush=True)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(work, jobs))
    timeline, concat, t = [], [], 0.0
    chapter_starts = []
    for ci, ch in enumerate(chapters):
        chapter_starts.append({"id": ch["id"], "title": ch["title"], "start": round(t, 3)})
        for pi, para in enumerate(ch["paras"]):
            for si, (text, peak) in enumerate(para):
                clean, _new = voice(text, peak, sent_dir)
                d = dur(clean)
                last_in_para = si == len(para) - 1
                last_in_ch = last_in_para and pi == len(ch["paras"]) - 1
                if last_in_ch and ci < len(chapters) - 1:
                    gap = PAUSE_CHAPTER
                elif peak:
                    gap = PAUSE_PEAK
                elif last_in_para:
                    gap = PAUSE_PARA
                elif text.endswith("…"):
                    gap = PAUSE_ELLIPSIS
                else:
                    gap = PAUSE_SENT
                timeline.append({"chapter": ch["id"], "para": f"{ch['id']}.{pi}", "text": text, "peak": peak,
                                 "start": round(t, 3), "end": round(t + d, 3)})
                concat.append((clean, gap))
                t += d + gap
    # build narration.wav with exact gaps (anullsrc segments)
    lst = os.path.join(ep, "audio", "concat.txt")
    sil_dir = os.path.join(ep, "audio", "sil")
    os.makedirs(sil_dir, exist_ok=True)
    with open(lst, "w", encoding="utf-8") as f:
        for clean, gap in concat:
            sil = os.path.join(sil_dir, f"{int(gap * 1000)}.wav")
            if not os.path.exists(sil):
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                                "-t", str(gap), sil], check=True)
            f.write(f"file '{os.path.abspath(clean)}'\nfile '{os.path.abspath(sil)}'\n")
    out = os.path.join(ep, "audio", f"narration{tag}.wav")
    fx = ["-af", VOICE["fx"]] if VOICE.get("fx") else []  # studio polish, applied once to the whole narration
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, *fx, "-c:a", "pcm_s16le",
                    out], check=True)
    json.dump({"duration": round(t, 3), "chapters": chapter_starts, "sentences": timeline},
              open(os.path.join(ep, "audio", f"timings{tag}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(ep, f"{slug}{tag}.ta.srt"), "w", encoding="utf-8") as f:
        for i, s in enumerate(timeline, 1):
            f.write(f"{i}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['text']}\n\n")
    print(f"narration {t / 60:.1f} min, {len(timeline)} sentences -> {out}")
    for c in chapter_starts:
        print(f"  {int(c['start'] // 60):02d}:{int(c['start'] % 60):02d}  {c['title']}")


if __name__ == "__main__":
    main()
