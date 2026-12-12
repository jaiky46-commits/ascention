---
name: feedback-no-flow-automation
description: "Flow automation: user explicitly overrode the old refusal on 2026-10-21 and installed Flow Connector (flow-auto); use it for Flow images/video"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 3d0cda9a-6e92-49eb-8971-22bbef43d78e
  modified: 2026-10-20T19:08:35.693Z
---

**Superseded 2026-10-21.** The user was told the ToS/account-suspension risk and explicitly said "Automate it. I'm not
okay with doing the manual flow prompt." Flow Connector is now installed and connected: `flow-auto` 1.0.12
(npm global, `%APPDATA%\npm`), Chrome extension connected, skill `flow-generate` in `~/.claude/skills/`.

**Why:** the user's own call on their own account; they no longer want to paste prompts into Flow by hand.

**How to apply:** use `flow-auto` / the `flow-generate` skill for Flow images and videos on any channel. Free plan:
30 videos + 40 images per day. A Flow tab must be open, logged in and visible; if the daily limit is hit, stop and
report the reset time. Still do NOT build bespoke reverse-engineered tools (gflow-cli, VEO Automation extension) —
only the user-installed Flow Connector. In a session started before the install, prepend
`C:\Program Files\nodejs;%APPDATA%\npm` to PATH inside the command. Vertex AI remains the paid sanctioned alternative.
