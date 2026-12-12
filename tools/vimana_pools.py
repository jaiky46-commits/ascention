# -*- coding: utf-8 -*-
"""vimana-part2 (2D cartoon style): ordered pools per chapter. Keys = alphabetical index in D:\Claude Project\Ascension\vimana-part2\Flow
(80 files 001.jpg..080.jpg -> index 0..79; folder is final). Every picture is used once."""
_sizes = [("HOOK", 6), ("PROMISE", 4), ("WORD", 4), ("PUSHPAKA", 9), ("OTHER", 7), ("VAHANA", 7), ("TEMPLE", 3), ("TAMIL", 9),
          ("BOOKS", 9), ("FUEL", 5), ("MERCURY", 3), ("WRIGHT", 4), ("DREAM", 4), ("KNOW", 3), ("END", 3)]
CHAP_KEYS = [k for k, _ in _sizes]
_p, _i = {}, 0
for k, n in _sizes:
    _p[k] = list(range(_i, _i + n)); _i += n
assert _i == 80
POOLS = {"vimana-part2": _p}
TRAD, REC = "#c9822b", "#2f8f5b"
CHIPS = {"PUSHPAKA": ("ராமாயணம் சொல்வது", TRAD), "OTHER": ("புராணங்கள் சொல்வது", TRAD), "TAMIL": ("இலக்கியம் சொல்வது", REC),
         "BOOKS": ("நூல்கள் சொல்வது", REC), "FUEL": ("கற்பனைச் சிந்தனை", TRAD), "MERCURY": ("கற்பனைச் சிந்தனை", TRAD)}
