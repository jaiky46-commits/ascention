"""Narration-only audio (voice + light music + SFX) for the user to QA before any video is made.

Uses the same TTS cache and the same per-cue pauses the video render uses (work/<slug>/tts_index.json,
pause_after), so once approved this mix lines up with the video's cue clock exactly.
Music: the channel's tanpura drone + a soft Mohanam pluck melody, ducked under the voice.
SFX (user's direction 2026-10-04): no whoosh/"wave" sound; the bell only twice (opening, and the final
shot as it fades); deep low hits on the big reveals; a soft palm-leaf rustle on the manuscript lines.

    .venv\\Scripts\\python tools\\story_audio.py nathamuni            (long video, from briefs/nathamuni.json)
    .venv\\Scripts\\python tools\\story_audio.py nathamuni-4000-short (Shorts, from tools/w1_shorts.py)
Writes output/nathamuni/audio/<slug>_narration.mp3
"""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline import ledger, tts  # noqa: E402
from female_voice_samples import SR, DRONE, MOHANAM_D, _pcm, bell, impact, rustle, pluck, write_wav  # noqa: E402

OUT = "output/nathamuni/audio/"


def out_dir(slug):
    """Where a slug's QA narration goes: the Nathamuni set keeps its folder; others go to their project's audio/."""
    if slug.startswith("nathamuni"):
        return OUT
    if slug.startswith("ss-") or slug == "skanda-sashti":
        return "output/skanda-sashti/audio/"
    if slug.startswith("chola5") or slug == "chola-5-temples":
        return "output/chola-5-temples/audio/"
    return f"output/{slug}/audio/"
LEAD_IN, TAIL = 2.0, 4.0
USE_SFX = False  # user 2026-10-04: "dont make with effects" -> voice + light music only
# line text (start) -> effect. Two bells only.
SFX = {
    "nathamuni": {
        "ஒரு நிமிஷம் யோசிச்சுப் பாருங்க": "bell",
        "__end__": "bell",  # the user's final shot: temple bell as the picture fades
        "இருந்தது… சில வரிகள் மட்டும்தான்": "impact",
        "கவனிச்சீங்களா?": "impact",
        "பன்னிரண்டாயிரம்.": "impact",
        "அந்த மரபுலதான்": "impact",
        "ஒரு பாட்டும் இல்ல. ஒரு ஓலைச்சுவடியும்": "rustle",
        "அந்த வழி என்ன தெரியுமா?": "rustle",
    },
    "nathamuni-4000-short": {
        "இன்னைக்கு 4000 பாசுரங்கள்": "bell",
        "__end__": "bell",
        "அதோட கடைசி வரியில": "impact",
        "கண்ணிநுண் சிறுத்தாம்பு… பன்னிரண்டாயிரம்": "impact",
        "அப்போ மீதி பாட்டு எங்க": "rustle",
    },
    "nathamuni-11-to-4000-short": {
        "பதினொரு பாட்டு… எப்படி": "bell",
        "__end__": "bell",
        "பன்னிரண்டாயிரம் தடவை": "impact",
        "4000 பாசுரங்கள் மறுபடியும்": "impact",
        "அங்க கிடைச்ச சாவியும்": "rustle",
    },
}
_PLUCKS = {}


def _pluck(f):
    if f not in _PLUCKS:
        _PLUCKS[f] = pluck(f)
    return _PLUCKS[f]


def melody(total_s):
    rng = np.random.default_rng(11)
    out = np.zeros(int(total_s * SR) + SR * 3)
    t, idx = 0.8, 2
    while t < total_s - 1:
        idx = int(np.clip(idx + rng.choice([-2, -1, 1, 2]), 0, len(MOHANAM_D) - 1))
        p = _pluck(MOHANAM_D[idx])
        i = int(t * SR)
        out[i:i + len(p)] += p
        t += rng.choice([1.6, 2.4, 3.2])
    return out[:int(total_s * SR)]


def cues_for(slug):
    """(cue id, text, pause_after) in the order the video will speak them, plus the narrator spec."""
    if not slug.endswith("-short") and os.path.exists(f"briefs/{slug}.json"):  # long videos (nathamuni, chola-5-temples ...)
        b = json.load(open(f"briefs/{slug}.json", encoding="utf-8"))
        cfg = json.load(open("config_doc.json", encoding="utf-8"))["tts"]
        spec = (b.get("voice", cfg["voice"]), b.get("rate", cfg["rate"]), b.get("pitch", cfg["pitch"]), cfg.get("style"))
        return [(c["id"], c["text"], c.get("pause_after", 0)) for c in b["cues"]], spec
    import w1_shorts
    sh = w1_shorts.SHORTS[slug]
    cfg = json.load(open("config_shorts.json", encoding="utf-8"))["tts"]
    v = sh.get("voice") or (cfg["voice"], cfg["rate"], cfg["pitch"])
    cues = [(f"s{i:02d}", text, 0.1) for i, (text, _en, _d) in enumerate(sh["cues"])]
    cues[-1] = (cues[-1][0], cues[-1][1], 1.5)  # same as w1_shorts.write()
    return cues, (v[0], v[1], v[2], cfg.get("style"))


def build(slug):
    cues, (voice, rate, pitch, style) = cues_for(slug)
    L = ledger.Ledger(f"work/{slug}/tts_index.json")
    track, marks, t = [], [], LEAD_IN
    for cid, text, pause in cues:
        r = tts.synth_cue(cid, text, voice, rate, pitch, f"work/{slug}/tts", L, style)
        a = _pcm(r["path"])
        fx = next((v for k, v in SFX.get(slug, {}).items() if k != "__end__" and text.startswith(k)), None)
        marks.append((t, fx))
        track.append((t, a))
        t += len(a) / SR + pause
    if SFX.get(slug, {}).get("__end__"):
        marks.append((t + 0.4, SFX[slug]["__end__"]))  # rings out over the fade
    total = t + TAIL
    n = int(total * SR)
    v = np.zeros(n)
    for start, a in track:
        i = int(start * SR)
        v[i:i + len(a)] += a[:n - i]
    fx = np.zeros(n)
    gen = {"bell": bell, "impact": impact, "rustle": rustle}
    for start, kind in marks:
        if kind and USE_SFX:
            s = gen[kind]()
            i = max(0, int((start - 0.05) * SR))
            fx[i:i + len(s)] += s[:n - i]
    work = f"work/{slug}/"
    write_wav(work + "qa_voice.wav", v)
    write_wav(work + "qa_fx.wav", fx)
    write_wav(work + "qa_mel.wav", melody(total))
    os.makedirs(out_dir(slug), exist_ok=True)
    out = out_dir(slug) + f"{slug}_narration.mp3"
    filt = (f"[0:a]asplit=2[v][vsc];"
            f"[1:a]aloop=loop=-1:size=2646000,atrim=0:{total:.2f},volume=0.55[drone];"
            f"[2:a]volume=0.9,aecho=0.8:0.7:60|120:0.25|0.15[mel];"
            f"[drone][mel]amix=inputs=2:normalize=0,afade=t=in:d=1.5,afade=t=out:st={total - 3:.2f}:d=3,volume=0.32[music];"
            f"[music][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[ducked];"
            f"[v]bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08[vw];"
            f"[3:a]volume=0.7[fx];"
            f"[vw][ducked][fx]amix=inputs=3:normalize=0[mix]")
    # two-pass loudness: measure, then normalise to -16 LUFS exactly
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", work + "qa_voice.wav", "-i", DRONE, "-i", work + "qa_mel.wav",
                           "-i", work + "qa_fx.wav", "-filter_complex", filt + ";[mix]loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json[o]",
                           "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", work + "qa_voice.wav", "-i", DRONE, "-i", work + "qa_mel.wav",
                    "-i", work + "qa_fx.wav", "-filter_complex", filt + f";[mix]{ln}[o]", "-map", "[o]",
                    "-ar", "44100", "-ac", "2", "-b:a", "192k", out], check=True)
    print(f"{out}  {total / 60:.1f} min  ({sum(1 for _, k in marks if k == 'bell')} bells, "
          f"{sum(1 for _, k in marks if k == 'impact')} impacts, {sum(1 for _, k in marks if k == 'rustle')} rustles)")


if __name__ == "__main__":
    for slug in sys.argv[1:]:
        build(slug)
