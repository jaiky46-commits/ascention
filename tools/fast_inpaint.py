"""Fast LaMa watermark removal: crops a window around the mark, inpaints only that, pastes it back.
Same result as flow-auto's inpaint (every pixel outside the box stays identical) but ~1 s/image instead of ~50 s.
usage: python fast_inpaint.py <outdir> <WxH+X+Y> <img1> <img2> ..."""
import sys, re
from pathlib import Path
import numpy as np, torch
from PIL import Image

out_dir = Path(sys.argv[1]); out_dir.mkdir(parents=True, exist_ok=True)
bw, bh, bx, by = (int(g) for g in re.fullmatch(r"(\d+)x(\d+)\+(\d+)\+(\d+)", sys.argv[2]).groups())
srcs = sys.argv[3:]
FEATHER, WIN, MOD = 6, 512, 8
model = torch.jit.load(str(Path.home() / ".cache" / "lama" / "big-lama.pt"), map_location="cpu"); model.eval()


def to_t(a):
    a = a.astype(np.float32) / 255
    a = a[np.newaxis, ...] if a.ndim == 2 else np.transpose(a, (2, 0, 1))
    ph, pw = (-a.shape[1]) % MOD, (-a.shape[2]) % MOD
    a = np.pad(a, ((0, 0), (0, ph), (0, pw)), mode="symmetric")
    return torch.from_numpy(a).unsqueeze(0)


for i, s in enumerate(srcs):
    img = Image.open(s).convert("RGB"); W, H = img.size; arr = np.array(img)
    cx, cy = bx + bw // 2, by + bh // 2
    x0w, y0w = max(0, min(W - WIN, cx - WIN // 2)), max(0, min(H - WIN, cy - WIN // 2))
    win = arr[y0w:y0w + WIN, x0w:x0w + WIN]
    mask = np.zeros(win.shape[:2], np.uint8)
    mx0, my0 = max(0, bx - FEATHER - x0w), max(0, by - FEATHER - y0w)
    mx1, my1 = min(WIN, bx + bw + FEATHER - x0w), min(WIN, by + bh + FEATHER - y0w)
    mask[my0:my1, mx0:mx1] = 255
    with torch.inference_mode():
        res = model(to_t(win), (to_t(mask) > 0) * 1)
    res = np.clip(res[0].permute(1, 2, 0).numpy() * 255, 0, 255).astype(np.uint8)[:WIN, :WIN]
    final = arr.copy()
    final[y0w + my0:y0w + my1, x0w + mx0:x0w + mx1] = res[my0:my1, mx0:mx1]
    Image.fromarray(final).save(out_dir / Path(s).name)
    print(i + 1, len(srcs), Path(s).name, flush=True)
print("DONE", flush=True)
