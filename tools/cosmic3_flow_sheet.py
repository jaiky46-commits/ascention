"""Contact sheet of downloaded Ep3 Flow images (Downloads/ep3flow) to check each against its prompt."""
import glob, os, re, sys
from PIL import Image, ImageDraw
D = os.path.join(os.environ["USERPROFILE"], "Downloads", os.environ.get("EP3DIR", "ep3flow"))
fs = sorted(glob.glob(os.path.join(D, "*.webp")) + glob.glob(os.path.join(D, "*.jpg")) + glob.glob(os.path.join(D, "*.png")),
            key=lambda f: int(re.match(r"(\d+)", os.path.basename(f)).group(1)))
lo, hi = int(sys.argv[1]), int(sys.argv[2])
fs = [f for f in fs if lo <= int(re.match(r"(\d+)", os.path.basename(f)).group(1)) <= hi]
cols, tw, th = 3, 420, 236
rows = (len(fs) + cols - 1) // cols
S = Image.new("RGB", (cols * tw, rows * (th + 34)), (25, 25, 25)); d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); sz = im.size; im.thumbnail((tw, th))
    x, y = (i % cols) * tw, (i // cols) * (th + 34)
    S.paste(im, (x, y)); d.text((x + 3, y + th + 2), os.path.basename(f)[:58] + " %dx%d" % sz, fill=(255, 255, 0))
S.save(sys.argv[3]); print(len(fs))
