# -*- coding: utf-8 -*-
"""murugan-thirukalyanam: ordered picture pools (8-hex Flow hash, P-number in FLOW_PROMPTS.md) per chapter for ascension_render.py."""
CHAP_KEYS = ['HOOK', 'VALLI', 'NARADA', 'TURN 1 HUNTER AND TREE', 'TURN 2 OLD MAN', 'TURN 3 ELEPHANT', 'TURN 4 THE SECRET', 'CLIFFHANGER',
             'THE FIRST WEDDING', 'NARADAS WARNING', 'WHERE', 'TODAY', 'WHY TWO', 'CLOSE']
POOLS = {"murugan-thirukalyanam": {
    'HOOK': ['3f7f3c2b', '786c14ef', '385630a3', 'b1721be2', '4bd0b53b', '3418d846', '27e20c2e'],
    'VALLI': ['3f7765b3', '59c8af78', '13429bdb', '51bd5739', '9ebebeeb', '3f9884c9', '3bab76f2', 'f791331a'],
    'NARADA': ['1027b6f8', 'e4db4030', '654c9b8f', '0bd8729e', 'b5024e4c'],
    'TURN 1 HUNTER AND TREE': ['38c4b5f8', '14dc553b', '7fa77865', '420a0772', 'a1b07e51'],
    'TURN 2 OLD MAN': ['cf059d9b', '5a08ca8f', 'ebc41956', '043afa6c', '571a5a3b'],
    'TURN 3 ELEPHANT': ['9f509685', 'd60a1025', '2d983736', 'dab94868', '8a368a0b', 'dfd72696', 'e886ecc0', '16885fdb', '798abded', 'c04b2e29'],
    'TURN 4 THE SECRET': ['0b36bfe7', 'e92ae45c', '53b0aa2f', 'b27e4c59', '1bcdb1cc', '0393840e', '3c959e8d', '308af795', '3ac198f5'],
    'CLIFFHANGER': ['da107d0b', '2c693489', 'd0c53f77'],
    'THE FIRST WEDDING': ['450b0fe0', '56988b6f', '324f64ff', '987f28d6', '6b63ee01', 'b110b7b7', '42728c1e'],
    'NARADAS WARNING': ['581ac75a', '8df11ca9', 'f16a9bab', 'fbaa6777', 'af87d3fc', '95adeb6a', '08060934'],
    'WHERE': ['80d87527', '16fd4548', 'c29c42d0', 'b21f141d', '50d77c0e', '4d49507e', '218729cc', '97d9cac0'],
    'TODAY': ['13e35066', 'c84d6c05', 'c566bfa8', '6e9349c7', '6df9f193', 'f59181f3'],
    'WHY TWO': ['5f65e4ff', '183aa9be', '43ce9a44', 'b381a20c', '0f1ac38b', '34304d76', '9a4a6517', '40d62159'],
    'CLOSE': ['f08dc9f2', 'bde74f68', '30e69153', 'd7417106', 'b146781d', '9ef538da', 'fdd9a5fe', '297fbdd4', '963be2df', '836d0f57', '89d46a45'],
}}
TRAD = "#c9822b"
CHIPS = {k: ("மரபுக் கதை", TRAD) for k in ['VALLI', 'NARADA', 'TURN 1 HUNTER AND TREE', 'TURN 2 OLD MAN', 'TURN 3 ELEPHANT', 'THE FIRST WEDDING', 'NARADAS WARNING']}
CHIPS['WHERE'] = ("கோயில் மரபு", TRAD); CHIPS['WHY TWO'] = ("விளக்கங்கள் – வரலாறு அல்ல", "#2f8f5b")
