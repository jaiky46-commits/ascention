"""Google Flow prompt sheet for Bhagavad Gita Episode 1: the user's G1-G18 (+ REF-K / REF-A consistency images and
G-T1 / G-T2) reworked to the channel's reference look (hyper-real cinematic art, golden hour, saturated gold/teal, HDR),
photos only, plus g19-g22 for the sections added to reach 22 minutes. File names match tools/gita1_script.py.

    .venv\\Scripts\\python tools\\gita1_flow_prompts.py   -> output/gita-01/FLOW_PROMPTS.md
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gita1_script import H, SCRIPT  # noqa: E402

STYLE = ("Hyper-realistic cinematic digital art, epic Mahabharata-era India, golden-hour light, dramatic glowing sky, rich "
         "saturated gold, saffron and red tones with deep teal shadows, HDR, volumetric light rays, floating dust and golden "
         "particles, ultra-detailed 8K, 16:9, no text, no letters, no watermark.")
REF_K = ("Portrait of Lord Krishna as a young charioteer, dark blue-toned skin, calm half-smile, peacock feather in a golden "
         "crown, yellow silk garment, gold ornaments, warm golden light. " + STYLE)
REF_A = ("Portrait of Arjuna, a strong young warrior prince of ancient India, bronze armour, long hair tied back, holding a "
         "large ornate bow, determined eyes, warm golden light. " + STYLE)
F = {
    "g01_kurukshetra": ("G1", "Dawn over the vast Kurukshetra battlefield, two enormous armies facing each other across an open plain, banners, chariots and elephants, dust and golden mist, a single chariot with white horses in the centre."),
    "g02_bhishma_arrows": ("G2", "An old white-bearded warrior lying on a bed of arrows on the battlefield at sunset, calm face, soldiers standing at a respectful distance."),
    "g03_blind_king": ("G3", "A blind old king seated on a throne in a dim ancient palace hall, lamp light, a loyal minister seated beside him speaking softly."),
    "g04_dice_game": ("G4", "A royal game of dice in a grand ancient Indian palace hall, princes seated around a board, tense faces, a smiling schemer rolling the dice."),
    "g05_forest_exile": ("G5", "Five princes and a queen walking through a deep forest in simple clothes, sunlight filtering through tall trees, exile."),
    "g06_peace_envoy": ("G6", "Krishna (REF-K) standing in a royal assembly hall as a peace envoy, kings and ministers seated around, a proud prince refusing with a raised hand."),
    "g07_armies_aerial": ("G7", "Aerial view of two huge ancient armies forming battle lines, thousands of soldiers, chariots, elephants and flags."),
    "g08_chariot_silent": ("G8", "Wide shot: the chariot between two silent armies, Arjuna (REF-A) seated with head bowed, Krishna (REF-K) standing beside him, calm, evening light."),
    "g09_duryodhana_drona": ("G9", "A proud young prince in rich armour walking up to an elderly teacher-warrior with white hair and a bow, the army behind them."),
    "g10_bhishma_conch": ("G10", "An old white-bearded warrior standing in a chariot blowing a large conch shell with full force, banners flying, dramatic sky."),
    "g11_white_horses": ("G11", "A grand chariot drawn by four white horses, Krishna (REF-K) and Arjuna (REF-A) standing in it, both blowing conch shells, a flag with Hanuman on top."),
    "g12_arjuna_bow": ("G12", "Arjuna (REF-A) in the chariot raising his great bow, tense moment before battle, Krishna (REF-K) holding the reins."),
    "g13_chariot_between": ("G13", "The chariot halted alone between the two armies, Krishna (REF-K) turning to speak to Arjuna (REF-A), wide shot, golden light."),
    "g14_elders_ahead": ("G14", "View over Arjuna's shoulder toward the opposing army, where an old white-bearded warrior and an elderly teacher stand in front, faces of relatives behind them."),
    "g15_trembling_hands": ("G15", "Close-up of Arjuna's (REF-A) trembling hands as the great bow slips from his grip, sweat on his skin, shallow depth of field."),
    "g16_arjuna_pleads": ("G16", "Arjuna (REF-A) pleading with Krishna (REF-K), eyes wet, hands folded, Krishna listening calmly."),
    "g17_arjuna_slumped": ("G17", "Arjuna (REF-A) sitting slumped on the chariot floor, bow and arrows lying at his feet, head bowed, grief."),
    "g18_krishna_smile": ("G18", "Close-up of Krishna (REF-K) with a gentle, knowing smile, soft golden light."),
    "g19_eighteen": ("NEW", "Eighteen glowing palm-leaf manuscript bundles arranged in a great circle on a stone floor around a single oil lamp, the Kurukshetra plain faintly visible beyond a doorway, mystical."),
    "g20_chariot_symbol": ("NEW", "Symbolic art: a golden chariot drawn by five white horses with flowing reins, Krishna (REF-K) as the calm charioteer, a glowing human silhouette seated behind him, cosmic sky, the chariot as a metaphor for body, senses and mind."),
    "g21_gita_world": ("NEW", "An old leather-bound book and a palm-leaf manuscript lying open side by side on a wooden desk in warm lamplight, a globe and spectacles beside them, pages too blurred to read."),
    "g22_jyotisar": ("NEW", "A huge ancient banyan tree with hanging roots beside a sacred pond at sunset in Kurukshetra, a small shrine and a sculpted chariot under it, pilgrims walking, golden light."),
}
THUMB_BG = ("YouTube thumbnail background, 16:9, hyper-realistic epic cinematic digital art, ultra-saturated, HDR, extreme "
            "contrast. LEFT HALF: Arjuna (REF-A) slumped in the chariot with the bow fallen at his feet under a dark dramatic "
            "sky. RIGHT HALF: Krishna (REF-K) in profile, calm, looking toward the left, golden rim light. TOP: darker area left "
            "empty for large title text. Red smoke and golden embers, strong vignette, no text, no letters, no watermark.")
THUMB_ALL = ("YouTube thumbnail, 16:9, hyper-realistic epic cinematic digital art, ultra-saturated, HDR. Left: Arjuna slumped in "
             "the chariot with the bow fallen at his feet. Right: Krishna in profile with a calm smile, golden rim light. Top "
             "centre: huge bold 3D yellow-gold Tamil text \"ஒரே ஒரு வரி!\" with a thick black outline on a red brush-stroke "
             "banner. A small gold corner badge with Tamil text \"கீதை 1\". Red smoke and golden embers, strong vignette.")


def main():
    uses = collections.Counter(i[0] for i in SCRIPT if i[0] != H)
    first, scene = {}, ""
    for i in SCRIPT:
        if i[0] == H:
            scene = i[1].title()
        else:
            first.setdefault(i[0], scene)
    assert set(uses) <= set(F), set(uses) - set(F)
    rows = [f"| {k} | {F[n][0]} | `{n}.jpg` | {first.get(n, '–')} | {uses.get(n, 0)} | {F[n][1]} {STYLE} |"
            for k, n in enumerate(sorted(F), 1)]
    doc = f"""# பகவத் கீதை அத்தியாயம் 1 – Google Flow prompts ({len(F)} photos, photos only) + thumbnail

These are your G1–G18, reworked to the channel's reference look, plus four new pictures (marked NEW) for the sections
added to reach 22 minutes. The style line is already in every prompt, so paste each one as it is.

**Step 1: the two reference images** (keep Krishna and Arjuna the same in every image and every episode, if your Flow
supports reference images / "ingredients"):
- **REF-K (Krishna):** {REF_K}
- **REF-A (Arjuna):** {REF_A}

**Step 2:** make each photo below in **16:9**, using REF-K / REF-A wherever the prompt names them. Save with the exact file
name into `C:\\Users\\Radhika\\Mana_Vizhippunarvu\\output\\gita-01\\flow\\`. Photos only, no clips.

| # | Your # | Save as | First used in | Lines | Prompt (paste as is) |
|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

## Thumbnail (16:9), same formula as the Chola and Skanda Sashti thumbnails
Your plan: "ஒரே ஒரு வரி!" big across the top, plus a small "கீதை 1" corner badge, the same badge on every episode.
- **Background** (I add the Tamil text and the badge), save as `g_thumb_bg.jpg`: {THUMB_BG}
- **All-in-one** (like your Chola and Skanda Sashti thumbnails; check every letter): {THUMB_ALL}
"""
    os.makedirs("output/gita-01/flow", exist_ok=True)
    open("output/gita-01/FLOW_PROMPTS.md", "w", encoding="utf-8").write(doc)
    print(len(F), "photo prompts")


if __name__ == "__main__":
    main()
