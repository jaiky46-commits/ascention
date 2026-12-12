"""Tamil narration via edge-tts. One mp3 + word-boundary timing per cue,
ledger-cached so editing one cue's text does not re-synthesise the rest.
"""
import asyncio
import json
import os
import re
import subprocess

import edge_tts

from . import ledger


async def _synth(text: str, voice: str, rate: str, pitch: str, out_mp3: str):
    """Returns (sentences, words). Asks for WordBoundary events: ta-LK-KumarNeural (and the
    en-IN voices) report every word's offset, so captions start exactly when a phrase's first
    word is spoken. Inside one sentence the voice pauses at "…" and commas for up to a second,
    which a split by character share cannot see (that was the subtitle lag). The sentence entry
    spans first-word start -> last-word end, i.e. the speech itself, not the leading silence."""
    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    words = []
    with open(out_mp3, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({
                    "text": chunk["text"],
                    "offset_s": chunk["offset"] / 10_000_000,
                    "duration_s": chunk["duration"] / 10_000_000,
                })
    sentences = []
    if words:
        start = words[0]["offset_s"]
        end = words[-1]["offset_s"] + words[-1]["duration_s"]
        sentences.append({"text": text, "offset_s": start, "duration_s": end - start})
    return sentences, words


# "storyteller" style: each sentence is voiced on its own with a small rate /
# pitch shift chosen from its punctuation, then joined with real pauses --
# quicker and brighter on a surprise (!), a lift on a question (?), slower and
# lower on a trailing reveal (...). Chosen by the user from
# output/voice_samples (tools/voice_samples.py), 2026-09-29.
# (ends with, rate delta %, pitch delta Hz, pause after s)
_STORY_RULES = [("?", -3, 5, 0.80), ("!", 6, 3, 0.60), ("...", -6, -2, 0.55)]
_STORY_DEFAULT = (0, 0, 0.45)
_CUE_TAIL = 0.25  # after a cue's last sentence; the next cue starts its own beat


def _run_synth(text, voice, rate, pitch, out_mp3, tries=20):
    """edge-tts is an online service; the user's Wi-Fi drops now and then.
    Wait and retry instead of failing a long narration halfway."""
    import time
    for i in range(tries):
        try:
            return asyncio.run(_synth(text, voice, rate, pitch, out_mp3))
        except Exception as e:  # network / DNS / websocket errors
            if i == tries - 1:
                raise
            print(f"tts: network problem ({type(e).__name__}); retrying in 30s", flush=True)
            time.sleep(30)


def _shift(value: str, delta: int, unit: str) -> str:
    return f"{int(value.replace(unit, '')) + delta:+d}{unit}"


def _story_parts(text: str):
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]
    out = []
    for i, p in enumerate(parts):
        dr, dp, pause = _STORY_DEFAULT
        for end, r, pt, pz in _STORY_RULES:
            if p.rstrip("\"'”’ ").endswith(end) or (end == "..." and "..." in p):
                dr, dp, pause = r, pt, pz
                break
        out.append((p, dr, dp, _CUE_TAIL if i == len(parts) - 1 else pause))
    return out


def _synth_story(text, voice, rate, pitch, out_mp3):
    base = out_mp3[:-4]
    pieces, sentences, words, t = [], [], [], 0.0
    for i, (p, dr, dp, pause) in enumerate(_story_parts(text)):
        part = f"{base}.p{i}.mp3"
        sents, wds = _run_synth(p, voice, _shift(rate, dr, "%"), _shift(pitch, dp, "Hz"), part)
        d = _probe_duration(part)
        # the piece is resampled before the concat below; its timeline (and so its word offsets) is unchanged
        words += [{**w, "offset_s": w["offset_s"] + t} for w in wds]
        if wds:
            s0 = wds[0]["offset_s"]
            sentences.append({"text": p, "offset_s": t + s0, "duration_s": wds[-1]["offset_s"] + wds[-1]["duration_s"] - s0})
        else:
            sentences.append({"text": p, "offset_s": t, "duration_s": d})
        pieces.append((part, pause))
        t += d + pause
    inputs, filt = [], ""
    for i, (part, pause) in enumerate(pieces):
        inputs += ["-i", part]
        filt += f"[{i}:a]aresample=24000,aformat=channel_layouts=mono,apad=pad_dur={pause}[s{i}];"
    filt += "".join(f"[s{i}]" for i in range(len(pieces))) + f"concat=n={len(pieces)}:v=0:a=1[out]"
    subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", filt, "-map", "[out]",
                    "-b:a", "96k", out_mp3], check=True, capture_output=True)
    for part, _ in pieces:
        os.remove(part)
    return sentences, words


def synth_cue(cue_id: str, text: str, voice: str, rate: str, pitch: str,
              cache_dir: str, ledger_obj: ledger.Ledger, style: str = None) -> dict:
    """Returns {id, path, duration_s, sentences}. Cached by (text, voice, rate, pitch[, style])."""
    spec = {"kind": "tts", "id": cue_id, "text": text, "voice": voice,
            "rate": rate, "pitch": pitch}
    if style:
        spec["style"] = style
    cached = ledger_obj.get(spec)
    if cached and "words" in cached["meta"]:
        meta = cached["meta"]
        return {"id": cue_id, "path": cached["path"], "duration_s": meta["duration_s"],
                "sentences": meta["sentences"], "words": meta["words"]}

    os.makedirs(cache_dir, exist_ok=True)
    # spec hash in the filename: a voice/text change must not overwrite the
    # file an older ledger entry still points at (switching voice back would
    # otherwise "hit" that stale entry and reuse the other voice's audio)
    out_mp3 = os.path.join(cache_dir, f"{cue_id}.{ledger.spec_hash(spec)}.mp3")
    if style == "storyteller":
        sentences, words = _synth_story(text, voice, rate, pitch, out_mp3)
    else:
        sentences, words = _run_synth(text, voice, rate, pitch, out_mp3)

    duration_s = _probe_duration(out_mp3)
    if not sentences:
        sentences = [{"text": text, "offset_s": 0.0, "duration_s": duration_s}]
    meta = {"duration_s": duration_s, "sentences": sentences, "words": words}
    ledger_obj.put(spec, out_mp3, meta)
    return {"id": cue_id, "path": out_mp3, **meta}


def _probe_duration(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "json", path],
        capture_output=True, text=True, check=True,
    )
    return float(json.loads(out.stdout)["format"]["duration"])
