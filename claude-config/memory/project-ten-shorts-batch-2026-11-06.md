---
name: project-ten-shorts-batch-2026-11-06
description: "10 Shorts, one per posted temple video" batch - which are done/in progress and how to resume (tools/a10_data.py + ns_short_voice/render)
metadata:
  type: project
---

User asked (2026-11-06) for 10 engaging Shorts, one per posted temple video, in the style of the reference Short jpGhNU72xcQ (Padmanabhaswamy "1750 / runway torch procession": hook + ?! cover, SHORTS_NARRATION_STANDARD.md shape, Omni MALE voice).

Pipeline: data in `Mana_Vizhippunarvu/tools/a10_data.py` (Shorts 3+; 1-2 in ns_shorts_data.py, which merges NEW). Per Short N:
`ns_short_voice.py N` (Omni male, ~25 min CPU, resumable) -> `ns_short_render.py N` (video+srt, writes cover) ; `--cover` makes only the cover. Output: D:\Claude Project\Ascension\new-shorts-2026-11-06\short-N. UPLOAD_PACK.txt still has to be written per Short (no script yet; copy short-2 format).

Status 2026-11-06: 1 Nageswaraswamy school + 2 Thiruparankundram Nakkeerar = DONE and already live on the channel. 3 Tirupati (first puja), 4 Chakrapani (sun dimmed), 5 Chidambaram (tiger/fire) = text + cover done; voice for 3 started, 4-5 pending. Still to add: Srirangam, Kanchi Varadaraja, Uppiliappan, Nachiyar Koil, Kumbeswarar (8 total new picked).

**Why:** user wants engaging teaser Shorts like the reference; never reveal the answer, true to long video, tradition hedged.
**How to apply:** resume from saved voice/covers; don't rebuild. Read [[feedback-resume-dont-rebuild]]. Cover = [[project-thumbnail-formula]].

Update 2026-11-06 23:20: scope is now 12 Shorts (user added 2 Nathamuni 12,000-chants Shorts = 11, 12; Uppiliappan = 9 with new Flow images in short-9\flow as up_NN). Omni male voice is mandatory (already what ns_short_voice uses). MEASURED: ~7 min per voice line on this CPU (~80 min per 13-line Short, NOT 25 min) - tell the user real ETAs. Closing lines c012/c013 are copied from short-1 raw to save time. Queues: work/a10_queue.sh (voices 3,4,5,6,7,8,10,11,12,9) and work/a10_render_queue.sh (renders after each voice); logs work/a10_queue.log, a10_render_queue.log. Packs: tools/a10_pack.py (done for 3-12).

Update 2026-11-07 01:20: user supplied Flow pictures: Short 9 up_01..05,07..11 (up_06 is an unused placeholder copy of up_01 so the render queue's ">=11 files" wait passes) and Short 6 kc_01..11 (override in a10_data picks kc_NN/na_NN/kb_NN automatically if present; Short 8 na_*, Short 10 kb_* still optional/pending). Paused: Flow connector (stopped by user) and the user's gen_ramayana_female.py (suspended with NtSuspendProcess, PIDs 12484/17036/7308 - RESUME it when the Shorts voices finish, user knows). Voice now ~26 min per Short at full 16 steps. Short 3 needs re-render at the end (ph_hills swapped for ph_vimana).

Update 2026-11-07 01:45: user wants auto-restart (never ask them to restart) and everything done by morning. Watchdogs running (nohup bash, logs in Mana_Vizhippunarvu/work): a10_watchdog.sh (Shorts voice+render queues, resumable via a10_voice_resume.sh / a10_render_resume.sh, 4 attempts each, stall kill after 40 min) and a10_ram_watchdog.sh (Ramayana: gen_ramayana_female.py female voice job relaunched at Idle priority [it had died, resumable cache, 84 lines left at 01:42], and Part 1 long render ramayana_render.py ramayana-south-part1 relaunched if it dies and no mp4). Ramayana Part 2 CANNOT render yet: no Flow images folder (ramayana-south-part2\Flow missing). Another Claude session owns Ramayana Part 1 shorts/narration. A PC reboot kills all watchdogs (could offer a logon scheduled task).
