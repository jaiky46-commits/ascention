"""Google Flow animation prompts for the Nathamuni video (13-min and 22-min cuts + 2 Shorts): a mix of photos and
8 s "Frames to Video" clips for the key moments (ANIMATE), each clip started from that same Flow image so characters and places stay consistent.
Each shot's on-screen time is computed from the recorded narration (work/<slug>/tts_index.json), so the sheet says
where a Flow "Extend" is worth it. In the video, the clip plays, then the shot holds on its last frame with
a slow zoom until the narration moves on. The still photo remains the fallback for any shot without a clip.

    .venv\\Scripts\\python tools\\nm_anim_prompts.py   -> output/nathamuni/FLOW_ANIMATION_PROMPTS.md
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.ledger import Ledger  # noqa: E402

CLIP_S = 8
# image -> (camera, motion). Order = the 47 Flow images (#1-47), then the 5 reused Sarangapani images.
ANIM = [
    ("nm_palm_leaves_dark", "slow push-in", "dust motes drift through the single shaft of light; the light slowly grows brighter on the palm leaves"),
    ("nm_empty_leaves", "locked-off camera", "a faint breeze lifts the edge of one loose palm leaf; shadows slowly lengthen across the desk"),
    ("nm_devotees_singing", "slow sideways dolly", "the devotees sway gently as they chant, lips moving; lamp flames flicker"),
    ("nm_old_map", "slow push-in over the map", "candlelight flickers; a faint golden glow travels along one river line"),
    ("nm_few_lines", "slow push-in", "the few lines of script shimmer and glow brighter gold; dust motes float"),
    ("nm_map_south", "slow downward tilt following the path", "the golden path draws itself southward across the map toward the tip of the peninsula"),
    ("nm_old_kumbakonam", "slow aerial drift forward", "dawn mist rolls between the temple towers; birds fly across; people walk with water pots"),
    ("nm_nathamuni_listening", "very slow push-in on his face", "his eyes glisten and slowly close as he listens; lamplight flickers on his face"),
    ("nm_empty_shelf", "slow push-in toward the single bundle", "dust drifts in the light shafts; a cobweb sways slightly"),
    ("nm_nathamuni_asks", "locked-off medium shot", "Nathamuni gestures earnestly with one hand; the singers gently shake their heads; lamps flicker"),
    ("nm_nathamuni_departs", "locked-off wide shot", "he walks slowly away toward the rising sun; his long shadow moves with him; sky brightens"),
    ("nm_village_search", "slow sideways dolly", "the villagers gesture as they talk with him; palm fronds sway; dust drifts on the road"),
    ("nm_temple_search", "slow push-in", "he slowly unwraps the palm-leaf bundle, looks, and lowers it in disappointment; dust in the lamplight"),
    ("nm_alwarthirunagari", "slow aerial drift along the river", "morning mist rolls over the river; the water flows; coconut palms sway"),
    ("nm_parankusa_meeting", "very slow arc around the two men", "they talk quietly; the elder nods slowly; a few leaves fall in the courtyard"),
    ("nm_parankusa_light", "slow push-in", "the elder slowly raises his hand; a soft light grows and glows between the two men"),
    ("nm_kanninun_leaf", "slow push-in", "the golden glow of the eleven leaves pulses gently; the lamp flame flickers"),
    ("nm_tamarind_night", "locked-off wide shot", "moonlight shifts through the rustling tamarind leaves; the lamp flickers; the seated figure stays perfectly still"),
    ("nm_meditation_closeup", "locked-off close-up", "his lips move softly in recitation; flame light flickers on his face; eyes stay closed"),
    ("nm_days_passing", "locked-off wide shot, time-lapse", "the sun and the moon arc across the sky, day and night cycle quickly, lamps light and fade; the meditating figure never moves"),
    ("nm_golden_revelation", "slow push-in", "a radiant golden light blooms; Nammalvar's figure brightens; golden particles drift down onto the meditating Nathamuni"),
    ("nm_inner_ocean", "slow circular drift", "golden palm leaves swirl like ocean waves around the meditating figure"),
    ("nm_leaves_multiply", "slow upward tilt", "one palm leaf multiplies into hundreds, then thousands, rising into the sky like a flock of birds"),
    ("nm_twelve_alwars", "slow sideways pan across the saints", "halos glow softly; flower petals fall gently"),
    ("nm_teaching_disciples", "slow push-in", "the teacher chants and the disciples repeat, swaying slightly; morning light shafts move"),
    ("nm_arayar_sevai", "slow sideways dolly", "the performers strike small cymbals and move their hands in expressive gestures; lamps flicker"),
    ("nm_manuscript_to_modern", "slow push-in", "the glowing palm leaf dissolves into the light of the modern temple; devotees' lamps flicker"),
    ("nm_nathamuni_portrait", "very slow push-in", "the halo glows and pulses softly; lamplight flickers; the face stays unchanged"),
    ("nm_history_faith", "slow push-in toward the dividing line", "the golden side glows warmer while the daylight side stays cool and still"),
    ("nm_modern_chanting", "slow dolly along the rows", "devotees and priests chant together; lamp flames flicker; flower garlands stir"),
    ("nm_sunset_lamp", "locked-off shot", "the lamp flame flickers in a light breeze; the sun sinks and the sky deepens; birds cross behind the gopuram"),
    ("nm_kattumannarkoil", "slow aerial drift forward", "the lake shimmers and ripples; birds fly over the water; dawn light grows on the gopuram"),
    ("nm_uranga_puli", "slow push-in toward the trunk", "the tamarind leaves rustle; devotees walk slowly around the tree"),
    ("nm_nephews_music", "slow push-in", "the young men tap the small cymbals in rhythm and sing; the teacher keeps time with his hand"),
    ("nm_route_map", "slow push-in", "the golden route line draws itself between the three pins; each pin pulses softly as the line reaches it"),
    ("nm_young_nathamuni", "slow push-in", "he turns a palm leaf and reads; the lamp flickers; light glints on the veena strings"),
    ("nm_temple_service", "locked-off medium shot", "he slowly waves the oil lamp in a circle before the shrine; incense smoke curls"),
    ("nm_crumbling_leaves", "slow push-in", "the edges of the palm leaves crumble and small flakes fall through the shaft of light"),
    ("nm_baby_tamarind", "very slow push-in", "a soft divine light pulses around the serene baby; tamarind leaves sway; the parents hold each other"),
    ("nm_northern_light", "slow push forward behind the pilgrim", "the pilgrim walks toward the light on the horizon; the light twinkles; clouds drift across the moon"),
    ("nm_madhurakavi_riddle", "locked-off medium shot", "Madhurakavi speaks with a questioning gesture; the meditating Nammalvar stays still, then slowly opens his eyes"),
    ("nm_madhurakavi_bow", "slow push-in", "Madhurakavi lowers himself fully into prostration; Nammalvar's blessing hand glows; rays of morning light"),
    ("nm_nammalvar_singing", "slow sideways dolly", "Nammalvar sings with closed eyes; Madhurakavi's stylus moves across the leaf; the stack of leaves grows"),
    ("nm_four_bundles", "slow sideways dolly past the four bundles", "each bundle glows softly one after another; the lamp flickers"),
    ("nm_srirangam_festival", "slow dolly along the rows", "priests recite with gentle hand movements; many lamp flames flicker; flower petals fall"),
    ("nm_acharya_chain", "slow sideways pan", "a glowing palm-leaf bundle passes from hand to hand along the row of teachers"),
    ("nm_yoga_leaf", "slow push-in", "the leaf glows brighter; the faint yogi silhouette fades in within the light; tamarind leaves drift down"),
    ("sunset_gopuram", "slow push-in", "clouds drift; birds circle the gopuram; the sunset glow deepens"),
    ("chariot_sanctum", "slow push-in", "lamp flames flicker; light moves softly over the carved chariot wheels"),
    ("two_gates", "slow push-in toward the gates", "lamplight flickers across the doors; a few devotees pass in the distance"),
    ("aravamudhan", "locked-off camera", "only the lamp flames flicker and the flower garlands stir slightly; the deity stays exactly unchanged"),
    ("locked_gate", "locked-off camera", "light slowly shifts across the closed gate; a little dust drifts"),
]
COMMON = ("Animate this image as an 8-second cinematic shot. Camera: {cam}, smooth and slow, no cuts. Motion: {mot}. "
          "Keep every face, costume, the white namam marks, the architecture and the colours exactly as in the image. "
          "Style: semi-realistic cinematic digital painting, epic Indian mythological art, ornate gold detail, rich jewel "
          "tones, glowing oil lamps, floating golden light particles. Gentle motion only: soft cloth and hair sway, "
          "flickering flames, drifting particles. No new people, no text, no speech, no music.")


def shot_seconds(slug):
    """image -> its longest unbroken stretch on screen in that cut, in seconds (from the recorded narration), or None
    if not recorded. The clip replays wherever the image comes back, so only the longest stretch decides Extend."""
    path = f"briefs/{slug}.json"
    if not os.path.exists(path):
        return None
    b = json.load(open(path, encoding="utf-8"))
    style = json.load(open("config_doc.json", encoding="utf-8"))["tts"].get("style")
    L = Ledger(f"work/{slug}/tts_index.json")
    script = "output/nathamuni/" + ("nathamuni_22_" if slug.endswith("-22") else "nathamuni_") + "tamil_script.md"
    names = re.findall(r"^\[படம்: ([a-z_]+)\]", open(script, encoding="utf-8").read(), re.M)
    assert len(names) == len(b["cues"]), (slug, len(names), len(b["cues"]))
    out, prev, run = {}, None, 0.0
    for c, img in zip(b["cues"], names):
        hit = L.get({"kind": "tts", "id": c["id"], "text": c["text"], "voice": b["voice"], "rate": b["rate"],
                     "pitch": b["pitch"], "style": style})
        if not hit:
            return None
        run = (run if img == prev else 0.0) + hit["meta"]["duration_s"] + c.get("pause_after", 0)
        out[img] = max(out.get(img, 0), run)
        prev = img
    return out


# The user (2026-10-04): "Give me few animated videos and few photos" -> only these key moments are animated;
# every other shot stays a photo (slow zoom). Order = story order.
ANIMATE = ["nm_palm_leaves_dark", "nm_old_kumbakonam", "nm_nathamuni_listening", "nm_nathamuni_departs",
           "nm_alwarthirunagari", "nm_northern_light", "nm_madhurakavi_riddle", "nm_madhurakavi_bow",
           "nm_tamarind_night", "nm_meditation_closeup", "nm_days_passing", "nm_golden_revelation",
           "nm_leaves_multiply", "nm_arayar_sevai", "nm_srirangam_festival", "nm_sunset_lamp"]


def fmt(sec, img):
    if sec is None:
        return "?"
    return f"{sec[img]:.0f}s" if sec.get(img) else "–"


def main():
    s13, s22 = shot_seconds("nathamuni"), shot_seconds("nathamuni-22")
    spec = {img: (cam, mot) for img, cam, mot in ANIM}
    rows = []
    for n, img in enumerate(ANIMATE, 1):
        cam, mot = spec[img]
        longest = max((s13 or {}).get(img, 0), (s22 or {}).get(img, 0))
        ext = "2 (Extend once)" if longest > 30 else "1"
        rows.append(f"| A{n} | `{img}_anim.mp4` | `{img}.png` | {fmt(s13, img)} | {fmt(s22, img)} | {ext} | "
                    f"{COMMON.format(cam=cam, mot=mot)} |")
    photos = [img for img, _, _ in ANIM if img not in ANIMATE]
    used13 = sum(1 for i in ANIMATE if (s13 or {}).get(i))
    doc = f"""# Nathamuni – the mix: {len(ANIMATE)} ANIMATED shots + {len(photos)} PHOTO shots

The video mixes both: the big story moments move (8 s Flow clips), everything else is a photo with a slow zoom.
The 13-min cut uses {used13} of the animated shots; the 22-min cut uses all {len(ANIMATE)}.

**Step 1: the photos** (all of them, including the ones you will animate): make them from `FLOW_PROMPTS.md`, saved in
`output\\nathamuni\\flow\\`, as before.

**Step 2: animate only these {len(ANIMATE)}** in Flow:
1. **Frames to Video**, 16:9 landscape, 8 seconds, best quality.
2. **Start frame:** that shot's photo (column "Start frame"), so the faces and places match the photos.
3. Paste the prompt. Download, save with the **exact file name** into `C:\\Users\\Radhika\\Mana_Vizhippunarvu\\output\\nathamuni\\anim\\`
4. "Clips" = 2: the shot is on screen for over 30 s, so use Flow's **Extend** once and save the longer clip under the same name.

**In the video:** the clip plays, then holds on its last frame with a slow zoom until the narration moves on. If a clip is
missing, that shot simply uses its photo. Flow's audio is discarded (our voice and music are used).
Columns 13-min / 22-min = longest time the shot stays on screen in one go, in each cut ("–" = not in that cut). Keep the main action in the centre: the
Shorts crop these to vertical.

**If time is short, animate these first:** A12, A9, A10, A7, A8, A14, A4, A1.

## Animated shots ({len(ANIMATE)})

| # | Save as | Start frame | 13-min | 22-min | Clips | Prompt |
|---|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

## Photo-only shots ({len(photos)}): no animation needed, just the photo from FLOW_PROMPTS.md
""" + ", ".join(f"`{p}`" for p in photos) + "\n"
    open("output/nathamuni/FLOW_ANIMATION_PROMPTS.md", "w", encoding="utf-8").write(doc)
    os.makedirs("output/nathamuni/anim", exist_ok=True)
    print(f"{len(ANIMATE)} animated + {len(photos)} photos; timings 13-min {'ok' if s13 else 'missing'}, "
          f"22-min {'ok' if s22 else 'missing'}")


if __name__ == "__main__":
    main()
