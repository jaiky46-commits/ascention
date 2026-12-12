r"""Crop caption-free picture areas out of the long video's frames (frames\f_NNN.jpg = t/3+1) into stills\t<sec>.jpg.
Burned captions sit at y~955-1045 and the AI tag/credit at y<65 of 1080, so keep y 70..945 (875 px high, full width); the 9:16 window later pans over it."""
import cv2, os
P = r"D:\Claude Project\Perumal\thirukkadaiyur"
TS = [159,384,378,375,387,393,408,411,162,93,87,84,66,75,99,102,105,108,309,117, 168,219,177,180,183,186,189,192,213,156,210, 477,417,435,429,432,453,471,468,489,498,510, 255,276,240,261,267,297,225]
for t in sorted(set(TS)):
    n = t // 3 + 1
    img = cv2.imread(f"{P}/frames/f_{n:03d}.jpg")
    crop = img[70:945]
    big = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(big, (0, 0), 1.6)
    big = cv2.addWeighted(big, 1.5, blur, -0.5, 0)       # light unsharp after the 2x upscale
    cv2.imwrite(f"{P}/stills/t{t}.jpg", big, [cv2.IMWRITE_JPEG_QUALITY, 95])
print("ok", len(set(TS)))
