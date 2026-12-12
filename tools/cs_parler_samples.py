r"""Professional Tamil voice auditions with AI4Bharat Indic Parler-TTS (Apache-2.0,
commercial use OK, runs on CPU). Needs the separate venv at C:\Users\Radhika\tts_venv
(torch DLLs are blocked by Windows Application Control when the venv is on D:).

    C:\Users\Radhika\tts_venv\Scripts\python tools\cs_parler_samples.py [voice_key ...]
Writes per-sentence WAVs to work/cs_parler/<key>/; tools/cs_parler_mix.py assembles them.
"""
import os
import sys
import time

import soundfile as sf
import torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

sys.path.insert(0, os.path.dirname(__file__))
from cs_voice_samples import SCRIPT  # same Nokia hook as the edge-tts auditions

MODEL = "ai4bharat/indic-parler-tts"
WORK = "work/cs_parler"
STUDIO = ("The recording is of very high quality, with the speaker's voice sounding clear and very "
          "close up, with no background noise.")
VOICES = {
    "p1_jaya_anchor": "Jaya speaks with a confident, professional news-anchor tone at a moderate pace "
                      "with slightly expressive delivery. " + STUDIO,
    "p2_kavitha_presenter": "Kavitha speaks in a calm, authoritative, professional documentary-presenter "
                            "voice at a moderate pace. " + STUDIO,
    "p3_male_deep": "A male speaker with a deep, low-pitched voice delivers a professional, authoritative "
                    "documentary narration at a moderate pace with clear articulation. " + STUDIO,
    "p4_male_anchor": "A male speaker with a confident, moderate-pitched voice delivers a crisp, professional "
                      "business news presentation at a slightly fast pace. " + STUDIO,
}


def main():
    keys = sys.argv[1:] or list(VOICES)
    torch.manual_seed(7)
    model = ParlerTTSForConditionalGeneration.from_pretrained(MODEL)
    tok = AutoTokenizer.from_pretrained(MODEL)
    desc_tok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
    for key in keys:
        os.makedirs(f"{WORK}/{key}", exist_ok=True)
        d = desc_tok(VOICES[key], return_tensors="pt")
        for i, (text, *_rest) in enumerate(SCRIPT):
            out = f"{WORK}/{key}/{i}.wav"
            if os.path.exists(out):
                continue
            t0 = time.time()
            p = tok(text, return_tensors="pt")
            torch.manual_seed(7)  # same seed per sentence keeps the speaker consistent
            with torch.no_grad():
                audio = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                                       prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
            sf.write(out, audio.cpu().numpy().squeeze(), model.config.sampling_rate)
            print(f"{key} {i} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
