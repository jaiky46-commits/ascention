"""Ascension Viral-200k-plan inserts: V2 Arupadai (12) and V1 Meenakshi (10), built one at a time.
    python tools/ascension_hf.py list
    python tools/ascension_hf.py write  [name ...]    # HTML projects into OUT/_src/<name>
    python tools/ascension_hf.py snap   [name ...]    # PNG stills (mid + late) into OUT/_stills/<name>
    python tools/ascension_hf.py render [name ...]    # mp4 into V2_hf / V1_hf, one at a time, skips finished files
Cue length comes from the cue maps (V2_CUE_MAP.md / V1_CUE_MAP.md = measured line seconds). The voice is not recorded yet, so sentence
starts inside a cue are estimated from character share of the cue's measured duration (exact at the cue edges, about +-0.4 s inside):
re-time against the real TTS offsets if the voice is re-recorded."""
import os, re, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hf_inserts as H

PLAN = "D:/Claude Project/Ascension/Viral_200k_Plan"
OUT = {"v2": f"{PLAN}/V2_hf", "v1": f"{PLAN}/V1_hf"}
NARR = {"v2": f"{PLAN}/V2_arupadai_NARRATION.md", "v1": f"{PLAN}/V1_meenakshi_NARRATION.md"}
_cache = {}


def spoken(ver):
    if ver not in _cache:
        _cache[ver] = [l.strip() for l in open(NARR[ver], encoding="utf-8") if l.strip() and not l.startswith("#") and not l.startswith(">")]
    return _cache[ver]


def timing(ver, lines, dur):
    """-> (sentences, S): sentence texts of the cue's spoken lines and their estimated start offsets (s) on the cue clock."""
    sents, pauseafter = [], []
    for ln in lines:
        parts = [s for s in re.split(r"(?<=[.?!])\s+", spoken(ver)[ln - 1]) if s]
        sents += parts
        pauseafter += [0] * (len(parts) - 1) + [4]
    w = [len(s) + pa for s, pa in zip(sents, pauseafter)]
    tot = sum(w) - pauseafter[-1]
    S, acc = [], 0
    for s, x in zip(sents, w):
        S.append(round(dur * acc / tot, 2))
        acc += x
    return sents, S


def lin(a, b, n):
    return [round(a + (b - a) * i / max(1, n - 1), 2) for i in range(n)]


NAMES6 = ["திருப்பரங்குன்றம்", "திருச்செந்தூர்", "பழனி", "சுவாமிமலை", "திருத்தணி", "பழமுதிர்சோலை"]
PINS6 = [dict(k="tpk", n=1, name=NAMES6[0], lat=9.88, lon=78.07, side="l", dy=34),
         dict(k="tcr", n=2, name=NAMES6[1], lat=8.49, lon=78.12, side="r"),
         dict(k="pal", n=3, name=NAMES6[2], lat=10.45, lon=77.52, side="l", dy=-24),
         dict(k="swm", n=4, name=NAMES6[3], lat=10.96, lon=79.33, side="r"),
         dict(k="thn", n=5, name=NAMES6[4], lat=13.18, lon=79.61, side="l"),
         dict(k="pmc", n=6, name=NAMES6[5], lat=10.12, lon=78.25, side="r", dy=-30, px=16, py=-10)]


def build():
    """[(version, name, template, params, dur)] in build order: Arupadai first, then Meenakshi."""
    I = []

    # ---------------------------------------------------------------- V2 Arupadai
    d = 4.7; _, S = timing("v2", [8], d)
    pins = [dict(q, at=round(0.45 + i * 0.58, 2)) for i, q in enumerate(PINS6)]
    I.append(("v2", "v2_c008_hf_six_abodes_map", "asc_amap", dict(title="ஆறுபடை வீடுகள்", pins=pins, pulse_at=3.95, x0=760), d))

    d = 9.7; _, S = timing("v2", [11], d)
    keys = [("garland", "திருமணம்"), ("staff", "துறவு"), ("book", "பாடம்"), ("olive", "அமைதி"), ("fruit", "விளையாட்டு")]
    I.append(("v2", "v2_c011_hf_five_icons", "asc_icons5", dict(title="மற்ற ஐந்து வீடுகளில்?",
              items=[(k, w, round(S[i + 1] + 0.15, 2)) for i, (k, w) in enumerate(keys)]), d))

    d = 8.8; _, S = timing("v2", [25], d)
    I.append(("v2", "v2_c024_hf_six_letters", "asc_letters6", dict(title="ஆறு… ஆறு… ஆறு…",
              chips=[("ஆறு பொறிகள்", S[0] + .1), ("ஆறு தாய்மார்", S[1] + .1), ("ஆறு முகங்கள்", S[2] + .1)],
              letters=["ச", "ர", "வ", "ண", "ப", "வ"], letters_at=round(S[3] + .1, 2), step=.3,
              days_at=round(S[4] + .2, 2), days_step=round((d - S[4] - .8) / 6, 2), day_word="நாள்"), d))

    d = 5.8; _, S = timing("v2", [30], d)
    I.append(("v2", "v2_c029_hf_order_vs_story", "asc_crossing", dict(title="பட்டியலின் வரிசை, கதையின் வரிசையா?",
              left_head="பட்டியல்", right_head="கதையில்", left=NAMES6,
              right=[(NAMES6[1], "போர்"), (NAMES6[0], "போருக்குப் பிறகு திருமணம்"), None, None, None, None], cross=[(0, 1), (1, 0)],
              left_at=0.3, right_at=round(S[1] + .1, 2), cross_at=round(S[1] + 1.0, 2)), d))

    d = 5.9; _, S = timing("v2", [57], d)
    I.append(("v2", "v2_c053_hf_two_names_card", "asc_twocards", dict(
              a=("பழனி", "இன்றைய பெயர்", round(S[2] - 1.3, 2)), b=("திருவாவினன்குடி", "பழைய பாடலில்", round(S[2] - .1, 2)),
              icon_label="மலை அடிவாரக் கோயில்\n(கருதப்படுகிறது)", icon_at=round(min(S[2] + .4, d - 1.1), 2), size_a=120, size_b=82), d))

    d = 11.8; _, S = timing("v2", [78], d)
    I.append(("v2", "v2_c067_hf_name_pairs", "asc_pairs", dict(title="இன்றைய பெயர் ஒன்று, பாடலில் பெயர் வேறு",
              head_l="இன்றைய பெயர்", head_r="பாடலில் உள்ள பெயர் (கருதப்படுவது)",
              rows=[("திருச்செந்தூர்", "திருச்சீரலைவாய்"), ("பழனி", "திருவாவினன்குடி"), ("சுவாமிமலை", "திருவேரகம்")],
              left_at=[round(S[2] + .15 + i * .75, 2) for i in range(3)], right_at=[round(S[4] + .05 + i * .45, 2) for i in range(3)],
              q_row=("திருத்தணி", round(min(S[4] + 1.5, d - 1.7), 2))), d))

    d = 5.6; _, S = timing("v2", [90], d)
    I.append(("v2", "v2_c071_hf_counter_365", "asc_stairs365", dict(n=365, t0=0.35, t1=round(S[1] - .15, 2), unit="படிகள்",
              tag="ஆண்டின் ஒவ்வொரு நாளுக்கும், ஒரு படி", tag_at=round(S[1] + .2, 2)), d))

    d = 9.7; _, S = timing("v2", [134, 135], d)
    cards = [("1", "வரிசை, கதையின் வரிசை அல்ல"), ("2", "படை என்ற சொல் ஒரே இடத்துக்குத்தான்"), ("3", "மூலம்: ஒரு பழைய பாடல்"),
             ("4", "இன்றைய பெயர் ஒன்று, பாடலில் வேறு"), ("5", "ஐந்தாவது, ஒரு ஊரே அல்ல"), ("6", "ஒரு புலவர், ஒரு பாடம்")]
    I.append(("v2", "v2_c096_hf_clues_board", "asc_board", dict(title="ஆறு தடயங்கள்", cards=cards, card_at=lin(.25, S[1] + .1, 6),
              threads_at=round(S[4] + 1.0, 2), q_at=round(S[4] + 2.2, 2), foot="ஆறு தடயங்கள் · ஆறு வீடுகள் · ஒரு பாடல்", foot_at=round(S[3] + .2, 2)), d))

    d = 11.1; _, S = timing("v2", [142], d)
    I.append(("v2", "v2_c100_hf_six_names_card", "asc_bars6", dict(title="திருமுருகாற்றுப்படை – ஆறு பகுதிகள்",
              names=["திருப்பரங்குன்றம்", "திருச்சீரலைவாய்", "திருவாவினன்குடி", "திருவேரகம்", "குன்றுதோறாடல்", "பழமுதிர்சோலை"],
              at=[round(S[2 + i] + .05, 2) for i in range(6)]), d))

    d = 23.5; _, S = timing("v2", [166, 167], d)
    I.append(("v2", "v2_c110c_hf_two_readings", "asc_tworead", dict(title="ஆறுபடை வீடு: இரண்டு காட்சிகள்",
              left=("படை தங்கிய முகாம்", "படை வீடு – பாசறை"), right=("வழி காட்டும் பாடல்", "ஆறு இடங்கள்"),
              events=[(S[1] + .1, "L"), (S[2] + .1, "R"), (S[4] + .1, "L"), (S[5] + .1, "R"), (S[6] + .1, "B")],
              foot="உங்களுக்கு நெருக்கமானது எது? கமெண்டில் சொல்லுங்கள்", foot_at=round(S[3] + .3, 2)), d))

    d = 25.3; _, S = timing("v2", [168, 169], d)
    P = lambda i, at, **kw: dict(PINS6[i], at=round(at, 2), **kw)
    I.append(("v2", "v2_c110d_hf_route_map_1", "asc_amap", dict(title="மனதில் வரையும் வரைபடம்",
              pins=[P(0, S[1] + .1, sub="மதுரைக்கு அருகில்"), P(1, S[2] + 1.5, sub="கடற்கரை"), P(2, S[3] + .6)],
              segs=[dict(a="tpk", b="tcr", at=round(S[2] + .1, 2), dur=1.6, bow=-.05), dict(a="tcr", b="pal", at=round(S[3] + .1, 2), dur=1.4, bow=.07)],
              tags=[dict(text=t, at=round(S[6 + i] + .1, 2)) for i, t in enumerate(["கடற்கரை", "மலை", "சோலை", "ஆற்றங்கரை"])], tags_top=230, foot_top=712, foot_size=38,
              foots=[dict(text="ஆறு இடங்கள் · ஆறு வெவ்வேறு நிலங்கள்", at=round(S[5] + .1, 2), end=round(S[10] - .1, 2)),
                     dict(text="தமிழ் நிலம் முழுவதையும் தொடும் ஒரு பாதை", at=round(S[11] + .1, 2))]), d))

    d = 13.2; _, S = timing("v2", [170], d)
    pre = [P(0, .1, sub="மதுரைக்கு அருகில்"), P(1, .1, sub=""), P(2, .1)]
    for q in pre:
        q["at"] = .1
    I.append(("v2", "v2_c110e_hf_route_map_2", "asc_amap", dict(title="பாதை தொடர்கிறது", river_at=round(S[0] + .2, 2),
              pins=pre + [P(3, S[0] + 2.4, sub="காவிரிக் கரை"), P(4, S[1] + 2.1, sub="சென்னைக்கு அருகில்"), P(5, S[2] + 2.2, sub="மதுரைக்கு அருகில்")],
              refs=[dict(name="சென்னை", lat=13.08, lon=80.27, side="r", at=round(S[1] + .9, 2))],
              segs=[dict(a="tpk", b="tcr", pre=True, bow=-.05), dict(a="tcr", b="pal", pre=True, bow=.07),
                    dict(a="pal", b="swm", at=round(S[0] + .3, 2), dur=2.0, bow=.05), dict(a="swm", b="thn", at=round(S[1] + .15, 2), dur=1.9, bow=-.06),
                    dict(a="thn", b="pmc", at=round(S[2] + .15, 2), dur=2.0, bow=-.18), dict(a="pmc", b="tpk", at=round(S[3] + .3, 2), dur=1.0, bow=.3)],
              pulse_at=round(S[3] + 1.9, 2), foot_top=300,
              foots=[dict(text="தொடங்கிய இடத்துக்கு அருகிலேயே வந்து நிற்கும் ஒரு வட்டம்", at=round(S[3] + 1.2, 2))]), d))

    # ---------------------------------------------------------------- V1 Meenakshi
    d = 4.8; _, S = timing("v1", [11], d)
    I.append(("v1", "v1_c010_hf_counter_48", "asc_flamecount", dict(n=48, t0=.1, t1=1.5, unit="ஆண்டுகள்", sub="அணையாத விளக்கா?", sub_at=round(S[0] + 1.9, 2)), d))

    d = 3.9
    I.append(("v1", "v1_c015_hf_record_vs_tradition", "asc_splitcard", dict(left=("ஆவணம்", "எழுதி வைத்த பதிவு", .5), right=("மரபு", "வழிவழிச் செய்தி", 1.25)), d))

    d = 3.2
    I.append(("v1", "v1_c041_hf_timeline_1311", "asc_timeline3", dict(nodes=[
        dict(year=1311, label="முதல் படையெடுப்பு", at=.35, filled=True, up=False),
        dict(year=1323, label="இன்னொரு படையெடுப்பு", at=1.3, up=True),
        dict(year=1371, label="மீட்பு (ஆண்டு வேறுபடும்)", at=2.0, up=False)]), d))

    d = 9.2; _, S = timing("v1", [78], d)
    I.append(("v1", "v1_c057_hf_three_numbers", "asc_bars3", dict(title="கோயில் எத்தனை ஆண்டுகள் மூடிக் கிடந்தது?", unit="ஆண்டுகள்",
              bars=[dict(v=48, label="48", at=round(S[1] + .4, 2)), dict(v=50, label="சுமார் 50", at=round(S[2] + .1, 2)), dict(v=60, label="60", at=round(min(S[3] - .1, d - 2.0), 2))]), d))

    d = 6.5; _, S = timing("v1", [110], d)
    R3 = lambda **kw: [dict(t="", at=None), dict(t="", at=None), dict(t="", at=None)]
    r = R3()
    r[0] = dict(t="படையெடுப்பும், கோயில் மூடப்பட்டதும்", at=round(S[0] + .2, 2), subs=[("வரலாற்று நூல்கள் ஏற்றுக்கொண்ட பதிவு", round(S[2] + .1, 2))])
    I.append(("v1", "v1_c082_hf_ladder_step1", "asc_ladder", dict(rungs=r), d))

    d = 17.6; _, S = timing("v1", [111], d)
    r = R3()
    r[0] = dict(t="படையெடுப்பும், கோயில் மூடப்பட்டதும்", at=.05, dim_at=round(S[0] + .3, 2))
    r[1] = dict(t="கம்பண்ணர் மதுரையை மீட்டதும், கோயில்களைத் திறந்ததும்", at=round(S[0] + .3, 2), slow=round(max(1.5, S[2] - S[1]), 2),
                subs=[("காவியம் இருக்கிறது (மதுரா விஜயம்)", round(S[2] + .2, 2)), ("திருப்பணிமாலை என்ற கோயில் நூலும் சொல்கிறது", round(S[3] + .3, 2))])
    I.append(("v1", "v1_c083_hf_ladder_step2", "asc_ladder", dict(rungs=r), d))

    d = 22.7; _, S = timing("v1", [112, 113], d)
    r = R3()
    r[0] = dict(t="படையெடுப்பும், கோயில் மூடப்பட்டதும்", at=.05, dim_at=.6)
    r[1] = dict(t="கம்பண்ணர் மீட்பு · திருப்பணிமாலை", at=.05, dim_at=round(S[3] + .1, 2),
                subs=[("திருப்பணி = கோயிலைச் செப்பனிடும் பணி", round(S[0] + .3, 2)), ("கோயிலே தன் மீட்புக் கதையை எழுதி வைத்திருக்கிறது", round(S[2] + .2, 2))])
    r[2] = dict(t="அணையாத விளக்கு · வாடாத மலர்", at=round(S[3] + .2, 2), dashed=True,
                subs=[("ஒரு பழைய குறிப்பு · கோயில் மரபு", round(S[6] + .2, 2))])
    I.append(("v1", "v1_c084_hf_ladder_step3", "asc_ladder", dict(rungs=r), d))

    d = 11.4; _, S = timing("v1", [118], d)
    ts = lin(S[1] + .2, S[3] - .3, 6) + [round(S[3] + .9, 2)]
    pn = [("சிதைந்த லிங்கம்", 1010, 640, "r"), ("கிழக்குக் கோபுரம்", 1460, 450, "r"), ("தெற்குக் கோபுரம்", 960, 790, "c"), ("ஆயிரங்கால் மண்டபம்", 1235, 300, "r"),
          ("மொட்டைக் கோபுரம்", 960, 150, "c"), ("பொற்றாமரைக் குளம்", 715, 325, "l"), ("ஒவ்வொரு இரவும் நடக்கும் சடங்கு", 960, 470, "l")]
    pins = [dict(n=i + 1, name=n, x=x, y=y, side=s, at=ts[i]) for i, (n, x, y, s) in enumerate(pn)]
    pins[2]["y"] = 790; pins[4]["y"] = 150
    I.append(("v1", "v1_c087_hf_seven_pins", "asc_plan7", dict(pins=pins), d))

    d = 10.1; _, S = timing("v1", [146], d)
    a0 = S[1] + .5
    ats = [round(a0, 2), round(a0 + (d - 2.8 - a0) / 2, 2), round(d - 2.8, 2)]
    I.append(("v1", "v1_c108_hf_three_dates", "asc_doors3", dict(title="கதவுகளுக்கு முக்கியமான மூன்று நாட்கள்", show_at=round(S[1] - .2, 2), doors=[
        dict(date1="8 ஜூலை", date2="1939", label="ஆலய நுழைவு", at=ats[0]),
        dict(date1="பிப்ரவரி", date2="2018", label="தீ விபத்து", at=ats[1]),
        dict(date1="17 செப்டம்பர்", date2="2026", label="மகா கும்பாபிஷேகம்", at=ats[2])]), d))

    d = 4.2
    I.append(("v1", "v1_c116_hf_four_questions", "asc_fourq", dict(title="தொடக்கத்தில் கேட்ட நான்கு கேள்விகள்", items=[
        dict(q="சுவரைக் கட்டியது?", a="சாதாரண மனிதர்கள்", q_at=.3, a_at=1.5),
        dict(q="வெளியே நின்ற லிங்கம்?", a="சிதைந்த லிங்கம்", q_at=.5, a_at=2.0),
        dict(q="எழுதி வைத்தவர்?", a="கங்காதேவி", q_at=.7, a_at=2.5),
        dict(q="அந்த விளக்கு?", a="மரபு", q_at=.9, a_at=3.0, dashed=True)]), d))
    return I


def select(names):
    return [x for x in build() if not names or x[1] in names or any(x[1].startswith(n) or n in x[1] for n in names)]


def pdir(v, name):
    return f"{OUT[v]}/_src/{name}"


def write(names=None):
    for v, name, tpl, p, d in select(names):
        H.stage(pdir(v, name), tpl, p, d)
        print(f"{name:36s} {tpl:14s} {d:5.1f}s")


def snap(names=None):
    for v, name, tpl, p, d in select(names):
        pts = [d * 0.5, d * 0.97]
        H.snapshot_dir(pdir(v, name), pts, f"{OUT[v]}/_stills/{name}")
        print("stills:", name, flush=True)


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,nb_frames,duration", "-of", "csv=p=0", f],
                       capture_output=True, text=True, env=H._env())
    return r.stdout.strip().replace("\n", " | ")


def render(names=None):
    for v, name, tpl, p, d in select(names):
        out = f"{OUT[v]}/{name}.mp4"
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            print("skip (done):", out); continue
        H.stage(pdir(v, name), tpl, p, d)
        ok, txt = H.lint_dir(pdir(v, name))
        if not ok:
            print(txt[-1500:]); raise SystemExit("lint failed " + name)
        H.render_dir(pdir(v, name), out, 1)
        print("rendered:", out, "|", probe(out), flush=True)


if __name__ == "__main__":
    cmd, names = sys.argv[1], sys.argv[2:]
    if cmd == "list":
        for v, name, tpl, p, d in build():
            print(f"{name:36s} {tpl:14s} {d:5.1f}s")
    else:
        {"write": write, "snap": snap, "render": render}[cmd](names or None)
