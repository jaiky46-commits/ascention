r"""பகவத் கீதை தொடர் Episode 1 (அர்ஜுன விஷாத யோகம்): builds briefs/gita-01.json from output/gita-01/gita01_tamil_script.md
+ gita01_english_subtitles.md (written by tools/gita1_script.py). Photos only (the user's Flow images in flow/); number and
question cards on a few lines; a six-abodes journey bar is not used (one place story), the chapter scenes carry it.

    .venv\Scripts\python tools\gita1_script.py && .venv\Scripts\python tools\gita1_build.py
"""
import json
import os
import re
import subprocess

SLUG = "gita-01"
USE_CLIPS = False  # photos only (user 2026-10-06)
DIR = f"output/{SLUG}/"
FLOW = DIR + "flow/"
STAND_IN = "output/Completed/sarangapani-gates/flow/sunset_gopuram.jpg"
CARDS = {"ஆனால் ஒரு விஷயம் உங்களுக்குத் தெரியுமா? அதன் முதல்": ("47 ஸ்லோகங்கள்… ஒரே ஒரு வரி!", 1.4),
         "\"தர்மக்ஷேத்திரே குருக்ஷேத்திரே": ("தர்மக்ஷேத்திரே குருக்ஷேத்திரே…", 1.3),
         "இங்கே ஒரு கேள்வி. பதினொரு அக்ஷௌஹிணி": ("11 அக்ஷௌஹிணி… 7 அக்ஷௌஹிணி", 1.3),
         "\"பார்த்த பஷ்யைதான்": ("பார்த்தா, இங்கே கூடியிருக்கும் குருக்களைப் பார்.", 1.1),
         "இன்னொரு ஆச்சரியம். மகாபாரதத்துக்குப் பதினெட்டுப்": ("18 பர்வங்கள், 18 நாட்கள், 18 படைகள், 18 அத்தியாயங்கள்", 1.0),
         "இன்னொரு சுவாரஸ்யமான கணக்கு.": ("700 ஸ்லோகங்கள்: கிருஷ்ணர் 574, அர்ஜுனன் 84, சஞ்சயன் 41, திருதராஷ்டிரர் 1", 1.0)}
TIMELINE = []
SCENE_STAGE = {}
TAG = {"வரலாறு": "வரலாறு", "மரபு": "மரபு", "நம்பிக்கை": "பக்தர்களின் நம்பிக்கை"}
OUTRO_CARD = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
              "எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
for _t, _ in CARDS.values():
    assert not re.search(r"[A-Za-z&·]", _t), _t


def image(name):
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
    ch_ta, ta = parse(DIR + "gita01_tamil_script.md", "படம்")
    _, en = parse(DIR + "gita01_english_subtitles.md", "image")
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
        "title": "கிருஷ்ணர் பேசியது ஒரே ஒரு வரி! பகவத் கீதை அத்தியாயம் 1 | அர்ஜுன விஷாத யோகம் | Bhagavad Gita in Tamil", "description": "",
        "music": f"music/{SLUG}_bed.wav", "music_duck": True, "voice_fx": "bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08",
        "music_credit": "Original music: tanpura drone and a Mohanam melody, made for this channel.",
        "source": "Bhagavad Gita, Chapter 1 (Arjuna Vishada Yoga), 47 verses, within the Mahabharata (Bhishma Parva). "
                  "Interpretations are attributed to commentators.",
        "tags": ["பகவத் கீதை", "அர்ஜுன விஷாத யோகம்", "Bhagavad Gita", "Krishna", "Arjuna"],
        "photo_credits": ["AI-generated illustrations (Google Flow)."],
        "timeline": TIMELINE, "timeline_shots": shots,
        "thumbnail": {"image": image("g17_arjuna_slumped")[0], "text": "ஒரே ஒரு வரி!"},
        "cues": cues,
    }
    json.dump(brief, open(f"briefs/{SLUG}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(len(cues), "cues,", sum(len(c["text"].split()) for c in cues), "words")
    print("Flow images used:", len(used), "| stand-ins for:", len(stand_in))


if __name__ == "__main__":
    main()
