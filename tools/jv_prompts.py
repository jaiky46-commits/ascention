"""Writes FLOW_PROMPTS.md for jambavan-part1 / jambavan-part2 (stills + animated hook shots)."""
NW = "No watermark, no sparkle mark, no logo, no text, no letters. "
ST = (" Cinematic hyper-realistic digital painting, epic Ramayana film look, anamorphic lens, shallow depth of field, golden-hour and "
      "teal-orange grade, volumetric light rays, floating dust and embers, ultra-detailed 8K, vertical 9:16 composition.")
HAN = "Hanuman, a mighty golden-brown vanara, muscular humanlike build, thick golden fur, long tail, gold armlets and a gold headband"
JAM = "Jambavan, an ancient giant bear king, silver-grey shaggy fur, white mane, deep amber wise eyes, rudraksha beads, leaning on a wooden staff"
KRI = "young Krishna, dark blue skin, peacock-feather crown, yellow dhoti, a flute, painterly devotional style"
HEAD = ("# Flow prompts, {s}\n\n**Rules:** every prompt starts with the no-watermark line; run flow-generate `clean` on every image and clip; Shorts are 9:16. "
        "Characters are painterly epic art, never a photo-real face of a real person. Paste the character lock word-for-word in every prompt so Hanuman, "
        "Jambavan and Krishna look the same across both parts.\n\n**Character locks:**\n- HANUMAN = {h}\n- JAMBAVAN = {j}\n- KRISHNA = {k}\n\n## A. Stills\n")


def tbl(rows):
    return ("| # | scene (narration beat) | Flow image prompt (9:16) |\n|---|---|---|\n"
            + "\n".join(f"| {i:02d} | {a} | {NW}{b}{ST} |" for i, (a, b) in enumerate(rows, 1)))


def atb(rows):
    return ("| use still | what moves | Flow image-to-video prompt (5-8 s, 9:16) |\n|---|---|---|\n"
            + "\n".join(f"| {a} | {b} | {c} |" for a, b, c in rows))


p1 = [
    ("Hook: vast sea, nobody can cross", "a vast stormy ocean at dusk seen from a rocky shore, a hundred-yojana horizon, dark waves, a line of vanara warriors as tiny silhouettes, dramatic clouds"),
    ("Vanara army, heads bowed", "a long line of vanara warriors sitting on the shore with heads bowed in despair, blue twilight, waves crashing, grief, seen from behind and the side"),
    ("Hanuman alone on a rock", f"{HAN}, sitting alone and silent on a huge sea rock, chin on fist, deep in thought, blue twilight rim light, waves below"),
    ("Jambavan walks toward him", f"{JAM}, walking slowly across the wet sand toward a distant rock, long shadow, wind in his fur, dignified, low camera angle"),
    ("'Why this silence?' two-shot", f"{JAM}, standing before the seated {HAN}, a hand reaching to his shoulder, warm gold light beginning to break through teal clouds"),
    ("Childhood memory: sun as a fruit", "a tiny child vanara in golden light leaping into the sky toward a huge glowing orange rising sun, arms outstretched, rays bursting, epic scale"),
    ("Strength forgotten (the sages' curse, tradition)", "a faint spectral silhouette of a great sage with a raised hand above a small vanara child, golden mist, mystical legend mood, painterly"),
    ("Son of the wind", f"{HAN}, with wind swirling around him, fur and tail streaming, dust and leaves spiralling, sky turning gold, heroic shot from below"),
    ("Extreme close-up: the eyes", f"extreme close-up of the eyes of {HAN}, dark amber, reflecting the sea and a distant fire, just beginning to glow red, sea spray on fur"),
    ("Rising on Mahendra mountain", f"{HAN}, standing tall on the peak of Mahendra mountain at sunrise, one fist raised to the sky, cape of clouds, sea far below, golden rays, triumphant"),
    ("Cliffhanger: Jambavan watching", f"{JAM}, alone in the foreground gazing up at the sky with a quiet knowing look, a tiny figure leaping across the glowing horizon behind him"),
]
a1 = [
    ("04 (Jambavan walks)", "Jambavan walks toward camera",
     "Slow cinematic dolly-back. The giant bear king walks steadily toward the camera along the shore, shaggy fur and white mane rippling in the sea wind, waves rolling behind, sand kicking up, volumetric light."),
    ("09 (eyes) - THE HOOK SHOT", "Hanuman's eyes turn RED",
     "Locked extreme close-up. The dark amber eyes slowly ignite from amber to glowing blood-red, a pulse of heat shimmer around them, sea spray on the fur, the red reflection grows, a final slow blink. Sound idea: deep heartbeat, then a swelling drone."),
    ("10 (rising)", "Hanuman rises and roars",
     "Low-angle hero shot. The vanara rises to full height on the mountain peak, raises his fist, clouds part, golden rays burst, a cape of mist swirls, fur ruffles in the wind."),
]
p2 = [
    ("Hook: Hanuman grows big", f"{HAN}, standing on a mountain peak, his body grown to the size of the mountain, towering into the clouds, a tiny vanara army far below looking up in awe, golden sunrise behind, ultra-wide dramatic scale"),
    ("The leap into the sky", f"{HAN}, in mid-leap, body stretched horizontal, streaking across a glowing sky above the ocean, a trail of cloud and light, tiny shore far below"),
    ("Jambavan alone on the shore", f"{JAM}, standing alone on the empty shore watching the sky, a small shrinking speck of light above the sea, calm, golden-teal dusk, wide shot"),
    ("Born from Brahma's yawn (tradition)", "a cosmic scene of Brahma with four faces on a lotus in a swirling golden nebula, a huge bear spirit emerging from his yawn as light, devotional painterly style, mystical"),
    ("Chiranjivi: the eternal watcher", f"{JAM}, sitting still on a rock as seasons and ages pass around him, day and night blending in a time-lapse sky, stars wheeling, ancient temple ruins rising and fading"),
    ("Vamana asks for three steps", "a small Brahmin dwarf boy Vamana with a parasol and a sacred thread standing humbly before a grand king Mahabali in a golden court, painterly devotional style, warm light"),
    ("Trivikrama: the giant stride", "Vishnu as the colossal Trivikrama, one foot on the earth and the other raised across the sky, cosmos, stars, planets and clouds beneath him, a tiny kingdom below, divine golden glow, god-scale"),
    ("Jambavan circles the Lord", f"{JAM}, running in a great circle around the base of a colossal glowing divine foot, motion trails of gold light, devotion and awe, wide low angle"),
    ("He knew everything", f"extreme close-up of the amber eye of {JAM}, reflecting the sea, a tiny leaping figure and a golden flame of memory, wise and tearful"),
    ("Teaser: Jambavan vs Krishna (tradition)", f"{JAM}, facing {KRI}, in a dark forest cave mouth, locked in a tense wrestling stance, torchlight, dust, two titans, dramatic chiaroscuro, legend mood"),
    ("Closing: Krishna smiles", f"close-up portrait of {KRI}, a warm gentle knowing smile, soft golden light on his face, the peacock feather catching the light, shallow depth of field, serene, glowing backlight"),
]
a2 = [
    ("01 (Hanuman grows) - OPENING HOOK", "Hanuman GROWS BIG",
     "Wide locked shot. The golden vanara standing on the peak grows steadily larger, his body rising to the size of the mountain and towering into the clouds, the ground trembling, rocks and dust lifting, the vanara army shrinking below, golden light flaring."),
    ("07 (Trivikrama)", "the stride across the cosmos",
     "Slow epic tilt-up. The colossal divine foot lifts and strides across the sky, clouds and stars swirling beneath it, light waves radiating, the tiny kingdom shaking below."),
    ("11 (Krishna smiles) - CLOSING HOOK", "Krishna SMILES",
     "Locked close-up. The calm face of the blue-skinned youth slowly breaks into a warm, knowing smile, eyes crinkling softly, the peacock feather sways, a gentle golden light blooms behind him, a soft breeze moves his hair."),
]
N1 = "\n\n**Part 1 animation focus (as requested):** Hanuman's eyes turn red (shot 09). Animation total across both parts: 6 clips (3 + 3); every other beat is a still with the shake-free sub-pixel zoom. The growth to giant size is in Part 2 so the two Shorts have different payoffs.\n"
N2 = ("\n\n**Part 2 animation focus (as requested):** Hanuman grows big (shot 01, the opening hook) and Krishna smiles (shot 11, the closing hook). "
      "Brahma's yawn, Vamana, Trivikrama and the cave fight are tradition scenes: add a small 'tradition / artist's imagination' chip when rendering.\n")
for s, p, a, n in (("jambavan-part1", p1, a1, N1), ("jambavan-part2", p2, a2, N2)):
    t = HEAD.format(s=s, h=HAN, j=JAM, k=KRI) + tbl(p) + "\n\n## B. Animated hook shots (Flow image-to-video; first column = the still to animate)\n" + atb(a) + n
    open(f"output/Ascention/{s}/FLOW_PROMPTS.md", "w", encoding="utf-8").write(t)
    print(s, len(p), "stills,", len(a), "animations")
