"""Padmanabhaswamy: remove the two Veo sparkles (bottom right) from the Flow clips, conform to 1920x1080 30 fps. usage: pm_clipclean.py <part>"""
import os, subprocess, sys
import cv2, numpy as np
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ["PATH"]
part = sys.argv[1]
P = rf"D:\Claude Project\Perumal\padmanabhaswamy-part{part}"
JOBS = {"1": {"Golden_light_slithers_across_floor_1245c48c.mp4": "pm1_C1_vault_light.mp4",
              "Vishnu_vision_above_temple_57cc5634_1080p.mp4": "pm1_C2_vishnu_vision.mp4",
              "Torch_beam_sweeps_mountains_of_2a37a439_1080p.mp4": "pm1_C3_gold_torch.mp4"}}[part]
os.makedirs(os.path.join(P, "clips_clean"), exist_ok=True)
for src, dst in JOBS.items():
    cap = cv2.VideoCapture(os.path.join(P, "FLow", src))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)); fps = cap.get(cv2.CAP_PROP_FPS)
    k = w / 1920.0
    m = np.zeros((h, w), np.uint8)
    for poly in ([(1704, 900), (1740, 864), (1776, 900), (1740, 936)], [(1758, 943), (1791, 908), (1824, 943), (1791, 977)]):
        cv2.fillPoly(m, [np.array([(int(x*k), int(y*k)) for x, y in poly], np.int32)], 255)
    m = cv2.dilate(m, np.ones((int(19*k)|1, int(19*k)|1), np.uint8))
    y0, y1, x0, x1 = int(840*k), int(1010*k), int(1660*k), int(1870*k)
    out = os.path.join(P, "clips_clean", dst)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                           "-vf", "scale=1920:1080:flags=lanczos,fps=30", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    while True:
        ok, fr = cap.read()
        if not ok: break
        fr[y0:y1, x0:x1] = cv2.inpaint(fr[y0:y1, x0:x1].copy(), m[y0:y1, x0:x1], 9, cv2.INPAINT_TELEA)
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait(); print(out, w, h, fps)
