"""Pronunciation spot-check samples for the Tirupati v2 narration (Pallavi, rate -6%).

Writes to output/Ascention/tirupati/pronunciation_check/ (the v1 samples are in pronunciation_check.v1/):
  <word>.mp3        the tricky word alone, spoken with the project's Pallavi settings
  cue_<id>_<word>.mp3  the real recorded cue that contains the word (what the film will actually say)
A machine cannot judge Tamil pronunciation by ear: these are for the user's listening.
"""
import asyncio
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import edge_tts  # noqa: E402

import tirupati_script as S  # noqa: E402
from pipeline import ledger, tts  # noqa: E402

OUT = "output/Ascention/tirupati/pronunciation_check"
# (file stem, word as written in the narration, cue ids that contain it)
WORDS = [
    ("hathiram", "ஹாத்திராம் பாவாஜி", ["tp94"]),
    ("bhrigu", "பிருகு முனிவர்", ["tp16", "tp18", "tp51"]),
    ("mahatmyam", "வேங்கடாசல மகாத்மியம்", ["tp11"]),
    ("jarugandi", "ஜருகண்டி, ஜருகண்டி", ["tp50", "tp113"]),
    ("suprabhatam", "வேங்கடேச சுப்ரபாதம்", ["tp53"]),
    ("tallapakkam", "தாள்ளபாக்கத்து அன்னமாசார்யர்", ["tp88"]),
    ("thirumamani", "திருமாமணி மண்டபம்", ["tp85"]),
    ("ezhumalaiyaan", "ஏழுமலையான்", ["tp47"]),
]


async def main():
    os.makedirs(OUT, exist_ok=True)
    cues = {c["id"]: c for c in S.cues() if not c.get("intro")}
    cfg = json.load(open("config_doc.json", encoding="utf-8"))
    led = ledger.Ledger("work/tirupati/tts_index.json")
    lines = []
    for stem, word, ids in WORDS:
        await edge_tts.Communicate(word, "ta-IN-PallaviNeural", rate="-6%", pitch="+0Hz").save(f"{OUT}/{stem}.mp3")
        lines.append(f"{stem}.mp3: {word}")
        for cid in ids:
            c = cues[cid]
            r = tts.synth_cue(cid, c["text"], "ta-IN-PallaviNeural", "-6%", "+0Hz", "work/tirupati/tts", led,
                              cfg["tts"].get("style"))
            shutil.copyfile(r["path"], f"{OUT}/cue_{cid}_{stem}.mp3")
            lines.append(f"cue_{cid}_{stem}.mp3: {c['text']}")
    open(f"{OUT}/words.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("ok", len(WORDS), "words")


asyncio.run(main())
