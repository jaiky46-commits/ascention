# -*- coding: utf-8 -*-
r"""Palani Part 1 Short covers: poster frame of the hero picture + the usual 2-line "?!" hook (tk_cover.make_cover).
    .venv\Scripts\python tools\palani_cover.py palani-part1-short-N"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2
import palani_short as P
from tk_cover import make_cover

HOOK = {"1": ["கோபித்துக்", "கொண்ட கடவுள்?!"], "2": ["காவடி எப்படிப்", "பிறந்தது?!"], "3": ["போகர் எப்போது", "வாழ்ந்தார்?!"], "4": ["நச்சு", "மருந்தாகுமா?!"]}
HERO = {"1": ("bb5386b0", .50), "2": ("TH:5442615f", .50), "3": ("09715040", .50), "4": ("da118d3b", .50)}


def main():
    n = P.SLUG[-1]
    idx, fx = HERO[n]
    frame = next(P.shot_frames(idx, fx, fx, 1))
    base = os.path.join(P.WORK, "cover_base_poster.png")
    cv2.imwrite(base, frame)
    out = os.path.join(P.PROJ, f"cover_short-{n}_1080x1920.jpg")
    make_cover(base, (1080, 1920), " ".join(HOOK[n]), "பழனி", out, bias_x=0.5, bias_y=0.5, hook_lines=HOOK[n], fs_scale=0.88, lift=120)
    print("cover ->", out)


if __name__ == "__main__":
    main()
