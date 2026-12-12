r"""Kumbakonam 5 Divya Desams: ledger / narration / QA from the OmniVoice female cue wavs, using pm_voice_omni.py UNCHANGED
(same trim, pads 0.25 s / 1.0 s at chapter change / 2.5 s at end, -22.4 LUFS, pause-anchored word timings, same QA keys).
Only two things differ: the NARRATION.md v2 cue TABLE is parsed (Tamil line column; bumper row skipped) and the voice dir is
D:\Claude Project\Perumal\kumbakonam-5-divya-desams\voice, mirrored afterwards to output\Ascention\<slug>\voice.

    .venv\Scripts\python tools\kb_voice_omni.py
"""
import os
import re
import shutil
import sys

SLUG = "kumbakonam-5-divya-desams"
WAVDIR = r"D:\Claude Project\VoiceTest\kb_female"
D_VOICE = r"D:\Claude Project\Perumal\kumbakonam-5-divya-desams\voice"
sys.argv = [sys.argv[0], SLUG, WAVDIR, "omnivoice-female"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pm_voice_omni as m  # noqa: E402

MIRROR = m.VOICE_DIR                       # output\Ascention\<slug>\voice
m.VOICE_DIR = D_VOICE


def parse_script():
    cues = []
    for ln in open(os.path.join(m.PROJ, "NARRATION.md"), encoding="utf-8"):
        if not ln.startswith("| "):
            continue
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) >= 8 and re.fullmatch(r"\d+", c[0]):
            cues.append({"id": f"c{len(cues):03d}", "num": int(c[0]), "text": c[4], "chapter": c[2]})
    assert [c["num"] for c in cues] == list(range(1, 136)), len(cues)
    return cues


m.parse_script = parse_script

if __name__ == "__main__":
    os.makedirs(D_VOICE, exist_ok=True)
    m.main()
    if os.path.isdir(MIRROR):
        shutil.rmtree(MIRROR)
    shutil.copytree(D_VOICE, MIRROR)
    print("mirrored ->", MIRROR)
