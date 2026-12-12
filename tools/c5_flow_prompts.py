"""Google Flow prompt sheet for the five forgotten Chola temples video, v2 (2026-10-06): reworked to the look of the
user's reference, Ragasiya Ulagam's "ஸ்ரீரங்கத்தின் 10 மர்மங்கள்" (youtube.com/watch?v=Hkwm9dN2fDU): hyper-real
cinematic digital art, golden hour / fiery sunset skies, saturated gold-amber-orange with teal shadows, HDR glow,
light rays and particles, epic aerials, lamp-lit interiors, festive crowds, heroic historical scenes. Also the
Flow thumbnail prompts in that channel's thumbnail formula. v1 (plain documentary look) is kept in *_v1_documentary.

    .venv\\Scripts\\python tools\\c5_flow_prompts.py   -> output/chola-5-temples/FLOW_PROMPTS.md
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c5_script import H, SCRIPT  # noqa: E402

STYLE = ("Hyper-realistic cinematic digital art, epic historical documentary look, golden-hour sunlight, dramatic glowing "
         "sky, rich saturated gold, amber and orange tones with deep teal shadows, HDR, volumetric light rays, floating "
         "dust and light particles, ultra-detailed 8K texture, sharp focus, 16:9, no text, no letters, no watermark.")
F = [
    ("F1", "c5_f01_thanjavur", "Low-angle view of the towering granite vimana of the Brihadeeswarar temple, Thanjavur, blazing at sunset, the sky on fire with orange and gold clouds, long shadows across the vast stone courtyard, a few devotees in white and saffron walking toward it for scale."),
    ("F2", "c5_f02_field_lingam", "A small black stone Shiva lingam half-buried in red earth in the middle of a lush green paddy field in a Tamil Nadu village at golden sunset, a marigold garland and a small glowing oil lamp beside it, coconut palms silhouetted against a fiery sky, lonely and mysterious mood."),
    ("F3", "c5_f03_hill_temple", "A small ancient South Indian stone temple standing alone on top of a bare granite rock hill, dramatic storm clouds lit gold by the setting sun, wind-blown grass, lonely and epic."),
    ("F4", "c5_f04_festival", "A grand night festival at a huge South Indian temple, thousands of devotees in colourful silk, rows of glowing oil lamps and flower garlands, the giant gopuram lit gold behind them, joyful energy."),
    ("F5", "c5_f05_empty_hall", "An empty ancient South Indian pillared stone hall, rows of carved granite pillars vanishing into the distance, golden sunbeams cutting through dust, a single burning brass lamp on the floor, silent and mysterious."),
    ("F6", "c5_f06_narthamalai_aerial", "Epic aerial drone view of a cluster of low granite rock hills rising from green fields and scrubland near Pudukkottai, Tamil Nadu, morning mist glowing gold, a tiny ancient stone temple on one hilltop."),
    ("F7", "c5_f07_vijayalaya", "A small 9th-century early Chola granite temple on a sloping bare rock outcrop; its vimana has square lower tiers topped by a rounded dome-shaped top, a small flat-roofed hall in front, no gopuram; warm sunrise light on the stone, dramatic glowing sky."),
    ("F8", "c5_f08_king", "Epic cinematic scene: a 9th-century Tamil king in a gold crown, ornaments and silk veshti standing tall before a stone fort at dawn, sword in hand, warriors with spears and tiger banners behind him, the sun rising behind them, heroic and powerful."),
    ("F9", "c5_f09_inscription", "Extreme close-up of ancient carved letters along the moulded granite base of a temple, weathered and too worn to read, lichen, a beam of golden side light revealing the carving, mysterious."),
    ("F10", "c5_f10_cave", "A rock-cut cave shrine carved into a granite hillside, square pillars at the entrance, inside a row of tall carved Vishnu figures faintly lit by oil lamps, warm glow spilling out, afternoon sun."),
    ("F11", "c5_f11_twin", "Two small identical early Chola stone temples standing side by side inside one low stone compound wall in a rural Tamil Nadu village, green lawn, coconut palms, golden morning light and soft mist."),
    ("F12", "c5_f12_shiva_niche", "Close-up of a finely carved granite sculpture of Lord Shiva in a wall niche of an early Chola temple, weathered stone glowing in warm side light, a small oil lamp flickering below, shallow depth of field."),
    ("F13", "c5_f13_moovar", "Two small early Chola stone temples with pyramidal vimanas side by side, and beside them only the lotus-moulded stone base of a third vanished shrine, open grassy compound, dramatic golden-hour sky, long shadows."),
    ("F14", "c5_f14_consecration", "Epic cinematic scene: a 10th-century Tamil chieftain with his two queens in rich silk and gold jewellery at the night consecration of three new stone shrines, priests holding blazing oil lamps, garlands, incense smoke, grand and emotional."),
    ("F15", "c5_f15_plinth", "Close-up of a weathered lotus-petal moulded granite plinth, the only remains of a vanished temple shrine, grass and wildflowers at its edges, low golden sunset light, melancholy mood."),
    ("F16", "c5_f16_sculpture", "Close-up of an exquisite early Chola granite sculpture on a temple vimana wall, Shiva with flowing matted locks, intricate carving, warm golden light."),
    ("F17", "c5_f17_gk_vimana", "A massive granite temple vimana with gently curved concave sides rising above green paddy fields, no town around it, morning mist glowing gold, the sun rising behind it, epic wide shot."),
    ("F18", "c5_f18_army", "Epic cinematic scene: a vast 11th-century Chola army with war elephants, cavalry and soldiers carrying tiger-emblem banners marching toward the wide river Ganga at sunrise, dust glowing gold, heroic scale."),
    ("F19", "c5_f19_lion_well", "An ancient circular stone well inside a South Indian temple compound, a carved stone lion at its entrance, steps descending into dark water, golden light reflecting on the water, mysterious."),
    ("F20", "c5_f20_nandi", "A huge stone Nandi bull seated on a platform facing a massive granite temple vimana, sunset sky on fire, birds flying, grand and quiet."),
    ("F21", "c5_f21_excavation", "An archaeological excavation in an open field: old burnt-brick palace foundation walls and granite pillar bases emerging from red earth, golden evening light, dramatic clouds, the feeling of a lost empire."),
    ("F22", "c5_f22_village_road", "A quiet village road near Kumbakonam lined with coconut palms and banana plants, a river canal alongside reflecting the golden sunrise, light mist, peaceful."),
    ("F23", "c5_f23_inscription_wall", "An old granite temple wall covered with rows of ancient carved inscriptions, worn and unreadable, a small Shiva shrine doorway with a glowing oil lamp in the corner, warm morning sunbeams."),
    ("F24", "c5_f24_lingam_closeup", "Ground-level close-up of a small black stone Shiva lingam partly buried in earth in a cultivated field, morning dew sparkling, a simple flower garland, golden sunrise backlight, shallow depth of field, emotional."),
    ("F25", "c5_f25_pallippadai", "A small Chola-era stone shrine in a Tamil Nadu village temple compound at dusk, simple vimana, an oil lamp glowing at the doorway, fiery sunset sky."),
    ("F26", "c5_f26_delta_sunset", "Breathtaking sunset over the Kaveri delta paddy fields, a distant temple tower silhouette on the horizon, golden sky reflected in flooded fields, birds flying, calm and reflective."),
    ("F27", "c5_f27_ponneri_lake", "A vast calm ancient lake at sunrise in rural Tamil Nadu, a long earthen embankment lined with palms, golden mist over the water, a distant temple vimana on the far shore, birds flying low."),
    ("F28", "c5_f28_chandesa", "A finely carved Chola granite relief: Lord Shiva seated with Parvati, placing a flower garland on the head of a kneeling devotee, weathered stone glowing in warm lamp light, shallow depth of field."),
]
VARIATION = {  # second variation of the same prompt, for pictures that stay on screen long
    "c5_f07b_vijayalaya": ("F7", "a closer, lower angle on the vimana's round top against the glowing sky"),
    "c5_f11b_twin": ("F11", "a different angle: from the gateway, both shrines in a row"),
    "c5_f12b_shiva_niche": ("F12", "a different sculpture panel on the same wall"),
    "c5_f13b_moovar": ("F13", "an aerial drone view showing the compound and the empty third base"),
    "c5_f17b_gk_vimana": ("F17", "closer, the curved sides of the vimana against a fiery sunset"),
}
ANIMATE = {  # the six strongest, as 8 s Flow clips (the user's list)
    "c5_f01_thanjavur": "slow cinematic push-in up the vimana; the sunset glow deepens; golden particles drift; birds circle the top",
    "c5_f02_field_lingam": "slow cinematic push-in toward the lingam; the lamp flame flickers; grass and marigold petals stir in the breeze",
    "c5_f07_vijayalaya": "slow cinematic orbit around the temple on the rock; cloud shadows and sun rays sweep across the stone",
    "c5_f13_moovar": "slow cinematic sideways dolly past the two vimanas to the empty third base; long shadows move; dust glows",
    "c5_f17_gk_vimana": "slow cinematic push-in through the golden mist toward the vimana; mist rolls over the paddy; sun rays",
    "c5_f18_army": "slow cinematic push-in; elephants and soldiers march forward, tiger banners ripple, golden dust rises",
}
# Thumbnails in the reference channel's formula: hero image(s) + giant 3D gold Tamil hook on a red brush stroke + a
# huge cracked-gold number + a big "?" + a small white sub-line on a red tag. Flow can't spell Tamil reliably, so the
# recommended route is the background-only prompt (Tamil text added by the pipeline in that style); the all-in-one
# prompt is there to try, but every letter must be checked.
THUMB_BG = ("YouTube thumbnail background, 16:9, hyper-realistic epic cinematic digital art, ultra-saturated, HDR, extreme "
            "contrast and glow. LEFT THIRD: a towering ancient Chola granite temple vimana blazing at golden sunset under a "
            "fiery orange sky with dark storm clouds. RIGHT THIRD: a dramatic close-up of a black stone Shiva lingam "
            "half-buried in red earth in a field, a glowing oil lamp and marigolds beside it, mysterious red-orange backlight. "
            "CENTRE: a darker area of red smoke and glowing golden embers, left empty for large title text. Strong vignette, "
            "volumetric light rays, golden particles, no text, no letters, no watermark.")
THUMB_ALL = ("YouTube thumbnail, 16:9, hyper-realistic epic cinematic digital art, ultra-saturated, HDR. Left: a towering "
             "ancient Chola granite temple vimana blazing at golden sunset. Right: a black stone Shiva lingam half-buried in "
             "red earth with a glowing oil lamp. Centre: a huge glossy cracked-gold number \"5\" next to big bold 3D "
             "yellow-gold Tamil text \"கைவிடப்பட்ட\" with a thick black outline on a red brush-stroke banner, and below it "
             "white bold Tamil text \"சிவன் கோயில்கள்\" with a black outline; a big glowing red question mark on the right. "
             "Red smoke and golden embers behind the text, strong vignette, extreme contrast.")
THUMB_SHORTS = [
    ("chola5-rajaraja-short", "c5_ts1_rajaraja", "Vertical 9:16 YouTube Shorts cover background, hyper-realistic epic cinematic digital art, ultra-saturated, HDR. Top half: the towering Thanjavur Brihadeeswarar vimana blazing at sunset under a fiery sky. Bottom half: a black stone Shiva lingam half-buried in red earth in a dark field with one glowing oil lamp, red-orange mist. A darker band across the middle left empty for title text. Golden particles, strong vignette, no text, no letters, no watermark."),
    ("chola5-moovar-short", "c5_ts2_moovar", "Vertical 9:16 YouTube Shorts cover background, hyper-realistic epic cinematic digital art, ultra-saturated, HDR. Two small early Chola stone temples with pyramidal vimanas and the empty lotus-moulded base of a vanished third shrine, at golden sunset under a dramatic sky, long shadows, a faint ghostly golden outline of the missing third vimana above the empty base. Darker top and middle bands left empty for title text, no text, no letters, no watermark."),
    ("chola5-paluvettaraiyar-short", "c5_ts3_paluvettaraiyar", "Vertical 9:16 YouTube Shorts cover background, hyper-realistic epic cinematic digital art, ultra-saturated, HDR. A powerful 10th-century Tamil chieftain in gold armour and silk, stern and heroic, standing before two small identical early Chola stone temples at sunset, torches and tiger banners, fiery sky. Darker top band left empty for title text, no text, no letters, no watermark."),
]


def main():
    uses = collections.Counter(i[0] for i in SCRIPT if i[0] != H)
    first, scene = {}, ""
    for i in SCRIPT:
        if i[0] == H:
            scene = i[1].title()
        else:
            first.setdefault(i[0], scene)
    rows, n = [], 0
    for fid, name, subject in F:
        n += 1
        anim = ""  # photos only (user 2026-10-06: "Cancel the animation part"); ANIMATE kept for a future clip pass
        rows.append(f"| {n} | {fid}{anim} | `{name}.jpg` | {first.get(name, '–')} | {uses.get(name, 0)} | {subject} {STYLE} |")
        for vname, (vf, how) in VARIATION.items():
            if vf == fid:
                n += 1
                rows.append(f"| {n} | {fid} (variation 2) | `{vname}.jpg` | {first.get(vname, '–')} | {uses.get(vname, 0)} | "
                            f"Same prompt as {fid}, {how}. Keep the same temple, stone and colours. |")
    doc = f"""# கைவிடப்பட்ட 5 சிவன் கோயில்கள் – Google Flow prompts v2 (reference look) – {n} photos + thumbnails (photos only, no clips)

**Reference matched:** Ragasiya Ulagam, "ஸ்ரீரங்கத்தின் 10 மர்மங்கள்" (youtube.com/watch?v=Hkwm9dN2fDU).
Their look is hyper-real cinematic digital art:
- golden hour and fiery sunset skies
- saturated gold, amber and orange against teal shadows
- HDR glow, light rays and floating particles
- epic aerial wides, lamp-lit interiors, festive crowds, heroic historical scenes

Every prompt below now carries that look (the style line is already appended, so paste each one as it is). The
previous plain-documentary sheet is kept as `FLOW_PROMPTS_v1_documentary.md`.

**How to use**
1. Flow: **16:9 landscape**, best quality. Make 2–4 variations of each and keep the best.
2. Save with the **exact file name** into `C:\\Users\\Radhika\\Mana_Vizhippunarvu\\output\\chola-5-temples\\flow\\`
3. **Variation 2** rows: same prompt, a second angle, because that picture stays on screen a long time.
4. **Photos only:** no animated clips are needed. Every picture gets a slow cinematic zoom in the video.
5. The split screen (F1 + F24) and the number cards are made automatically.

**Still kept from before**
- Inscriptions (F9, F23) are "worn and unreadable", because Flow invents fake letters.
- Kings and armies (F8, F14, F18) are clearly cinematic art, like the reference, so no one takes them for real photographs.
- The temples won't look exactly like the real ones, and the description says so.

**If time is short, make these first:** F2, F24, F1, F7, F13, F17, F11, F21, F15, F25.
**New for the 22-minute version:** F27 (the Ponneri lake) and F28 (the Chandesanugraha sculpture).

## Photos

| # | Flow prompt | Save as | First used in | Lines | Prompt (paste as is) |
|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

## Thumbnails in the reference channel's formula

How their thumbnails work, from their last 10 history and temple uploads:
- one or two dramatic hero images, either a monument or an intense face
- a giant 2–4 word Tamil hook in 3D yellow-gold with a thick black outline, on a red brush-stroke or smoke backing
- a huge cracked-gold number (10, 1500, 2000+)
- a big red or yellow "?"
- a small white sub-line on a red tag
- text covering 40–50% of the frame, with extreme saturation and contrast

**Recommended:** make the *background* in Flow (no text), save it as below, and I'll add the Tamil text in exactly
that style. Flow can't reliably spell Tamil.

| For | Save as | Flow prompt |
|---|---|---|
| Long video (16:9) | `c5_thumb_bg.jpg` | {THUMB_BG} |
""" + "\n".join(f"| Short: {slug} (9:16) | `{name}.jpg` | {p} |" for slug, name, p in THUMB_SHORTS) + f"""

**Text I'll put on them:**
- **Long video:** a huge cracked-gold **5**; **கைவிடப்பட்ட** in 3D gold on a red brush stroke; **சிவன் கோயில்கள்** in white; a red **?**
- **Rajaraja Short:** "ராஜராஜ சோழர்" / **எங்கே உறங்குகிறார்?**
- **Moovar Short:** **3 → 2?** / "மூன்றாவது எங்கே?"
- **Paluvettaraiyar Short:** "பொன்னியின் செல்வனின்" / **பழுவேட்டரையர் உண்மையா?**

**If you want to try an all-in-one thumbnail in Flow** (text included; check every Tamil letter before using it):
> {THUMB_ALL}
"""
    open("output/chola-5-temples/FLOW_PROMPTS.md", "w", encoding="utf-8").write(doc)
    names = {i[0] for i in SCRIPT if i[0] != H} - {"c5_split"}
    listed = {name for _, name, _ in F} | set(VARIATION)
    assert names <= listed, names - listed
    print(n, "photos (no clips),", 1 + len(THUMB_SHORTS), "thumbnail backgrounds; unused:", sorted(listed - names) or "none")


if __name__ == "__main__":
    main()
