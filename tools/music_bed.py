"""The light music bed the user approved with the narration (2026-10-04): the channel's tanpura drone plus a
soft Mohanam pluck melody, faded in and out, at exactly the narration's length. The video render ducks it
under the voice (brief "music_duck": true), so the finished video sounds like tools/story_audio.py's QA mix.

    .venv\\Scripts\\python tools\\music_bed.py nathamuni-22 nathamuni-4000-short ...   (needs ffmpeg on PATH)
Writes music/<slug>_bed.wav and returns nothing else; the brief points at it.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.ledger import Ledger  # noqa: E402
from female_voice_samples import DRONE, write_wav  # noqa: E402
from story_audio import melody  # noqa: E402


def narration_seconds(slug):
    """The video's cue clock: every recorded line plus its pause, as render.py lays it out."""
    b = json.load(open(f"briefs/{slug}.json", encoding="utf-8"))
    cfg = json.load(open("config_shorts.json" if b.get("format") == "short" else "config_doc.json", encoding="utf-8"))["tts"]
    spec = (b.get("voice", cfg["voice"]), b.get("rate", cfg["rate"]), b.get("pitch", cfg["pitch"]), b.get("style", cfg.get("style")))
    L = Ledger(f"work/{slug}/tts_index.json")
    total = 0.0
    for c in b["cues"]:
        hit = L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": spec[0], "rate": spec[1],
                     "pitch": spec[2], "style": spec[3]})
        if not hit:
            sys.exit(f"{slug}: {c['id']} is not recorded yet (run tools/story_audio.py {slug})")
        total += hit["meta"]["duration_s"] + c.get("pause_after", 0)
    return total


def build(slug):
    total = narration_seconds(slug) + 1.0
    os.makedirs("music", exist_ok=True)
    mel = f"work/{slug}/bed_mel.wav"
    os.makedirs(os.path.dirname(mel), exist_ok=True)
    write_wav(mel, melody(total))
    out = f"music/{slug}_bed.wav"
    filt = (f"[0:a]aloop=loop=-1:size=2646000,atrim=0:{total:.2f},volume=0.55[drone];"
            f"[1:a]volume=0.9,aecho=0.8:0.7:60|120:0.25|0.15[mel];"
            f"[drone][mel]amix=inputs=2:normalize=0,afade=t=in:d=1.5,afade=t=out:st={total - 4:.2f}:d=3.5,volume=0.32[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", DRONE, "-i", mel, "-filter_complex", filt, "-map", "[o]",
                    "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", out], check=True)
    print(f"{out}  {total / 60:.2f} min")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        build(s)
