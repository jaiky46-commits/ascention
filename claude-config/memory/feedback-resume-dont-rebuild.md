---
name: feedback-resume-dont-rebuild
description: "After pausing a render, resume from where it stopped; never rebuild finished parts (user 2026-10-18)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4a4a0016-4083-46c7-aca3-f6e4a39b2ae4
  modified: 2026-10-18T07:44:37.493Z
---

When a render/agent is paused and then resumed, continue from the saved state. Do not redo voice, segments or parts that already exist and are valid.

**Why:** user was annoyed at the Tirupati v2 resume, which seemed to rebuild everything after a pause.
**How to apply:** tell render agents to skip existing parts that ffprobe OK, build only the missing ones; on pause keep work files; say so in the resume message. See [[feedback-no-repeat-images]].
