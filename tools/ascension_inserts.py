# -*- coding: utf-8 -*-
r"""Ascension long-video inserts: HyperFrames motion graphics + 3D map shots, anchored to the voice ledger.

    .venv\Scripts\python tools\ascension_inserts.py thiruvannamalai-part1 plan      # print where every insert lands (no render)
    .venv\Scripts\python tools\ascension_inserts.py thiruvannamalai-part1 hf         # render the HyperFrames inserts   -> <project>\inserts\H*.mp4
    .venv\Scripts\python tools\ascension_inserts.py thiruvannamalai-part1 write      # write <project>\inserts\plan.json (the renderer reads it)

Maps come from tools/map3d.py (<project>\maps\M*.mp4). An insert REPLACES the still for its window (0.35 s dissolve in/out).
Never run next to a voice job or a long render (memory)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascension_render as R
import hf_inserts as HF

SLUG = sys.argv[1]
PROJ = os.path.join(R.A, SLUG)
OUT = os.path.join(PROJ, "inserts")


def cue_at(cues, prefix, nth=0):
    hits = [c for c in cues if c["text"].startswith(prefix)]
    assert len(hits) > nth, ("no cue starts with", prefix)
    return hits[nth]


# kind "map": file = maps/<name>.mp4 ; kind "hf": built from template/params below.   a = anchor cue prefix, off = seconds after that cue starts,
# dur = seconds (or "to" = prefix of the LAST cue to cover; the window then ends at that cue's end + pad).
PLANS = {
    "thiruvannamalai-part1": [
        dict(id="M1", kind="map", a="தமிழ்நாட்டின் வடபகுதியில்", off=0.0, dur=8.0),
        dict(id="H1", kind="hf", a="மலையின் உயர்ந்த இடம்", off=0.0, dur=5.6, tpl="bignum",
             p=dict(title="அண்ணாமலை", n=814, label="மீட்டர் உயரம்", sub="ஐந்து சிகரங்கள் · வெறும் பாறைகள்", at_s=0.9, span=1.9, tag="பதிவு")),
        dict(id="M2", kind="map", a="இந்த மலை சமவெளியின் நடுவே தனியாக", off=0.0, dur=7.0),
        dict(id="H2", kind="hf", a="படைப்பவன் ஒருவர்", off=0.0, dur=5.2, tpl="chips",
             p=dict(title="யார் பெரியவர்?", groups=[[0, ["படைப்பவன் – பிரம்மா", "காப்பவன் – விஷ்ணு"]]], step=1.0, final_s=3.4, sub="நடுவே ஒரு நெருப்புத் தூண்")),
        dict(id="H3", kind="hf", a="மாலை ஆறு மணி", off=0.0, dur=5.6, tpl="bignum",
             p=dict(title="கார்த்திகை தீபம்", n=6, label="மாலை ஆறு மணி", sub="சூரியன் மறைகிறது · முழு நிலவு எழுகிறது", at_s=0.8, span=1.3, steps=6, tag="கோயில் மரபு")),
        dict(id="H4", kind="hf", a="விஜயநகர சங்கம வம்சக்", off=0.0, to="துளுவ வம்சக் காலத்தில்", tpl="bignum",
             p=dict(title="கல்வெட்டுகள்", n=55, first="48", label="கல்வெட்டுகள்", sub="விஜயநகரம் 48 → துளுவ வம்சம் 55", span=1.6, tag="வரலாற்றுப் பதிவு", _at_cue="துளுவ வம்சக் காலத்தில்")),
        dict(id="H5", kind="hf", a="இந்தப் பட்டியலை இன்னும்", off=0.0, to="ஆனால் ஒரே மலை.", tpl="timeline",
             p=dict(title="ஆட்சி மாறியது", tag="வரலாற்றுப் பதிவு", line_y=500,
                    _nodes=[("1328", "ஹொய்சாளர் தலைநகர்", "ஆயிரத்து முந்நூற்று இருபத்தெட்டில்"),
                            ("1509–1529", "கிருஷ்ணதேவராயர் ஆதரவு", "ஆயிரத்து ஐந்நூற்று ஒன்பது"),
                            ("1757", "பிரெஞ்சுக்காரர்கள்", "ஆயிரத்து எழுநூற்று ஐம்பத்தேழில்"),
                            ("1760", "ஆங்கிலேயர்கள்", "ஆயிரத்து எழுநூற்று அறுபதில்"),
                            ("1790", "திப்பு சுல்தான்", "ஆயிரத்து எழுநூற்றுத் தொண்ணூறில்")],
                    _foot=("ஆனால் ஒரே மலை. ஒரே தீ.", "ஆனால் ஒரே மலை.")), ),
        dict(id="H6", kind="hf", a="கிழக்கு ராஜகோபுரம்", off=0.0, dur=5.6, tpl="bignum",
             p=dict(title="கிழக்கு ராஜகோபுரம்", n=66, label="மீட்டர் உயரம்", sub="பதினொரு அடுக்கு", at_s=0.9, span=1.9, tag="வரலாற்றுப் பதிவு")),
        dict(id="M3", kind="map", a="நிலம், நீர், நெருப்பு", off=-1.2, dur=9.0),
        dict(id="H7", kind="hf", a="அவர்கள் ஒவ்வோர் ஆண்டும்", off=0.0, dur=6.0, tpl="bignum",
             p=dict(title="ஃபாரெஸ்ட் வே · 2008", n=18000, label="மரக்கன்றுகள் – ஆண்டுக்கு", sub="பதினைந்தாயிரம் முதல் பதினெட்டாயிரம் வரை", at_s=0.9, span=2.4, tag="இன்றைய பதிவு")),
        dict(id="H8", kind="hf", a="பதினான்கு கிலோமீட்டர்.", off=0.0, dur=5.6, tpl="bignum",
             p=dict(title="கிரிவலம்", n=14, label="கிலோமீட்டர் – செருப்பில்லாமல்", sub="ஒவ்வொரு பௌர்ணமியும்", at_s=0.7, span=1.5, tag="மரபு")),
        dict(id="M4", kind="map", a="இந்த மலையைச் சுற்றி எட்டுத் திசைகளில்", off=0.0, dur=8.0),
        dict(id="H9", kind="hf", a="ஆயிரத்து எண்ணூற்றுத் தொண்ணூற்றாறில்", off=0.0, dur=6.2, tpl="bignum",
             p=dict(title="இன்னொரு ரகசியம்", n=1896, plain=True, label="ஆண்டு", sub="பதினாறு வயதுச் சிறுவன் ஒருவன் வந்தான்", at_s=0.8, span=2.2)),
        dict(id="H10", kind="hf", a="உங்களுக்கு என்ன தோன்றுகிறது?", off=0.0, to="கமெண்டில் சொல்லுங்கள்.", tpl="ask",
             p=dict(icon="comment", size=64, _lines=[("உங்களுக்கு என்ன தோன்றுகிறது?", "உங்களுக்கு என்ன தோன்றுகிறது?"), ("ஒரு மலையையே கடவுளாக வணங்க முடியுமா?", "ஒரு மலையையே கடவுளாக")],
                    _cta=("கமெண்டில் சொல்லுங்கள்", "கமெண்டில் சொல்லுங்கள்."))),
    ],
}


def resolve(cues):
    """-> [{'id','kind','t0','t1','tpl','p'}] with absolute seconds and every _cue-anchored param turned into seconds on the clip clock."""
    out = []
    for e in PLANS[SLUG]:
        c = cue_at(cues, e["a"])
        t0 = max(0.0, c["start_s"] + e["off"])
        if "to" in e:
            last = cue_at(cues, e["to"])
            t1 = last["end_s"] + 0.6
        else:
            t1 = t0 + e["dur"]
        dur = round(t1 - t0, 2)
        p = dict(e.get("p", {}))
        if p.get("_at_cue"):
            p["at_s"] = round(cue_at(cues, p.pop("_at_cue"))["start_s"] - t0 + 0.1, 2)
            p["first_at"] = 0
        if "_nodes" in p:
            p["nodes"] = [[a, b, round(cue_at(cues, k)["start_s"] - t0 + 0.2, 2)] for a, b, k in p.pop("_nodes")]
            f = p.pop("_foot")
            p["foot"] = [f[0], round(cue_at(cues, f[1])["start_s"] - t0 + 0.2, 2)]
        if "_lines" in p:
            p["lines"] = [[txt, round(max(0.4, cue_at(cues, k)["start_s"] - t0 + 0.2), 2)] for txt, k in p.pop("_lines")]
            cta = p.pop("_cta")
            p["cta"] = [cta[0], round(cue_at(cues, cta[1])["start_s"] - t0 + 0.2, 2)]
        out.append(dict(id=e["id"], kind=e["kind"], t0=round(t0, 2), t1=round(t1, 2), dur=dur, tpl=e.get("tpl"), p=p))
    out.sort(key=lambda i: i["t0"])
    # no overlaps
    for a, b in zip(out, out[1:]):
        if a["t1"] > b["t0"] - 0.05:
            assert a["t1"] - b["t0"] < 1.0, ("insert windows overlap", a["id"], b["id"], a["t1"], b["t0"])
            a["t1"] = round(b["t0"] - 0.05, 2); a["dur"] = round(a["t1"] - a["t0"], 2)
    return out


def main():
    cmd = sys.argv[2]
    cues, _, total = R.build_ledger()
    items = resolve(cues)
    os.makedirs(OUT, exist_ok=True)
    if cmd == "plan":
        for i in items:
            print(f"{i['id']:3s} {i['kind']:3s} {i['t0'] // 60:.0f}:{i['t0'] % 60:05.2f} - {i['t1']:6.1f}s  ({i['dur']:.1f}s)  {i['tpl'] or ''}")
        print(f"{sum(i['dur'] for i in items):.0f} s of {total:.0f} s are inserts ({100 * sum(i['dur'] for i in items) / total:.0f}%)")
    elif cmd == "hf":
        only = set(sys.argv[3:])
        for i in items:
            if i["kind"] != "hf" or (only and i["id"] not in only):
                continue
            out = os.path.join(OUT, i["id"] + ".mp4")
            pdir = HF.stage(os.path.join(OUT, "_src", i["id"]), i["tpl"], i["p"], i["dur"], [0.0, i["dur"] / 2])
            ok, txt = HF.lint_dir(pdir)
            if not ok:
                print(txt[-1200:]); raise SystemExit("lint failed " + i["id"])
            HF.render_dir(pdir, out, 1)
            print("rendered", out, flush=True)
    elif cmd == "write":
        plan = []
        for i in items:
            f = os.path.join(PROJ, "maps", i["id"] + ".mp4") if i["kind"] == "map" else os.path.join(OUT, i["id"] + ".mp4")
            assert os.path.exists(f), ("missing", f)
            plan.append(dict(id=i["id"], kind=i["kind"], t0=i["t0"], t1=i["t1"], file=f))
        json.dump(plan, open(os.path.join(OUT, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
        print("wrote", os.path.join(OUT, "plan.json"), len(plan), "inserts")


if __name__ == "__main__":
    main()
