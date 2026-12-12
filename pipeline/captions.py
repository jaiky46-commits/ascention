"""Burned-in Tamil captions, timed from the voice's own WordBoundary events
(ta-LK-KumarNeural reports every word): each on-screen phrase appears when its
first word is spoken and stays until the next phrase starts. The old method
split a sentence's duration by character share, which ran up to ~1 s ahead of
the voice wherever Kumar pauses at "…" or a comma. Cues recorded without word
timing (old caches) still fall back to that split.

Burning uses a hand-built .ass, not the `subtitles` filter with
force_style on a plain .srt: a bare SRT carries no PlayResX/PlayResY, so
libass assumes the ASS default script canvas (384x288) and rescales every
Style pixel value (FontSize, MarginV, ...) by ~(real_height/288) when it
renders onto a 1080p frame -- a 46px caption came out ~170px, and a
MarginV meant to sit 130px off the bottom pushed the line to mid-frame
instead. An .ass with PlayResX/PlayResY set to the real frame size makes
every Style number a literal output pixel, no hidden scale factor.
"""
import os
import re

_PAUSE_BREAK_S = 0.5  # a silence this long inside a sentence starts a new caption line
_HOLD_S = 0.6  # a phrase stays this long after its last word ends, unless the next phrase starts first
_NONWORD = re.compile(r"[^\w஀-௿]+")


def _norm(w: str) -> str:
    return _NONWORD.sub("", w.replace("‌", "").replace("‍", "")).lower()


def _align(tokens: list[str], words: list[dict]):
    """Pair each written token with its spoken word timing: [(token, start, end)] or None when the
    two sequences can't be matched (then the caller falls back). Punctuation-only tokens ride with
    the previous token; a token the voice reads as several words (a hyphenated pair) takes them all."""
    spoken = [(_norm(w["text"]), w["offset_s"], w["offset_s"] + w["duration_s"]) for w in words]
    spoken = [x for x in spoken if x[0]]
    out, j = [], 0
    for tok in tokens:
        n = _norm(tok)
        if not n:
            if out:
                out[-1] = (out[-1][0] + " " + tok, out[-1][1], out[-1][2])
            continue
        if j >= len(spoken):
            return None
        start, end, got = spoken[j][1], spoken[j][2], spoken[j][0]
        j += 1
        while len(got) < len(n) and j < len(spoken) and n.startswith(got + spoken[j][0]):
            got += spoken[j][0]
            end = spoken[j][2]
            j += 1
        if got != n and not (n.startswith(got) or got.startswith(n)):
            return None
        out.append((tok, start, end))
    return out if j == len(spoken) else None


def _word_captions(text: str, words: list[dict], cue_start_s: float, max_chars: int):
    timed = _align(text.split(), words)
    if not timed:
        return None
    phrases, cur = [], []
    for tok, a, b in timed:
        line = " ".join(t for t, _, _ in cur + [(tok, a, b)])
        # new line when it would get too long, or after a real pause (Kumar's "…" / comma beat):
        # otherwise the words after the pause would sit on screen before they are spoken
        if cur and (len(line) > max_chars or a - cur[-1][2] > _PAUSE_BREAK_S):
            phrases.append(cur)
            cur = []
        cur.append((tok, a, b))
        if re.search(r"[.!?]['\"”’]*$", tok):  # a sentence never shares a caption with the next one
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)
    entries = []
    for i, ph in enumerate(phrases):
        start = cue_start_s + ph[0][1]
        end = cue_start_s + ph[-1][2] + _HOLD_S
        if i + 1 < len(phrases):
            end = min(end, cue_start_s + phrases[i + 1][0][1])
        entries.append({"text": " ".join(t for t, _, _ in ph), "start": start, "end": max(end, start + 0.3)})
    return entries


def _fmt_srt_ts(t: float) -> str:
    if t < 0:
        t = 0
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _fmt_ass_ts(t: float) -> str:
    if t < 0:
        t = 0
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    cs = int(round((t - int(t)) * 100))
    return f"{h:01d}:{m:02d}:{s:02d}.{cs:02d}"


def _wrap_phrases(text: str, max_chars: int) -> list[str]:
    words = text.split()
    phrases, line = [], ""
    for w in words:
        candidate = (line + " " + w).strip()
        if len(candidate) <= max_chars or not line:
            line = candidate
        else:
            phrases.append(line)
            line = w
    if line:
        phrases.append(line)
    return phrases


def cue_captions(sentences: list[dict], cue_start_s: float, max_chars: int,
                 words: list[dict] | None = None, text: str | None = None) -> list[dict]:
    """sentences: [{text, offset_s, duration_s}] relative to the cue's own
    audio. Returns film-clock-relative caption entries. With `words` (the
    voice's WordBoundary timings) and the cue `text`, phrases are timed from
    the words themselves; otherwise by the sentence split below.

    edge-tts SentenceBoundary events are independent hints, not a
    guaranteed-gapless timeline -- one sentence's reported duration can
    run a beat past the next sentence's reported offset. Clamp each
    phrase's start to the previous phrase's end so two phrases never
    render on screen at once (seen as a "double caption" flash at
    sentence handoffs)."""
    if words and text:
        timed = _word_captions(text, words, cue_start_s, max_chars)
        if timed:
            return timed
    entries = []
    last_end = cue_start_s
    for sent in sentences:
        phrases = _wrap_phrases(sent["text"], max_chars)
        if not phrases:
            continue
        total_chars = sum(len(p) for p in phrases) or 1
        t = max(cue_start_s + sent["offset_s"], last_end)
        for p in phrases:
            share = len(p) / total_chars
            dur = sent["duration_s"] * share
            end = t + dur
            entries.append({"text": p, "start": t, "end": end})
            t = end
            last_end = end
    return entries


def write_srt(all_entries: list[dict], path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for i, e in enumerate(all_entries, 1):
            f.write(f"{i}\n{_fmt_srt_ts(e['start'])} --> {_fmt_srt_ts(e['end'])}\n{e['text']}\n\n")


def _ass_color(hex_str: str, alpha: str = "00") -> str:
    hex_str = hex_str.lstrip("#")
    r, g, b = hex_str[0:2], hex_str[2:4], hex_str[4:6]
    return f"&H{alpha}{b}{g}{r}".upper()


def write_ass(all_entries: list[dict], path: str, config: dict):
    video_w = config["video"]["width"]
    video_h = config["video"]["height"]
    text_cfg = config["text"]
    size = text_cfg["caption_size"]
    margin_v = int(video_h * (1 - text_cfg["caption_y"]))
    primary = _ass_color(config["theme"]["ink"])
    outline = _ass_color("#000000")
    font = text_cfg.get("caption_font", "Noto Sans Tamil")  # English films: a Latin face (Noto Sans Tamil has no Latin)

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {video_w}
PlayResY: {video_h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},{size},{primary},{primary},{outline},&H00000000,0,0,0,0,100,100,0,0,1,{text_cfg.get('caption_outline', 2)},0,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(header)
        for e in all_entries:
            text = e["text"].replace("\n", "\\N")
            f.write(f"Dialogue: 0,{_fmt_ass_ts(e['start'])},{_fmt_ass_ts(e['end'])},Default,,0,0,0,,{text}\n")


def burn_filter(ass_path: str) -> str:
    # forward slashes: ffmpeg's filter parser treats Windows backslashes as
    # escapes. fontsdir: libass finds the bundled Noto Sans Tamil even where
    # it isn't installed system-wide (e.g. Windows).
    escaped = ass_path.replace("\\", "/").replace(":", r"\:")
    return f"ass={escaped}:fontsdir=fonts"
