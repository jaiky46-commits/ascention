---
name: project-stick-million-view-plan
description: "Stick Around million-view plan 2026-10-28: ancient-humans \"What did they do when...\" cluster, 3 episodes packaged, 30 Flow pictures each, Remotion now allowed"
metadata:
  node_type: memory
  type: project
  originSessionId: 53b14817-8800-4832-85da-b2854075d890
  modified: 2026-10-28T16:30:12.804Z
---

Competitor research (read from YouTube 2026-10-28): Zenn (@Zenn0009, 198K subs, stick-man) hit 5.1M with "The Calhoun Effect", ~30 others 9K-90K. Ink Explainer (@Inkexplainer96, 151K subs, same style) hit 16M with "What Did Ancient Humans Actually Do All Day?", plus 1.9M rain, 1.6M "only human species left", 1.3M winter. The proven cluster = "What did ancient humans do when ___?" plain question, 2-3 word "?!" thumbnail, 6-12 min. "When they got sick" flopped (49K): practical/medical loses to emotional/tense.

Built in D:\Claude Project\Stick Around\: ancient-kids, ancient-fire, ancient-elders. Each has flow_prompts_7min.md (30 pictures, user cut from 36 on 2026-10-28), packaging.md (title, thumbnail, description, 26-27 tags, pinned comment, motion plan), shorts.md (3 teaser Shorts each with cover prompt, title, description, tags). Narration scripts NOT written yet; beats are in the Flow prompt brackets; CHECK items listed in each packaging.md.

**Why:** User wants 1M views; she rejected medieval "Stick Gets a Job" as not proven by competitors.

**How to apply:** Next = check YouTube that titles are free, write 7-min narration (~890 words, Ryan voice), generate images (she supplies or Flow), build with medieval-dinner/tools/build_video.py. User said 2026-10-28 "use Remotion, HyperFrames and all video resources": this overrides the old "no Remotion" note in [[project-hyperframes]]; Remotion is not installed (npx fails), ask before installing. See [[project-stick-around-channel]], [[project-stick-neolithic-war]].

**Status 2026-10-28 22:50:** ancient-kids long video RENDERED (D:\Claude Project\Stick Around\ancient-kids\render\ancient_kids.mp4, 7:16, base look only: Ken Burns + captions, no overlays/HF/music) + 3 Shorts built (shorts\short1-3.mp4, covers, .en.srt). Tools: ancient-kids\tools\build_video.py (python = Mana_Vizhippunarvu\.venv), shorts\build_short.py (tts_venv + PYTHONPATH edge73). Flow sparkle removed with `flow-auto clean --mark flow --mode crop` (delogo leaves a smudge). Pictures 1,3,4-10 are off-model (no scarf/realistic); redo prompts given. Shorts covers are vertical Flow art (Flow\shorts_N). Fire/elders episodes: prompts+scripts only, no images yet. Remaining for kids: overlays, HF inserts, music, final Shorts upload pack check.
