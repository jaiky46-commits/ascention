# -*- coding: utf-8 -*-
"""Picture plans for the 7 two-minute Ascension Shorts (Meenakshi V1 x4, Arupadai V2 x3).
One entry per spoken row of the md table: the list of CUE_FILES keys (V1_final / V2_final) shown during that row, in order.
Every key is used once in the whole set of 7 Shorts (checked by tools/viral200k_short_render.py --plan).
V1 keys are written as bare numbers (6 -> 'V1-006'); V2 keys are the cue ids ('034b')."""

SHORTS = {
    "meenakshi-short-2m-lamp": dict(
        V="V1", md="V1_SHORT_2m1_lamp", chip_rows=([3, 4, 5], "கோயில் மரபு"),
        rows=[[133, 6], [5, 14], [41, 47], [7, 86], [55, 68], [11, 83], [2, 4], [126, 1], [75, 80], [138, 127], [137]]),
    "meenakshi-short-2m-wall": dict(
        V="V1", md="V1_SHORT_2m2_wall", chip_rows=([4, 5, 6, 7], "கோயில் மரபு"),
        rows=[[131, 78], [38, 36], [44, 42], [3, 48], [49, 50], [52, 31], [53, 57], [96, 136], [46, 123], [100, 135], [130]]),
    "meenakshi-short-2m-record": dict(
        V="V1", md="V1_SHORT_2m3_record", chip_rows=None,
        rows=[[76, 21], [37, 63], [40, 116], [72, 115], [71, 70], [73, 74], [88, 129], [82, 77], [118, 117], [121]]),
    "meenakshi-short-2m-silence": dict(
        V="V1", md="V1_SHORT_2m4_silence", chip_rows=None,
        rows=[[69, 10], [17, 32], [35], [58, 64], [62, 28, 16], [23, 33], [26, 12], [95, 93], [105, 108], [132, 92], [99, 97], [134]]),
    "arupadai-short-2m-thiruthani-elephant": dict(
        V="V2", md="V2_SHORT_2m2_thiruthani_elephant", chip_rows=None,
        rows=[["056", "063b"], ["069", "065"], ["068", "069b"], ["036", "058"], ["025", "100b"], ["088", "077"], ["023", "100g"],
              ["106", "080"], ["042", "072"], ["012", "100h"], ["094c"]]),
    "arupadai-short-2m-first-house-wedding": dict(
        V="V2", md="V2_SHORT_2m3_first_house_wedding", chip_rows=None,
        rows=[["037", "027"], ["035", "045"], ["028", "044"], ["026", "110f"], ["032", "034"], ["030"], ["031", "034b"], ["033", "103"],
              ["114", "115"], ["110g", "111"], ["019", "021"], ["022", "115b"], ["118"]]),
    "arupadai-short-2m-palani-foot": dict(
        V="V2", md="V2_SHORT_2m4_palani_foot", chip_rows=None,
        rows=[["055b", "046"], ["055", "097"], ["048", "078"], ["050"], ["049", "060"], ["062", "047"], ["084", "059"], ["105b", "099"],
              ["107", "054"], ["076", "095"], ["098c", "091c"], ["119"]]),
}
# the manifest / md stem of each Short (voice manifests are manifests/<md>.json)


def key(V, k):
    return f"V1-{k:03d}" if V == "V1" else str(k)


def flat(slug):
    s = SHORTS[slug]
    return [[key(s["V"], k) for k in r] for r in s["rows"]]


# Commons photos that are a representative stand-in, not the place named in the line
STANDINS = {
    "V1": {"V1-040", "V1-071", "V1-079", "V1-082", "V1-076", "V1-098", "V1-037", "V1-093"},
    "V2": {"020", "025", "078", "082", "091", "091b", "091c", "097", "098b", "098c", "099", "104", "106b", "107b", "107c", "116", "117", "093",
           "100e", "100g"},
}
