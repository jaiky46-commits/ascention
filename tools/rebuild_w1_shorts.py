"""Recovery (2026-10-17): tools/w1_shorts.py was truncated to 0 bytes by a failed patch. This rebuilds it from the compiled copy
tools/__pycache__/w1_shorts.cpython-312.pyc (all 25 SHORTS entries, incl. the two Kanchi Shorts) plus the builder functions
(bg, anim, card, fit_scale, write, upload, main). The new file is written to a temp name and only swapped in after it parses."""
import ast
import importlib.machinery
import importlib.util
import os
import pprint
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PYC = os.path.join(HERE, "__pycache__", "w1_shorts.cpython-312.pyc")
OUT = os.path.join(HERE, "w1_shorts.py")

loader = importlib.machinery.SourcelessFileLoader("w1_shorts_pyc", PYC)
spec = importlib.util.spec_from_loader("w1_shorts_pyc", loader)
m = importlib.util.module_from_spec(spec)
loader.exec_module(m)

CONSTS = ["CD", "TP", "SG", "NM", "NMA", "C5", "AY", "AY2", "NY", "SR", "SS", "BELIEF", "PRIEST", "TRAD", "AITH", "PUR", "HIST",
          "OUTRO", "OUTRO_CARD", "OUTRO_EN", "OUTRO_TEXT", "FIVE", "FIVE_EN", "K", "CTA_KA", "CTA_KA_EN", "KA_TAGS_BASE"]
const_src = "\n".join(f"{n} = {getattr(m, n)!r}" for n in CONSTS if hasattr(m, n))
data_src = "SHORTS = " + pprint.pformat(m.SHORTS, width=150, sort_dicts=False)

HEAD = '''"""Shorts builder: every teaser / Short is one entry in SHORTS (voice, title, cover, description, tags, cues with `en`).
Cues carry `en` for the .en.srt (English subtitles only, per the channel default). Every Short ends with the channel outro.
(Rebuilt 2026-10-17 from the compiled copy after the file was truncated; the SHORTS data below is the exact data of that copy.)

    .venv\\\\Scripts\\\\python tools\\\\w1_shorts.py [slug ...]   (writes briefs/<slug>.json)
    .\\\\mv.cmd all briefs\\\\<slug>.json                  (config comes from the brief, see pipeline/config_select.py)
    tools\\\\make_en_srt.py <slug>
    .venv\\\\Scripts\\\\python tools\\\\w1_shorts.py upload   (youtube_upload.txt)
"""
import json
import os
import re
import subprocess
import sys

'''

FUNCS = '''

def bg(src, tag=None):
    d = {"visual": {"kind": "bg", "src": src, "darken": 0.04, "fill": True}}
    if tag:
        d["tag"] = tag
    return d


def anim(clip, tag=None, bias_x=0.5):
    """A Google Flow clip, then a slow zoom on its last frame (pipeline/visuals.render_anim)."""
    d = {"visual": {"kind": "anim", "src": clip, "bias_x": bias_x}}
    if tag:
        d["tag"] = tag
    return d


def card(text, src, scale=1.4, label=None):
    assert not re.search(r"[A-Za-z&·]", text), text  # the Tamil card font has no Latin, "&" or "·"
    v = {"kind": "quote", "bg": src, "motion": "still", "scale": scale}
    if label:
        v["label"] = label
    return {"visual": v, "quote": {"text": text}}


def fit_scale(text, scale, label, cfg, tmp):
    """Shrink a card until its text keeps >= 60 px from both edges of the vertical frame (a long Tamil
    word can't wrap, so at a big scale it ran off the sides). Needs fribidi on PATH, as mv.cmd sets."""
    import numpy as np
    from PIL import Image
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from pipeline import visuals
    W = cfg["video"]["width"]
    while scale > 0.6:
        visuals.make_quote_canvas(text, tmp, cfg, None, label, "quote", scale)
        im = np.asarray(Image.open(tmp).convert("L"))
        x0 = (im.shape[1] - W) // 2
        cols = np.where((im > 200).sum(0) > 2)[0]
        if min(cols.min() - x0, x0 + W - cols.max()) >= 60:
            return round(scale, 2)
        scale -= 0.1
    return round(scale, 2)


def write(only=None):
    cfg = json.load(open("config_shorts.json", encoding="utf-8"))
    tmp = os.path.join("work", "_card_fit.png")
    for slug, sh in SHORTS.items():
        if only and slug not in only:
            continue
        cues = []
        for i, (text, en, d) in enumerate(sh["cues"]):
            assert os.path.exists(d["visual"].get("src") or d["visual"]["bg"]), (slug, i)
            c = {"id": f"s{i:02d}", "text": text, "en": en, **json.loads(json.dumps(d)), "pause_after": 0.1}
            v = c["visual"]
            if v["kind"] == "quote":
                fitted = fit_scale(c["quote"]["text"], v["scale"], v.get("label"), cfg, tmp)
                if fitted != v["scale"]:
                    print(f"  {slug} {c['id']}: card scale {v['scale']} -> {fitted}")
                v["scale"] = fitted
            cues.append(c)
        cues[-1]["pause_after"] = 1.5
        img, ttext, tkick = sh["thumb"]
        b = {"slug": slug, "title": sh["title"], "description": sh["desc"], "format": "short", "music": "none",
             "music_credit": "No music bed (voice only).", "source": sh["source"], "tags": sh["tags"],
             "photo_credits": sh.get("photo_credits", ["AI-generated images (Google Flow)."]),
             "thumbnail": {"image": img, "text": ttext, "kicker": tkick, "bias_x": sh.get("thumb_bias_x", 0.5), "bias_y": 0.35}, "cues": cues}
        if sh.get("voice"):
            b["voice"], b["rate"], b["pitch"] = sh["voice"]
        if sh.get("music_bed"):  # the approved narration sound: the tanpura/Mohanam bed ducked under the voice
            b.update({"music": f"music/{slug}_bed.wav", "music_duck": True, "voice_fx": "bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08",
                      "music_credit": "Original music: tanpura drone and a Mohanam melody, made for this channel."})
        if sh.get("zones"):  # three-zone cover (channel standard since 2026-10-04)
            b["thumbnail"]["zones"] = sh["zones"]
        json.dump(b, open(f"briefs/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(slug, len(cues), "cues")


def upload():
    for slug, sh in SHORTS.items():
        mp4 = f"output/{slug}/{slug}.mp4"
        if not os.path.exists(mp4):
            continue
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                                 capture_output=True, text=True).stdout)
        tags = ", ".join(sh["tags"])
        assert len(sh["title"]) <= 100 and len(tags) <= 500
        txt = f"""TITLE ({len(sh['title'])} chars):
{sh['title']}

DESCRIPTION:
{sh['desc']}

{OUTRO_TEXT}

ℹ️ AI குரல்; {sh.get('images_note', 'AI-generated images (Google Flow).')} Legends and traditions are labelled on screen, not presented as fact.{sh.get('credits_block', '')}

{sh['hashtags']}

TAGS ({len(tags)} chars):
{tags}

PINNED COMMENT (post it yourself, then Pin):
{sh['pin']}

LINK IT: YouTube Studio -> Content -> Shorts -> this Short -> Details -> "Related video" -> {sh['related']} -> Save.

UPLOAD SETTINGS:
- Video: {slug}.mp4 (vertical, {d:.0f}s) | Cover: {slug}.thumb.jpg
- Subtitles: {slug}.ta.srt (Tamil) and {slug}.en.srt (English)
- Language: Tamil | Audience: Not made for kids | Altered or synthetic content: YES (AI voice + AI art)
"""
        open(f"output/{slug}/youtube_upload.txt", "w", encoding="utf-8").write(txt)
        if os.path.exists(f"output/{slug}/youtube.txt"):
            os.remove(f"output/{slug}/youtube.txt")
        print(slug, f"{d:.0f}s")


if __name__ == "__main__":
    if sys.argv[1:2] == ["upload"]:
        upload()
    else:
        write(sys.argv[1:] or None)
'''

src = HEAD + const_src + "\n\n\n" + data_src + "\n" + FUNCS
ast.parse(src)                                   # must parse before anything is replaced
tmp = OUT + ".new"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(src)
os.replace(tmp, OUT)
print("rebuilt", OUT, len(src), "chars,", len(m.SHORTS), "Shorts")
