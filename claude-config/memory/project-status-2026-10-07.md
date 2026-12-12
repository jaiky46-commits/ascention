---
name: project-status-2026-10-07
description: "Snapshot of all channel work as of 2026-10-07 04:30 — what is uploaded-ready, what waits on the user (photos/narration review), next stories"
metadata:
  node_type: memory
  type: project
  originSessionId: 85df3ccf-d4f3-4ae4-a6bd-0c4b2e052878
  modified: 2026-10-07T05:51:53.778Z
---

This is the status as of 2026-10-07 04:30 IST. Nothing was rendering then.

**Ready to upload.** The user uploads by hand. Files are in `C:\Users\Radhika\Mana_Vizhippunarvu\output\<slug>\`, or on D: via junctions.
- **Chola 5 temples:** `chola-5-temples` long, plus 3 old-style Shorts (rajaraja, moovar, paluvettaraiyar).
- **Nathamuni:** `nathamuni-22` long (arrow boxes fixed), plus the `nathamuni-11-to-4000-short`.
- **Skanda Sashti:**
  - `skanda-sashti` long, now with the new thumbnail "அசுரன் இன்னும் கோயிலில்?!" (`thumb_A`). There is also `thumb_B` (sea), and `thumb_user_flow` is the user's original.
  - Teasers: `ss-asura-teaser` and `ss-sea-teaser`. Do NOT upload `ss-peacock/six/sikkal-short`, which reveal the answers.
- **Sarangapani:** `sarangapani-gates-teaser` (the long video is already published).
- **Srirangam (perumal-01):**
  - 26.6 min with 9 HyperFrames inserts. Uses the user's thumbnail "ஏன் தெற்கு நோக்கி?!".
  - Chapters are in `D:\Claude Project\Perumal\perumal-01\UPLOAD_SHORTS_THUMBNAIL.md`.
  - Teasers: `srirangam-true-teaser` and `srirangam-water-teaser`.
  - p42–p46 are stand-ins (copies; see `flow/STAND_INS.txt`).
- All of these passed sync_check.

**Waiting on the user**
1. **Ayyappan Ep 1 and Ep 2** (publish by 1 Nov and 8 Nov):
   - Narration review: 21.5 min and 21.0 min.
   - Flow photos: Ep 1 needs 20 plus REF-M; Ep 2 needs 18.
   - Covers are in `D:\Claude Project\Ayyappan\SHORTS_AND_COVERS_EP01-02.md` ([[project-ayyappan-series]]).
2. **Nayanmars Ep 1:** narration review (21.3 min), 31 Flow photos and the thumbnail. The 8 HF inserts are written.
3. **Optional:**
   - Srirangam's 5 missing photos.
   - New teaser covers (`sg_cover`, `ss_cover_a/d`). The Skanda ship photo has a British flag.
   - Kal Garudan (published) has "→" boxes; it needs a re-render and re-upload if the user wants it.
   - Skanda description is 2,300 chars, under the standard.
   - Chola and Nathamuni Shorts could be redone as teasers.
   - Srirangam second thumbnail "12,000 உயிர்கள்… ஒரு சிலைக்காக?!" (Flow prompt is in the upload file; `tools/wide_cover.py` can also make it).

**Next stories:** Perumal Ep 2 (Tirupati / Srivilliputhur / Kanchipuram), Ayyappan Ep 3 (the mala, by 14 Nov), Nayanmars Ep 2. Gita: the user writes those scripts.

**Lessons from this session**
- Any Pillow Tamil text needs the ffmpeg bin folder on PATH, or libraqm breaks the vowel signs ([[project-thumbnail-formula]]).
- Don't edit a running bash job script, because bash reads it as it goes. Use a separate hold/kill script.
- Flow downloads arrive named like `` `pNN_name.jpg`_2K_<ts>.jpg ``. Rename them, and keep originals in `flow/_original_downloads/`.

Related: [[project-perumal-series]], [[project-hyperframes]], [[feedback-shorts-teaser]]

**UPDATE 2026-10-07 17:00:** Ayyappan Ep 1 and Ep 2 are DONE and ready to upload.
- **Ep 1:** 21.4 min, 10 inserts (4 Remotion + 6 HF).
  - Thumb "யாராலும் கொல்ல முடியாத அரக்கி?!"; B is "சாத்தியமே இல்லாத பிறப்பு?!".
  - Teasers: `ayyappan1-demon-teaser`, `ayyappan1-baby-teaser`.
- **Ep 2:** 21.0 min, 8 inserts (3 Remotion + 5 HF).
  - Thumb is the user's Flow "ஏன் 41 நாள்?!"; B is "டீக்கடைக்காரரும் சாமியா?!".
  - Teasers: `ayyappan2-black-teaser`, `ayyappan2-swamy-teaser`.
- Both passed sync. The upload text is in `D:\Claude Project\Ayyappan\ayyappan-0N\youtube_upload.txt`. Publish by 1 Nov and 8 Nov.
- In the Ep 1 photos, a08 and a09 were mislabelled and have been fixed.
