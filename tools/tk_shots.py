r"""Thirukkadaiyur: one sharp mid-shot frame per cut of the long video -> thirukkadaiyur\shots\sNNN.jpg + labelled contact sheets."""
import cv2, json
from PIL import Image, ImageDraw
P = r"D:\Claude Project\Perumal\thirukkadaiyur"
cuts = [0.0] + [float(x) for x in open(P + r"\cuts.txt").read().split()]
cap = cv2.VideoCapture(r"C:\Users\Radhika\Downloads\thirukkadaiyur_long.mp4")
fps = cap.get(cv2.CAP_PROP_FPS)
ends = cuts[1:] + [606.0]
meta = []
for i, (a, b) in enumerate(zip(cuts, ends)):
    best = None
    for f in (0.4, 0.5, 0.6):
        t = a + (b - a) * f
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
        ok, img = cap.read()
        if not ok:
            continue
        s = cv2.Laplacian(cv2.cvtColor(img[70:945], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
        if best is None or s > best[0]:
            best = (s, t, img)
    s, t, img = best
    cv2.imwrite(f"{P}\shots\s{i:03d}.jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 95])
    meta.append((i, round(a, 1), round(b, 1), round(t, 1), round(s)))
json.dump(meta, open(P + r"\shots\meta.json", "w"))
for k in range(0, len(meta), 20):
    sheet = Image.new("RGB", (5 * 384, 4 * 216))
    d = ImageDraw.Draw(sheet)
    for j, m in enumerate(meta[k:k + 20]):
        im = Image.open(f"{P}\shots\s{m[0]:03d}.jpg").crop((0, 70, 1920, 945)).resize((384, 216))
        x, y = (j % 5) * 384, (j // 5) * 216
        sheet.paste(im, (x, y))
        d.rectangle((x, y, x + 78, y + 20), fill=(0, 0, 0))
        d.text((x + 4, y + 4), f"#{m[0]} {m[3]}s", fill=(255, 255, 0))
    sheet.save(f"{P}\shots\sheet{k // 20:02d}.jpg", quality=88)
print(len(meta))
