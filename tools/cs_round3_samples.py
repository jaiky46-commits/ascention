r"""Round 3 voice auditions: three non-Microsoft Tamil voice sources.
  i1/i2  AI4Bharat Indic-TTS FastPitch+HiFiGAN, male/female (MIT, studio voice artists)
  g1     Google Translate Tamil voice (gTTS)
  s1     Meta MMS-TTS Tamil (CC-BY-NC: non-commercial only)
Runs in C:\Users\Radhika\tts_venv (torch 2.8 cpu, transformers 4.57, coqui-tts, no sklearn --
Windows Application Control blocks sklearn's DLLs). Writes work/cs_round3/<key>/<i>.wav;
tools/cs_parler_mix.py assembles them.
"""
import os
import re
import sys

import numpy as np
import soundfile as sf
import torch

sys.path.insert(0, os.path.dirname(__file__))
from cs_voice_samples import SCRIPT

WORK = "work/cs_round3"
M = "C:/Users/Radhika/tts_models/ta"


def spoken(text):
    # Indic-TTS only knows Tamil letters, space, comma, full stop
    text = text.replace("2007", "இரண்டாயிரத்து ஏழு").replace("...", ",")
    text = re.sub(r"[?!]", ".", text)
    return re.sub(r"[^\u0b80-\u0bff ,.]", "", text).strip()


def indic(keys):
    from TTS.utils.synthesizer import Synthesizer
    syn = Synthesizer(tts_checkpoint=f"{M}/fastpitch/best_model.pth", tts_config_path=f"{M}/fastpitch/config.json",
                      vocoder_checkpoint=f"{M}/hifigan/best_model.pth", vocoder_config=f"{M}/hifigan/config.json")
    speakers = syn.tts_model.speaker_manager.speaker_names
    print("speakers:", speakers)
    for key, spk in keys:
        os.makedirs(f"{WORK}/{key}", exist_ok=True)
        for i, (text, *_r) in enumerate(SCRIPT):
            wav = syn.tts(spoken(text), speaker_name=spk)
            syn.save_wav(wav, f"{WORK}/{key}/{i}.wav")
        print("done", key)


def google():
    from gtts import gTTS
    os.makedirs(f"{WORK}/g1_google", exist_ok=True)
    for i, (text, *_r) in enumerate(SCRIPT):
        gTTS(text, lang="ta").save(f"{WORK}/g1_google/{i}.mp3")
    print("done g1_google")


def mms():
    from transformers import AutoTokenizer, VitsModel
    model = VitsModel.from_pretrained("facebook/mms-tts-tam")
    tok = AutoTokenizer.from_pretrained("facebook/mms-tts-tam")
    os.makedirs(f"{WORK}/s1_mms", exist_ok=True)
    torch.manual_seed(3)
    for i, (text, *_r) in enumerate(SCRIPT):
        with torch.no_grad():
            out = model(**tok(spoken(text), return_tensors="pt")).waveform
        sf.write(f"{WORK}/s1_mms/{i}.wav", out.squeeze().numpy().astype(np.float32), model.config.sampling_rate)
    print("done s1_mms")


if __name__ == "__main__":
    indic([("i1_indic_male", "male"), ("i2_indic_female", "female")])
    google()
    mms()
