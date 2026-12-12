r"""கைவிடப்பட்ட 5 சிவன் கோயில்கள் (Chola temples) long video: builds briefs/chola-5-temples.json from
output/chola-5-temples/chola5_tamil_script.md + chola5_english_subtitles.md (both written by tools/c5_script.py).
Pictures: the user's Flow images in output/chola-5-temples/flow/ (F1-F26 as c5_fNN_*); a few Flow clips in anim/
play the first time their picture appears (same photo + clip mix as Nathamuni). Until a picture exists, a stand-in
shows. A five-temple journey bar lights the temple each chapter is at; number/question cards replace the picture
on a few lines; c5_split is composed from F1 (Thanjavur) and F24 (the Udayalur lingam).

    .venv\Scripts\python tools\c5_script.py && .venv\Scripts\python tools\c5_build.py
    .\mv.cmd --config config_doc.json all briefs\chola-5-temples.json
"""
import json
import os
import re
import subprocess

SLUG = "chola-5-temples"
USE_CLIPS = False  # user 2026-10-06: "Cancel the animation part ... Use only the photos to make the video."
DIR = f"output/{SLUG}/"
FLOW = DIR + "flow/"
STAND_IN = "output/Completed/sarangapani-gates/flow/sunset_gopuram.jpg"
# line text (start) -> card text, scale. The Tamil card font has no Latin letters, "&" or "·".
CARDS = {"ஏறக்குறைய கி.பி. 850": ("கி.பி. 850", 2.6),
         "கி.பி. 862-இல்": ("கி.பி. 862: கட்டியது யார்?", 1.5),
         "அரிஞ்சய சோழரின் மகன் சுந்தர சோழர்.": ("பராந்தக சோழர் – அரிஞ்சய சோழர் – சுந்தர சோழர் – ராஜராஜ சோழர்", 0.95),
         "இங்கே நூற்றெட்டுக் கோயில்கள்": ("108 கோயில்கள்?", 2.4),
         "எந்தக் கருவறை யாருக்கானது?": ("எது யாருடையது?", 2.2),
         "சுமார் இருநூற்றைம்பது ஆண்டுகள்": ("250 ஆண்டுகள்", 2.6),
         "இன்று அவை எங்கே?": ("இன்று அவை எங்கே?", 2.2),
         "தன் தாத்தாவுக்கு நினைவுக் கோயில்": ("அவருக்கு நினைவுக் கோயில் எங்கே?", 1.3),
         "இந்த இடத்தைச் சுற்றி, நிலத்தடி": ("மண்ணுக்கு அடியில் என்ன?", 1.8)}
TIMELINE = ["நார்த்தாமலை", "கீழையூர்", "கொடும்பாளூர்", "கங்கைகொண்ட சோழபுரம்", "உடையாளூர்"]
SCENE_STAGE = {3: 0, 4: 1, 5: 2, 6: 3, 7: 4}  # temple chapters -> lit stop on the journey bar
TAG = {"வரலாறு": "வரலாறு", "மரபு": "மரபு", "நம்பிக்கை": "ஊர் மக்கள் நம்பிக்கை"}
OUTRO_CARD = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
              "எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
for _t, _ in CARDS.values():
    assert not re.search(r"[A-Za-z&·]", _t), _t


def image(name):
    if name == "c5_split":
        return split_image()
    for ext in (".jpg", ".png", ".jpeg", ".webp"):
        if os.path.exists(FLOW + name + ext):
            return FLOW + name + ext, True
    return STAND_IN, False


def split_image():
    """F1 (the Thanjavur vimana) and F24 (the buried lingam) side by side, for "look at these two together"."""
    a, ok_a = image("c5_f01_thanjavur")
    b, ok_b = image("c5_f24_lingam_closeup")
    if not (ok_a and ok_b):
        return STAND_IN, False
    out = FLOW + "c5_split.jpg"
    if not os.path.exists(out) or os.path.getmtime(out) < max(os.path.getmtime(a), os.path.getmtime(b)):
        from PIL import Image, ImageDraw
        W, H = 2560, 1440
        canvas = Image.new("RGB", (W, H), "black")
        for i, src in enumerate((a, b)):
            im = Image.open(src).convert("RGB")
            s = max((W // 2) / im.width, H / im.height)
            im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            x = (im.width - W // 2) // 2
            y = (im.height - H) // 2
            canvas.paste(im.crop((x, y, x + W // 2, y + H)), (i * W // 2, 0))
        ImageDraw.Draw(canvas).rectangle([W // 2 - 3, 0, W // 2 + 3, H], fill=(255, 205, 40))
        canvas.save(out, quality=95)
    return out, True


def parse(path, tag):
    chapters, lines = [], []
    for ln in open(path, encoding="utf-8").read().splitlines():
        if ln.startswith("## "):
            chapters.append((len(lines), ln[3:].strip()))
            continue
        m = re.match(r"\[" + tag + r": ([a-z0-9_]+)\] (.+)$", ln)
        if m:
            text, label = m.group(2).strip(), None
            lm = re.search(r"\s*\[([^\]]+)\]\s*$", text)
            if lm:
                text, label = text[:lm.start()].strip(), lm.group(1)
            lines.append((m.group(1), text, label))
    return chapters, lines


def last_frame(clip):
    png = clip[:-4] + "_last.png"
    if not os.path.exists(png) or os.path.getmtime(png) < os.path.getmtime(clip):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.2", "-i", clip, "-update", "1", "-q:v", "1", png],
                       check=True)
    return png


def animate(cues, scenes):
    """Photo + clip mix: a picture with a clip in anim/ plays it the first time it appears; the rest of that run
    continues on the clip's last frame; later appearances and pictures without a clip stay slow-zoom photos."""
    played, prev, run_clip = set(), None, None
    for c, scene in zip(cues, scenes):
        if scene != prev:
            run_clip = None
        clip = DIR + "anim/" + scene + "_anim.mp4"
        if os.path.exists(clip) and c["visual"]["kind"] == "bg":
            if run_clip == scene:
                c["visual"] = {"kind": "bg", "src": last_frame(clip), "darken": 0.0}
            elif scene not in played:
                c["visual"] = {"kind": "anim", "src": clip}
                played.add(scene)
                run_clip = scene
        prev = scene


def build():
    ch_ta, ta = parse(DIR + "chola5_tamil_script.md", "படம்")
    _, en = parse(DIR + "chola5_english_subtitles.md", "image")
    assert len(ta) == len(en) and [s for s, _, _ in ta] == [s for s, _, _ in en], "Tamil and English scripts differ"
    starts = dict(ch_ta)
    cues, used, stand_in, shots = [], set(), set(), []
    for i, ((scene, t_ta, label), (_, t_en, _)) in enumerate(zip(ta, en)):
        img, ok = image(scene)
        (used if ok else stand_in).add(scene)
        c = {"id": f"l{i:02d}", "text": t_ta, "en": t_en, "pause_after": 0.25}
        m = re.match(r"SCENE (\d+)", starts.get(i, ""))
        if m and int(m.group(1)) in SCENE_STAGE:
            c["tl"] = SCENE_STAGE[int(m.group(1))]
            shots.append(c["id"])
            c["pause_after"] = 0.6  # a breath before each new temple
        if i == len(ta) - 1:
            c.update({"quote": {"text": OUTRO_CARD}, "pause_after": 2.5,
                      "visual": {"kind": "quote", "bg": img, "motion": "still", "scale": 0.95, "label": "SUBSCRIBE"}})
        else:
            card = next((v for k, v in CARDS.items() if t_ta.startswith(k)), None)
            if card:
                c["quote"] = {"text": card[0]}
                c["visual"] = {"kind": "quote", "bg": img, "motion": "still", "scale": card[1]}
            else:
                c["visual"] = {"kind": "bg", "src": img, "darken": 0.0}
            if label:
                c["tag"] = TAG[label]
        cues.append(c)
    # each temple ends on a cliffhanger: hold a beat before the next chapter
    for i in range(len(cues) - 1):
        if i + 1 in starts:
            cues[i]["pause_after"] = max(cues[i]["pause_after"], 1.0)
    if USE_CLIPS:
        animate(cues, [scene for scene, _, _ in ta])
    return cues, used, stand_in, shots


def main():
    cues, used, stand_in, shots = build()
    brief = {
        "slug": SLUG, "voice": "ta-IN-PallaviNeural", "rate": "-6%", "pitch": "+0Hz",
        "title": "தமிழ்நாட்டின் கைவிடப்பட்ட 5 சிவன் கோயில்கள் | Chola Temple Documentary Tamil", "description": "",
        "music": f"music/{SLUG}_bed.wav", "music_duck": True, "voice_fx": "bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08",
        "music_credit": "Original music: tanpura drone and a Mohanam melody, made for this channel.",
        "source": "Narthamalai 862 CE inscription (Sattan Paliyili, Mutharaiyar); Keezhaiyur twin temples (Paluvettaraiyar), "
                  "Anbil plates (Parantaka I's marriage); Kodumbalur Moovar Koil inscription (Bhuti Vikramakesari); "
                  "Gangaikonda Cholapuram and Maligaimedu (Tamil Nadu Archaeology); Melpadi Arinjigai Isvaram; "
                  "Panchavan Madeviswaram (TN Archaeology publication); Udayalur: local belief, no direct evidence of the burial so far. "
                  "Local beliefs and traditions are labelled on screen.",
        "tags": ["கைவிடப்பட்ட கோயில்கள்", "சோழர்", "ராஜராஜ சோழன்", "Chola temples", "Lord Shiva"],
        "photo_credits": ["AI-generated illustrations (Google Flow); they may differ from the actual temples."],
        "timeline": TIMELINE, "timeline_shots": shots,
        "thumbnail": {"image": image("c5_f02_field_lingam")[0], "text": "கைவிடப்பட்ட 5 கோயில்கள்", "bias_x": 0.5, "bias_y": 0.4,
                      "zones": {"top": "ராஜராஜ சோழர் எங்கே உறங்குகிறார்?", "center": "கைவிடப்பட்ட 5 கோயில்கள்",
                                "bottom": "சோழர்களின் மறந்த ரகசியங்கள்"}},
        "cues": cues,
    }
    json.dump(brief, open(f"briefs/{SLUG}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(len(cues), "cues,", sum(len(c["text"].split()) for c in cues), "words")
    print("Flow images used:", len(used), "| stand-ins for:", len(stand_in))


if __name__ == "__main__":
    main()
