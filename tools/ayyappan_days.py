# -*- coding: utf-8 -*-
r"""Ayyappan 41-day series: parse tools/ayyappan_days/dayNN.txt and write, per day, into D:\Claude Project\Ayyappan\DAILY41\dayNN\
  narration_long.md, narration_short.md, english_subtitles.md, FLOW_PROMPTS.md (Thanjavur style, one picture per long cue + Short cover)
Format of dayNN.txt: header lines TITLE_TA/TITLE_EN/HOOK, '## LONG' lines 'scene | tamil | english', '## SHORT' with COVER: scene
then lines 'n | tamil | english' where n = long cue number whose picture the Short reuses (cropped 9:16).
Usage:  .venv\Scripts\python tools\ayyappan_days.py words 1-3     |    ... prompts 1-3  (prompts only when asked)"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = r"D:\Claude Project\Ayyappan\DAILY41"
THANJ = ("No watermark. Traditional Thanjavur (Tanjore) painting style: flat opaque rich colours with bold dark outlines, rounded "
         "serene faces with large almond eyes, raised gold-foil gesso relief on crowns, jewellery and arches, inlaid ruby and emerald "
         "gem accents, ornate gold arched mandapam frame with draped curtains, deep red or teal-green background, frontal "
         "symmetrical devotional composition, no photographic perspective, no text, no letters")
REFS = {
    "REF-M": "Young Manikandan, age 12, gentle radiant boy prince, small gold bell at his neck, sandal mark, simple royal silk, soft halo.",
    "REF-A": "Lord Ayyappa seated in yoga pose (yogapattam band across knees), chin-mudra hand, gold crown and bell necklace, deep blue-black skin, halo, framed by an ornate gold arch.",
    "REF-MH": "Mahishi, a buffalo-headed demoness with curved horns, red eyes, dark body, gold armlets, fierce but stylised.",
    "REF-MOHINI": "Mohini, the enchanting female form of Vishnu, graceful pose, rose-gold jewellery, flowers in her hair, soft glow.",
    "REF-SHIVA": "Lord Shiva, calm face, crescent moon and Ganga in his matted hair, blue throat, tiger-skin, serene smile.",
    "REF-VISHNU": "Lord Vishnu, dark blue skin, gold crown, conch and discus, yellow silk, serene smile.",
}


def parse(n):
    d = {"long": [], "short": [], "cover": ""}
    sec = None
    for raw in open(os.path.join(HERE, "ayyappan_days", f"day{n:02d}.txt"), encoding="utf-8"):
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"(TITLE_TA|TITLE_EN|HOOK):\s*(.*)", line)
        if m:
            d[m.group(1)] = m.group(2)
        elif line.startswith("## "):
            sec = line[3:].strip().lower()
        elif sec == "short" and line.startswith("COVER:"):
            d["cover"] = line[6:].strip()
        elif sec in ("long", "short"):
            a = [x.strip() for x in line.split(" | ")]
            assert len(a) == 3, (n, line)
            d[sec].append(tuple(a))
    addf = os.path.join(HERE, "ayyappan_days", f"day{n:02d}.add")
    if os.path.exists(addf):
        for raw in open(addf, encoding="utf-8"):
            if not raw.strip():
                continue
            k, ta, en = [x.strip() for x in raw.strip().split(" | ")]
            sc, t0, e0 = d["long"][int(k) - 1]
            m = re.search(r"\s*(\[[^\]]+\])\s*$", t0)
            t1 = (t0[:m.start()] + " " + ta + " " + m.group(1)) if m else t0 + " " + ta
            e1 = e0 + " " + en
            d["long"][int(k) - 1] = (sc, t1, e1)
    for k, *_ in d["short"]:
        assert 1 <= int(k) <= len(d["long"]), (n, k, len(d["long"]))
    return d


def words(items, col):
    return sum(len(re.sub(r"\[[^\]]*\]", "", i[col]).split()) for i in items)


def write(n, prompts):
    d = parse(n)
    L, S = d["long"], d["short"]
    o = os.path.join(OUT, f"day{n:02d}")
    os.makedirs(o, exist_ok=True)
    w = lambda f, t: open(os.path.join(o, f), "w", encoding="utf-8").write(t)
    w("narration_long.md", f"# Day {n} - {d['TITLE_TA']}\n\n" + "\n".join(f"[படம் {i}] {t[1]}" for i, t in enumerate(L, 1)) + "\n")
    w("narration_short.md", f"# Day {n} Short - {d['HOOK']}\n\n" + "\n".join(f"[படம் {t[0]}] {t[1]}" for t in S) + "\n")
    w("english_subtitles.md", "# LONG\n" + "\n".join(f"[{i}] {t[2]}" for i, t in enumerate(L, 1)) +
      "\n\n# SHORT\n" + "\n".join(f"[{t[0]}] {t[2]}" for t in S) + "\n")
    if prompts:
        rows = [f"| {i} | `d{n:02d}_{i:02d}.jpg` | {THANJ}, 16:9. Scene: {t[0]} |" for i, t in enumerate(L, 1)]
        rows.append(f"| cover | `d{n:02d}_cover.jpg` | {THANJ}, 9:16 vertical Short cover, one subject filling the frame, empty space at the bottom. Scene: {d['cover']} |")
        refs = "\n".join(f"- **{k}** (`{k.lower()}.jpg`): {THANJ}, 16:9. Scene: {v}" for k, v in REFS.items())
        w("FLOW_PROMPTS.md",
          f"# Day {n} - {d['TITLE_EN']} - Flow prompts, Thanjavur painting style ({len(L)} pictures + 1 Short cover)\n\n"
          f"Paste each prompt as is, in order; each picture is one narration line, so together they tell the story. The Short reuses these pictures cropped 9:16.\n"
          f"Save to `D:\\Claude Project\\Ayyappan\\DAILY41\\day{n:02d}\\flow\\`. Make the reference images first (attach as ingredients when that character appears; "
          f"the same references serve all days).\n\n## Reference images\n{refs}\n\n| # | Save as | Prompt |\n|---|---|---|\n" + "\n".join(rows) + "\n")
    print(f"day {n:02d}: long {len(L)} cues, {words(L, 1)} words (~{words(L, 1) / 77:.1f} min at Pallavi pace); short {len(S)} cues, {words(S, 1)} words")


if __name__ == "__main__":
    cmd, arg = sys.argv[1], sys.argv[2]
    a, _, b = arg.partition("-")
    for n in range(int(a), int(b or a) + 1):
        write(n, cmd == "prompts")
