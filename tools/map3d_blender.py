"""Runs inside Blender (blender -b --factory-startup -P map3d_blender.py -- npz spec.json outdir).
Builds a terrain mesh from a height grid + baked vertex colours (hillshade already in the colours), adds pins / drawn paths / rings
from the spec, flies a camera along the spec's keyframes and writes one PNG per frame (Workbench, flat light = the baked colours are final).
Also writes labels.json: the screen position of each label at the LAST frame (camera holds still there)."""
import json, math, os, sys
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

npz, specp, outdir = sys.argv[sys.argv.index("--") + 1:][:3]
S = json.load(open(specp, encoding="utf8"))
D = np.load(npz)
H, RGB = D["h"], D["rgb"]            # H: metres (n x n), RGB: 0..1 sRGB (n x n x 3)
n = H.shape[0]
half, exag = S["half_km"], S["exag"]
FPS, W, HH = 30, S["w"], S["h"]
frames = int(round(S["secs"] * FPS))
os.makedirs(outdir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def lin(c):
    if isinstance(c, str):
        c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [float(x) ** 2.2 for x in c]


def make_obj(name, verts, faces, rgb):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ca = mesh.color_attributes.new("c", "FLOAT_COLOR", "POINT")
    cols = np.zeros((len(verts), 4), np.float32)
    cols[:, 3] = 1
    cols[:, :3] = np.asarray(rgb, np.float32).reshape(-1, 3) ** 2.2 if not isinstance(rgb, str) and np.ndim(rgb) > 1 else lin(rgb)
    ca.data.foreach_set("color", cols.ravel())
    ob = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(ob)
    return ob


# ---- terrain ------------------------------------------------------------------------------
xs = np.linspace(-half, half, n)
X, Y = np.meshgrid(xs, xs)
Z = np.maximum(H, S.get("sea_level", 0.0)) / 1000.0 * exag
Zs = np.where(H < 0, np.maximum(H, -400) / 1000.0 * exag * 0.25, Z)     # sea floor shown shallow, not as a trench
verts = np.stack([X, Y, Zs], -1).reshape(-1, 3).tolist()
idx = np.arange(n * n).reshape(n, n)
faces = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1).tolist()
make_obj("terrain", verts, faces, RGB.reshape(-1, 3))


def ground(x, y):
    i = int(round((x + half) / (2 * half) * (n - 1)))
    j = int(round((y + half) / (2 * half) * (n - 1)))
    i, j = min(max(i, 0), n - 1), min(max(j, 0), n - 1)
    return float(Zs[j, i])


def pillar(name, x, y, h, r, color, t_in, dur=0.6):
    z0 = ground(x, y)
    seg = 10
    vs, fs = [], []
    for k in range(seg):
        a, b = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        vs += [(x + r * math.cos(a), y + r * math.sin(a), z0), (x + r * math.cos(b), y + r * math.sin(b), z0),
               (x + r * math.cos(b) * 0.35, y + r * math.sin(b) * 0.35, z0 + h), (x + r * math.cos(a) * 0.35, y + r * math.sin(a) * 0.35, z0 + h)]
        fs.append([4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3])
    ob = make_obj(name, vs, fs, color)
    ob.location = (x, y, z0); ob.scale = (1, 1, 1)
    # grow from the ground: scale about its own base point
    for v in ob.data.vertices:
        v.co.x -= x; v.co.y -= y; v.co.z -= z0
    ob.scale = (0.001, 0.001, 0.001)
    ob.keyframe_insert("scale", frame=max(1, int(t_in * FPS)))
    ob.scale = (1, 1, 1)
    ob.keyframe_insert("scale", frame=max(2, int((t_in + dur) * FPS)))
    # head: a bright ball
    return ob


def ball(name, x, y, h, r, color, t_in, dur=0.6):
    z0 = ground(x, y)
    mesh = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=r)
    bm.to_mesh(mesh); bm.free()
    ca = mesh.color_attributes.new("c", "FLOAT_COLOR", "POINT")
    cols = np.zeros((len(mesh.vertices), 4), np.float32); cols[:, 3] = 1; cols[:, :3] = lin(color)
    ca.data.foreach_set("color", cols.ravel())
    ob = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(ob)
    ob.location = (x, y, z0 + h)
    ob.scale = (0.001, 0.001, 0.001); ob.keyframe_insert("scale", frame=max(1, int(t_in * FPS)))
    ob.scale = (1, 1, 1); ob.keyframe_insert("scale", frame=max(2, int((t_in + dur) * FPS)))
    return ob


def strip(name, pts, width, color, t0, t1, lift=0.02, chunks=14):
    """A ribbon that follows the ground, revealed piece by piece between t0 and t1 (looks drawn)."""
    m = len(pts)
    per = max(1, (m - 1) // chunks)
    for c0 in range(0, m - 1, per):
        seg = pts[c0:min(m, c0 + per + 1)]
        if len(seg) < 2:
            continue
        vs, fs = [], []
        for k, (x, y) in enumerate(seg):
            if k < len(seg) - 1:
                dx, dy = seg[k + 1][0] - x, seg[k + 1][1] - y
            else:
                dx, dy = x - seg[k - 1][0], y - seg[k - 1][1]
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L * width / 2, dx / L * width / 2
            z = ground(x, y) + lift
            vs += [(x + nx, y + ny, z), (x - nx, y - ny, z)]
            if k:
                fs.append([2 * k - 2, 2 * k - 1, 2 * k + 1, 2 * k])
        ob = make_obj(f"{name}{c0}", vs, fs, color)
        t = t0 + (t1 - t0) * c0 / max(1, m - 1)
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1)
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=max(2, int(t * FPS)))


for i, p in enumerate(S.get("pins", [])):
    pillar(f"pin{i}", p["x"], p["y"], p["h"], p["r"], p["color"], p["t"])
    ball(f"ball{i}", p["x"], p["y"], p["h"], p["r"] * 1.5, p.get("ball", "#fff6c8"), p["t"] + 0.3)
for i, s in enumerate(S.get("strips", [])):
    strip(f"strip{i}", s["pts"], s["w"], s["color"], s["t0"], s["t1"], s.get("lift", 0.03))

# ---- camera -----------------------------------------------------------------------------------
cam = bpy.data.cameras.new("cam"); cam.lens = S.get("lens", 28); cam.clip_start = 0.05; cam.clip_end = 5000
cob = bpy.data.objects.new("cam", cam); sc.collection.objects.link(cob); sc.camera = cob
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
con = cob.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
kf = S["cam"]


def sm(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def at(t):
    for a, b in zip(kf, kf[1:]):
        if a["t"] <= t <= b["t"]:
            u = sm((t - a["t"]) / max(1e-6, b["t"] - a["t"]))
            return [a["pos"][k] + (b["pos"][k] - a["pos"][k]) * u for k in range(3)], [a["look"][k] + (b["look"][k] - a["look"][k]) * u for k in range(3)]
    last = kf[-1]
    return last["pos"], last["look"]


for f in range(1, frames + 1):
    p, l = at((f - 1) / FPS)
    cob.location = p; tgt.location = l
    cob.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f)

# ---- render -----------------------------------------------------------------------------------
sc.render.engine = "BLENDER_WORKBENCH"
sc.render.resolution_x, sc.render.resolution_y = W, HH
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
sh = sc.display.shading
sh.light = "FLAT"; sh.color_type = "VERTEX"; sh.show_cavity = False; sh.show_object_outline = False
sc.display.render_aa = "8"
sc.world = bpy.data.worlds.new("w"); sc.world.color = lin(S.get("bg", [0.03, 0.10, 0.12]))
sc.render.film_transparent = False
sc.frame_start, sc.frame_end = 1, frames
sc.render.filepath = os.path.join(outdir, "f_")
bpy.ops.render.render(animation=True)

# ---- label screen positions at the last frame ----------------------------------------------------
sc.frame_set(frames)
out = []
for lb in S.get("labels", []):
    v = world_to_camera_view(sc, cob, Vector((lb["x"], lb["y"], ground(lb["x"], lb["y"]) + lb.get("up", 0.0))))
    out.append({"text": lb["text"], "px": v.x * W, "py": (1 - v.y) * HH, "t": lb["t"], "style": lb.get("style", "pin"), "dpx": lb.get("dpx", 0), "dpy": lb.get("dpy", 0)})
json.dump(out, open(os.path.join(outdir, "labels.json"), "w", encoding="utf8"), ensure_ascii=False)
print("MAP3D_DONE", frames)
