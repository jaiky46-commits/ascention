---
name: project-files-location
description: Since 2026-10-06 new project files go under "D:\Claude Project" (user's instruction); repo output/<slug> paths are junctions to it
metadata:
  type: project
---

On 2026-10-06 the user said: "Use this as a path now on for creating the files 'D:\Claude Project'".

**How to apply:**
- Put each new project's deliverables (scripts, Flow prompts, flow/ images, audio/, rendered videos) under `D:\Claude Project\<Series>\<slug>\`.
- The pipeline still runs from C:\Users\Radhika\Mana_Vizhippunarvu and writes to `output/<slug>`, so create a directory junction `output/<slug>` pointing to the D: folder, for example: `New-Item -ItemType Junction -Path output\gita-01 -Target "D:\Claude Project\Bhagavad Gita\gita-01"`.
- The Bhagavad Gita series (gita-01 to gita-18) is set up this way. Older projects stay in the repo's output/.
- Tell the user the D: paths.

See [[ascension-channel-project]].
