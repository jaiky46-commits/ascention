# -*- coding: utf-8 -*-
r"""Writes UPLOAD_PACK.txt (+ FLOW_PROMPTS.md / THUMBNAIL.md for long videos, COVER_PROMPT.md for Shorts) for the Ramanujar and
Thirumayam series.   .venv\Scripts\python tools\rt_pack.py [slug ...]     (no args = all 12)
Chapters come from output/Ascention/<slug>/voice/timing_ledger.json (narration clock); CHAPTER_OFFSET_S is added for any opening clip."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rt_data as D  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASC = os.path.join(ROOT, "output", "Ascention")
CHAPTER_OFFSET_S = 0.0       # set to the opening-clip length if one is placed before the narration
MIN_D, MAX_D = 2400, 3000

ENG_KEYS = {
    "ramanujar": "ramanujar story, ramanujar history, ramanujacharya, ramanuja life, thirukoshtiyur temple, sowmya narayana perumal, thirukoshtiyur nambi, sri vaishnavism, 108 divya desam, perumal temple tamil, tamil temple stories",
    "thirumayam": "thirumayam temple, thirumeyyam, sathyamurthy perumal temple, sathyagiriswarar temple, pudukkottai temples, rock cut cave temples tamilnadu, pallava pandya cave, tamil inscriptions, 108 divya desam, tamil temple stories",
}
HASH = {
    "ramanujar": "#Ramanujar #Ramanujacharya #Thirukoshtiyur #SriVaishnavism #Perumal #108DivyaDesam #TamilTemples #AscensionTamil #TempleStories #Vishnu #TamilHistory #Srirangam #Kanchipuram #TempleDocumentary #KovilVaralaru",
    "thirumayam": "#Thirumayam #Thirumeyyam #Pudukkottai #CaveTemple #RockCutTemple #SathyamurthyPerumal #Sathyagiriswarar #TamilInscriptions #108DivyaDesam #TamilTemples #AscensionTamil #TempleStories #KovilVaralaru #TempleDocumentary",
}
SHORT_POOL = ["tamil temple shorts", "perumal shorts", "temple mystery tamil", "kovil rahasyam", "tamil history shorts", "devotional shorts tamil",
              "lord vishnu", "temple facts tamil", "ancient temples india", "tamil culture", "spiritual shorts tamil"]
ABOUT = ("Ascension – The Sacred Journey: தமிழ்நாட்டுக் கோயில்களின் வரலாறு, மரபு, கல்வெட்டு, கட்டடக் கலை ஆகியவற்றை ஆதாரத்துடன், "
         "கதை சொல்லும் பாணியில் தரும் சேனல். புராணம் மரபாகவே சொல்லப்படும்; ஆய்வாளர்களிடையே கருத்து வேறுபாடு இருந்தால் அதையும் சொல்வோம்.")


def fam(slug):
    return "ramanujar" if slug.startswith("ramanujar") else "thirumayam"


def mmss(sec):
    sec = int(sec + CHAPTER_OFFSET_S)
    return f"{sec // 60:02d}:{sec % 60:02d}"


def chapters(slug):
    p = os.path.join(ASC, slug, "voice", "timing_ledger.json")
    if not os.path.exists(p):
        return None, None
    j = json.load(open(p, encoding="utf-8"))
    seen, out = set(), []
    for c in j["cues"]:
        if c["chapter"] not in seen:
            seen.add(c["chapter"])
            out.append((c["start_s"], c["chapter"]))
    return out, j["total_s"]


def trim_tags(base, specific, pool=(), lo=25, hi=27, cmin=455, cmax=505):
    tags = []
    for t in base + specific + D.BROAD_TAGS + list(pool):
        if t not in tags and "tamil temple history" not in t:
            tags.append(t)
    out = []
    for t in tags:
        if len(out) >= hi or sum(len(x) + 2 for x in out) + len(t) > cmax:
            continue
        out.append(t)
    return out


def build_desc(parts_required, parts_optional):
    """parts_required always; optional appended while total <= MAX_D; returns text."""
    text = "\n\n".join(parts_required)
    for p in parts_optional:
        if len(text) + 2 + len(p) <= MAX_D:
            text += "\n\n" + p
    return text


def long_pack(slug, d):
    f = fam(slug)
    chs, total = chapters(slug)
    mate = d["mate"]
    ch_txt = "🕉️ அத்தியாயங்கள் / Chapters\n" + ("\n".join(f"{mmss(s)} {c}" for s, c in chs) if chs else "(chapters are filled in from the voice ledger after recording)")
    related = "▶️ தொடர்புடைய வீடியோக்கள் / Related\n" + "\n".join(d["related"])
    topics = "🔑 முக்கிய தலைப்புகள் / Key topics\n" + "\n".join("• " + t for t in d["topics"])
    req = [d["hook"][0] + "\n" + d["hook"][1], d["english"], d["paras"][0], d["paras"][1], "🛕 எப்படிச் செல்வது / Visit\n" + d["route"], topics, ch_txt,
           "👉 Subscribe செய்யுங்கள் | Like | Comment | Share\n" + D.OUTRO, related]
    opt = [d["paras"][2], "Keywords: " + ENG_KEYS[f], HASH[f], D.DISCLAIMER]
    # order of priority: disclaimer and hashtags matter more than the third paragraph, so try them first
    desc = build_desc(req, [opt[3], opt[2], opt[1], opt[0]])
    tags = trim_tags(D.BASE_TAGS, d["tags"])
    return desc, tags


def short_pack(slug, d):
    f = fam(slug)
    L = D.LONG[d["long"]]
    req = [d["titles"][0].split("|")[0].strip() + "\n" + d["paras"][0], d["paras"][1],
           "▶️ முழு வீடியோ (Related video): இந்த Short-இன் கீழே லிங்க் செய்யப்பட்டுள்ளது.\n" + L["titles"][0], "👉 Subscribe செய்யுங்கள் | Like | Comment | Share\n" + D.OUTRO]
    eng = " / ".join(x.split("|")[-1].replace("#Shorts", "").strip() for x in d["titles"][:2])
    opt = [D.DISCLAIMER, HASH[f], "Keywords: " + ENG_KEYS[f], ABOUT,
           "🛕 எப்படிச் செல்வது / Visit\n" + L["route"],
           "English: a short teaser from the Ascension Tamil temple stories series (" + eng + "). The full story, with sources and the answer, is in the linked video.",
           "📺 இந்தத் தொடர் / Series (two parts)\n" + D.LONG[d["long"].replace("part2", "part1")]["titles"][0] + "\n" + D.LONG[d["long"].replace("part1", "part2")]["titles"][0],
           "👇 விடையை இப்போதே பாருங்கள்: இந்த Short-இன் கீழே உள்ள லிங்கைத் தொடுங்கள். கருத்தில் உங்கள் யூகத்தை எழுதுங்கள்; பதில் முழு வீடியோவில். இந்தக் கதை பிடித்திருந்தால், நண்பர்களுக்கும் பகிருங்கள்."]
    # shorts must reach 2,400+; add optional blocks in this order until in range
    text = "\n\n".join(req)
    for p in opt:
        if len(text) < MIN_D and len(text) + 2 + len(p) <= MAX_D:
            text += "\n\n" + p
    tags = trim_tags(D.BASE_TAGS, d["tags"], pool=SHORT_POOL)
    return text, tags


def write_pack(slug, title_list, desc, tags, pinned, extra_lines, mate_note=""):
    folder = os.path.join(ASC, slug)
    os.makedirs(folder, exist_ok=True)
    tag_line = ", ".join(tags)
    out = []
    out.append(f"UPLOAD PACK, {slug}\n{'=' * 60}")
    out.append("TITLES (100 characters or fewer; use #1, keep #2/#3 as alternates)")
    for i, t in enumerate(title_list, 1):
        out.append(f"  {i}. {t}   [{len(t)} chars]")
    out.append("\nDESCRIPTION [%d chars]\n%s\n%s" % (len(desc), "-" * 60, desc))
    out.append("\n" + "-" * 60 + f"\nTAGS [{len(tags)} tags, {len(tag_line)} chars]\n{tag_line}")
    out.append("\nPINNED COMMENT (post, then Pin)\n" + pinned)
    out.append("\n" + "\n".join(extra_lines))
    out.append(
        "\nUPLOAD CHECKLIST\n"
        "  [ ] Tick the synthetic / altered content box (AI voice + AI images).\n"
        "  [ ] Language: Tamil. Upload <slug>.ta.srt and <slug>.en.srt as caption tracks.\n"
        "  [ ] Replace every {PLACEHOLDER_LINK} (MATE_LINK, SRIRANGAM_LINK, NATHAMUNI_LINK, NAGESWARAR_LINK, DIVYA_LINK) with the real URL.\n"
        "  [ ] Category: Education or Travel and Events. Audience: not made for kids.\n"
        "  [ ] Shorts: set 'Related video' to the paired long video. Long: end screen = the other part + best related + Subscribe.\n"
        "  [ ] Post the pinned comment and pin it.\n" + mate_note)
    open(os.path.join(folder, "UPLOAD_PACK.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    return len(desc), len(tags), len(tag_line), max(len(t) for t in title_list)


def long_extras(slug, d):
    z = d["zones"]
    thumb = [
        "THUMBNAIL (long video, 1280x720, three zones; Flow makes the picture only, the cover tool adds the Tamil)",
        f"  top    : {z['top']}",
        f"  centre : {z['center']}",
        f"  bottom : {z['bottom']}",
        f"  badge  : {z['badge']}",
        "  Cover Flow prompt: see THUMBNAIL.md",
    ]
    return thumb


def write_long_files(slug, d):
    folder = os.path.join(ASC, slug)
    z = d["zones"]
    open(os.path.join(folder, "THUMBNAIL.md"), "w", encoding="utf-8").write(
        f"# Thumbnail, {slug}\n\nRule ({'project-thumbnail-formula'}): ONE sacred object in extreme close-up, an action frozen mid-moment, vivid gold / jasmine white / "
        f"marigold / kumkum red on a dark blurred background, lower-middle simple, never show the answer.\n\n"
        f"## Flow cover prompt (16:9, picture only)\n\n{D.NO_WM} {d['cover']} {D.STYLE_CAVE if fam(slug) == 'thirumayam' else D.STYLE_VAI}\n\n"
        f"## Text overlay (zone thumbnail, `thumbnail.zones` in the brief)\n\n- top: {z['top']}\n- centre: {z['center']}\n- bottom: {z['bottom']}\n- badge: {z['badge']}\n\n"
        f"## Build\n\nWhen the Flow image is saved (watermark cleaned), put its path in the brief's `thumbnail.image` and run `run.py thumbnail briefs/{slug}.json`.\n"
        f"The hook is a contradiction the video answers; it must stay true to the script.\n")
    style = D.STYLE_CAVE if fam(slug) == "thirumayam" else D.STYLE_VAI
    rows = ["| # | chapter | Flow prompt (16:9) |", "|---|---|---|"]
    for i, (ch, subj) in enumerate(d["flow"], 1):
        rows.append(f"| {i:02d} | {ch} | {D.NO_WM} {subj}. {style} |")
    open(os.path.join(folder, "FLOW_PROMPTS.md"), "w", encoding="utf-8").write(
        f"# Flow prompts, {slug}\n\n**Rules:** every prompt starts with the no-watermark line; at most 25 Flow images per video "
        f"({len(d['flow'])} here); fill the rest with licence-checked photos + HyperFrames inserts; run flow-generate `clean` on every Flow image before rendering.\n\n"
        f"{D.FIG}\n\n" + "\n".join(rows) +
        "\n\n## Real photos to source (Wikimedia Commons, licence-checked, credited)\n" + "\n".join("- " + p for p in d["photos"]) +
        "\n\n## HyperFrames inserts\n" + "\n".join("- " + h for h in d["hf"]) + "\n")


def write_short_files(slug, d):
    folder = os.path.join(ASC, slug)
    open(os.path.join(folder, "COVER_PROMPT.md"), "w", encoding="utf-8").write(
        f"# Short cover, {slug}\n\nReference: output/thiruparankundram-short cover. Flow makes the picture only; the cover tool adds the badge and the hook.\n\n"
        f"## Flow prompt (9:16, picture only)\n\n{D.NO_WM} {d['cover']} Hyper-realistic cinematic devotional photograph style, vivid gold, jasmine white, marigold, kumkum red on a dark blurred temple background, shallow depth of field.\n\n"
        f"## Text overlay\n\n- badge: {d['badge']}\n- hook: {d['hookcard']}\n\n"
        f"Shorts reuse the long video's Flow images cropped to 9:16 for the body; only this cover needs its own image.\n"
        f"Build: `run.py --config config_shorts.json thumbnail briefs/{slug}.json` (cover tool: thumbnail.make_shorts_cover).\n")


def main():
    only = set(sys.argv[1:])
    rep = []
    for slug, d in D.LONG.items():
        if only and slug not in only:
            continue
        desc, tags = long_pack(slug, d)
        mate = f"  The paired part is {d['mate']}."
        r = write_pack(slug, d["titles"], desc, tags, d["pinned"], long_extras(slug, d), mate)
        write_long_files(slug, d)
        rep.append((slug,) + r)
    for slug, d in D.SHORT.items():
        if only and slug not in only:
            continue
        desc, tags = short_pack(slug, d)
        pin = d["pinned"] + "\n▶️ முழு வீடியோ: {MATE_LINK}"
        extras = ["COVER (Short, 9:16): hook '%s', badge '%s'; Flow prompt in COVER_PROMPT.md" % (d["hookcard"], d["badge"])]
        r = write_pack(slug, d["titles"], desc, tags, pin, extras)
        write_short_files(slug, d)
        rep.append((slug,) + r)
    print("slug | desc chars | tags | tag chars | longest title")
    for r in rep:
        flag = "" if (MIN_D <= r[1] <= MAX_D and 25 <= r[2] <= 27 and r[4] <= 100) else "   <-- CHECK"
        print(*r, sep=" | ", end=flag + "\n")


if __name__ == "__main__":
    main()
