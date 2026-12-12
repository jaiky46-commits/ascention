"""Google Flow prompt sheet for the Skanda Sashti video, photos only, in the reference look (Ragasiya Ulagam:
hyper-real cinematic art, golden hour, saturated gold and teal, HDR glow). File names match tools/ss_script.py.
Deities and saints are devotional art; poets with no photographs (Nakkeerar, Avvaiyar) are painted, never photoreal portraits.

    .venv\\Scripts\\python tools\\ss_flow_prompts.py   -> output/skanda-sashti/FLOW_PROMPTS.md
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ss_script import H, SCRIPT  # noqa: E402

STYLE = ("Hyper-realistic cinematic digital art, epic Indian devotional and historical look, golden-hour light, dramatic "
         "glowing sky, rich saturated gold, saffron and red tones with deep teal shadows, HDR, volumetric light rays, "
         "floating golden particles, ultra-detailed 8K, 16:9, no text, no letters, no watermark.")
F = {
    "ss_f01_shore_crowd": "A vast crowd of devotees on the seashore at Thiruchendur at sunset, the ancient seaside Murugan temple with its tall gopuram behind them, waves rolling in, raised hands, festive saffron and red clothes.",
    "ss_f02_six_lamps": "Six brass oil lamps glowing in a row on a temple floor, a carved silver Vel standing behind them, marigold petals, dark background with golden bokeh.",
    "ss_f03_asura_throne": "A colossal demon king with a crown of fire seated on a black and gold throne in a palace rising from the middle of a stormy sea, his two monstrous brothers beside him, menacing and grand.",
    "ss_f04_devas_flee": "Celestial beings in shining garments fleeing a burning heavenly city above the clouds, chains and fire, a dark storm overhead.",
    "ss_f05_six_sparks": "Six brilliant sparks of divine fire flying out from a radiant glowing third eye on the forehead of Lord Shiva meditating on snowy Kailash, cosmic sky, devotional art.",
    "ss_f06_saravana_lotus": "A sacred forest pond full of pink lotuses at dawn, six glowing divine babies resting on six lotus flowers, six graceful celestial maidens approaching, mist and golden light.",
    "ss_f07_parvati_embrace": "Goddess Parvati embracing a radiant divine child with six faces and twelve small arms, a halo of golden light around them, devotional art, tender and divine.",
    "ss_f08_vel_sakti": "Goddess Parvati handing a radiant golden spear, the Vel, to young Lord Murugan, beams of divine light, temple-art inspired, powerful and sacred.",
    "ss_f09_sikkal_vel": "The decorated golden festival image of Lord Murugan holding the Vel inside a South Indian temple at night, oil lamps, flower garlands, priests and devotees, sacred and glowing.",
    "ss_f10_punugu_rock": "A rock-cut cave shrine carved into a granite hill, a deity sculpted in the rock glowing in oil-lamp light, a silver Vel in front being bathed with milk, devotional atmosphere.",
    "ss_f11_veerabahu": "A mighty warrior commander in gold armour striding across the sea toward a dark demon city on an island, waves crashing, heroic and determined, epic art.",
    "ss_f12_army_shore": "A divine army camped on a long golden beach at sunset, tents and banners with the rooster emblem, young Lord Murugan with his Vel standing on the shore looking out to sea.",
    "ss_f13_nazhi_well": "A small ancient stone well right beside the sea on a temple shore, fresh water glinting inside, the ocean waves behind, golden morning light, pilgrims' footprints in the sand.",
    "ss_f14_battle": "An epic mythological battle by the sea: young Lord Murugan on a chariot hurling a glowing Vel at a giant demon emerging from a mountain, armies clashing, fire and dust.",
    "ss_f14b_battle": "The demon king Surapadman taking many monstrous shapes in a storm over the sea, facing young Lord Murugan who stands calm with a blazing Vel, epic and cosmic.",
    "ss_f15_murugan_peacock": "Lord Murugan seated majestically on a magnificent peacock with outspread tail, holding the Vel, a rooster banner behind him, glowing halo, devotional temple art.",
    "ss_f16_mango_tree": "A gigantic dark mango tree rising out of the middle of a stormy sea under lightning, a glowing golden spear streaking toward it, epic mythological scene.",
    "ss_f17_peacock_rooster": "A giant mango tree split in two over the sea in a burst of golden light, one half transforming into a magnificent peacock and the other into a proud rooster, divine and spectacular.",
    "ss_f18_inner_light": "Silhouette of a person meditating by the sea at dawn, a soft golden light glowing in the chest, a faint shadow of a demon dissolving away behind them, symbolic and peaceful.",
    "ss_f19_soorasamharam": "The Soorasamharam festival on the Thiruchendur beach at dusk: a huge crowd, the decorated festival image of Murugan carried on a palanquin facing a towering demon effigy, torches and drums.",
    "ss_f20_thirukalyanam": "A divine wedding in a temple hall: Lord Murugan with his consort Deivanai in bridal silk and gold, garlands, priests, oil lamps, flowers, festive and auspicious.",
    "ss_f21_fasting_home": "A devotee family at home before a small Murugan shrine with a Vel and oil lamps, fruits and milk offered, early morning light through a window, calm devotion.",
    "ss_f22_kavasam": "An elderly grandmother reading a small prayer book in front of a home shrine of Lord Murugan, a child sitting beside her listening, warm lamp light.",
    "ss_f23_mother_child": "A young couple praying with folded hands before a Murugan shrine, the woman holding a small flower garland, soft hopeful golden light.",
    "ss_f24_six_abodes": "An illustrated map-like panorama of six hill and seaside temples of Lord Murugan across Tamil Nadu connected by a glowing golden path, sunrise, epic, no lettering.",
    "ss_f25_temple_sunset": "A Murugan hill temple at sunset with steps climbing the hill, glowing gopuram, birds flying, peaceful and golden.",
    "ss_f26_kamadahanam": "Lord Shiva in deep meditation opening his blazing third eye as Manmatha, the god of love with a sugarcane bow and flower arrows, bursts into flames, dramatic devotional art.",
    "ss_f27_pleiades": "Six glowing celestial maidens rising into a starry night sky and becoming a bright cluster of six stars, the Pleiades, over a lotus pond, magical and serene.",
    "ss_f28_parankundram": "A granite hill temple with a cave shrine at dawn, wedding decorations of flowers and lamps, a festive procession at its foot, warm golden light.",
    "ss_f29_palani_fruit": "Young Lord Murugan as a renunciant boy standing on a hilltop with a staff, wearing only a loincloth, a golden fruit glowing in the sky before him, sunset, devotional art.",
    "ss_f30_swamimalai": "The boy Lord Murugan seated on a high seat teaching, while Lord Shiva sits below him listening with folded hands, the sacred syllable shown only as a glowing light, temple-art inspired.",
    "ss_f31_viswaroopam": "Lord Murugan revealing a gigantic cosmic form filling the sky with galaxies and fire, a tiny demon king below looking up in awe, epic and divine.",
    "ss_f32_thiruthani": "A serene hill temple on a green hill at sunrise, the calm Lord Murugan with his consort Valli in hunter-forest attire, peaceful mood.",
    "ss_f33_avvaiyar": "An old woman poet with white hair and a walking staff standing under a jamun tree in a forest, a smiling divine boy sitting on a branch above holding fruit, painterly devotional art.",
    "ss_f34_kurinji_hills": "Misty green hills of the Western Ghats covered with blue kurinji flowers at sunrise, a small ancient shrine on a hilltop, a peacock on a rock.",
    "ss_f35_nakkeerar": "An ancient Tamil poet of the Sangam age writing on palm leaves by an oil lamp in a forest hermitage, a vision of Lord Murugan glowing in the distance, painterly, face in soft shadow.",
    "ss_f36_panneer_leaf": "Close-up of a green leaf folded with sacred ash (vibhuti) as temple prasadam held in cupped hands, the leaf's veins clearly visible, warm lamp light, shallow depth of field.",
    "ss_f37_batu_caves": "A giant golden statue of Lord Murugan holding the Vel standing beside a long colourful staircase leading up to a limestone cave temple, crowds of devotees, blue sky with clouds.",
    "ss_f38_navaveerar": "Nine heroic warriors in shining armour emerging from nine glowing gemstones scattered on a temple floor, each glowing a different colour, epic devotional art.",
    "ss_f40_dutch_ship": "NEW: A 17th-century European sailing ship tossed by a violent storm off a South Indian temple coast at night, lightning, huge waves, the seaside temple tower faintly visible on the shore.",
    "ss_f41_idol_recovered": "NEW: Fishermen and a devout man in a white veshti lifting a radiant golden temple idol of Lord Murugan out of the shallow sea at dawn, glowing light, crowds on the shore with folded hands.",
    "ss_f42_kumarakottam": "NEW: An old Tamil poet-priest writing on palm leaves by an oil lamp inside an ancient South Indian temple mandapam at night, a soft divine glow from the sanctum, painterly, face in soft shadow.",
    "ss_f39_kavadi": "A mighty figure carrying two small hills balanced on a pole across his shoulders, walking toward a hill temple, and beside it devotees carrying decorated kavadi with peacock feathers, sunrise.",
}
THUMB_BG = ("YouTube thumbnail background, 16:9, hyper-realistic epic devotional digital art, ultra-saturated, HDR, extreme "
            "contrast and glow. LEFT THIRD: Lord Murugan on a magnificent peacock holding a blazing golden Vel, glowing halo. "
            "RIGHT THIRD: a giant mango tree split in two over a stormy sea, one half turning into a rooster, golden light "
            "bursting. CENTRE: dark red smoke and golden embers, left empty for large title text. Strong vignette, no text, "
            "no letters, no watermark.")
THUMB_ALL = ("YouTube thumbnail, 16:9, hyper-realistic epic devotional digital art, ultra-saturated, HDR. Left: Lord Murugan on "
             "a peacock holding a blazing golden Vel. Right: a split mango tree over a stormy sea turning into a peacock and a "
             "rooster. Centre: big bold 3D yellow-gold Tamil text \"கந்த சஷ்டி\" with a thick black outline on a red "
             "brush-stroke banner, below it white bold Tamil text \"மயிலும் சேவலும் யார்?\" with a black outline. Red smoke "
             "and golden embers, strong vignette.")


def main():
    uses = collections.Counter(i[0] for i in SCRIPT if i[0] != H)
    first, scene = {}, ""
    for i in SCRIPT:
        if i[0] == H:
            scene = i[1].title()
        else:
            first.setdefault(i[0], scene)
    names = sorted(uses)
    missing = [n for n in names if n not in F]
    assert not missing, missing
    rows = [f"| {k} | `{n}.jpg` | {first[n]} | {uses[n]} | {F[n]} {STYLE} |" for k, n in enumerate(names, 1)]
    doc = f"""# கந்த சஷ்டி – Google Flow prompts ({len(names)} photos, photos only) + thumbnail

The same look as the Chola video (the Ragasiya Ulagam reference). The style line is already in every prompt, so paste each one as it is.

**How to use**
1. Flow: **16:9 landscape**, best quality. Make 2–4 variations and keep the best.
2. Save with the **exact file name** into `C:\\Users\\Radhika\\Mana_Vizhippunarvu\\output\\skanda-sashti\\flow\\`
3. Photos only, no clips. Every picture gets a slow cinematic zoom. Number cards (ஏன் சரியாக 6 நாள்?, ச ர வ ண ப வ …)
   are drawn by the builder.
4. Deities are devotional art. The poets (Nakkeerar, Avvaiyar) are painted with soft or shadowed faces, never a fake "photo".
5. Watch for Flow inventing letters. If a picture shows writing (the prayer book, the map), ask Flow for "no letters"
   again or pick a variation without text.

**If time is short, make these first:** f01, f15, f17, f16, f19, f05, f06, f07, f03, f14, f12, f02.

| # | Save as | First used in | Lines | Prompt (paste as is) |
|---|---|---|---|---|
""" + "\n".join(rows) + f"""

## Thumbnail (16:9), in the reference formula

**Recommended:** make this background in Flow, save it as `ss_thumb_bg.jpg`, and I'll add the Tamil text. Or, like the
Chola thumbnail you made, try the all-in-one prompt below and check every letter.

- **Background:** {THUMB_BG}
- **All-in-one:** {THUMB_ALL}
"""
    open("output/skanda-sashti/FLOW_PROMPTS.md", "w", encoding="utf-8").write(doc)
    print(len(names), "photo prompts")


if __name__ == "__main__":
    main()
