---
name: project-ascension-master-prompt
description: Ascension channel master prompt (user 2026-10-16) - use for EVERY new documentary; 2 Shorts per long video (not 5); all files under output\Ascention
metadata:
  node_type: memory
  type: project
  originSessionId: ef2f6f4d-e728-4bed-ba94-65cd2c2d9d88
  modified: 2026-10-16T09:38:11.294Z
---

On 2026-10-16 the user pasted a long master prompt (11 phases: reference-video analysis, topic scoring with 5+ angles, sourced fact-check with A-E claim labels, 10 titles + 3 thumbnails, full Tamil narration with timecodes, storyboard table, camera/editing plan, audio cue sheet, YouTube packaging, Shorts, final quality check). Saved verbatim, with the overrides, at `C:\Users\Radhika\Mana_Vizhippunarvu\output\Ascention\ASCENSION_MASTER_PROMPT.md`.

**Rules from the user (override the prompt text):**
- **2 Shorts per long video**, not 5 ("Do not create 5 shorts"). Each is a teaser, never reveals the answer ([[feedback-shorts-teaser]]).
- **All Ascension files live under `C:\Users\Radhika\Mana_Vizhippunarvu\output\Ascention\`**, one folder per video (`Ascention\<slug>\`). Spelling "Ascention" is the user's. The pipeline reads `output/<slug>`, so make that a junction into `Ascention\<slug>` ([[project-files-location]]).
- Topics are picked using this prompt's scoring system; narration and the rest follow the prompt.
- The prompt names a reference video https://www.youtube.com/watch?v=wTk9q8y8BEE: do not claim to have watched it unless its content/transcript is really readable; otherwise ask the user for transcript, title, screenshots.

**Why:** the user wants a premium documentary standard (sourced claims, mystery-to-reveal pacing) instead of list-style temple videos.

**How to apply:** at the start of each new Ascension video, read the master prompt file and run its phases; the prompt says 16 min, but follow the user's latest runtime request (Kanchi was 14 min). Conflicts with older notes (e.g. [[feedback-narration-22min]]): the newest instruction wins. Related: [[project-upload-standard]], [[feedback-no-misleading-content]], [[feedback-script-riddle-structure]].

**Finding 2026-10-16:** the prompt's reference link wTk9q8y8BEE is Ascension's OWN Nathamuni video (about 42 views), not a competitor's hit, so no 'why it succeeded' analysis is possible from it. Topic evidence was taken from public YouTube search results instead. Chosen next topic: Thiruchendur, the Dutch and Murugan's idol (Soorasamharam 15 Nov 2026); research is in output/Ascention/thiruchendur-dutch-idol/01_TOPIC_RESEARCH.md (under C:/Users/Radhika/Mana_Vizhippunarvu). Pending: the 2 Kanchi Shorts.

