"""Real 3D photo moves: MoGe-2 builds a 3D surface from the real photo, Blender flies a
slow camera through it (push / drift / rise). Nothing is generated -- every pixel is the
photo's own. visuals.py composites the frames and adds the film look.

Use in a brief:   {"kind": "bg", "src": "...", "move": "push"}      # or "drift" / "rise"
                  optional "move_dir": -1 to mirror a drift or rise

    render(canvas_png, frames_dir, frames, w, h, move)  -> True, or False if anything failed
                                                           (the caller then falls back to parallax)

Stage 1 (tools/photo3d_moge.py, .venv3d, ~15 s per photo, cached by picture content)
Stage 2 (tools/photo3d_blender.py, Blender 4.5 Workbench, one PNG per frame)
"""
import glob
import hashlib
import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
VENV3D = os.path.join(ROOT, ".venv3d", "Scripts", "python.exe")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
MESH_CACHE = os.path.join(ROOT, "models", "mesh_cache")
MOVES = ("push", "drift", "rise")


def available():
    return os.path.exists(VENV3D) and os.path.exists(BLENDER) and \
        os.path.exists(os.path.join(ROOT, "models", "moge2_vitl_normal", "model.pt"))


def _mesh(canvas_png, tokens, grid, cut):
    h = hashlib.sha1(open(canvas_png, "rb").read()).hexdigest()[:20]
    npz = os.path.join(MESH_CACHE, f"{h}_{grid}_{tokens}_{cut}_v2.npz")
    if not os.path.exists(npz):
        os.makedirs(MESH_CACHE, exist_ok=True)
        subprocess.run([VENV3D, "-I", os.path.join(TOOLS, "photo3d_moge.py"), canvas_png, npz + ".part.npz",
                        str(grid), str(tokens), str(cut)], check=True, capture_output=True, text=True)
        os.replace(npz + ".part.npz", npz)
    return npz


def render(canvas_png, frames_dir, frames, w, h, move, direction=1, base_w=None, tokens=1200, grid=512, cut=0.08):
    """base_w = canvas pixels that fill the frame width at zoom 1.0 (visuals.CANVAS_SCALE)."""
    try:
        if move not in MOVES:
            raise ValueError(f"unknown move {move!r} (use {', '.join(MOVES)})")
        if not available():
            raise FileNotFoundError("3D tools not installed (.venv3d / MoGe weights / Blender)")
        npz = _mesh(canvas_png, tokens, grid, cut)
        shutil.rmtree(frames_dir, ignore_errors=True)
        os.makedirs(frames_dir)
        from PIL import Image
        with Image.open(canvas_png) as im:
            base_w = base_w or im.width / 1.2
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.join(TOOLS, "photo3d_blender.py"), "--",
                            npz, canvas_png, frames_dir, str(frames), str(w), str(h), str(base_w), move, str(direction)],
                           capture_output=True, text=True)
        n = len(glob.glob(os.path.join(frames_dir, "*.png")))
        if r.returncode or n != frames:
            raise RuntimeError(f"blender wrote {n}/{frames} frames: {(r.stdout + r.stderr)[-400:]}")
        return True
    except Exception as e:  # noqa: BLE001 -- a 3D failure must never stop a film; the shot gets parallax instead
        print(f"[photo3d] {move} failed, using parallax: {e}")
        shutil.rmtree(frames_dir, ignore_errors=True)
        return False
