---
name: feedback-warn-tradeoffs-upfront
description: Before any render, count pictures vs scenes and tell the user the full cost of the plan (user 2026-10-18)
metadata:
  type: feedback
---

Before starting a render, count distinct pictures against scenes and state the real trade-offs (hold length, mid-sentence cuts, picture-to-line mismatch, weak ending photos). Tirupati v2 shipped with 50 pictures for 117 scenes; I only said "pictures hold longer" and the user asked why they were not told.

**Why:** the user rejected v1 and then got v2 with looser picture fit than they expected.
**How to apply:** when pictures < scenes, say so up front with the numbers and the effects, and offer making more images; do it before the render agent starts. See [[feedback-no-repeat-images]].
