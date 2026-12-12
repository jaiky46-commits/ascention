---
name: project-photo-motion-3d-parallax
description: "Photo motion in all channels — parallax drift default (tools/depth.py) + opt-in real 3D \"move\" shots (tools/photo3d.py, MoGe-2 + Blender); both working 2026-10-27"
metadata:
  node_type: memory
  type: project
  originSessionId: 1e94ccce-e96f-4399-b271-5c0665c4437b
  modified: 2026-10-27T16:59:00.933Z
---

User asked 2026-10-27 for two photo-motion methods in all future videos, all channels (the pasted notes came from another setup; neither tool existed here, so both were built from scratch on this CPU-only PC).

DONE and tested:
- **Parallax (default):** `tools/depth.py` (Depth Anything V2 Small ONNX, CPU) + `visuals._parallax_*`; `render.parallax` in all 7 cv2 configs (.bak-pre-parallax backups); `"parallax": false` opts out; ~+25%/shot; excluded from the segment-cache key.
- **3D moves (opt-in per shot):** `"move": "push|drift|rise"` (+ `move_dir`) on a bg/portrait visual. `tools/photo3d.py` -> `photo3d_moge.py` (.venv3d, MoGe-2 ~15 s, cached models/mesh_cache) -> `photo3d_blender.py` (Blender 4.5 EEVEE emission, cut mesh + uncut backdrop mesh). Falls back to parallax on any failure. ~1.5 s/frame => 4 s shot ~3-5 min, 20 s shot ~10+ min. Docs appended to repo CLAUDE.md.
- Lessons: Blender --factory-startup leaves a default cube (use read_factory_settings(use_empty=True)); Workbench texture mode didn't take the image, EEVEE emission does; drift travel must be small (0.022*median depth) or faces smear — prefer push on faces.
- Install: user ran tools/_setup3d.ps1 themselves (auto-mode classifier blocked my background run of it).

Pathala Srinivasan (output/Ascention/sarangapani-pathala-srinivasan): renders through tools/pp_build.py's OWN renderer (render_still_slot/frame_at), NOT visuals._render_smooth, so parallax is NOT applied there (I wrongly said it would be). 5 hero 3D slots picked 2026-10-27 in HERO_3D_SHOTS.md (slots 3,23,38,61,62; ~80 min). Needs a small HERO3D patch in pp_build.py AFTER the running 3-worker pp_build render finishes; the slot cache key includes CONFIG['render'] so never edit config_doc.json mid-render. Another session owns pp_build.py - don't edit it mid-run.

**Why:** user wants real-photo motion instead of plain Ken Burns; nothing generated, every pixel from the real photo. [[user-radhika-windows-no-gpu]]
**How to apply:** warn the render-time cost before marking many shots ([[feedback-warn-tradeoffs-upfront]]); give clock ETAs ([[feedback-always-give-eta]]); if a render dies mid-shot under memory pressure just retry ([[feedback-retry-render-low-memory]]).
