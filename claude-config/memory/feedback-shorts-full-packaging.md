---
name: feedback-shorts-full-packaging
description: "Every Short must ship with a full upload pack (3 titles, 2.4-3k description, 25-27 tags, question pinned comment) next to the video, not a short summary file"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 56016457-6b96-44fa-ab3a-330d6d054fd7
  modified: 2026-10-22T07:12:45.425Z
---

When building any Short (Unsolved Universe or other channel), create the full packaging in the same step: UPLOAD_PACK.txt beside the .mp4 with 3 title options, a 2,400-3,000 character description, 25-27 tags, a question pinned comment, and an upload checklist.

**Why:** On 2026-10-22 I made 5 Unsolved Universe Shorts and only wrote short title/description/tag blurbs in one shared file; the user said no title, description or tags were given. Same standard as [[project-upload-standard]] applies to Shorts.

**How to apply:** Run the metadata-packager agent (or write it inline) as part of every Short build, verify char/tag counts, and tell the user the pack path. Shorts stay teasers ([[feedback-shorts-teaser]]).
