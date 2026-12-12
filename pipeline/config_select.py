"""The ONE place that decides which config file a brief is rendered with.

Why this exists (2026-10-16): run.py used to default to config.json, so a documentary rendered without an explicit
`--config config_doc.json` came out with the old zoom/crf instead of the approved documentary look, and the render
(about an hour) had to be redone. Now the choice follows the brief, never a forgotten flag.

Order of precedence:
  1. brief["config"]            -- written by the series builders (perumal / ayyappan / nayanmar ...), the source of truth
  2. --config on the command line -- only if the brief has no "config"; if both exist and DIFFER, it is an error
  3. inferred from the brief    -- Shorts -> config_shorts.json, English dubs (*-english) -> *_en.json,
                                   pinnani-* -> config_pinnani*.json, everything else (long documentary) -> config_doc.json
config.json is never chosen automatically. Every command prints the config it chose.
"""
import os
import sys


def _name(p):
    return os.path.basename(str(p)).lower()


def infer(brief):
    slug = brief.get("slug", "")
    short = brief.get("format") == "short"
    if slug.startswith("pinnani-"):
        return "config_pinnani_shorts.json" if short else "config_pinnani.json"
    english = slug.endswith("-english")
    if short:
        return "config_shorts_en.json" if english else "config_shorts.json"
    return "config_doc_en.json" if english else "config_doc.json"


def resolve(brief, explicit=None, quiet=False):
    """Return the config path to use for this brief (dict). Exits with a clear message on a conflict."""
    recorded = brief.get("config")
    if explicit and recorded and _name(explicit) != _name(recorded):
        sys.exit(f"CONFIG MISMATCH for '{brief.get('slug')}': the brief says {recorded} but --config {explicit} was given. "
                 f"Rendering with the wrong config repeats the config.json mistake. Drop --config, or fix the brief's \"config\" on purpose.")
    if explicit:
        cfg, why = explicit, "--config"
    elif recorded:
        cfg, why = recorded, "brief"
    else:
        cfg, why = infer(brief), "inferred"
    if not os.path.exists(cfg):
        sys.exit(f"config file not found: {cfg}")
    if _name(cfg) == "config.json":
        # old/default config: allow only when someone asked for it explicitly or the brief records it
        if why == "inferred":
            sys.exit("refusing to use config.json automatically")
    if not quiet:
        print(f"config: {cfg}  ({why})", flush=True)
    return cfg
