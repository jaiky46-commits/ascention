---
name: feedback-safe-file-patching
description: "Never patch a source file by opening it with \"w\" directly - a failed open truncated tools/w1_shorts.py to 0 bytes (2026-10-17); write to .new then os.replace, back up first"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ef2f6f4d-e728-4bed-ba94-65cd2c2d9d88
  modified: 2026-10-16T21:54:43.627Z
---

On 2026-10-17 a one-off patch script of mine opened `tools/w1_shorts.py` for writing with an invalid `newline=` argument. Python truncates the file before it validates the argument, so the Shorts builder for ALL 25 Shorts became 0 bytes. The repo has no git, so there was no undo. It was recovered only because a compiled copy (`tools/__pycache__/w1_shorts.cpython-312.pyc`) existed: I loaded it (importlib SourcelessFileLoader), rebuilt the source (`tools/rebuild_w1_shorts.py`), then proved it exact by regenerating all 25 briefs and all 25 youtube_upload.txt files and diffing them against backups (all identical).

**Why:** the user's builders are single files holding the data for many videos; losing one silently would cost hours.

**How to apply:** when editing any existing source/data file from a script: (1) copy a backup first, (2) `ast.parse` / validate the new text BEFORE touching the file, (3) write to `<file>.new` and `os.replace()` it over the original, never `open(file, "w")` on the real file, (4) prefer the Edit tool for small changes. If a file is ever empty or broken, check `__pycache__/*.pyc` before anything else. Related: [[feedback-render-config]].
