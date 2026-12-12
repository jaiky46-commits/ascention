---
name: feedback-retry-render-low-memory
description: "If a render is reaped for low memory, wait and retry automatically; don't stall until the user asks"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 71dede93-39d3-4f6a-b523-acb98f007e07
  modified: 2026-10-22T02:38:32.078Z
---

If a render/long job is stopped for low memory, retry it after some time on its own (user, 2026-10-22).

**Why:** On 2026-10-21 the Pinnani Tesla render was reaped at 23:23 and I waited for the user; the whole night was lost.
**How to apply:** Check free memory (Win32_OperatingSystem), free it if safe (windowless leftover Chrome), wait, restart. Always read the real clock (Get-Date) before quoting ETAs. See [[feedback-always-give-eta]].
