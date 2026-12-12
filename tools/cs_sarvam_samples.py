r"""Round 4 voice auditions: every Sarvam AI Bulbul voice reading the Nokia hook.
Key is read from C:\Users\Radhika\.sarvam_key (never commit it).
    .\.venv\Scripts\python tools\cs_sarvam_samples.py   (ffmpeg on PATH)
Writes D:\Claude Project\Case Study Channel\voice_samples_sarvam\ + 00_compare_male/female.mp3.
"""
import asyncio
import base64
import json
import os
import urllib.request

import cs_voice_samples as cs

OUT = r"D:\Claude Project\Case Study Channel\voice_samples_sarvam"
WORK = "work/cs_sarvam"
KEY = open(os.path.expanduser(r"~\.sarvam_key")).read().strip()
TEXT = " ".join(t for t, *_r in cs.SCRIPT)

V3_FEMALE = ["ritu", "priya", "neha", "pooja", "simran", "kavya", "ishita", "shreya", "roopa", "tanya",
             "shruti", "suhani", "kavitha", "rupali"]
V3_MALE = ["aditya", "ashutosh", "rahul", "rohan", "amit", "dev", "ratan", "varun", "manan", "sumit", "kabir",
           "aayan", "shubh", "advait", "anand", "tarun", "sunny", "mani", "gokul", "vijay", "mohit", "rehan", "soham"]


def tts(speaker, model, path):
    body = {"text": TEXT, "target_language_code": "ta-IN", "speaker": speaker, "model": model,
            "speech_sample_rate": 24000}
    req = urllib.request.Request("https://api.sarvam.ai/text-to-speech", data=json.dumps(body).encode(),
                                 headers={"api-subscription-key": KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.load(r)
    with open(path, "wb") as f:
        f.write(base64.b64decode("".join(data["audios"])))


def finish(src, out):
    cs._run(["ffmpeg", "-y", "-i", src, "-stream_loop", "-1", "-i", cs.BED, "-filter_complex",
             "[0:a]aresample=44100,highpass=f=70,apad=pad_dur=1.5[n];[1:a]volume=-22dB[m];"
             "[n][m]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-16:TP=-1.5:LRA=11[out]",
             "-map", "[out]", "-ar", "44100", "-ac", "2", "-b:a", "192k", out])


def compare(files, out):
    inputs, filt = [], ""
    for i, f in enumerate(files):
        inputs += ["-i", f]
        filt += f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad=pad_dur=0.8[s{i}];"
    filt += "".join(f"[s{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1[out]"
    cs._run(["ffmpeg", "-y", *inputs, "-filter_complex", filt, "-map", "[out]", "-b:a", "192k", out])


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(cs.WORK, exist_ok=True)
    cs.make_bed()
    groups = {"male": [(s, "bulbul:v3") for s in V3_MALE],
              "female": [(s, "bulbul:v3") for s in V3_FEMALE]}
    for gender, voices in groups.items():
        seq = []
        for n, (spk, model) in enumerate(voices, 1):
            tag = f"{gender[0].upper()}{n:02d}"
            name = f"{tag}_{spk}"
            raw = f"{WORK}/{name}.wav"
            try:
                if not os.path.exists(raw):
                    tts(spk, model, raw)
            except Exception as e:  # one bad voice shouldn't stop the batch
                print("FAILED", name, e)
                continue
            out = os.path.join(OUT, f"{name}.mp3")
            finish(raw, out)
            lab = f"{WORK}/{name}_label.mp3"
            asyncio.run(cs._say(f"{tag}. {spk.capitalize()}.", "en-IN-PrabhatNeural", "+0%", "+0Hz", lab))
            seq += [lab, out]
            print(out, flush=True)
        compare(seq, os.path.join(OUT, f"00_compare_{gender}.mp3"))
        print("compare:", os.path.join(OUT, f"00_compare_{gender}.mp3"))


if __name__ == "__main__":
    main()
