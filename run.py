#!/usr/bin/env python3
"""CLI for the Mana Vizhippunarvu pipeline.

    .venv/bin/python run.py check    briefs/<slug>.json
    .venv/bin/python run.py render   briefs/<slug>.json
    .venv/bin/python run.py thumbnail briefs/<slug>.json
    .venv/bin/python run.py describe briefs/<slug>.json
    .venv/bin/python run.py all      briefs/<slug>.json

Never runs an upload step -- uploads are done by hand in YouTube Studio.
"""
import argparse
import json
import sys

from pipeline import config_select
from pipeline import render as render_mod
from pipeline import thumbnail as thumbnail_mod
from pipeline import describe as describe_mod


def cmd_check(args):
    brief = render_mod.load_brief(args.brief)
    config = render_mod.load_config(args.config)
    problems = []
    if not brief.get("slug"):
        problems.append("brief has no 'slug'")
    if not brief.get("title"):
        problems.append("brief has no 'title'")
    cues = brief.get("cues", [])
    if not cues:
        problems.append("brief has no 'cues'")
    total_words = 0
    for i, cue in enumerate(cues):
        if "id" not in cue:
            problems.append(f"cue {i} missing 'id'")
        if "text" not in cue or not cue["text"].strip():
            problems.append(f"cue {cue.get('id', i)} missing 'text'")
        v = cue.get("visual")
        if not v or "kind" not in v:
            problems.append(f"cue {cue.get('id', i)} missing visual.kind")
        elif v["kind"] in ("portrait", "bg", "clip", "anim") and not v.get("src"):
            problems.append(f"cue {cue.get('id', i)} visual kind '{v['kind']}' needs 'src'")
        total_words += len(cue.get("text", "").split())

    wps = config["tts"]["words_per_second"]
    est_s = total_words / wps if wps else 0
    print(f"cues: {len(cues)}  words: {total_words}  est. duration: {est_s/60:.1f} min")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    print("check OK")


def cmd_render(args):
    result = render_mod.build(args.brief, args.config)
    print(f"rendered: {result['final']}  ({result['duration_s']/60:.1f} min)")
    print(f"captions: {result['srt']}")


def cmd_thumbnail(args):
    brief = render_mod.load_brief(args.brief)
    config = render_mod.load_config(args.config)
    tcfg = brief.get("thumbnail", {})
    portrait = tcfg.get("image") or _first_image_src(brief)
    if not portrait:
        print("no image available for thumbnail (set brief.thumbnail.image or a portrait/bg cue)")
        sys.exit(1)
    headline = tcfg.get("text", brief["title"])
    out_path = f"output/{brief['slug']}/{brief['slug']}.thumb.jpg"
    if tcfg.get("hook"):  # reference-channel formula since 2026-10-06 (pipeline/hook_thumbnail.py)
        from pipeline import hook_thumbnail
        hk = tcfg["hook"]
        size = (1080, 1920) if brief.get("format") == "short" else (1280, 720)
        hook_thumbnail.make_hook_thumbnail(hk.get("images") or [portrait], out_path, config, size=size,
                                           number=hk.get("number"), hook=hk.get("hook"), sub=hk.get("sub"),
                                           top=hk.get("top"), qmark=hk.get("qmark", True))
    elif tcfg.get("zones"):  # channel standard since 2026-10-04: three-zone thumbnail (top / center / bottom)
        size = (1080, 1920) if brief.get("format") == "short" else (1280, 720)
        thumbnail_mod.make_zone_thumbnail(portrait, tcfg["zones"], out_path, config, size=size,
                                          bias_x=tcfg.get("bias_x", 0.5), bias_y=tcfg.get("bias_y", 0.35))
    elif brief.get("format") == "short":
        thumbnail_mod.make_shorts_cover(portrait, headline, out_path, config, kicker=tcfg.get("kicker"),
                                         bias_x=tcfg.get("bias_x", 0.5), bias_y=tcfg.get("bias_y", 0.15))
    else:
        thumbnail_mod.make_thumbnail(portrait, headline, out_path, config, kicker=tcfg.get("kicker"))
    print(f"thumbnail: {out_path}")


def cmd_describe(args):
    brief = render_mod.load_brief(args.brief)
    config = render_mod.load_config(args.config)
    describe_mod.write(brief, config, f"output/{brief['slug']}")
    print(f"description: output/{brief['slug']}/youtube.txt")


def cmd_all(args):
    cmd_check(args)
    cmd_render(args)
    cmd_thumbnail(args)
    cmd_describe(args)


def _first_image_src(brief):
    for cue in brief.get("cues", []):
        v = cue.get("visual", {})
        if v.get("kind") in ("portrait", "bg") and v.get("src"):
            return v["src"]
        if v.get("bg"):
            return v["bg"]
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", default=None,
                   help="normally omit: the config follows the brief (see pipeline/config_select.py)")
    sub = p.add_subparsers(dest="cmd", required=True)

    for name, fn in [("check", cmd_check), ("render", cmd_render),
                      ("thumbnail", cmd_thumbnail), ("describe", cmd_describe),
                      ("all", cmd_all)]:
        sp = sub.add_parser(name)
        sp.add_argument("brief")
        sp.set_defaults(func=fn)

    args = p.parse_args()
    args.config = config_select.resolve(render_mod.load_brief(args.brief), args.config)
    args.func(args)


if __name__ == "__main__":
    main()
