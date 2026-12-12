# Generates D:\Claude Project\Bogar\FLOW_PROMPTS_300.md : 10 categories x 10 scenes x 3 camera/mood variants = 300 Flow image prompts
PRE = ("No watermark. No text, no letters, no captions anywhere in the image. Polished hyper-real digital illustration, dark cinematic lighting, "
       "saturated colours, smooth painterly skin and fabric, one strong glowing light source, 16:9. ")
BOG = "Siddhar Bogar, an elderly Tamil sage with grey hair, long grey beard, white vibhuti lines on forehead and arms, dark rudraksha malas and a saffron robe"
SUF = " Keep the bottom 18% of the frame darker and uncluttered for a Tamil caption."
CATS = [
("A  Bogar hero portraits (thumbnails, intros, section openers)", [
 f"{BOG}, sitting cross-legged in a dark carved-pillar temple hall, a blue-white energy orb floating between his open palms, brass oil lamps burning around him.",
 f"{BOG}, standing with one palm raised, a golden light spiral rising from his hand, behind him a vast temple gopuram under a starry sky.",
 f"{BOG}, eyes closed in deep meditation, a glowing golden halo behind his head and floating golden sparks, centred and symmetrical.",
 f"{BOG}, holding an open palm-leaf manuscript bundle that glows with golden light, his face lit from below, dark cave background.",
 f"{BOG}, walking on a misty mountain path with a wooden staff, his shadow glowing blue, dawn light breaking behind him.",
 f"{BOG}, sitting before a small fire of sacred ash and incense smoke that forms swirling golden shapes in the air, eyes open and intense.",
 f"{BOG}, floating a metre above a stone floor in lotus pose, rings of golden light spinning slowly around his body.",
 f"{BOG}, looking up at a huge glowing planet in the sky, one hand pointing at it, an ancient ruined temple behind him.",
 f"{BOG}, kneeling beside a glowing stone lingam, both hands pressed together, light flowing from the lingam into his chest.",
 f"{BOG}, a close-up face portrait, eyes glowing faint gold, a thin line of blue light across the forehead, a dark misty temple blurred behind."],
 [("Medium shot", "amber and teal colour mood"), ("Low angle hero shot", "deep blue and gold colour mood"), ("Close, slightly low shot", "crimson and gold colour mood")]),
("B  Chakras, kundalini and the spine of light", [
 f"{BOG} meditating, a glowing blue spine of light running through his torso, a red glowing chakra symbol at his base and orange lightning roots spreading across the stone floor.",
 f"{BOG} meditating, seven glowing chakra wheels stacked along his body from red at the base to violet above the head, each a clearly different colour.",
 "A glowing serpent of golden energy coiled three times at the base of a meditating sage's spine, slowly rising, dark temple hall around him.",
 f"{BOG} with a lotus of a thousand golden petals blooming above his head, light rays shooting upward through a temple ceiling.",
 f"A cutaway view of {BOG}'s head, a glowing brain with golden neural light, a bright point of light at the centre of the forehead.",
 f"{BOG} seated while a river of blue light rises from his hips up his spine and splits into two spiral streams around it.",
 f"Close-up of {BOG}'s chest, a bright orange glowing heart chakra with petals of light opening outward.",
 f"{BOG} in a dark cave, a red mandala symbol glowing on the floor in front of him and golden roots of light climbing his body.",
 "A glowing human silhouette of light, with six chakra points lit one after another in a vertical line, floating in a dark temple, ancient carved yantras glowing on the pillars.",
 f"{BOG} with both hands raised, a blue-white fire burning at the top of his head, sparks falling like rain, dark mountain sky behind."],
 [("Front view, centred", "electric blue and orange mood"), ("Slightly low angle", "violet and gold mood"), ("Wide shot showing the whole body", "red and teal mood")]),
("C  Soul leaving the body, astral travel (kudu vittu kudu paithal)", [
 "A translucent glowing blue astral body rising out of a lifeless body lying on a temple floor, a grey-haired sage kneeling beside it with one hand raised.",
 "A glowing blue soul in the form of a sage floating upward through a stone temple roof into a night sky full of stars, trailing wisps of light.",
 f"{BOG} sitting upright and calm while his glowing blue double stands up out of his body and looks back at him, sparks of light between them.",
 "A glowing ghostly figure floating over a dark mountain valley at night, a faint silver thread of light connecting it to a meditating body far below.",
 "A silver thread of light stretching between a meditating sage in a cave and a bright floating astral figure above the clouds.",
 "A translucent blue sage-figure entering a second lifeless body lying under a tree, golden light spreading through the new body's chest.",
 f"{BOG} gazing at a glowing blue spirit that rises from the chest of a young man lying on a stone slab, oil lamps burning around them.",
 "A line of glowing blue souls rising from a still lake in moonlight toward a giant glowing moon, a lone sage watching from the bank.",
 "A glowing blue astral sage flying fast over the Himalayas at night above storm clouds, light trails streaming behind him.",
 "A body lying peacefully on a tiger skin in a dark temple hall, a golden lotus of light opening above its chest, light rays rising up."],
 [("Wide cinematic shot", "ice blue and amber mood"), ("Dramatic low shot", "moonlit blue and gold mood"), ("Close medium shot", "cyan and orange mood")]),
("D  Cosmos, other worlds, planets and flying machines", [
 f"{BOG} floating in deep space among galaxies, a glowing ancient temple gopuram drifting in the distance, nebulae in purple and gold.",
 "A glowing sage figure standing on the surface of a red alien planet with two moons in the sky, his saffron robe lit by a golden orb in his hand.",
 "A huge golden ancient flying chariot (vimana) with carved temple-style spires gliding through glowing clouds above a mountain at sunrise.",
 "A cosmic ocean of stars with a sage's silhouette in lotus pose at the centre, concentric golden rings spreading outward like ripples.",
 f"{BOG} on a stone platform looking up at a giant Jupiter-like planet filling half the sky, glowing meteors crossing the dark sky.",
 "A swirling galaxy shaped like a lotus flower, with a tiny meditating sage glowing at its centre.",
 "Several ancient temple towers floating on islands of rock in a purple starry sky, connected by bridges of golden light, a lone sage walking one bridge.",
 f"{BOG} stepping through a glowing circular golden portal between two worlds, one side a dark temple, the other a starry cosmos.",
 "A glowing sun and moon facing each other across a dark sky, a sage in lotus pose between them with beams of light touching his palms.",
 "An ancient golden flying machine landing in a rocky valley at dusk, a sage with a staff standing at the open door, glowing dust in the air."],
 [("Epic wide shot", "purple and gold cosmic mood"), ("Wide low angle", "deep blue and orange mood"), ("Medium wide shot", "magenta and teal mood")]),
("E  Alchemy, rasavadam and the Siddha laboratory", [
 f"{BOG} in a dark stone laboratory, a glowing clay pot over a fire, molten golden liquid and rising golden smoke, shelves of clay jars behind him.",
 "A close-up of hands pouring glowing silver liquid metal from a clay crucible into a stone mould, orange sparks flying.",
 f"{BOG} grinding glowing herbs in a large stone mortar, green and gold light rising from the powder, oil lamps burning.",
 "Nine glowing coloured stones in a ring on an ancient stone table, each a different colour, with a faint beam of light rising from each.",
 "A clay furnace in a cave glowing red-orange, a sage feeding it with sticks, golden vapour curling into the rock ceiling.",
 f"{BOG} holding up a glowing golden pill between two fingers, examining it, a dark workshop with copper vessels behind him.",
 "A row of clay pots on a fire pit, each leaking a different coloured smoke (green, gold, blue), a sage standing watching with arms folded.",
 "A stone altar with a gleaming golden idol-shaped lump forming from molten metal, a sage's hands shaping it, sparks and golden steam.",
 "A transparent glass-like vessel full of swirling gold light, glowing on a wooden table, small herb leaves floating inside it.",
 f"{BOG} at night beside a small fire in a forest clearing, mixing a glowing potion in a clay bowl, fireflies floating around him."],
 [("Medium shot", "orange and teal fire mood"), ("Close, low angle", "gold and deep green mood"), ("Wide shot", "ember red and blue mood")]),
("F  Palani, Navapashanam idol and ancient temples", [
 "A dark granite idol of Lord Murugan with a faint golden glow at its chest, a priest's hands raising a lit lamp before it in a dark sanctum.",
 f"{BOG} touching the dark stone idol of a young Murugan with one hand, soft golden light flowing from the idol into his palm, temple pillars behind.",
 "A hilltop temple of Palani at dawn above a sea of clouds, golden rays hitting the gopuram, pilgrims as tiny silhouettes climbing the steps.",
 "A ring of nine glowing stones around a granite idol in a cave sanctum, each stone shining a different colour, incense smoke rising.",
 "An ancient Tamil temple gopuram carved with thousands of figures, lit by a golden sunset, a glowing sage figure standing in the entrance.",
 "A close-up of a dark stone idol's hands holding a staff, golden light flowing in thin veins along the stone, oil lamps flickering around.",
 f"{BOG} sitting before a small dark temple cave on a hill, a glowing idol faintly visible inside, golden mist pouring out of the entrance.",
 "A stone temple corridor with endless carved pillars, a single bright lamp at the far end, a sage's long shadow stretching toward it.",
 "A stone idol bathed in milk and sacred ash by priests' hands, golden lamps all around, warm smoky light, ancient temple interior.",
 "A glowing sacred hill seen from above at night, a winding line of lamps climbing to the temple at the top, a starry sky overhead."],
 [("Cinematic medium shot", "golden hour amber mood"), ("Low angle shot", "deep teal and gold mood"), ("Wide establishing shot", "dusk orange and blue mood")]),
("G  Herbs, medicine, kayakalpa and long life", [
 f"{BOG} kneeling in a misty forest, picking a single glowing herb whose leaves shine green-gold, early morning light through trees.",
 "A hand holding a small bunch of glowing herb leaves with golden veins, a blurred forest behind, drops of dew sparkling.",
 f"{BOG} pressing two fingers to a sleeping man's wrist in a candle-lit stone room, a faint golden pulse line glowing along the arm.",
 "A young-looking sage drinking from a clay cup, golden light flowing through his body as his white hair turns dark, a glowing outline around him.",
 "A flowing river of green and gold light running through the veins of a transparent human arm, herb leaves floating around it.",
 "A shelf of old clay jars and bundles of dried herbs glowing faintly in a cave, a sage's hand lifting one jar toward the light.",
 f"{BOG} holding a glowing golden fruit up toward the sunlight on a mountain, smiling gently, rays filtering through.",
 "A vast mountain slope covered with glowing medicinal plants at dawn, golden mist between the trees, a tiny sage walking among them.",
 "A tall old man shown in two glowing halves, one weak and grey, the other strong and golden, light flowing between them.",
 f"{BOG} resting under a huge banyan tree at dusk, healing herbs glowing around his feet, a faint golden aura around him."],
 [("Medium shot", "green and gold mood"), ("Close shot", "emerald and amber mood"), ("Wide shot", "misty blue-green and gold mood")]),
("H  Palm-leaf manuscripts, verses and secret texts (keep the centre calm for a verse card)", [
 "Bundles of ancient palm-leaf manuscripts tied with cord on a stone table, a faint golden glow rising from the open bundle, dark temple hall behind.",
 f"{BOG} writing on a palm leaf with a sharp iron stylus by the light of an oil lamp, golden light sparkling from the stylus tip.",
 "A close-up of ancient palm leaves with faint scratched lines, golden light flowing along the scratches, shallow depth of field.",
 "A wooden chest opened in a dark cave, hundreds of glowing palm-leaf bundles inside, golden light spilling out onto stone.",
 f"{BOG} unrolling a long glowing palm-leaf scroll that floats open in the air before him, light flowing from it, dark temple around him.",
 "An old stone library room with shelves of palm-leaf bundles, a single shaft of golden light from a high window, dust glowing in the beam.",
 "A dim temple pillar hall with a soft, plain stone wall in the centre of the frame, glowing yantra carvings on the pillars around it, oil lamps at the base.",
 "A pair of ageing hands tying a glowing palm-leaf bundle with a red cord by lamplight, shallow depth of field, dark background.",
 "A sage's silhouette reading a bright palm leaf against a window of golden sunrise in a cave mouth, mist outside.",
 "A river carrying dozens of floating glowing palm leaves through a dark forest at night, fireflies and a tiny lamp on the bank."],
 [("Medium close shot", "warm amber mood"), ("Close shot", "gold and brown mood"), ("Wide shot", "teal and gold mood")]),
("I  Journeys: Pothigai hills, Himalaya, China and the sea", [
 f"{BOG} standing on a snow-covered Himalayan peak in a storm, hands pressed together, a glowing golden chakra at his chest and a faint ghost-like elder guru behind him.",
 "A lone sage walking over a long ancient stone bridge in a misty Chinese mountain landscape, lanterns glowing, a dragon-shaped cloud overhead.",
 f"{BOG} sitting on a rock at sunrise in the Pothigai hills, layered blue mist valleys behind him, a small oil lamp beside him.",
 "A tiny wooden boat on a calm dark ocean under a huge starry sky, a lone sage standing at the front with a glowing lantern.",
 f"{BOG} crossing a mountain stream by stepping on glowing stones, lanterns hanging from the trees, evening mist.",
 "A caravan of ancient traders and monks on a high mountain pass under a golden sunset, a sage with a staff leading at the front.",
 f"{BOG} at the mouth of a deep cave in a jungle mountain, golden light inside, vines hanging, a waterfall beside him.",
 "A Chinese-style pagoda temple on a misty cliff at dawn, a Tamil sage and an old Chinese master facing each other across a stone table with tea.",
 "A bird's-eye view of a winding mountain path lit by a thin trail of golden light, a tiny sage walking it, clouds below.",
 "A sage meditating on a floating rock above a thundering waterfall, mist and rainbows, golden sunbeams breaking through clouds."],
 [("Epic wide shot", "cold blue and gold mood"), ("Medium wide shot", "dawn pink and teal mood"), ("Dramatic low shot", "storm grey and orange mood")]),
("J  Disciples and fellow Siddhars: Agathiyar, Pulippani, Kakapujandar, Thirumoolar", [
 f"{BOG} teaching a young disciple, both sitting under a banyan tree, golden light flowing between their open palms, lamplit dusk.",
 "A giant black crow with glowing golden eyes perched on a stone, a sage in lotus pose beside it, a cosmic starry background.",
 "A short elder sage with a long white beard (Agathiyar) standing on a mountain top, a glowing blue vessel in his hand, ancient cosmic sky behind him.",
 f"{BOG} and a second sage sitting face to face on a floating stone platform, glowing geometric mandalas rotating between them, starry sky.",
 "A tiger lying calmly at the feet of a meditating sage in a jungle clearing, shafts of golden light through the trees.",
 f"{BOG} placing a hand on a kneeling disciple's head, soft golden light spreading over the disciple's body, an oil-lamp-lit temple porch.",
 "A line of eighteen small glowing sages in lotus pose on a mountain ridge at sunrise, each with a different coloured aura, seen from behind.",
 "A sage with long matted hair (Thirumoolar) sitting beside a sleeping cow in a quiet forest, glowing breath-like light rising above him.",
 f"{BOG} writing in the dust with a stick, a young disciple watching in awe, glowing patterns rising from the lines in the dust.",
 "Three sages sitting in a triangle in a dark cave around a glowing flame, their faces lit from below, golden sparks floating upward."],
 [("Medium shot", "warm amber mood"), ("Wide shot", "twilight blue and gold mood"), ("Close, low shot", "green and gold mood")]),
]
out = []
n = 0
for title, scenes, variants in CATS:
    out.append(f"\n## {title}\n")
    for si, sc in enumerate(scenes):
        for vi, (cam, mood) in enumerate(variants):
            n += 1
            out.append(f"**{n:03d}** [{title[0]}{si+1}.{vi+1}]\n{PRE}{sc} {cam}, {mood}.{SUF}\n")
hdr = ("# Bogar series - 300 Flow image prompts\n\nStyle matched to the Motive Mind reference: polished glowing illustration, dark temple/cosmic settings, one strong glow, "
       "the idea shown as light. Sage = Bogar (grey hair/beard, vibhuti, rudraksha, saffron). 10 categories x 10 scenes x 3 camera/colour variants.\n"
       "How to use: pick 25-30 prompts per video by topic (category letter), paste each into Flow (16:9). Tamil captions are added by the editor, not in the image.\n")
p = r"D:\Claude Project\Bogar\FLOW_PROMPTS_300.md"
open(p, "w", encoding="utf-8").write(hdr + "\n".join(out))
print(n, p)
