"""Stage 1 of tools/photo3d.py -- runs in .venv3d (torch + MoGe-2, CPU).

Reads a photo, asks MoGe-2 (MIT) for a per-pixel 3D point map, thins it to a mesh
grid and writes everything Blender needs to an .npz. Nothing is generated: the
geometry is only a surface for the real pixels to sit on.

    python photo3d_moge.py <photo.png> <out.npz> [grid=512] [tokens=1200] [cut=0.08]
"""
import os
import sys

import cv2
import numpy as np
import torch
from moge.model.v2 import MoGeModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS = os.path.join(ROOT, "models", "moge2_vitl_normal", "model.pt")


def main(photo, out_npz, grid=512, tokens=1200, cut=0.08):
    torch.set_num_threads(max(1, (os.cpu_count() or 4) - 2))  # leave two cores for the rest of the PC
    model = MoGeModel.from_pretrained(WEIGHTS).eval()
    img = cv2.cvtColor(cv2.imread(photo, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    x = torch.tensor(img / 255.0, dtype=torch.float32).permute(2, 0, 1)
    with torch.no_grad():
        out = model.infer(x, num_tokens=int(tokens), use_fp16=False)
    p, m, k = out["points"].numpy(), out["mask"].numpy(), out["intrinsics"].numpy()
    h, w = m.shape

    # thin to a grid by *sampling* (not averaging: averaging across a depth edge makes flying points)
    step = max(h, w) / grid
    ys = np.minimum(((np.arange(int(h / step)) + 0.5) * step).astype(int), h - 1)
    xs = np.minimum(((np.arange(int(w / step)) + 0.5) * step).astype(int), w - 1)
    P = p[np.ix_(ys, xs)]
    M = m[np.ix_(ys, xs)]
    z = P[..., 2]

    # MoGe is x right, y down, z forward (OpenCV); Blender is x right, y forward, z up
    pts = np.stack([P[..., 0], P[..., 2], -P[..., 1]], axis=-1).astype(np.float32)

    # drop quads that span a depth jump (a stretched "rubber sheet" is what makes 3D photos look boxy);
    # the soft background plate shows through the gap instead
    zc = np.stack([z[:-1, :-1], z[:-1, 1:], z[1:, 1:], z[1:, :-1]])
    mc = M[:-1, :-1] & M[:-1, 1:] & M[1:, 1:] & M[1:, :-1]
    zmin = np.maximum(zc.min(0), 1e-6)
    face_ok = mc & ((zc.max(0) - zc.min(0)) / zmin < float(cut))

    zv = z[M]
    np.savez_compressed(
        out_npz, pts=pts, face_ok=face_ok, face_all=mc,
        u=((xs + 0.5) / w).astype(np.float32), v=(1 - (ys + 0.5) / h).astype(np.float32),
        fx_px=np.float32(k[0, 0] * w), fy_px=np.float32(k[1, 1] * h),
        cx_px=np.float32(k[0, 2] * w), cy_px=np.float32(k[1, 2] * h),
        size=np.int32([w, h]), zmed=np.float32(np.median(zv)), z5=np.float32(np.percentile(zv, 5)),
    )
    print(f"mesh {pts.shape[1]}x{pts.shape[0]}, faces kept {face_ok.mean():.1%}, "
          f"depth {zv.min():.2f}..{zv.max():.2f} (median {np.median(zv):.2f})")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], *[float(v) if i == 2 else int(v) for i, v in enumerate(a[2:])])
