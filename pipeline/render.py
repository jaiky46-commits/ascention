"""Orchestrates one film end to end: TTS -> per-cue visual segment ->
concat -> narration + music mix -> loudnorm -> burned captions -> mp4.

Segment frame counts come from the CUMULATIVE clock (round(end*fps) -
round(start*fps)), not per-cue rounding -- per-cue rounding does not
cancel and a long film ends up audibly short of the last word.
"""
import json
import os
import subprocess

from . import captions, ledger, tts, visuals


def load_brief(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_config(path: str = "config.json") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _run(cmd: list[str]):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd)}\n{r.stderr[-4000:]}")


def _concat(paths: list[str], out_path: str, list_path: str):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(list_path, "w", encoding="utf-8") as f:
        for p in paths:
            f.write(f"file '{os.path.abspath(p)}'\n")
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", out_path])


def _probe_duration(path: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                         "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def _prepend_bumper(bumper_path: str, content_mp4: str, config: dict):
    """Re-encodes content_mp4 in place with bumper_path's video+audio spliced
    in front -- a channel-identity sting so every upload opens the same way.
    Audio is normalized to a common rate/layout before concat since the
    bumper (stereo chime) and the narration mix (mono) don't share one."""
    branded = content_mp4 + ".branded.mp4"
    filt = ("[0:a]aformat=sample_rates=44100:channel_layouts=mono[a0];"
            "[1:a]aformat=sample_rates=44100:channel_layouts=mono[a1];"
            "[0:v][a0][1:v][a1]concat=n=2:v=1:a=1[v][a]")
    _run(["ffmpeg", "-y", "-i", bumper_path, "-i", content_mp4,
          "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
          "-c:v", "libx264", "-preset", config["render"]["preset"], "-crf", str(config["render"]["crf"]),
          "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", branded])
    os.replace(branded, content_mp4)


def _check_card_glyphs(brief: dict, config: dict):
    """Refuse to render a card whose text has a character the card font cannot draw -- it would show as an empty
    box on screen. Noto Sans Tamil Bold has no "→", "•", "·", "»" or Latin letters (the "→" on the Chola family-line
    card and the Nathamuni "11 → 11" card came out as boxes, 2026-10-06). Use "…", "–", "-", "/" or ">" instead."""
    from PIL import ImageFont
    font = ImageFont.truetype(config["text"]["font_bold"], 60)
    tofu = bytes(font.getmask(chr(0x2603)))
    bad = []
    for cue in brief.get("cues", []):
        text = (cue.get("quote") or {}).get("text")
        if not text:
            continue
        missing = sorted({ch for ch in text if not ch.isspace() and bytes(font.getmask(ch)) == tofu})
        if missing:
            bad.append(f"{cue['id']}: {missing} in {text[:40]!r}")
    if bad:
        raise RuntimeError("card text has characters the card font cannot draw (they would show as boxes):\n  "
                           + "\n  ".join(bad))


def build(brief_path: str, config_path: str = "config.json"):
    brief = load_brief(brief_path)
    config = load_config(config_path)
    slug = brief["slug"]
    _check_card_glyphs(brief, config)
    work_dir = os.path.join("work", slug)
    out_dir = os.path.join("output", slug)
    os.makedirs(work_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)

    fps = config["video"]["fps"]
    voice = brief.get("voice", config["tts"]["voice"])
    rate = brief.get("rate", config["tts"]["rate"])
    pitch = brief.get("pitch", config["tts"]["pitch"])
    style = brief.get("style", config["tts"].get("style"))

    tts_ledger = ledger.Ledger(os.path.join(work_dir, "tts_index.json"))
    cue_audio = []
    for cue in brief["cues"]:
        if cue.get("audio_file"):
            # pre-recorded narration (Pinnani: tools/pinnani_tts.py voices each sentence and
            # tools/pinnani_brief.py slices it per cue); sentence offsets are relative to the cue
            cue_audio.append({"id": cue["id"], "path": cue["audio_file"],
                              "duration_s": _probe_duration(cue["audio_file"]),
                              "sentences": cue["sentences"], "words": cue.get("words", [])})
            continue
        # a cue may speak in its own voice (story characters: the old man, the sage)
        result = tts.synth_cue(cue["id"], cue["text"], cue.get("voice", voice), cue.get("rate", rate),
                               cue.get("pitch", pitch), os.path.join(work_dir, "tts"), tts_ledger, style)
        pad = cue.get("pause_after", 0)
        if pad:
            # a deliberate silence after the line (dramatic beat / chapter break), part of the cue's own clock
            padded = result["path"][:-4] + f".pad{int(pad * 1000)}.mp3"
            # rebuild when the recording is newer: a line re-recorded under the same name (e.g. to add
            # word timing) must not reuse a padded copy of its old audio -- that played the old take
            # and pushed every later caption early (Thiruparankundram Short s06, 2026-10-03)
            if not os.path.exists(padded) or os.path.getmtime(padded) < os.path.getmtime(result["path"]):
                _run(["ffmpeg", "-y", "-i", result["path"], "-af", f"apad=pad_dur={pad}", "-b:a", "96k", padded])
            # second guard, independent of file dates: the padded copy must be this recording plus the pause
            want = _probe_duration(result["path"]) + pad
            if abs(_probe_duration(padded) - want) > 0.06:
                _run(["ffmpeg", "-y", "-i", result["path"], "-af", f"apad=pad_dur={pad}", "-b:a", "96k", padded])
                if abs(_probe_duration(padded) - want) > 0.06:
                    raise RuntimeError(f"{cue['id']}: padded audio is not the current recording + {pad}s")
            result = {**result, "path": padded, "duration_s": _probe_duration(padded)}
        # the caption word timings must belong to this audio: the last word has to end inside it
        words = result.get("words") or []
        if words and words[-1]["offset_s"] + words[-1]["duration_s"] > result["duration_s"] + 0.05:
            raise RuntimeError(f"{cue['id']}: word timings run past the audio -- recording and timing are out of step")
        cue_audio.append(result)

    # cumulative clock -> exact frame count per cue, no drift
    start_s = 0.0
    timeline = []
    for cue, audio in zip(brief["cues"], cue_audio):
        end_s = start_s + audio["duration_s"]
        frame_start = round(start_s * fps)
        frame_end = round(end_s * fps)
        timeline.append({
            "cue": cue, "audio": audio,
            "start_s": start_s, "end_s": end_s,
            "frames": max(1, frame_end - frame_start),
        })
        start_s = end_s
    total_s = start_s

    # mid-video channel intro (brief "mid_intro": {"after_cue": id, "src": bumper mp4}); the bumper is spliced in after
    # that cue, so every later caption/subtitle is pushed by the bumper's length (no bumper at t=0: "start_bumper": false)
    mid = brief.get("mid_intro")
    mid_dur = _probe_duration(mid["src"]) if mid else 0.0
    if mid:
        ids = [c["id"] for c in brief["cues"]]
        assert mid["after_cue"] in ids, f"mid_intro.after_cue {mid['after_cue']} is not a cue id"
        after_i = ids.index(mid["after_cue"])
        for k, t in enumerate(timeline):
            t["shift_s"] = mid_dur if k > after_i else 0.0

    # visuals
    seg_dir = os.path.join(work_dir, "segments")
    video_paths = []
    visuals._LAST_FRAME.clear()
    prev_spec = ""
    stages = brief.get("timeline") or []
    stage = None
    for t in timeline:
        visual = dict(t["cue"]["visual"])
        visual["id"] = t["cue"]["id"]
        stage = t["cue"].get("tl", stage)  # the lit timeline stage carries forward until a cue changes it
        # brief "timeline_shots" limits the bar to those cue ids (user: only ~5 shots)
        shots = brief.get("timeline_shots")
        show_bar = bool(stages) and (shots is None or visual["id"] in shots)
        if show_bar or t["cue"].get("tag") or visual.get("note"):
            visual["overlay"] = os.path.join(seg_dir, f"{visual['id']}.overlay.png")
            visuals.make_overlay(visual["overlay"], config, stages if show_bar else [], stage, t["cue"].get("tag"),
                                 note=visual.get("note"))
        text_for_card = t["cue"].get("quote", {}).get("text") or t["cue"]["text"]
        duration_s = t["frames"] / fps
        # segment cache: re-draw a shot only if it (or the shot before it, which it
        # dissolves out of) changed -- a photo swap then costs minutes, not a full render
        import hashlib
        import json as _json
        # "parallax" is left out of the key on purpose: turning it on must not make a resumed
        # or re-run film redraw every finished shot (delete a segment to re-draw it with it)
        render_key = {k: v for k, v in config["render"].items() if k != "parallax"}
        spec = _json.dumps([visual, text_for_card, t["frames"], render_key, config["video"],
                            t["cue"].get("tag"), stage, show_bar], sort_keys=True, ensure_ascii=False)
        key = hashlib.sha1((prev_spec + "|" + spec).encode("utf-8")).hexdigest()
        prev_spec = spec
        out_mp4 = os.path.join(seg_dir, f"{visual['id']}.mp4")
        key_file = out_mp4 + ".key"
        # one-time adoption of segments rendered before the cache existed (no .key yet):
        # RENDER_ADOPT=1 trusts them, except the ids listed in RENDER_REDO
        if (os.environ.get("RENDER_ADOPT") and os.path.exists(out_mp4) and not os.path.exists(key_file)
                and visual["id"] not in os.environ.get("RENDER_REDO", "").split(",")):
            with open(key_file, "w") as kf:
                kf.write(key)
        if os.path.exists(out_mp4) and os.path.exists(key_file) and open(key_file).read() == key:
            visuals.load_last_frame(out_mp4)
            path = out_mp4
        else:
            path = visuals.render_segment(visual, text_for_card, duration_s, seg_dir, config, frames=t["frames"])
            if visual["kind"] == "clip":
                visuals.load_last_frame(path)  # the next shot dissolves out of this clip, not out of the shot before it
            with open(key_file, "w") as kf:
                kf.write(key)
        video_paths.append(path)
        if mid and t["cue"]["id"] == mid["after_cue"]:
            # the channel intro, re-encoded exactly like a shot (same size/fps/codec) so the concat can stream-copy it
            bseg = os.path.join(seg_dir, "mid_intro.mp4")
            bframes = round(mid_dur * fps)
            _run(["ffmpeg", "-y", "-i", mid["src"], "-an",
                  "-vf", f"scale={config['video']['width']}:{config['video']['height']},fps={fps},format=yuv420p",
                  "-frames:v", str(bframes), "-r", str(fps),
                  "-c:v", "libx264", "-preset", config["render"]["preset"], "-crf", str(config["render"]["crf"]),
                  "-pix_fmt", "yuv420p", bseg])
            video_paths.append(bseg)
            visuals._LAST_FRAME.clear()  # the shot after the intro starts clean, no dissolve out of the intro
            prev_spec += "|after-intro"

    # captions -- skip cues whose visual already shows the words on screen
    # (a quote/chapter card), or the burned caption doubles the card's text
    caption_skip_kinds = {"quote", "chapter"}
    all_entries = []
    for t in timeline:
        if t["cue"]["visual"]["kind"] in caption_skip_kinds:
            continue
        all_entries.extend(captions.cue_captions(t["audio"]["sentences"], t["start_s"] + t.get("shift_s", 0.0),
                                                   config["text"]["caption_max_chars"],
                                                   t["audio"].get("words"), t["cue"]["text"]))
    # bumper duration shifts the exported .srt (uploaded as the real caption
    # track, so it must match the branded video's clock) but NOT the .ass --
    # that gets burned onto the content-only video below, before the bumper
    # is spliced on in front of it.
    bumper_path = None if brief.get("start_bumper") is False else config["render"].get("bumper")
    bumper_duration_s = _probe_duration(bumper_path) if bumper_path and os.path.exists(bumper_path) else 0.0
    srt_entries = all_entries
    if bumper_duration_s:
        srt_entries = [{"text": e["text"], "start": e["start"] + bumper_duration_s,
                         "end": e["end"] + bumper_duration_s} for e in all_entries]
    srt_path = os.path.join(out_dir, f"{slug}.ta.srt")
    captions.write_srt(srt_entries, srt_path)
    ass_path = os.path.join(work_dir, f"{slug}.ta.ass")
    captions.write_ass(all_entries, ass_path, config)

    # concat video + narration
    silent_video = os.path.join(work_dir, "silent.mp4")
    _concat(video_paths, silent_video, os.path.join(work_dir, "video_concat.txt"))

    # Decode while joining (PCM out), never stream-copy: every cue mp3 carries ~57 ms of
    # encoder delay/padding, and a "-c copy" concat kept all of it -- on a 117-cue film the
    # voice ended 6.7 s behind the pictures and burned subtitles (user-reported drift).
    narration_mp3 = os.path.join(work_dir, "narration.wav")
    list_path = os.path.join(work_dir, "audio_concat.txt")
    def _join_wav(paths, lst, out):
        with open(lst, "w", encoding="utf-8") as f:
            for p in paths:
                f.write(f"file '{os.path.abspath(p)}'\n")
        _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
              "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", out])

    if mid:
        # narration up to the intro cue | the intro's own sound | the rest -- all PCM 44.1k mono, joined without re-timing
        cut = after_i + 1
        pa, pb, pc = (os.path.join(work_dir, n) for n in ("narr_a.wav", "narr_intro.wav", "narr_b.wav"))
        _join_wav([a["path"] for a in cue_audio[:cut]], list_path, pa)
        _run(["ffmpeg", "-y", "-i", mid["src"], "-vn", "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", pb])
        _join_wav([a["path"] for a in cue_audio[cut:]], list_path + ".b.txt", pc)
        _join_wav([pa, pb, pc], list_path + ".all.txt", narration_mp3)
    else:
        _join_wav([a["path"] for a in cue_audio], list_path, narration_mp3)

    # narration + music -> loudnorm. Kept as PCM (not AAC) so only the
    # final mux below does lossy audio encoding -- encoding to AAC here
    # and then AGAIN at mux time (double lossy pass) plus an unset
    # sample rate (ffmpeg defaulted to 96kHz at ~64kbps, far too few bits
    # per sample for voice) was the cause of muffled-sounding narration.
    mixed_audio = os.path.join(work_dir, "mixed.wav")
    music_file = brief.get("music") or config["music"]["file"]
    lufs = config["render"]["loudness_lufs"]
    # optional ffmpeg audio filter chain on the narration only (e.g. a
    # temple-hall echo), applied before the music bed and loudnorm
    voice_fx = brief.get("voice_fx") or config["tts"].get("voice_fx") or "anull"
    if music_file and os.path.exists(music_file) and brief.get("music_duck"):
        # a pre-levelled bed (tools/music_bed.py) ducked under the voice by a sidechain, the same mix the
        # user approved as narration audio (tools/story_audio.py), so the video sounds like the QA file
        filt = (f"[0:a]{voice_fx},asplit=2[n][sc];"
                f"[1:a][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[m];"
                f"[n][m]amix=inputs=2:duration=first:normalize=0,"
                f"loudnorm=I={lufs}:TP=-1.5:LRA=11[aout]")
        _run(["ffmpeg", "-y", "-i", narration_mp3, "-i", music_file,
              "-filter_complex", filt, "-map", "[aout]", "-ar", "44100", "-c:a", "pcm_s16le", mixed_audio])
    elif music_file and os.path.exists(music_file):
        bed_db = config["music"]["bed_db"]
        filt = (f"[0:a]{voice_fx}[n];[1:a]volume={bed_db}dB[m];"
                f"[n][m]amix=inputs=2:duration=first:dropout_transition=2,"
                f"loudnorm=I={lufs}:TP=-1.5:LRA=11[aout]")
        _run(["ffmpeg", "-y", "-i", narration_mp3, "-stream_loop", "-1", "-i", music_file,
              "-filter_complex", filt, "-map", "[aout]", "-ar", "44100", "-c:a", "pcm_s16le", mixed_audio])
    else:
        _run(["ffmpeg", "-y", "-i", narration_mp3, "-af", f"{voice_fx},loudnorm=I={lufs}:TP=-1.5:LRA=11",
              "-ar", "44100", "-c:a", "pcm_s16le", mixed_audio])

    # final mux + burned captions -- the only lossy audio encode pass
    final_mp4 = os.path.join(out_dir, f"{slug}.mp4")
    vf = captions.burn_filter(ass_path) if config["text"]["caption_enabled"] else None
    cmd = ["ffmpeg", "-y", "-i", silent_video, "-i", mixed_audio]
    if vf:
        cmd += ["-vf", vf]
    cmd += ["-c:v", "libx264", "-preset", config["render"]["preset"], "-crf", str(config["render"]["crf"]),
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-shortest", final_mp4]
    _run(cmd)

    if bumper_duration_s:
        _prepend_bumper(bumper_path, final_mp4, config)
        total_s += bumper_duration_s
    total_s += mid_dur

    return {"final": final_mp4, "srt": srt_path, "duration_s": total_s}
