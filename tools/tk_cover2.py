r"""Thirukkadaiyur Short covers v2: the sharp poster layout of tk_short_render2 (1.4x window over a blurred fill) + the usual hook text.

    .venv\Scripts\python tools\tk_cover2.py <1|2|3|4>
"""
import os
import sys

import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tk_short_render2 as R  # noqa: E402  (also reads sys.argv[1])
from tk_cover import make_cover  # noqa: E402

LIFT = {"1": 120}   # px: keep the hook clear of the Shorts UI overlay (QC 2026-11-09)
COVER = {"1": (47, .30), "2": (118, .50), "3": (149, .50), "4": (91, .50)}


def main():
    n, fx = COVER[R.SID]
    frame = next(R.shot_frames(n, fx, fx, 1))
    base = os.path.join(R.PROJ, f"short-{R.SID}", "cover_base_poster.png")
    cv2.imwrite(base, frame)
    out = os.path.join(R.PROJ, f"short-{R.SID}", f"cover_short-{R.SID}_1080x1920.jpg")
    make_cover(base, (1080, 1920), R.T.SHORTS[int(R.SID)]["cover"], "திருக்கடையூர்", out, bias_x=0.5, bias_y=0.5,
               hook_lines=R.T.HOOK_LINES[R.SID], fs_scale=0.88, lift=LIFT.get(R.SID, 0))
    print("cover ->", out)


if __name__ == "__main__":
    main()
