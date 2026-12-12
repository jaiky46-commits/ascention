# -*- coding: utf-8 -*-
"""palani-part1 v2: ordered picture pools per chapter for tools/ascension_render.py.
Flow images are referenced by the 8-hex hash that ends the Flow file name (stable when files are added); Commons photos by the 6-char file-name prefix.
Every picture appears in exactly one pool, once.  The renderer stops if one is repeated.  (v1 index-based pools: palani_pools.py.bak_v1)"""

CHAP_KEYS = ['HOOK', 'WHERE', 'WONDER 1', 'WONDER 2', 'WONDER 3', 'WONDER 4', 'WONDER 4a', 'WONDER 4b', 'WONDER 4c', 'WONDER 4d', 'WONDER 5', 'CLIFFHANGER']

POOLS = {"palani-part1": {
    'HOOK': ['b0c66c37', 'da118d3b', 'f0c3f9fc', '364f0888', '09715040', '7baebd23', 'dda741aa', 'f14fc857', '0aac56b3', '8dd6402a', '7697adc2', 'd132597e', '08a62367', '470270b2', '98ef3d1a', '190ee743'],
    'WHERE': ['a73f5c61', '08_023', '2cd3f91e', '7b587406', '13189f56', '58591a06', '4439d8f7'],
    'WONDER 1': ['1a45a00a', 'f43ca090', '4905ccaf', '03f17bce', '278c3c01', 'a3c7e7bc', '63919bf6', 'dac28225', 'd965171d', '61afe174', 'b4e561cd', 'd2c59401', 'bb5386b0', 'b0179fb6', '9e7f6ebd', 'e4c25abd', 'd24202f3', '1109a1c3', 'ff53248a'],
    'WONDER 2': ['67f2a91f', '5df514ec', '87042f80', '07458cbb', '42ca9b67', 'f26143e7', '55605b78', '06c3e977', '18d6a630', 'd8e5cda2', '7e49c7bb', 'c08935f2', 'e839cded', 'f619d9e3', '01_006', '697745c3', 'e33c7de1', '25ad482e', '7100c9df', '075de29b'],
    'WONDER 3': ['9cc975c2', 'f61c8ce5', 'a8f84611', '696eff94', '01_003', '31b9be61', '06_004', '0fd9b4b5', '38ca1492', '41a11241', '06_009', '6b1d233b', 'fc760687'],
    'WONDER 4': ['db6b808b', '8fb89eee', 'e1ce5d51', 'ba22d89a', 'd502e126', 'a195ae5e', '19cfe2cc', '3747e805', '225f5650', '5df73fe3', '70eb053d', 'cb697a8e', '167ee3d8', 'fa491829', '27c1a012', '8767a773', '859c226b', '08aa325b', '067f2cf8', 'a6e9ca5a', '01_001', 'e724feb4', '01_002', '08_015'],
    'WONDER 4a': ['cacbfae3', '9861e7fd', '06abca0c', '06_010', '15d02960', '08_021', '8bb62e35'],
    'WONDER 4b': ['286ce3f4', '59794771', '26d29de9', '08_024', 'b9a3b528', '39649f2a', '450f5e01', 'cb6216ac', 'd7821953', '37caaec8', '5288f198'],
    'WONDER 4c': ['02_001', 'b337d5c7', '02_002', 'b136e211', 'b6949eb7', '07bf781c', '6db734b2'],
    'WONDER 4d': ['08_020', 'b548feeb', 'bae391bb', 'b75e157b', '08_001', '761a980b', '8d2a5d57', 'b7a8207a'],
    'WONDER 5': ['cb4fb264', '24c60087', 'de24992e', '1052ec21', 'd4cb6978', '3e060d66', 'c99a2c70', '9963436b', 'a03d2c0e', '2d94f8f3', '05b136a7', '08_026'],
    'CLIFFHANGER': ['398aa666', 'ca2c9ba2', 'c79f433c', '64beeec6', '50fa79d5', '570aa1fd', '01_005', '05_004', '08_003', '01_010'],
}}

TRAD, REC = "#c9822b", "#2f8f5b"
CHIPS = {"WONDER 1": ("ஒரு மரபு", TRAD), "WONDER 2": ("ஒரு மரபு", TRAD), "WONDER 3": ("வரலாற்றுப் பதிவு", REC),
         "WONDER 4": ("ஒரு மரபு", TRAD), "WONDER 4a": ("ஒரு மரபு", TRAD), "WONDER 4c": ("வரலாற்றுப் பதிவு", REC),
         "WONDER 5": ("ஒரு மரபு", TRAD)}

GAP_SAME, GAP_CHAP = 0.8, 1.2
SPLIT_AT = 4.6      # a picture held longer than this is cut into 2 crops of the same picture (3 above SPLIT3_AT)
SPLIT3_AT = 9.5

# ---- thiruvannamalai-part2 (added 2026-11-13)
try:
    from tvm2_pools import POOLS as _T2
    POOLS.update({"thiruvannamalai-part2": _T2})
    CHAP_KEYS += [k for k in ['WONDER 6', 'WONDER 7', 'WONDER 8', 'WONDER 9', 'THE ANSWER'] if k not in CHAP_KEYS]
except ImportError:
    pass
CHIPS_BY_SLUG = {"thiruvannamalai-part2": {"WONDER 2": ("ஒரு மரபு", "#c9822b"), "WONDER 3": ("ஒரு மரபு", "#c9822b"), "WONDER 4": ("ஒரு மரபு", "#c9822b"),
                                           "WONDER 5": ("ஒரு மரபு", "#c9822b"), "WONDER 6": ("ஒரு மரபு", "#c9822b"), "WONDER 7": ("ஒரு மரபு", "#c9822b"),
                                           "WONDER 9": ("செய்திகளின்படி", "#2f8f5b")}}
# ---- yali-part1 (added 2026-11-15)
try:
    from yali_pools import POOLS as _Y, CHAP_KEYS as _YK, CHIPS as _YC
    POOLS.update(_Y)
    CHAP_KEYS += [k for k in _YK if k not in CHAP_KEYS]
    CHIPS_BY_SLUG["yali-part1"] = _YC
except ImportError:
    pass

# ---- vimana-part2 (cartoon, added 2026-11-17)
try:
    from vimana_pools import POOLS as _V, CHAP_KEYS as _VK, CHIPS as _VC
    POOLS.update(_V)
    CHAP_KEYS += [k for k in _VK if k not in CHAP_KEYS]
    CHIPS_BY_SLUG["vimana-part2"] = _VC
except ImportError:
    pass

MAX_HOLD = 26
