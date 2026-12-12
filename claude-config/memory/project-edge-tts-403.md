---
name: project-edge-tts-403
description: edge-tts 7.2.8 in tts_venv gets HTTP 403 (2026-10-28); 7.3.1 works if installed to a side folder via PYTHONPATH
metadata:
  type: reference
---

edge-tts 7.2.8 in `C:\Users\Radhika\tts_venv` fails with `WSServerHandshakeError 403` (Oct 2026). Fix used: `pip install --target <scratch>\edge73 edge-tts==7.3.1`, then run scripts with `PYTHONPATH=<that folder>` and without `python -I` (-I ignores PYTHONPATH). The venv itself was left untouched; upgrading it (`pip install -U edge-tts`) is the permanent fix if the user agrees.

Stick Around Shorts builder: `D:\Claude Project\Stick Around\medieval-dinner\shorts\build_short.py` (Ryan -8% -2Hz, 1080x1920, word-timed captions). Related: [[project-stick-around-channel]].
