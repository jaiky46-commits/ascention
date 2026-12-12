"""Google Flow prompt sheet for the five forgotten Chola temples video: the user's F1-F26 / T1-T2 prompts, the exact
file names the builder looks for, how many narration lines each picture carries (from tools/c5_script.py), a second
variation where a picture is on screen long, and the six to animate (photo + clip mix).

    .venv\\Scripts\\python tools\\c5_flow_prompts.py   -> output/chola-5-temples/FLOW_PROMPTS.md
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c5_script import H, SCRIPT  # noqa: E402

TAIL = "Photorealistic documentary photograph, natural light, 16:9, no people, no text, no watermark."
# Real historical people have no photographs to match: reenactments stay painterly, never a fake "photo" of a king.
PAINT = "Cinematic painterly historical illustration, epic Indian art style, warm firelight, 16:9, no text, no watermark."
F = [
    ("F1", "c5_f01_thanjavur", "Wide view of the towering granite vimana of the Brihadeeswarar temple in Thanjavur, Tamil Nadu, at sunset, warm orange sky, long shadows across the stone courtyard, low angle looking up. Photorealistic documentary photograph, natural light, realistic weathered granite texture, full-frame camera, 24mm lens, sharp detail, 16:9, no text, no watermark."),
    ("F2", "c5_f02_field_lingam", "A small black stone Shiva lingam half-buried in red earth in the middle of a green agricultural field in a Tamil Nadu village at dusk, a few marigold flowers placed on it, coconut palms in the background, quiet and lonely mood. Photorealistic documentary photograph, natural light, 35mm lens, 16:9, no people, no text, no watermark."),
    ("F3", "c5_f03_hill_temple", "A small ancient South Indian stone temple standing alone on top of a bare granite rock hill under dark monsoon clouds, wind-blown dry grass, cinematic and lonely. Photorealistic documentary photograph, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F4", "c5_f04_festival", "A crowded festival at a large South Indian Hindu temple, thousands of devotees in colourful clothes, oil lamps and flowers, towering gopuram behind, evening light. Photorealistic documentary photograph, 35mm lens, 16:9, no text, no watermark."),
    ("F5", "c5_f05_empty_hall", "An empty ancient South Indian stone pillared hall inside a temple, dust in the air, beams of sunlight through gaps, carved granite pillars, silence. Photorealistic documentary photograph, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F6", "c5_f06_narthamalai_aerial", "Aerial drone view of a cluster of low bare granite hills surrounded by dry scrubland and small fields near Pudukkottai, Tamil Nadu, early morning haze. Photorealistic aerial photograph, 16:9, no text, no watermark."),
    ("F7", "c5_f07_vijayalaya", "A small 9th-century early Chola granite temple on a sloping bare rock outcrop; the vimana has square lower tiers topped by a rounded circular dome-shaped top, a small flat-roofed hall in front, no gopuram, blue sky with scattered clouds. Photorealistic documentary photograph, realistic weathered granite texture, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F8", "c5_f08_king", "Historical reenactment: a 9th-century South Indian Tamil king in gold ornaments and a silk veshti standing before a stone fort at dawn, warriors with spears and banners behind him, seen from a distance, face in soft shadow. " + PAINT),
    ("F9", "c5_f09_inscription", "Extreme close-up of an ancient inscription carved along the moulded granite base of a temple, weathered letters too worn to read, lichen, side lighting revealing the carving. Photorealistic macro photograph, 16:9, no watermark."),
    ("F10", "c5_f10_cave", "A rock-cut cave shrine carved into a granite hillside, a row of square carved pillars at the entrance, dark interior with faint carved deity figures, warm afternoon light. Photorealistic documentary photograph, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F11", "c5_f11_twin", "Two small identical early Chola stone temples standing side by side inside one low stone compound wall in a rural Tamil Nadu village, green lawn, palm trees, soft morning light. Photorealistic documentary photograph, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F12", "c5_f12_shiva_niche", "Close-up of a finely carved granite sculpture of Lord Shiva standing in a wall niche of an early Chola temple, weathered stone, soft side light, shallow depth of field. Photorealistic photograph, 85mm lens, 16:9, no text, no watermark."),
    ("F13", "c5_f13_moovar", "Two small early Chola stone temples with pyramidal vimanas standing side by side, and next to them only the lotus-moulded stone base of a third vanished shrine, open grass compound in Tamil Nadu, late afternoon light. Photorealistic documentary photograph, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F14", "c5_f14_consecration", "Historical reenactment: a 10th-century Tamil chieftain with his two queens in silk and gold jewellery at the consecration of three new stone shrines, priests holding oil lamps, seen from behind and the side. " + PAINT),
    ("F15", "c5_f15_plinth", "Close-up of a weathered lotus-petal moulded granite plinth, the only remains of a vanished temple shrine, grass growing at the edges, low golden light. Photorealistic photograph, 50mm lens, 16:9, no text, no watermark."),
    ("F16", "c5_f16_sculpture", "Close-up of an exquisite early Chola granite sculpture on a temple vimana wall, Shiva with flowing locks, fine carving, weathered stone, natural light. Photorealistic photograph, 85mm lens, 16:9, no text, no watermark."),
    ("F17", "c5_f17_gk_vimana", "A massive granite temple vimana with gently curved concave sides rising above green paddy fields, no town around it, morning mist, wide shot, Tamil Nadu. Photorealistic documentary photograph, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F18", "c5_f18_army", "Historical reenactment: a vast 11th-century South Indian army with war elephants and soldiers carrying tiger-emblem banners marching toward a wide river at sunrise, dust in the air, wide shot. " + PAINT),
    ("F19", "c5_f19_lion_well", "An ancient circular stone well inside a South Indian temple compound, a carved stone lion figure at its entrance, steps descending into dark water, soft overcast light. Photorealistic documentary photograph, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F20", "c5_f20_nandi", "A large Nandi bull statue seated on a platform facing a massive granite temple, evening light, birds in the sky. Photorealistic documentary photograph, 35mm lens, 16:9, no people, no text, no watermark."),
    ("F21", "c5_f21_excavation", "An archaeological excavation in an open field showing old burnt-brick foundation walls and granite pillar bases, measuring tags at the edges, overcast sky, Tamil Nadu countryside. Photorealistic documentary photograph, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F22", "c5_f22_village_road", "A quiet village road near Kumbakonam, Tamil Nadu, coconut palms and banana plants on both sides, a small river canal alongside, soft morning light, no vehicles. Photorealistic documentary photograph, 35mm lens, 16:9, no people, no text, no watermark."),
    ("F23", "c5_f23_inscription_wall", "An old granite temple wall covered with rows of ancient carved inscriptions, worn and unreadable, a small Shiva shrine doorway in the corner, morning sunlight. Photorealistic documentary photograph, 35mm lens, 16:9, no people, no watermark."),
    ("F24", "c5_f24_lingam_closeup", "Ground-level close-up of a small black stone Shiva lingam partly buried in earth in a cultivated field, morning dew on the grass, a simple flower garland, soft morning light, shallow depth of field. Photorealistic photograph, 50mm lens, 16:9, no people, no text, no watermark."),
    ("F25", "c5_f25_pallippadai", "A small Chola-era stone shrine in a Tamil Nadu village temple compound, simple vimana, an oil lamp glowing at the doorway, dusk light. Photorealistic documentary photograph, 35mm lens, 16:9, no people, no text, no watermark."),
    ("F27", "c5_f27_ponneri_lake", "NEW: A vast calm ancient lake in rural Tamil Nadu at sunrise, long earthen embankment with palm trees, mist over the water, a distant temple vimana silhouette on the far shore, birds flying low. Photorealistic documentary photograph, 24mm lens, 16:9, no people, no text, no watermark."),
    ("F28", "c5_f28_chandesa", "NEW: A finely carved Chola granite relief sculpture in a temple wall niche: Lord Shiva seated with Parvati, placing a flower garland on the head of a kneeling devotee, weathered stone, soft side light, shallow depth of field. Photorealistic photograph, 85mm lens, 16:9, no text, no watermark."),
    ("F26", "c5_f26_delta_sunset", "Sunset over the Kaveri delta paddy fields, a distant temple tower silhouette on the horizon, golden sky, birds flying, calm and reflective mood. Photorealistic landscape photograph, 16:9, no people, no text, no watermark."),
]
VARIATION = {  # second variation of the same prompt, for pictures that stay on screen long
    "c5_f07b_vijayalaya": ("F7", "a closer, lower angle on the vimana's round top"),
    "c5_f11b_twin": ("F11", "a different angle: from the gateway, both shrines in a row"),
    "c5_f12b_shiva_niche": ("F12", "a different sculpture panel on the same wall"),
    "c5_f13b_moovar": ("F13", "a wider view showing the open compound and the empty third base"),
    "c5_f17b_gk_vimana": ("F17", "closer, the curved sides of the vimana against the sky"),
}
ANIMATE = {  # the six strongest, as 8 s Flow clips (the user's list)
    "c5_f01_thanjavur": "slow cinematic push-in up the vimana; the sunset glow deepens; birds circle the top",
    "c5_f02_field_lingam": "slow cinematic push-in toward the lingam; grass and marigold petals stir in the dusk breeze",
    "c5_f07_vijayalaya": "slow cinematic orbit around the temple on the rock; cloud shadows drift across the stone",
    "c5_f13_moovar": "slow cinematic sideways dolly past the two vimanas to the empty third base; long shadows move",
    "c5_f17_gk_vimana": "slow cinematic push-in through the morning mist toward the vimana; mist rolls over the paddy",
    "c5_f18_army": "slow cinematic push-in; elephants and soldiers march forward, banners ripple, dust rises",
}
T = [("T1", "c5_t1_vimana", "A weathered early Chola stone temple vimana at golden hour under dramatic dark clouds, strong rim light, placed in the left third of the frame with the centre and right darker and empty, high contrast. Photorealistic photograph, 16:9, no text, no watermark."),
     ("T2", "c5_t2_lingam", "A dramatic close-up of a black stone Shiva lingam half-buried in red earth in a field at dusk, glowing orange sky behind, moody shadows, placed in the right third of the frame, high contrast. Photorealistic photograph, 16:9, no text, no watermark.")]


def main():
    uses = collections.Counter(i[0] for i in SCRIPT if i[0] != H)
    first = {}
    scene = ""
    for i in SCRIPT:
        if i[0] == H:
            scene = i[1].title()
        else:
            first.setdefault(i[0], scene)
    rows, n = [], 0
    for fid, name, prompt in F:
        n += 1
        anim = " **+ ANIMATE**" if name in ANIMATE else ""
        rows.append(f"| {n} | {fid}{anim} | `{name}.jpg` | {first.get(name, '–')} | {uses.get(name, 0)} | {prompt} |")
        for vname, (vf, how) in VARIATION.items():
            if vf == fid:
                n += 1
                rows.append(f"| {n} | {fid} (variation 2) | `{vname}.jpg` | {first.get(vname, '–')} | {uses.get(vname, 0)} | "
                            f"Same prompt as {fid}, {how}. Keep the same place and stone, so it reads as the same temple. |")
    anim_rows = [f"| A{k} | `{name}_anim.mp4` | `{name}.jpg` | {motion}. Keep the stone, shapes and colours exactly as in "
                 f"the image. No people appearing, no text, no speech, no music. |"
                 for k, (name, motion) in enumerate(ANIMATE.items(), 1)]
    doc = f"""# கைவிடப்பட்ட 5 சிவன் கோயில்கள் – Google Flow prompts ({n} photos + {len(ANIMATE)} animated clips + 2 thumbnail images)

These are your prompts (F1–F26, T1–T2), set up for our video builder.

**How to use**
1. In Flow: **16:9 landscape**, best quality. Make 2–4 variations of each and keep the best.
2. Save with the **exact file name** (the "Save as" column) into
   `C:\\Users\\Radhika\\Mana_Vizhippunarvu\\output\\chola-5-temples\\flow\\`
3. **Variation 2** rows: run the same prompt again for a second angle, because that picture stays on screen a long time.
4. **Animated clips (A1–A6):** in Flow's video mode, use **Frames to Video** with that photo as the start frame,
   8 seconds, then save into `output\\chola-5-temples\\anim\\`. The clip plays the first time its picture appears;
   every other shot is a photo with a slow zoom (our photo + clip mix).
5. The **split screen** (Thanjavur vs the buried lingam) is made automatically from F1 and F24, so nothing to make there.
6. Number and question cards (கி.பி. 862, 108 கோயில்கள்?, the family line பராந்தக சோழர் → … → ராஜராஜ சோழர், 250 ஆண்டுகள், மண்ணுக்கு அடியில் என்ன?)
   are drawn by the builder on top of your photos, so you don't need to type Tamil text in Flow.

**Two changes to your prompts, and why**
- **F8, F14, F18 (the king, the chieftain and queens, Rajendra's army)** are now *painterly illustrations*, not
  "photorealistic film stills". These are real historical people with no photographs; a realistic fake "photo" of a
  king could be taken as real. A painted reenactment is clearly art. Faces are kept small or in shadow.
- **F9 and F23 (inscriptions)**: added "worn and unreadable", because Flow invents fake letters, and Tamil viewers will
  notice wrong script (this happened with the Nathamuni palm leaves).

**Your own honest note still applies:** Flow can't reproduce the real temples exactly. For F7, F11, F13, F17, a real
Wikimedia Commons photo (with its licence) is better if you have one; save it under the same file name.

**If time is short, make these first:** F2, F24, F1, F7, F13, F17, F11, F21, F15, F25.

**New for the 22-minute version:** F27 (the Chola Gangam / Ponneri lake) and F28 (the Chandesanugraha sculpture).

## Photos

| # | Flow prompt | Save as | First used in | Lines | Prompt |
|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

## Animated clips ({len(ANIMATE)}), made from the photos above

| # | Save as | Start frame | Motion prompt |
|---|---|---|---|
""" + "\n".join(anim_rows) + """

## Thumbnail images

| | Save as | Prompt |
|---|---|---|
""" + "\n".join(f"| {t} | `{name}.jpg` | {p} |" for t, name, p in T) + """

I'll put T1 and T2 together with the Tamil text ("கைவிடப்பட்ட / 5 கோயில்கள்", plus the red circle and "?") in our
three-zone thumbnail, so there's no Canva step.

## Shorts
The three Shorts reuse these pictures (cropped to vertical): F1, F2, F23, F24 (Rajaraja); F13, F13b, F14, F15, F16
(Moovar Koil); F8, F11, F11b, F12 (Paluvettaraiyar). Nothing extra to make.
"""
    open("output/chola-5-temples/FLOW_PROMPTS.md", "w", encoding="utf-8").write(doc)
    names = {i[0] for i in SCRIPT if i[0] != H} - {"c5_split"}
    listed = {name for _, name, _ in F} | set(VARIATION)
    assert names <= listed, names - listed
    unused = listed - names
    print(n, "photos,", len(ANIMATE), "clips; unused in narration:", sorted(unused) or "none")


if __name__ == "__main__":
    main()
