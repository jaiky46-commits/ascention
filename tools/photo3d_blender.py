"""Stage 2 of tools/photo3d.py -- runs inside Blender (blender -b -P ...).

Builds the mesh from stage 1, textures it with the real photo (flat, unlit Workbench,
so every pixel is the photo's own colour) and flies a slow camera through it.
Writes one transparent PNG per frame; photo3d.py / visuals.py composite them.

    blender -b --factory-startup -P photo3d_blender.py -- npz photo outdir frames W H base_w move dir
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

npz, photo, outdir, frames, W, H, base_w, move, direction = sys.argv[sys.argv.index("--") + 1:]
frames, W, H, base_w, direction = int(frames), int(W), int(H), float(base_w), float(direction)

bpy.ops.wm.read_factory_settings(use_empty=True)  # no starter cube / light / camera

d = np.load(npz)
pts, face_ok = d["pts"], d["face_ok"]
gh, gw = pts.shape[:2]
cw, ch = [int(v) for v in d["size"]]
zmed, z5 = float(d["zmed"]), float(d["z5"])

# ---- mesh -------------------------------------------------------------------------------
uv = np.stack(np.meshgrid(d["u"], d["v"]), axis=-1).reshape(-1, 2).astype(np.float32)


def add_mesh(mask, name, scale=1.0):
    ii, jj = np.nonzero(mask)
    a = ii * gw + jj
    faces = np.stack([a, a + 1, a + gw + 1, a + gw], axis=1)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata((pts.reshape(-1, 3) * scale).tolist(), [], faces.tolist())
    layer = mesh.uv_layers.new(name="uv")
    layer.data.foreach_set("uv", uv[faces.ravel()].ravel())
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj

# ---- the real photo as an unlit texture -------------------------------------------------
img = bpy.data.images.load(photo)
img.colorspace_settings.name = "sRGB"
mat = bpy.data.materials.new("photo")
mat.use_nodes = True
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image, tex.interpolation, tex.extension = img, "Linear", "EXTEND"
nt = mat.node_tree
emit, out = nt.nodes.new("ShaderNodeEmission"), nt.nodes.get("Material Output")
nt.links.new(tex.outputs["Color"], emit.inputs["Color"])  # emission 1.0 = the photo's own colour, unlit
nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
nt.nodes.active = tex
front = add_mesh(face_ok, "photo")  # cut at depth jumps: no rubber sheet between a statue and its wall
front.data.materials.append(mat)
# an uncut copy a hair further from the camera (same view, scaled about it): where the front mesh was
# cut, the gap shows stretched photo texture instead of a hole
if "face_all" in d.files:
    back = add_mesh(d["face_all"], "photo_back", scale=1.004)
    back.data.materials.append(mat)

sc = bpy.context.scene
ENGINE = os.environ.get("P3D_ENGINE", "BLENDER_EEVEE_NEXT")
sc.render.engine = ENGINE
if ENGINE == "CYCLES":
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "CPU", 4, False
    sc.cycles.max_bounces = 0
elif hasattr(sc, "eevee"):
    sc.eevee.taa_render_samples = 4
sc.render.film_transparent = True
sc.view_settings.view_transform, sc.view_settings.look = "Standard", "None"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"

# ---- camera that sees exactly the middle 1/1.2 of the photo at zoom 1 --------------------
s = W / base_w  # output px per photo px
cam_data = bpy.data.cameras.new("cam")
cam_data.sensor_fit, cam_data.sensor_width = "HORIZONTAL", 36.0
cam_data.lens = float(d["fx_px"]) * s / W * 36.0
px = float(d["cx_px"]) * s - (cw * s - W) / 2
py = float(d["cy_px"]) * s - (ch * s - H) / 2
cam_data.shift_x, cam_data.shift_y = (px - W / 2) / W, -(py - H / 2) / W
cam_data.clip_start, cam_data.clip_end = 0.01, 10000
cam = bpy.data.objects.new("cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam

# travel is a fraction of the scene's depth, but never more than a share of the nearest
# surface, so the camera cannot fly into the foreground
push = min(0.16 * zmed, 0.40 * z5)
side = min(0.022 * zmed, 0.06 * z5)  # small: a close subject smears into streaks if the camera slides far
focus = Vector((0, zmed, 0))

for i in range(frames):
    t = i / max(1, frames - 1)
    t = t * t * (3 - 2 * t)
    if move == "push":
        cam.location = Vector((0, push * t, 0))
        cam.rotation_euler = (math.pi / 2, 0, 0)
    else:
        e = (2 * t - 1) * direction
        cam.location = Vector((side * e, 0, 0)) if move == "drift" else Vector((0, 0, side * (t * 2 - 1) * 0.6 * direction))
        cam.rotation_euler = (focus - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{outdir}/{i + 1:05d}.png"
    bpy.ops.render.render(write_still=True)
print("photo3d_blender: done", frames)
