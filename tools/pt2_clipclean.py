"""Part 2: remove Veo sparkles (two 4-point stars, bottom right) from the two Flow clips, conform to 30 fps."""
import os, subprocess, sys
import cv2, numpy as np
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ["PATH"]
P = r"D:\Claude Project\Perumal\parthasarathy-part2"
JOBS = {"Garuda_dives_through_storm_clouds_5e79419e_1080p.mp4": "pt2_clipA1_garuda.mp4",
        "Eyes_open_in_calm_gaze_8f3dadbd_1080p.mp4": "pt2_clipA2_eyes.mp4"}
m = np.zeros((1080, 1920), np.uint8)
for poly in ([(1704, 900), (1740, 864), (1776, 900), (1740, 936)], [(1758, 943), (1791, 908), (1824, 943), (1791, 977)]):
    cv2.fillPoly(m, [np.array(poly, np.int32)], 255)
m = cv2.dilate(m, np.ones((19, 19), np.uint8))
for src, dst in JOBS.items():
    cap = cv2.VideoCapture(os.path.join(P, "Flow", src))
    out = os.path.join(P, "clips_clean", dst)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "24", "-i", "-",
                           "-vf", "fps=30", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        y0, y1, x0, x1 = 840, 1010, 1660, 1870
        roi = cv2.inpaint(fr[y0:y1, x0:x1].copy(), m[y0:y1, x0:x1], 9, cv2.INPAINT_TELEA)
        fr[y0:y1, x0:x1] = roi
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    print(out)
