r"""கந்த சஷ்டி (Skanda Sashti) long video: builds briefs/skanda-sashti.json from output/skanda-sashti/ss_tamil_script.md
+ ss_english_subtitles.md (written by tools/ss_script.py). Photos only (the user's Flow images in flow/); number and
question cards on a few lines; a six-abodes journey bar is not used (one place story), the chapter scenes carry it.

    .venv\Scripts\python tools\ss_script.py && .venv\Scripts\python tools\ss_build.py
"""
import json
import os
import re
import subprocess

SLUG = "skanda-sashti"
USE_CLIPS = False  # photos only (user 2026-10-06)
DIR = f"output/{SLUG}/"
FLOW = DIR + "flow/"
STAND_IN = "output/Completed/sarangapani-gates/flow/sunset_gopuram.jpg"
# pictures not made yet -> the closest picture that exists (user 2026-10-06: f16, f42 missing)
SUBSTITUTE = {"ss_f16_mango_tree": "ss_f14b_battle", "ss_f42_kumarakottam": "ss_f35_nakkeerar"}
CARDS = {"இன்னொரு கேள்வி. கந்த சஷ்டி விரதம்": ("ஏன் சரியாக 6 நாள்?", 2.0),
         "இன்னும் ஒன்று. முருகனின் மந்திரமான சரவணபவ": ("ச ர வ ண ப வ", 2.2),
         "ஆயிரத்தெட்டு அண்டங்களை": ("1008 அண்டங்கள், 108 யுகங்கள்", 1.3),
         "இப்போது, கதையின் தொடக்கத்தில் சொன்ன": ("அந்த ரகசியம்…", 2.2),
         "உங்களுக்குள் நீங்கள் வெல்ல விரும்பும்": ("உங்களுக்குள் இருக்கும் சூரன் எது?", 1.3),
         "ஆறு முகங்கள். ஆறு நாட்கள். ஆறு படைவீடுகள்.": ("6 முகங்கள், 6 நாட்கள், 6 படைவீடுகள்", 1.2)}
TIMELINE = []
SCENE_STAGE = {}
TAG = {"வரலாறு": "வரலாறு", "மரபு": "மரபு", "நம்பிக்கை": "பக்தர்களின் நம்பிக்கை"}
OUTRO_CARD = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
              "எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
for _t, _ in CARDS.values():
    assert not re.search(r"[A-Za-z&·]", _t), _t


def image(name):
    if name in SUBSTITUTE and not any(os.path.exists(FLOW + name + e) for e in (".jpg", ".png")):
        name = SUBSTITUTE[name]
    for ext in (".jpg", ".png", ".jpeg", ".webp"):
        if os.path.exists(FLOW + name + ext):
            return FLOW + name + ext, True
    return STAND_IN, False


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
    ch_ta, ta = parse(DIR + "ss_tamil_script.md", "படம்")
    _, en = parse(DIR + "ss_english_subtitles.md", "image")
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
        "title": "கந்த சஷ்டி | சூரசம்ஹாரம் | Skanda Sashti Story in Tamil", "description": "",
        "music": f"music/{SLUG}_bed.wav", "music_duck": True, "voice_fx": "bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08",
        "music_credit": "Original music: tanpura drone and a Mohanam melody, made for this channel.",
        "source": "Kanda Puranam (Kachiyappa Sivachariyar); Tolkappiyam (Seyon, Kurinji); Thirumurugatrupadai (Nakkeerar); "
                  "Thiruppugazh (Arunagirinathar); temple traditions of Thiruchendur, Sikkal, Thiruparankundram and the six abodes. "
                  "Traditions and devotees' beliefs are labelled on screen.",
        "tags": ["கந்த சஷ்டி", "சூரசம்ஹாரம்", "திருச்செந்தூர்", "Skanda Sashti", "Murugan"],
        "photo_credits": ["AI-generated illustrations (Google Flow)."],
        "timeline": TIMELINE, "timeline_shots": shots,
        "thumbnail": {"image": image("ss_f17_peacock_rooster")[0], "text": "கந்த சஷ்டி"},
        "cues": cues,
    }
    json.dump(brief, open(f"briefs/{SLUG}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(len(cues), "cues,", sum(len(c["text"].split()) for c in cues), "words")
    print("Flow images used:", len(used), "| stand-ins for:", len(stand_in))


if __name__ == "__main__":
    main()
