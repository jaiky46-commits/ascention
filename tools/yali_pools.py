# -*- coding: utf-8 -*-
"""yali-part1: ordered picture pools per chapter for tools/ascension_render.py (imported by palani_pools.py).
Keys are the alphabetical index of the Flow file in D:\\Claude Project\\Ascension\\yali-part1\\Flow (104 stills; the folder is final - do not add files
or the indices shift).  Alternate versions of one prompt ("(1)" files) are placed in different chapters or far apart.
Every picture is used once; the first 24 s are 3 Flow animation clips (inserts), so their first-frame still (26) is left out."""

CHAP_KEYS = ['HOOK', 'PROMISE', 'POETS', 'LION', 'TYPES', 'WHERE', 'GUARD', 'SIZE', 'EAT', 'WORLD', 'RIDER', 'KNOW', 'END']

POOLS = {"yali-part1": {
    'HOOK': [28, 55, 12, 27],
    'PROMISE': [50, 58, 2, 31],
    'POETS': [54, 53, 0, 21, 20, 18, 60, 34, 32],
    'LION': [10, 48, 47, 1, 33, 3, 67],
    'TYPES': [8, 24, 25, 7, 9, 70, 11],
    'WHERE': [49, 13, 79, 26, 57, 65, 61, 72, 74, 30],
    'GUARD': [71, 15, 14, 75, 51],
    'SIZE': [23, 85, 19, 84, 17, 86, 45, 82, 83, 35],
    'EAT': [43, 87, 36, 88, 80, 90, 37, 42, 89, 40, 44, 91, 81, 38, 76, 39, 41],
    'WORLD': [29, 63, 66, 4, 5],
    'RIDER': [59, 68, 56, 78],
    'KNOW': [73, 52, 69, 62],
    'END': [46, 6, 77, 16],
}}

TRAD, REC = "#c9822b", "#2f8f5b"
CHIPS = {"POETS": ("சங்க இலக்கியம்", REC), "LION": ("ஒரு கருத்து", TRAD), "WHERE": ("சிற்பங்கள் சொல்வது", REC),
         "SIZE": ("கற்பனைச் சிந்தனை", TRAD), "EAT": ("கற்பனைச் சிந்தனை", TRAD), "RIDER": ("சிற்பங்கள் சொல்வது", REC)}
