"""Depth for the small parallax drift on ordinary photos.

Depth Anything V2 Small (Apache 2.0), ONNX, on the CPU -- it never competes with
the GPU or with a long render. The depth map only steers a few pixels of camera
drift (see visuals._render_smooth); no pixel is generated, everything on screen
is still the real photo.

    depth_map("photo.jpg")  -> float32 HxW in 0..1 (1 = nearest), cached as .npy
    python tools/depth.py photo.jpg   # writes photo.depth.png to eyeball it

Returns None (and the caller falls back to the plain zoom) if onnxruntime or
the model file is missing -- a missing model must never stop a render.
"""
import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "models", "depth_anything_v2_small", "onnx", "model.onnx")
CACHE = os.path.join(ROOT, "models", "depth_cache")
SIZE = 518  # network input; must be a multiple of 14
_SESSION = {}


def _session():
    if "s" not in _SESSION:
        try:
            import onnxruntime as ort
            if not os.path.exists(MODEL):
                raise FileNotFoundError(MODEL)
            so = ort.SessionOptions()
            so.intra_op_num_threads = 2  # leave the other cores to ffmpeg / the render
            _SESSION["s"] = ort.InferenceSession(MODEL, so, providers=["CPUExecutionProvider"])
        except Exception as e:  # noqa: BLE001
            print(f"[depth] unavailable ({e}); plain zoom will be used")
            _SESSION["s"] = None
    return _SESSION["s"]


def depth_map(image_path, size=None):
    """Relative depth, 0..1, 1 = nearest. `size` = (w, h) to resize the result to."""
    import cv2
    import numpy as np
    st = os.stat(image_path)
    key = hashlib.sha1(f"{os.path.abspath(image_path)}|{st.st_size}|{st.st_mtime_ns}".encode()).hexdigest()[:20]
    os.makedirs(CACHE, exist_ok=True)
    npy = os.path.join(CACHE, key + ".npy")
    if os.path.exists(npy):
        d = np.load(npy)
    else:
        s = _session()
        if s is None:
            return None
        img = cv2.imread(image_path, cv2.IMREAD_COLOR)
        if img is None:
            return None
        rgb = cv2.cvtColor(cv2.resize(img, (SIZE, SIZE), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB)
        x = rgb.astype(np.float32) / 255.0
        x = (x - np.float32([0.485, 0.456, 0.406])) / np.float32([0.229, 0.224, 0.225])
        x = x.transpose(2, 0, 1)[None].astype(np.float32)
        out = s.run(None, {s.get_inputs()[0].name: x})[0]
        d = np.squeeze(out).astype(np.float32)
        lo, hi = np.percentile(d, 1), np.percentile(d, 99)
        d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1)  # model output is inverse depth: big = near
        np.save(npy, d)
    if size is not None:
        d = cv2.resize(d, size, interpolation=cv2.INTER_CUBIC)
    return d


if __name__ == "__main__":
    import cv2
    import numpy as np
    src = sys.argv[1]
    d = depth_map(src)
    if d is None:
        sys.exit("no depth (see message above)")
    out = os.path.splitext(src)[0] + ".depth.png"
    cv2.imwrite(out, (d * 255).astype(np.uint8))
    print(out, d.shape, float(d.min()), float(d.max()))
