---
name: feedback-render-config
description: Never render a documentary with config.json - run.py now picks the config from the brief (config_select.py); never pass --config by hand
metadata:
  node_type: memory
  type: feedback
  originSessionId: ef2f6f4d-e728-4bed-ba94-65cd2c2d9d88
  modified: 2026-10-16T10:08:49.500Z
---

On 2026-10-16 I rendered the Kanchi video (perumal-02) with run.py's default config.json instead of config_doc.json (the approved documentary look: gentle 7% zoom, crf 16), wasting about an hour. The user said: "Can you not keep rendering with wrong setting files anymore. Fix the bug and ensure it doesn't happen again."

**Fix (done):** `pipeline/config_select.py` chooses the config from the brief. `brief["config"]` wins (perumal/ayyappan/nayanmar builders write `config_doc.json`); else inferred (Shorts -> config_shorts.json, `*-english` -> `*_en.json`, `pinnani-*` -> config_pinnani*.json, other long videos -> config_doc.json); config.json is never picked automatically; a mismatching `--config` is refused. Same in `tools/make_en_srt.py`. Test: `tools/check_config_select.py`. Documented in the repo's CLAUDE.md.

**Why:** the user's time and CPU are costly (a render is ~1 hour) and they had already approved the documentary look ([[ascension-video-standard]]).

**How to apply:** run `python run.py all briefs/<slug>.json` with NO `--config` and read the `config: ... (brief|inferred)` line before the render continues; run `tools/check_config_select.py` after touching run.py or the builders. Any new series builder must write `"config"` into its briefs. Related: [[project-ascension-master-prompt]].
