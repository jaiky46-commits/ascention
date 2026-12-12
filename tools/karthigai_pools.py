# -*- coding: utf-8 -*-
"""karthigai-deepam: ordered picture pools (8-hex Flow hash) per chapter for ascension_render.py."""
CHAP_KEYS = ["HOOK","INTRO","SANGAM","TRANSITION","DEBATE","PILLAR","SEARCH","BRAHMA","REVEAL","LINGO","MURUGAN","FESTIVAL","BEYOND","CLOSE"]
GAP_SAME, GAP_CHAP, SPLIT_AT, SPLIT3_AT, MAX_HOLD = 0.45, 0.45, 4.6, 9.5, 34
POOLS = {"karthigai-deepam": {
 "HOOK": ["d403b761","0b6332b2","ea394374","66eb7a55"],
 "INTRO": ["b89046cf","b5111d0e","6165c764","1ed3f153","1da4277a"],
 "SANGAM": ["2b8ac648","bc0a19fd","937cc3bc","f7b82e12","9830f2f8"],
 "TRANSITION": ["da991119","fb497657"],
 "DEBATE": ["804cf0b4","b724a017","3fbdfe00","4331ff38"],
 "PILLAR": ["e00e7f42","17a8788a","500bc439","4eb570a2"],
 "SEARCH": ["72106095","38f34762","6ddbf835","6d6e1d2d"],
 "BRAHMA": ["0b6cf9f8","05c71d05","83ddf2cc","dcc434ab","2c4162ce"],
 "REVEAL": ["fa405af1","8a5f727c","b17bb22a","881e1392","b6015f76","33a420ed","3c4f2acd"],
 "LINGO": ["26a6a626","8f18d897","4ed6bcdf","5149d027","70204bb4","895f75e4"],
 "MURUGAN": ["13070d84","6ee0462f","31893697","d97e8a8a","402f97ed","2e6f98b9","63de8378","604fe625","f5029c82","1af2641a","f2133348","1fea6e76","76662d1f","f28f3dc6"],
 "FESTIVAL": ["b7a546f4","bca8ed18","5c2d2a63","947234cd","bc241cfc","611c591d"],
 "BEYOND": ["9e51d5b8","4643121b","320b94fc"],
 "CLOSE": ["39056a5b","ea95b20f","df2a6aad","20166c61"],
}}
TRAD = "#c9822b"
CHIPS = {k: ("மரபுக் கதை", TRAD) for k in ["DEBATE","PILLAR","SEARCH","BRAHMA","REVEAL","LINGO","MURUGAN"]}
