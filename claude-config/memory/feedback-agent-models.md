---
name: feedback-agent-models
description: Which model each crew agent runs on; VFX defaults to Sonnet until user says Opus
metadata:
  node_type: memory
  type: feedback
  originSessionId: d0ef5de7-f0d7-48c4-bc3f-2fa3bc579b6e
  modified: 2026-10-16T09:57:30.863Z
---

Agent models (user 2026-10-16): Opus = topic-scout, voice-director, sfx-designer. Sonnet = script-architect, narration-writer, flow-prompt-writer, metadata-packager, thumbnail-designer, video-renderer. VFX split into vfx-designer-sonnet and vfx-designer-opus.

**Why:** user chose the cost/quality split per role.
**How to apply:** ONLY use vfx-designer-sonnet for VFX unless the user explicitly says to use Opus for VFX. Part of [[project-explainer-channel-agents]].

**Update 2026-10-18 (Tirupati video):** user said "change the agent for render and narration in sonnet" and "do the rest of the things in sonnet". For the Tirupati video, spawn every agent (video-renderer, narration-writer, metadata-packager, thumbnail-designer, etc.) with model sonnet, including voice-director/sfx-designer, unless the user asks for Opus again. A running agent's model cannot be changed; stop it and respawn.

**Update 2026-10-19 (Chakrapani video):** user said "Use opus for VFX only for this video... Switch to sonnet for next video." For chakrapani-kumbakonam spawn vfx-designer-opus (model opus) for the animated first minute; every other agent stays sonnet; the NEXT video goes back to vfx-designer-sonnet.
