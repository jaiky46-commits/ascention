---
name: project-explainer-channel-agents
description: "3rd channel = Kurzgesagt-style Tamil explainer, 16-min episodes, photoreal Flow stills; built by a 10-agent crew in ~/.claude/agents"
metadata:
  node_type: memory
  type: project
  originSessionId: 31093034-74ec-439a-8bb8-d92c9a3d94ee
  modified: 2026-10-13T08:46:38.182Z
---

Started 2026-10-13: a **third channel**, modelled on Kurzgesagt – In a Nutshell
(user sent their "1200 Hours" behind-the-scenes video). Format = one big question
per episode, answered in **exactly 16 minutes** (~1,200 Tamil words at the ~75
words/min Kumar storyteller pace). Visuals are **PHOTOREAL Flow stills**, not
Kurzgesagt's flat vector animation — the user explicitly asked that the Flow
prompts "make this video look real", and stills are all they can generate
(see [[project-visual-style-reference]]). Runs on the existing Python + ffmpeg
Ken Burns pipeline, so no new engine.

Niche/lane was still open as of the first session; `topic-scout` was asked to
recommend one (space & science / human body & mind / Indian science &
engineering / future & big questions) alongside the first topic slate, written
to `output/new-explainer-channel/TOPIC_SLATE.md`.

**The user asked for a dedicated agent per production role.** Ten agent
definitions now live in `C:\Users\Radhika\.claude\agents\` (user-level, so they
load in every project): `topic-scout`, `script-architect`, `narration-writer`,
`voice-director`, `flow-prompt-writer`, `thumbnail-designer`,
`metadata-packager`, `sfx-designer`, `vfx-designer`, `video-renderer`.

**Why:** the user wants Claude to do the work end to end, and each role has real
standing rules (the thumbnail formula, the upload standard, the no-misleading
rule, cumulative-clock frame counts) that get dropped when one generalist does
everything.

**How to apply:** run them in pipeline order — topic → script → narration →
voice QA → Flow prompts → sfx/vfx → render → thumbnail → metadata. Each agent
file already encodes the channel standards, so update the agent file rather than
re-explaining a rule in a prompt. New agent definitions only register at session
start, so a freshly written agent isn't callable until the next session.
