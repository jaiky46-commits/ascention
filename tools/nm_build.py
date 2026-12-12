r"""Nathamuni / 4000 pasurams long video: builds briefs/nathamuni.json from
output/nathamuni/nathamuni_tamil_script.md and the line-for-line English subtitles (`en` -> .en.srt only).
Images: output/nathamuni/flow/, then the Sarangapani gates Flow set (gopuram, sanctum, gates, Aravamudhan).
Big number cards (the user's plan) replace the picture on a few lines; a Tamil story-timeline bar shows on
five chapter openers.

    .venv\Scripts\python tools\nm_build.py        13-min cut -> briefs/nathamuni.json
    .venv\Scripts\python tools\nm_build.py 22     22-min cut -> briefs/nathamuni-22.json (nathamuni_22_*.md)
    .\mv.cmd --config config_doc.json all briefs\nathamuni.json
"""
import json
import os
import re
import subprocess
import sys

DIR = "output/nathamuni/"
FLOWS = [DIR + "flow/", "output/Completed/sarangapani-gates/flow/"]
PF = "output/Puratasi illustrations/flow/"
SG = "output/sarangapani-gates/flow/"
FALLBACK = {}  # until the Flow images arrive, a missing scene shows the Sarangapani gopuram
STAND_IN = "output/Completed/sarangapani-gates/flow/sunset_gopuram.jpg"
# big-number cards from the user's plan: line text (start) -> card text, scale
CARDS = {"இருந்தது… சில வரிகள் மட்டுமே.": ("சில வரிகள் மட்டுமே!", 1.6),
         "அந்தப் பாடல்… \"ஆராவமுதே…\"": ("ஆராவமுதே…", 2.0),
         "அந்தக் கடைசி வரியில் என்ன இருந்தது தெரியுமா?": ("ஓராயிரத்துள் இப்பத்தும்", 1.5),
         "கவனித்தீர்களா?": ("11… 11", 3.0),
         "ஒருமுறை… பத்து முறை…": ("1… 10… 100", 2.4),
         "பிறகு வந்தது அந்தக் கடைசி எண்ணிக்கை.": ("11,999", 3.0),
         "பன்னிரண்டாயிரம்.": ("12,000", 3.0),
         "அந்த மரபில்தான்": ("4000 பாசுரங்கள்", 1.8),
         "இந்தத் தொகுப்புக்கு இன்னொரு பெயர்": ("திராவிட வேதம்", 2.0),
         "மரத்தடியில் கண்மூடி": ("செத்ததின் வயிற்றில் சிறியது பிறந்தால், எத்தைத் தின்று எங்கே கிடக்கும்?", 1.1),
         "பதினாறு ஆண்டுகள் பேசாதவர்": ("அத்தைத் தின்று அங்கே கிடக்கும்!", 1.5),
         "நம்மாழ்வார் பாடியவற்றுள் திருவாய்மொழி": ("1,102 பாசுரங்கள்", 2.0),
         "\"தேவு மற்று அறியேன்\"": ("தேவு மற்று அறியேன்", 1.8),
         "பன்னிரண்டு ஆழ்வார்கள். நூற்றெட்டு": ("12 ஆழ்வார்கள்… 108 திவ்ய தேசங்கள்", 1.3),
         "அதனால்தான், சில நேரங்களில்": ("ஒரு பாடலில் தொடங்கிய தேடல்… 4000 பாசுரங்களில் முடிந்தது.", 1.1)}
# scene -> lit timeline stage (bar shows on that scene's first line), per cut
STAGES = {"": {4: 1, 9: 0, 13: 2, 16: 3, 19: 4}, "22": {4: 1, 12: 0, 16: 2, 19: 3, 24: 4}}
CUT = sys.argv[1] if len(sys.argv) > 1 else ""
SCENE_STAGE = STAGES[CUT]
PREFIX = "nathamuni_22_" if CUT == "22" else "nathamuni_"
SLUG = "nathamuni-22" if CUT == "22" else "nathamuni"  # scene -> lit timeline stage (bar shows on that scene's first line)
TIMELINE = ["ஆழ்வார் காலம்", "நாதமுனிகள்", "பாசுர மீட்பு", "கோயில் பாராயணம்", "இன்று"]
TAG = {"கூற்று": "அவருடைய சொந்தக் கணக்கு", "புராணம்": "புராணம்", "மரபு": "கோயில் மரபு", "வரலாறு": "வரலாறு", "உண்மைச் சோதனை": "உண்மைச் சோதனை"}
OUTRO_CARD = ("இப்படிப்பட்ட கோயில் வரலாறுகள், சுவாரஸ்யமான தகவல்கள் மற்றும் உண்மைகளை அறிய… "
              "எங்கள் சேனலை சப்ஸ்கிரைப் செய்யுங்கள்! ஒவ்வொரு கோயிலும் ஒரு கதை.")
NUM_TA = ["", "ஒன்று", "இரண்டு", "மூன்று", "நான்கு", "ஐந்து", "ஆறு", "ஏழு", "எட்டு"]


def image(scene):
    for d in FLOWS:
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            if os.path.exists(d + scene + ext):
                return d + scene + ext, True
    return FALLBACK.get(scene, STAND_IN), False


def parse(path, tag):
    chapters, lines = [], []
    for ln in open(path, encoding="utf-8").read().splitlines():
        if ln.startswith("## "):
            chapters.append((len(lines), ln[3:].strip()))
            continue
        m = re.match(r"\[" + tag + r": ([a-z_]+)\] (.+)$", ln)
        if m:
            text, label = m.group(2).strip(), None
            lm = re.search(r"\s*\[([^\]]+)\]\s*$", text)
            if lm:
                text, label = text[:lm.start()].strip(), lm.group(1)
            lines.append((m.group(1), text, label))
    return chapters, lines


def build():
    ch_ta, ta = parse(DIR + PREFIX + "tamil_script.md", "படம்")
    ch_en, en = parse(DIR + PREFIX + "english_subtitles.md", "image")
    assert len(ta) == len(en), (len(ta), len(en))
    assert [s for s, _, _ in ta] == [s for s, _, _ in en], "scene lists differ"
    starts_ta, starts_en = dict(ch_ta), dict(ch_en)
    cues, used, stand_in, shots = [], set(), set(), []
    for i, ((scene, t_ta, label), (_, t_en, _)) in enumerate(zip(ta, en)):
        scene_no = None
        if i in starts_ta:
            m = re.match(r"SCENE (\d+)", starts_ta[i])
            scene_no = int(m.group(1)) if m else None
        img, ok = image(scene)
        (used if ok else stand_in).add(scene)
        c = {"id": f"l{i:02d}", "text": t_ta, "en": t_en, "pause_after": 0.25}
        if scene_no in SCENE_STAGE:
            c["tl"] = SCENE_STAGE[scene_no]
            shots.append(c["id"])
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
    animate(cues, [scene for scene, _, _ in ta])
    return cues, used, stand_in, shots


def last_frame(clip):
    """The clip's final frame as a still, for the lines that stay on that picture after the clip has played."""
    png = clip[:-4] + "_last.png"
    if not os.path.exists(png) or os.path.getmtime(png) < os.path.getmtime(clip):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.2", "-i", clip, "-update", "1", "-q:v", "1", png],
                       check=True)
    return png


CLIP_OVER_CARD = {"nm_leaves_multiply"}


def animate(cues, scenes):
    """The user's mix (2026-10-04, "few animated videos and few photos"): a picture with a Flow clip in
    output/nathamuni/anim/ plays it the first time it appears; the rest of that run of lines continues on the
    clip's last frame; later appearances, and every picture without a clip, stay a slow-zoom photo."""
    played, prev, run_clip = set(), None, None
    for c, scene in zip(cues, scenes):
        if scene != prev:
            run_clip = None
        clip = DIR + "anim/" + scene + "_anim.mp4"
        # a picture shown only on number cards (the leaves rising into "4000") plays its clip in place of
        # its first card -- the caption carries the line there instead
        if os.path.exists(clip) and c["visual"]["kind"] == "quote" and scene in CLIP_OVER_CARD and scene not in played:
            c.pop("quote")
            c["visual"] = {"kind": "bg", "src": c["visual"]["bg"], "darken": 0.0}
        if os.path.exists(clip) and c["visual"]["kind"] == "bg":
            if run_clip == scene:
                c["visual"] = {"kind": "bg", "src": last_frame(clip), "darken": 0.0}
            elif scene not in played:
                c["visual"] = {"kind": "anim", "src": clip}
                played.add(scene)
                run_clip = scene
        prev = scene


def main():
    cues, used, stand_in, shots = build()
    brief = {
        "slug": SLUG, "voice": "ta-IN-PallaviNeural", "rate": "-6%", "pitch": "+0Hz", "title": "நாதமுனிகள் எப்படி தொலைந்த 4000 பாசுரங்களை மீட்டார்?", "description": "",
        # the approved narration sound: Pallavi + the tanpura/Mohanam bed ducked under her (tools/music_bed.py)
        "music": f"music/{SLUG}_bed.wav", "music_duck": True, "voice_fx": "bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08",
        "music_credit": "Original music: tanpura drone and a Mohanam melody, made for this channel.",
        "source": "Sri Vaishnava tradition (Guruparampara): Nathamuni hears the Aravamudhe decad (Thiruvaimozhi 5.8) at Sarangapani, "
                  "Kumbakonam; Alwarthirunagari (Thirukkurugur); Parankusa Dasar; Madhurakavi Alvar's Kanninun Siruthambu (11 verses) "
                  "recited 12,000 times; the Naalayira Divya Prabandham. The vision and recovery are presented as tradition.",
        "tags": ["நாதமுனிகள்", "நாலாயிர திவ்யப் பிரபந்தம்", "Nathamuni", "Divya Prabandham", "Sarangapani"],
        "photo_credits": ["AI-generated images (Google Flow)."],
        "timeline": TIMELINE, "timeline_shots": shots,
        "thumbnail": {"image": image("nm_golden_revelation")[0], "text": "நாதமுனிகள்", "bias_x": 0.5, "bias_y": 0.35,
                      "zones": {"top": "தொலைந்த 4000 பாசுரங்கள் மீண்டது எப்படி?", "center": "நாதமுனிகள்",
                                "bottom": "11 பாடல்கள்… 12,000 முறை… பிறகு?"}},
        "cues": cues,
    }
    json.dump(brief, open(f"briefs/{SLUG}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(len(cues), "cues,", sum(len(c["text"].split()) for c in cues), "words")
    print("Flow images used:", len(used), "| stand-ins for:", sorted(stand_in))


if __name__ == "__main__":
    main()
