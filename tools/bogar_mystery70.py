# Generates D:\Claude Project\Bogar\FLOW_PROMPTS_MYSTERY_70.md : for each of the 70 Bogar episodes, 1 cover + 6 mystery-arc shots (490 prompts).
# Theme: Bogar the all-knowing sage who walks between dimensions and jumps from body to body. All 70 covers are unique (14 x 10 x 7 combos, lcm 70).
STYLE = ("No watermark. No text, no letters, no captions anywhere in the image. Polished hyper-real digital illustration, dark cinematic lighting, "
         "saturated colours, smooth painterly skin and fabric, one strong glowing light source, mysterious and awe-inspiring, 16:9. ")
BOG = "Siddhar Bogar, an elderly Tamil sage with grey hair, long grey beard, white vibhuti lines on forehead and arms, dark rudraksha malas and a saffron robe"
SUF = " Keep the bottom 18% of the frame darker and uncluttered for a Tamil caption."
SUF_COVER = " Keep the top 22% and the bottom 22% of the frame darker and uncluttered so Tamil title text can be added."

WORLDS = [  # (short name, scene description)
 ("a frozen dimension", "a frozen world of ice mountains under a green aurora sky, giant ice crystals glowing blue"),
 ("a world of floating temples", "a purple sky where ancient temple towers float on islands of rock linked by bridges of golden light"),
 ("a sea of stars", "an endless dark ocean mirroring a galaxy, glowing lotus flowers floating on the water"),
 ("a burning world", "a red desert under a fiery sky with two huge suns and rivers of molten gold"),
 ("a forest of light", "a dark jungle where every tree and leaf glows with soft blue and green light, fireflies like stars"),
 ("a city of the Siddhars", "a hidden mountain city of golden domes and stone stairways in the clouds, lamps glowing in every window"),
 ("a world under the earth", "a vast glowing underground cavern with a river of liquid gold and crystal pillars as tall as towers"),
 ("a world of giant planets", "a rocky platform in deep space with three giant ringed planets filling the sky, meteors crossing"),
 ("a world of mirrors", "an endless hall of tall glowing mirrors, each showing a different sky, a faint golden floor reflecting everything"),
 ("a world of silent sand", "a golden desert at night with a huge glowing moon, giant carved stone faces half buried in the dunes"),
 ("a storm dimension", "a black sky of lightning in gold and violet over a stone island, waves of light crashing"),
 ("a clockwork cosmos", "a vast dark space filled with slowly turning giant golden wheels and rings like an ancient cosmic clock"),
 ("a lotus realm", "a cloud sea at sunrise with giant pink-gold lotuses as big as houses floating, soft mist and glowing petals"),
 ("a world of ancient ruins", "enormous broken stone temples half sunk in a purple twilight sea, glowing carvings on the ruins"),
]
BODY = [  # sage leaving one body and entering another
 "a glowing translucent copy of the sage stepping out of his own body and into the body of a sleeping young man lying on a stone floor, golden light spreading through the young man's chest",
 "the sage's glowing spirit leaping from an old dying body into a healthy young body, a bridge of golden light between them, the old body fading to ash",
 "a glowing blue sage-spirit rising out of a lifeless body under a tree and floating into the body of a sleeping deer, the deer's eyes opening with golden light",
 "a lifeless young body on a stone slab with a glowing golden mist pouring into it from the sage's raised palm, the body's eyes starting to open",
 "two bodies lying side by side on a temple floor, one old, one young, a spiral of golden light spinning between their chests while the sage's silhouette stands between them",
 "a glowing ghost-like sage stepping through the chest of a startled stranger, golden sparks bursting from the stranger's eyes",
 "a sage's body sitting calm and still in lotus pose while his glowing double flies away through the roof of the cave, one silver thread still tied to the body",
 "a row of five different bodies (an old man, a child, a woman, a warrior, a priest) each with the same glowing golden eyes, seen from the same sage's point of view",
 "the sage's face melting into golden light and re-forming as the face of a young man, a mirror beside him showing both faces at once",
 "a sage's glowing spirit leaving a body of stone, a living statue turning from granite into flesh, the stone cracking with golden light",
]
KNOW = [  # the sage who knows everything
 "the sage with eyes wide open and glowing gold, countless glowing ancient letters and symbols spiralling around his head like a galaxy of knowledge",
 "the sage seated calmly while thousands of glowing palm-leaf pages fly around him in a huge circle, each page shining with golden light",
 "a giant glowing third eye opening on the sage's forehead, beams of golden light shooting outward and lighting a dark temple",
 "the sage standing still while a ghostly vision of the whole earth, with oceans, mountains and temples, glows inside his open palm",
 "the sage pointing at a dark sky where glowing constellations rearrange themselves into the shape of an ancient lotus map",
 "the sage looking into a still pool of black water that shows a different glowing scene from the past, the future and a distant world at the same time",
 "the sage whispering to a glowing orb of light that shows a tiny moving image of a village, a temple and a ship, while stars wheel above him",
 "a transparent glowing outline of the sage with his whole body filled with a swirling universe of stars and planets",
 "the sage with both hands raised, hundreds of glowing clay pots, herbs and metals hovering in the air around him in perfect order, each lit gold",
 "the sage sitting still while the shadows of every other sage in history, glowing and translucent, stand in a ring behind him",
]
MOOD = ["amber and teal", "deep blue and gold", "crimson and gold", "violet and gold", "ice blue and orange", "emerald and amber", "magenta and teal"]
POSE = ["sitting cross-legged, eyes closed, calm", "standing with one hand raised toward the viewer", "floating in lotus pose above the ground",
        "looking sideways with glowing gold eyes, mysterious half-smile", "walking toward the viewer through glowing mist", "kneeling with palms pressed together",
        "reaching one hand into a glowing rift in the air"]

def episode(i):
    A = WORLDS[i % 14]
    B = WORLDS[(i * 5 + 3) % 14]
    if B == A:
        B = WORLDS[(i * 5 + 4) % 14]
    bd = BODY[i % 10]
    kn = KNOW[(i * 3 + 1) % 10]
    mood = MOOD[i % 7]
    pose = POSE[(i * 2) % 7]
    cover = (f"{STYLE}On the right 45% of the frame, a large close-up of {BOG}, {pose}, a golden halo behind his head and golden sparks around him, eyes faintly glowing gold. "
             f"On the left and centre, a huge tear in the air like a doorway of light that opens onto {A[1]}, and in front of it {bd}. "
             f"His face is large and sharp, strong rim light, {mood} colour mood.{SUF_COVER}")
    shots = [
     ("HOOK (unexplained image)", f"{STYLE}A mysterious dark temple hall at night, in the centre {kn}. A faint doorway of light glows behind him. {mood} colour mood, dramatic low angle.{SUF}"),
     ("THE DOOR OPENS", f"{STYLE}{BOG} standing in a dark ancient temple, one hand pressed against the air as a crack of golden light splits open in front of him like a doorway, light spilling out onto the stone floor, through the crack a glimpse of {A[1]}. {mood} colour mood.{SUF}"),
     ("CROSSING THE DIMENSION", f"{STYLE}Seen from behind, {BOG} walking through a glowing golden doorway out of a dark stone temple into {A[1]}, his robe lit by the other world's light, sparks drifting around him. Wide cinematic shot, {mood} colour mood.{SUF}"),
     ("THE OTHER WORLD", f"{STYLE}A vast wide cinematic view of {B[1]}, a tiny glowing sage figure in lotus pose standing small in the middle for scale, one strong glowing light source. {mood} colour mood.{SUF}"),
     ("BODY TO BODY", f"{STYLE}{bd[0].upper() + bd[1:]}, dark ancient temple background lit by oil lamps and a golden glow. Medium wide shot, {mood} colour mood.{SUF}"),
     ("CLIFFHANGER (next episode tease)", f"{STYLE}{BOG} in a dark corridor turning to look straight at the viewer with glowing gold eyes, behind him a sealed stone door with a thin line of bright light around its edge, a hand-print of golden light on the door. Close, slightly low shot, {mood} colour mood.{SUF}"),
    ]
    return A[0], B[0], cover, shots

out = ["# Bogar 7000 - 70 episode mystery kits (490 Flow prompts)\n",
       "Theme: Bogar is the sage who knows everything, walks between dimensions and moves from one body to another. Every episode has 1 COVER (use for the thumbnail, add Tamil text later) and 6 mystery-arc shots: "
       "hook, door opens, crossing, other world, body to body, cliffhanger. Each episode uses a different pair of worlds, so no two covers match.\n"
       "Use: generate the cover first (2-3 tries), then the 6 shots, and pick extra scenes from FLOW_PROMPTS_300.md to fill the rest of the video. Upload the best Bogar face as a reference image so he looks the same in all 70 episodes.\n"]
cover_set = set()
n = 0
for i in range(1, 71):
    a, b, cover, shots = episode(i)
    cover_set.add(cover)
    out.append(f"\n## EPISODE {i:02d}  (worlds: {a} -> {b})\n")
    out.append(f"**E{i:02d}-COVER**\n{cover}\n")
    n += 1
    for k, (name, p) in enumerate(shots, 1):
        out.append(f"**E{i:02d}-{k}** {name}\n{p}\n")
        n += 1
p = r"D:\Claude Project\Bogar\FLOW_PROMPTS_MYSTERY_70.md"
open(p, "w", encoding="utf-8").write("\n".join(out))
print(n, "prompts;", len(cover_set), "unique covers;", p)
