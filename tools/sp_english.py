"""Old Sarangapani temple video (output/Completed/sarangapani-temple, Sep 2026): English subtitle text,
one entry per cue. Adds `en` to briefs/sarangapani-temple.json (and "style": null, the setting that video was
actually voiced with, so make_en_srt finds the cached narration). The video itself is not re-rendered.

    .venv\\Scripts\\python tools\\sp_english.py
    tools\\make_en_srt.py --config config.json sarangapani-temple
"""
import json

EN = {
    "p01": "A thousand years ago, eleven hymns sung in one temple brought back four thousand lost songs.",
    "p02": "That temple is right here. The Sri Sarangapani temple, Kumbakonam.",
    "p03": "The sanctum of this temple is itself a chariot. Wheels carved in stone. Stone elephants pulling it.",
    "p04": "Here, it is said, there are gates that open for only six months.",
    "p05": "Today, we will see the seven wonders of the Sarangapani temple. The seventh is the story of those four thousand songs. Watch till the end.",
    "p05b": "A tower that touches the sky. A Goddess born in a lotus. A Lord who tried to rise for his devotee. A chariot of stone. Each one, a wonder.",
    "p06": "If you love spiritual journeys like this, subscribe right now. Come, let us begin the journey.",
    "p07": "Wonder one. The Rajagopuram that touches the sky.",
    "p08": "As soon as you enter Kumbakonam, the first thing you see, even from far away, is the Rajagopuram of the Sarangapani temple.",
    "p09": "With twelve tiers, this tower is celebrated as one of the tallest in Kumbakonam.",
    "p10": "On every tier, hundreds of colourful sculptures. The avatars of Vishnu, scenes from the Puranas, devas, sages.",
    "p11": "Stop for a moment, and look closely. Every sculpture tells a story.",
    "p12": "This is an old black-and-white photograph of the tower. Then and now, the same majesty.",
    "p12b": "Historians believe this temple's beginnings go back to the Chola period, and that it was greatly expanded under the Nayak kings. Centuries of devotion and art are blended together in these stones.",
    "p13": "Wonder two. The Goddess born in a lotus.",
    "p14": "Right next to the temple is the Potramarai tank, the tank of the golden lotus.",
    "p15": "According to the Purana, a sage named Hema Maharishi did penance on the bank of this tank. His prayer was that Mahalakshmi herself be born as his daughter.",
    "p16": "Moved by his penance, Mahalakshmi appeared as a baby in a lotus flower with a thousand petals.",
    "p17": "The sage named her Komalavalli and raised her. Even today, the Goddess of this temple is Komalavalli Thayar.",
    "p18": "A sage's penance. A lotus. A divine birth.",
    "p18b": "This golden lotus tank has one more distinction. Remember the story of the pot of nectar from our previous video? It is believed that when the pot broke, this tank was one of the places where the nectar collected.",
    "p18c": "During festivals, a float festival is held in this tank. In the glow of the lamps, the float drifting on the water looks like a dream.",
    "p19": "Wonder three. The Lord who holds the bow.",
    "p20": "The Purana says that to marry Komalavalli, Vishnu came down from Vaikuntha.",
    "p21": "In his hand he carried a bow called Sarangam. Pani means hand. The one who holds the bow Sarangam in his hand is Sarangapani.",
    "p21b": "Conch, discus, mace, sword and bow. The Saranga bow is one of Vishnu's five weapons. It is the bow that destroys evil and protects his devotees.",
    "p22": "Here the Lord has another sweet name. Aravamudhan. It means one who is like nectar that never cloys, however much you drink.",
    "p23": "Nammalvar melted with love and sang to this Lord, calling him \"Aravamudhe\". That hymn is the beginning of our seventh wonder. Keep it in mind.",
    "p23b": "Here, it is said, the Lord appears in a reclining pose, as if trying to rise a little. Behind it is a beautiful traditional story.",
    "p23c": "When Thirumazhisai Alvar came here, he is said to have asked the Lord lovingly: are you tired from walking? Why are you lying down? Rise and speak! Tradition says the Lord tried to rise at the loving voice of his devotee.",
    "p24": "Aravamudhan. Nectar that never cloys.",
    "p25": "Wonder four. A chariot that runs in stone.",
    "p26": "Now let us go inside the temple. As you walk around the sanctum, you will notice a wonder.",
    "p27": "At the base of the sanctum, huge wheels carved in stone. Yes. The sanctum itself is built in the shape of a chariot.",
    "p28": "It is said that stone elephants and horses are carved as if pulling that chariot.",
    "p29": "The sculptors carved in stone the Purana that Vishnu came down from Vaikuntha in a chariot.",
    "p30": "A chariot that has not moved even an inch for centuries. And yet, in the hearts of devotees, it is still running.",
    "p31": "A chariot that does not move. But a chariot that moves our hearts.",
    "p32": "A question for you. Do you know any other temple with a chariot-shaped sanctum like this? Tell us in the comments.",
    "p32b": "Enjoying the journey so far? There are three more wonders. If you haven't subscribed yet, do it now.",
    "p33": "Wonder five. The six-month gates.",
    "p34": "This temple has two special gates. The Uttarayana gate. The Dakshinayana gate.",
    "p35": "From Thai to Aani, the Uttarayana period, when the sun travels north. From Aadi to Margazhi, the Dakshinayana period, travelling south.",
    "p36": "It is said that in each period, devotees go in only through the gate for that season. With the sun's journey, the temple's gate changes too.",
    "p37": "When the sun changes, the gate changes.",
    "p37b": "Have you been to this temple? In which month? Through which gate did you go? Tell us in the comments. It will help other devotees too.",
    "p38": "Wonder six. A giant chariot, and a touching story.",
    "p39": "The chariot of the Sarangapani temple is celebrated as one of the largest chariots in Tamil Nadu.",
    "p40": "On the chariot festival day, as thousands of devotees pull its ropes, the chariot moves along like a tower.",
    "p41": "Devotees also tell a touching story about this temple. It is believed that for a devotee with no heir, the Lord himself came as his son and performed his last rites.",
    "p42": "The Lord who came as a son, for his own devotee.",
    "p43": "In 2015, a grand Kumbabhishekam was held at this temple.",
    "p44": "Wonder seven. Eleven hymns, four thousand songs.",
    "p45": "Now, let us come to the story we told you at the very beginning.",
    "p45b": "It is like a mystery story. A small clue. A big question. A long journey. And at the end, a great treasure.",
    "p46": "Over time, the hymns sung by the Alvars were lost. Tradition says that at one point, no one knew them in full.",
    "p47": "One day, a great saint named Nathamuni heard some devotees singing in this temple. What they sang were the eleven hymns of Nammalvar that begin with \"Aravamudhe\".",
    "p48": "In the last hymn came the line, \"these ten among the thousand\". That is, these ten, out of a thousand songs.",
    "p49": "Then where are the rest of the songs?",
    "p50": "That question took Nathamuni to Thirukkurugur, where Nammalvar was born.",
    "p51": "There, the Guru Parampara says, in deep meditation, Nammalvar himself appeared to him and gave him all four thousand hymns.",
    "p52": "Today they are the Naalayira Divya Prabandham, one of the greatest works of Tamil devotional literature. And the place where its recovery began is this Sarangapani temple.",
    "p52b": "Nathamuni is honoured for compiling those hymns and creating the tradition of singing them with music. That is why he is revered as the first in the line of Sri Vaishnava acharyas.",
    "p52c": "Even today, when the hymns are sung in temples and homes, behind every voice are those eleven hymns that were sung in this temple.",
    "p53": "Eleven hymns. Four thousand songs. One temple.",
    "p54": "The glory of a Divya Desam.",
    "p55": "One of the 108 Divya Desams, this temple has been sung by many Alvars. It is revered as one of the most important Divya Desams, after Srirangam and Tirupati.",
    "p56": "It is also counted among the Pancharanga temples on the banks of the Kaveri. In old literature, Kumbakonam is praised as Thirukkudanthai.",
    "p57": "Darshan tips.",
    "p58": "The Sarangapani temple is in the heart of Kumbakonam, right next to the Potramarai tank.",
    "p59": "The temple is open in the morning and the evening. Please confirm the timings beforehand. An early-morning darshan brings great peace of mind.",
    "p59b": "In Kumbakonam you can visit many holy places in a single day. The Sarangapani, Chakrapani and Ramaswamy temples, Adi Kumbeswarar, the Potramarai tank, the Mahamaham tank. From morning to evening, a sacred journey.",
    "p60": "Nearby are the Adi Kumbeswarar temple and the Mahamaham tank. The full story of the Kumbeswarar temple is in our previous video. The link is in the description.",
    "p60b": "A quick recap. The seven wonders of the Sarangapani temple.",
    "p60c": "One, the twelve-tier Rajagopuram that touches the sky. Two, Komalavalli Thayar, born in a lotus. Three, Aravamudhan, who holds the Saranga bow.",
    "p60d": "Four, the chariot-shaped sanctum carved in stone. Five, the six-month gates. Six, the giant chariot, and the Lord who came as a son for his devotee. Seven, four thousand songs recovered from eleven hymns.",
    "p61": "In closing, a thought.",
    "p62": "What Nathamuni heard was just eleven hymns. But that small beginning recovered four thousand songs.",
    "p63": "In your life too, a small beginning is enough. One kind word. One small prayer. One step forward.",
    "p64": "A small beginning is the doorway to a great recovery.",
    "p64b": "Now, close your eyes for a moment. Slowly breathe in. Breathe out. And say softly in your mind: Om Namo Narayanaya.",
    "p65": "Like Aravamudhan, devotion is nectar that never cloys. However much you drink, you always want more.",
    "p66": "Which wonder in this video did you like the most? One, four, or seven? Tell us the number in the comments.",
    "p67": "Om Namo Narayanaya. See you at another holy place in the next video. Don't forget to subscribe.",
}


def main():
    p = "briefs/sarangapani-temple.json"
    b = json.load(open(p, encoding="utf-8"))
    ids = [c["id"] for c in b["cues"]]
    assert ids == list(EN), set(ids) ^ set(EN)
    for c in b["cues"]:
        c["en"] = EN[c["id"]]
    b.setdefault("style", None)  # the Sep 2026 render used plain Valluvar, not the storyteller style
    json.dump(b, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("added en to", len(ids), "cues")


if __name__ == "__main__":
    main()
