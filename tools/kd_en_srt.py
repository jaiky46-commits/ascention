# -*- coding: utf-8 -*-
r"""Karthigai Deepam: English subtitles (.en.srt) from the Tamil narration's cue timing (voice_pallavi/timing.json).
Each paragraph is split into sentences; each sentence gets its share of the paragraph's time by character count.
    .venv\Scripts\python tools\kd_en_srt.py"""
import json, os, re

A = r"D:\Claude Project\Ascension\karthigai-deepam"
EN = [
 "A fire... what if even two great gods could not find its base or its crown? And yet that same fire blazes again, every year, on top of a mountain. Lakhs of voices roar together, \"Annamalaiyarukku Arohara!\" Come, let us go to that very mountain. This is our Karthigai Deepam.",
 "Namaste! Welcome back to the channel that tells the stories of festivals celebrated in every corner and every community of India. In 2026, Karthigai Deepam falls on Tuesday, 24 November. It is the day in the month of Karthigai when the moon joins the Karthigai star, usually close to the full moon.",
 "That evening, across Tamil Nadu and Puducherry, rows of clay lamps shine at every doorstep. In Kerala the same night is Thirukarthigai. In Andhra and Telangana it is the high point of the sacred month of Karthika. Tamils living in Sri Lanka, Malaysia and Singapore, all over the world, light lamps too.",
 "This festival is very ancient. The Sangam-era work Akananuru, about two thousand years old, speaks of lamps lit on the full-moon day of Karthigai, and the poet Avvaiyar is also said to have sung of it. People then called it the great festival. So two thousand years ago this lamp-lighting festival already existed on Tamil soil. The same flame that our grandmother, and her grandmother, and hers, lit through the generations still burns at our doorstep today.",
 "So why a lamp on this day in particular? To find out, let us go back to a time before time. There, a question arose between two great gods, and the answer to that question is every lamp that burns at our door today.",
 "Once, Brahma the creator and Thirumal, the protector, fell into an argument. \"I made the whole world, so I am the greatest,\" said Brahma. Thirumal smiled. \"I protect everything you create. Without me your creation would not last a single day.\"",
 "The argument kept growing. The sky itself trembled. The devas were shaken. Who could settle the quarrel of these mighty gods?",
 "Then, suddenly, between the two of them, a great pillar of fire rose up. Brighter than a thousand suns. Look up, and it has no end. Look down, and it has no base. A flame that burns silently, without end.",
 "A voice rang out from inside that light: \"Whoever first sees my base or my crown is the greater one.\"",
 "The two looked at each other. Each was fully sure that he would win. Without another word, the challenge was accepted.",
 "Thirumal took the form of Varaha, a great boar, and dug down and down into the earth. Brahma became a swan and flew up and up, beyond the clouds and the stars.",
 "It felt as if a thousand years had passed. Thirumal went past the soil, past the ocean, past the nether worlds. But however far he dug, he could not see the base of the light. Tired, Thirumal stood humbly. \"This light has no end. I cannot measure it.\" He accepted the truth and turned back.",
 "Brahma was still flying. His wings ached, but he did not want to admit defeat. Then, near the light, he saw something slowly falling. It was a soft thazhampoo, a screwpine flower.",
 "\"Where do you come from?\" asked Brahma.",
 "\"I fell from the crown of the Lord who stands as this light. I have been falling for ages,\" said the flower.",
 "Brahma had an idea. Not a good idea. \"Come with me. Tell everyone that I reached the top and plucked you from there.\" The flower hesitated. Then it agreed.",
 "Back again, Brahma announced: \"I have seen the crown! This flower is my witness.\" The flower nodded too. But in that very moment the light roared, and Lord Shiva appeared from within it.",
 "\"Nothing can be hidden from the truth,\" said Shiva. Because he lied, Brahma's worship in temples would become rare. And indeed, in India there are very few temples for Brahma. The flower that gave false witness would no longer have a place in the worship of Shiva. The humility of Thirumal, who accepted the truth, was praised. The one who lost but told the truth was raised high. The one who lied about winning was lowered. That is the first lesson this story teaches children.",
 "This moment, when Shiva appeared from the endless light, is Lingodbhava. In our local Shiva temples, look at the back wall behind the sanctum. There you will see the Lingodbhava sculpture, with the boar below and the swan above.",
 "Then the devas begged: \"Lord, the world cannot bear your blaze. Take a calm form.\" That light cooled and became a mountain, so the devotees believe. That is Thiruvannamalai, Arunachalam, the red mountain. Shiva promised that every Karthigai he would appear again as a flame on its summit. That is the Maha Deepam. That is why Annamalai is praised as the Agni Lingam. Among the Pancha Bhuta temples for the five elements, earth, water, fire, air and space, the one for fire is Thiruvannamalai. There the mountain itself is Shiva. That is why devotees worship the mountain and walk around it.",
 "There is another light in this festival. It is the light of a child. The devas were suffering under the asura Surapadman. Only the son of Shiva could defeat him. Then Lord Shiva opened his third eye. Six sparks of fire flew out into the sky like stars. No one could bear their heat. Agni and Ganga gently carried them to the Saravana pond.",
 "There, on six lotuses, six babies appeared. The six Krittika women, the very stars of the sky, came down and raised them with love. Then Goddess Parvati came. She gathered all six children in a single embrace. The six became one: one child with six faces and twelve arms. He is Arumugan. Because the Krittika women raised him, he is Karthikeyan. Our beloved Murugan.",
 "When Murugan grew up, Goddess Parvati gave him a shining vel. With that vel Murugan defeated Surapadman and gave the world peace. As Kandan, Velan and Shanmugan, Tamils around the world celebrate him even today. In the six abodes, Thiruparankundram, Thiruchendur, Palani, Swamimalai, Thiruthani and Pazhamudircholai, the Karthigai day is especially dear to Murugan. Some people also keep a fast on the Karthigai star that comes every month.",
 "That is why, in Karthigai Deepam, we light lamps not only for Shiva's light, but also in memory of those six star-mothers who raised Murugan.",
 "This is the high point of the ten-day Brahmotsavam at Thiruvannamalai. In the early morning, the Bharani Deepam is lit inside the Arunachaleswarar temple. It is the moment the lamps for the five elements come together. At about six in the evening, as the sun sets, the Maha Deepam is lit in a ghee-filled cauldron on the summit of the 2,668-foot mountain. In that instant, lakhs of people standing at the foot of the hill roar with one voice, \"Arohara!\" At the same time, lamps are lit in homes all over the town. That light, visible from many kilometres away, burns for several days. Below, thousands of devotees walk the fourteen-kilometre girivalam.",
 "At home, we draw kolam at the doorstep and line up clay lamps along the thinnai, the windows and the walls. Children make maavilakku with rice flour and jaggery. At the temple gate, the sokkapanai, tied from dried palm leaves, is set on fire. That fire reminds us of Shiva's pillar of light. In many homes, sisters pray for the wellbeing of their brothers. In Perumal temples too, Vishnu Deepam is celebrated. In some villages, near Cuddalore for example, you can see people whirl the Karthigai chutru, a hand-held firework filled with charcoal powder, to shower sparks like rain. Once the lamps are lit in the evening, the whole house becomes like a temple.",
 "A festival without food? Pori urundai is the hero of the day. Along with it come nei appam, vella seedai, adhirasam and crisp adai! When the puffed rice is rolled with jaggery, the whole kitchen fills with the smell of jaggery. The children grab a ball and run, and the grandmother says, \"First for God!\" It is a sweet scene in every home.",
 "Now let us cross the borders. In Kerala, Thirukarthigai is an evening dear to the Goddess. People worship the Goddess as Karthyayini and as the local Bhagavathy. The Kumaranallur temple near Kottayam is famous. The whole house is lit with Karthigai lamps, and they share puzhukku made of tubers, and adai. In Andhra and Telangana, on Karthika Pournami, lamps float in Shiva temples and in the rivers. Karnataka's temples also shine with rows of lamps. In Sri Lanka, including Koneswaram in Trincomalee, Tamils light lamps in homes and temples.",
 "Two gods searched for the end of a light and did not find it. A flower lied, yet the truth shone out. Six sparks, through a mother's love, became one child.",
 "This is the message of Karthigai Deepam. God is greater than our ego. Truth matters more than victory. Like those six children, when we come together, we become whole.",
 "One clay lamp is small. Even a slight breeze makes its flame sway. But when a thousand lamps gather at every door of every street, the whole town shines like Annamalai. We are just the same. Alone, a small flame. Together, a Maha Deepam. In Tamil Nadu, in Kerala, in Andhra, or in some city across the sea, wherever we are, that light joins us together.",
 "This 24 November, wherever you are, light one lamp. A small flame for truth, for family, for hope.",
 "If you enjoyed this journey, like the video, share it with your loved ones, and subscribe to our channel. Press the bell icon too, so you do not miss the next festival journey we take across India. Wishing you all a very happy Karthigai Deepam!",
]
led = json.load(open(os.path.join(A, "voice_pallavi", "timing.json"), encoding="utf8"))
assert len(EN) == len(led), (len(EN), len(led))


def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


out, n = [], 0
for text, m in zip(EN, led):
    sents = [x.strip() for x in re.split(r"(?<=[.!?\"])\s+(?=[A-Z\"])", text) if x.strip()]
    w = [len(x) for x in sents]; tot = sum(w); t = m["start"]
    for x, wi in zip(sents, w):
        d = m["dur"] * wi / tot; n += 1
        out.append(f"{n}\n{ts(t)} --> {ts(t + d - 0.05)}\n{x}\n"); t += d
open(os.path.join(A, "karthigai-deepam.en.srt"), "w", encoding="utf-8").write("\n".join(out))
print("wrote", n, "cues")
