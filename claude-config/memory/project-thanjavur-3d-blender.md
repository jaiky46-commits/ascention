---
name: project-thanjavur-3d-blender
description: Blender 4.5 installed; procedural Thanjavur (Brihadisvara) brick-by-brick cinematic in output\Ascention\thanjavur-3d; narration draft for first 2 min
metadata:
  type: project
---

User (2026-10-16) wants a cinematic 3D opener for a Thanjavur video: blocks build the temple one by one, an elephant hauling on the ramp, aspects labelled, then the whole temple; narration for first 2 min must be a mystery + "how hard to build today". Sketchfab model https://skfb.ly/oAEZX ("Brihadisvara Temple", Dinesh.Jallu, 340k tris) shows no licence/download button, so not used unless user confirms it is downloadable.

**State:** Blender 4.5.10 LTS installed via winget (`C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`). `output\Ascention\thanjavur-3d\build_temple.py` builds ~3.2k granite blocks (13 tiers, ledges + overhanging cornices), golden-hour Nishita sky, tracked camera pull-back/orbit, Cycles CPU: ~8 s/frame at 960x540, 24 samples. Usage: `blender -b -P build_temple.py -- --frame 400 --out X.png --res 960x540 --samples 24` or `--anim --out frames/f_`.
**Why:** no GPU, so CPU Cycles; stylised procedural, not a survey-exact replica. Ramp/elephant/capstone weight are tradition - label as such in narration ([[feedback-no-misleading-content]]).
**How to apply:** still to build: elephant + ramp, courtyard walls/gopuram/Nandi, finer carving; final render 1080p (hours). Intro bumper goes after 2 min ([[feedback-intro-after-2min]]).
