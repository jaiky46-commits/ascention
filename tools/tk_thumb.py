import cv2, sys, os
sys.path.insert(0, "tools")
from tk_cover import make_cover
P = r"D:\Claude Project\Perumal\thirukkadaiyur"
img = cv2.imread(f"{P}/frames/f_{105 // 3 + 1:03d}.jpg")
crop = cv2.resize(img[100:940, 0:1493], (2560, 1440), interpolation=cv2.INTER_LANCZOS4)       # 16:9, no burned caption / AI chip
cv2.imwrite(f"{P}/thumb_base.jpg", crop, [cv2.IMWRITE_JPEG_QUALITY, 95])
make_cover(f"{P}/thumb_base.jpg", (1280, 720), "x", "திருக்கடையூர்", f"{P}/thirukkadaiyur_long.thumb.jpg", hook_lines=["மரணத்தை","உதைத்தவர்?!"])
print("ok")
