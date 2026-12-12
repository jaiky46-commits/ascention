"""Full narration for Cosmic History Ep.3 -- "The Planet Still Inside You".

Same architecture as tools/ep01_open_audio.py: each line is synthesised on its
own and placed at a computed start time (HEAD + running offset), so later the
Remotion picture is cut to the real voice track instead of the voice being
squeezed into guessed slots. Voice is the user's locked choice (2026-10-13):
en-US-ChristopherNeural, mastered.

    .venv\\Scripts\\python tools\\cosmic_ep03_audio.py
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "new-explainer-channel", "cosmic-history", "ep03-the-planet-inside-you")
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"

VOICE, RATE, PITCH = "en-US-ChristopherNeural", "-8%", "-2Hz"
MASTER = ("highpass=f=75,"
          "equalizer=f=130:t=q:w=1.2:g=2.5,"
          "equalizer=f=3200:t=q:w=2:g=1.5,"
          "acompressor=threshold=-18dB:ratio=3:attack=10:release=180:makeup=2")

GAP = 0.38
HEAD = 1.2
TAIL = 1.5

LINES = [
    # --- COLD OPEN ---
    "August 17th, 2017. Twelve forty-one, Universal Time. Two detectors in America, and one in Italy, feel space itself stretch and squeeze, by less than the width of a proton.",
    "A signal rises through the noise, a rising chirp, for one hundred seconds. Then it stops.",
    "One point seven seconds later, a space telescope sees a flash of gamma rays from the same spot in the sky.",
    "Within hours, every major telescope on Earth turns to look. And what they find answers a question that physics had been stuck on for sixty years.",
    "Where does the gold come from? The gold in your ring. The iron in your blood. The ground under your feet.",
    "Here is the question for this whole video. Where did the stuff you are made of come from, and why might a piece of a dead planet still be buried underneath you?",
    "I will answer it at the end. But the answer has a twist, and the twist is that the gold story is not finished.",
    # --- CH1: STAR STUFF ---
    "Start with the simplest fact about you. Almost none of your atoms were made on Earth.",
    "The universe began with almost nothing but hydrogen and helium. That is why the Webb telescope's oldest galaxies are made of the same two gases.",
    "Everything else, the carbon in your cells, the oxygen in your lungs, the calcium in your bones, had to be built. And the only factories big enough are stars.",
    "A star is a furnace. In its core, it squeezes small atoms into bigger ones, and releases the energy that makes it shine. Hydrogen becomes helium. Helium becomes carbon and oxygen. And so on, up the table.",
    "But the furnace has a hard stop. At iron, fusion stops paying. Making anything heavier than iron takes energy instead of giving it out. A star simply cannot make gold the way it makes carbon.",
    "Iron is the end of the line. Which means the iron in your blood was made inside a star, and flung into space when that star blew up.",
    "But gold is heavier than iron. Platinum is heavier. Uranium is heavier. So where did they come from?",
    # --- CH2: THE SIXTY YEAR MYSTERY ---
    "In 1957, a famous paper worked out the recipe. To build the heaviest atoms, you do not squeeze them together. You flood them with neutrons, so fast that a nucleus swallows dozens before it can fall apart.",
    "It is called the r-process. The r stands for rapid. The recipe was clear. The kitchen was not.",
    "You need a place with an almost unthinkable number of free neutrons. For decades, astronomers pointed at exploding stars. The simulations never quite worked.",
    "In the 1970s, a stranger idea appeared. What if the factory is a collision? Not of stars. Of the dead hearts of stars.",
    "When a massive star explodes, its core can collapse into a neutron star. An object the size of a city, heavier than the Sun. A teaspoon of it would weigh billions of tons.",
    "Now imagine two of them, orbiting each other, spiralling closer for millions of years. And then, in the last few seconds, colliding at a significant fraction of the speed of light.",
    "That was the theory. A beautiful, violent, unproven theory. For forty years, nobody had ever seen it happen.",
    # --- CH3: AUGUST 2017 ---
    "Until the chirp in August 2017. The shape of that gravitational wave told scientists exactly what had collided. Two neutron stars, about a hundred and thirty million light years away.",
    "The gamma-ray flash came from the same place, less than two seconds later. That alone was a first. Gravity and light, from one event.",
    "Then, eleven hours later, a telescope in Chile found a new point of light in a galaxy that had not shown it the night before.",
    "It was glowing blue, then fading to red, over days. Astronomers had predicted that exact behaviour. They had a name for it. A kilonova.",
    "And when they split its light into a spectrum, there it was. The fingerprints of heavy elements, freshly forged, still hot and being thrown into space.",
    "The collision had flung out material equal to about four hundredths of a Sun. That is roughly thirteen thousand Earths' worth of brand new heavy atoms. Gold, platinum, and more.",
    "For the first time in history, we watched a place where gold is made.",
    # --- CH4: IS THAT THE WHOLE STORY? ---
    "So the case is closed? Not quite. And this is where the honest part begins.",
    "Neutron star collisions are rare, and they take time. Two stars have to be born, die, and then slowly spiral together, which can take hundreds of millions of years, or much longer.",
    "But some of the oldest stars we know, born when the universe was very young, already contain these heavy elements. Collisions may simply have been too slow to make all of it.",
    "So astronomers went looking for other factories. One idea is a rare, extreme kind of exploding star. Another one arrived in April 2025.",
    "Back in 2004, a magnetar, a neutron star with a magnetic field a thousand trillion times stronger than the Earth's, had a giant flare. Nobody understood part of its afterglow.",
    "Twenty years later, a team realised the flare's glow fit the radioactive decay of freshly made heavy elements. A single flare may have forged material weighing about a third of the Earth.",
    "If that is right, magnetar flares could be making up to about ten percent of the heavy elements in our galaxy, with collisions making most of the rest.",
    "It is a new result, from one event, and other scientists are still checking it. But look at what that means. We watched gold being made once, and already we are unsure it was the only way.",
    # --- CH5: THE ARRIVAL ON EARTH ---
    "Now follow those atoms. Every collision, every flare, every explosion threw heavy atoms into space. They drifted, mixed into clouds of gas, and billions of years later, one of those clouds collapsed.",
    "That cloud became a star, our Sun, and a disc of leftovers around it. Out of those leftovers, about four and a half billion years ago, our planet formed.",
    "And here the story takes a turn that has nothing to do with stars. Because the young Earth did not stay alone for long.",
    "Around the time it formed, something about the size of Mars is thought to have slammed into it. Scientists even gave the impactor a name. Theia.",
    "The impact was so violent that both worlds melted. A ring of molten rock and vapour was thrown into orbit around the Earth, and cooled, and gathered, into the Moon.",
    "That is the giant impact hypothesis. It explains why the Moon is so big for our planet, and why the Earth spins as fast as it does.",
    "But it comes with a problem that is still unsolved. Computer simulations say the Moon should be made mostly from Theia. Yet the Moon's rocks are almost chemically identical to Earth's.",
    "Almost identical. That is strange. Two bodies that began in different parts of the solar system should not match so well. Scientists have proposed ideas, from Theia forming right beside Earth, to violent mixing. None has won.",
    "So what happened to the rest of Theia? If something Mars-sized hit the Earth, and only a fraction ended up in the Moon, where did the remaining part go?",
    # --- CH6: THE PLANET INSIDE YOU ---
    "In 2023, a team of researchers published a startling suggestion. It begins with earthquakes.",
    "When a big earthquake happens, waves ring through the whole planet. And deep down, near the boundary between the mantle and the core, those waves slow down in two enormous regions.",
    "One lies under Africa. One lies under the Pacific Ocean. Each is a continent-sized blob of rock, thousands of kilometres across, sitting right on top of the core. Geologists call them large low-velocity provinces.",
    "Nobody agrees what they are. They might be piles of old oceanic crust that sank. They might be something much older.",
    "The 2023 study says they could be the buried remains of Theia. Simulations suggested that dense blobs of Theia's mantle could have sunk through the young Earth, gathered in two piles above the core, and survived for four and a half billion years.",
    "Its models found that this material would be two to three and a half percent denser than the rest of the mantle. Just dense enough to settle at the bottom, and stay.",
    "If that is true, then a piece of another world has been sitting underneath Africa and the Pacific for as long as there has been an ocean on this planet.",
    "It is a proposal. Not a proof. Other explanations are still alive. But it is the kind of idea that science can test, with better seismic maps, and with lunar and meteorite chemistry.",
    # --- CH7: THE GOLD TWIST ---
    "Now, the twist about the gold.",
    "When the Earth was young and molten, iron sank to the middle and formed the core. And gold loves iron. Most of Earth's gold went down with it.",
    "There is enough gold in the core to coat the whole surface of the Earth, in a layer several metres thick. Unreachable. Nearly three thousand kilometres down.",
    "So how did any of it end up near the surface, where we can mine it? The leading idea says it arrived later. After the core had formed, asteroids and comets kept raining down on the young Earth, and each one brought a pinch of gold, platinum and other heavy metals.",
    "That is called the late veneer. It is supported by chemistry, and it is still debated. But it suggests something remarkable.",
    "The gold in a wedding ring was forged in a collision between two dead stars, flung across a galaxy, folded into a cloud, delivered to Earth by an asteroid, and finally lifted out of a mine.",
    # --- CH8: THE ANSWER ---
    "So, back to the question. Where did the stuff you are made of come from?",
    "Your hydrogen is from the Big Bang. Your carbon and oxygen were built in stars. Your iron was thrown out when stars exploded. And a good share of your gold was forged in collisions of dead stars, and possibly in giant flares from magnetars.",
    "And the ground under your feet may hold a piece of the world that smashed into the Earth, and made the Moon.",
    "What we still do not know is how much gold came from collisions and how much from flares, why the Moon matches the Earth so closely, and whether Theia is really sitting at the bottom of the mantle.",
    "That is the point of this channel. The universe is not finished telling us who we are. Every answer opens a better question.",
    "From the first galaxies, to the atoms in your body, to the ground under your shoes. The case is still open.",
    "This is Unsolved Universe. What we do not know yet.",
]

ANNOUNCER = ("en-US-GuyNeural", "+6%", "+0Hz")  # separate news-reader voice for the radio clip
# AM-radio sound: narrow band, squashed dynamics, light distortion (static is mixed in separately)
RADIO_FX = ("highpass=f=420,lowpass=f=3100,equalizer=f=1700:t=q:w=1:g=5,"
            "acompressor=threshold=-22dB:ratio=8:attack=3:release=60:makeup=4,"
            "acrusher=bits=9:mode=log:aa=1:samples=2:mix=0.5")


async def say(text, path, voice=None, rate=None, pitch=None):
    comm = edge_tts.Communicate(text, voice or VOICE, rate=rate or RATE, pitch=pitch or PITCH, boundary="WordBoundary")
    words = []
    with open(path, "wb") as fh:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                fh.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"text": ch["text"],
                              "offset_s": ch["offset"] / 1e7,
                              "duration_s": ch["duration"] / 1e7})
    return words


def dur(path):
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


async def main():
    os.makedirs(OUT, exist_ok=True)
    parts, all_words, starts = [], [], []
    t = HEAD

    print(f"{'#':>3} {'start':>7} {'len':>6}  line")
    for i, item in enumerate(LINES):
        p = os.path.join(OUT, f"line{i:03d}.mp3")
        segs = item if isinstance(item, list) else [("norm", item)]
        text = " ".join(s[1] for s in segs)
        if len(segs) == 1 and segs[0][0] == "norm":
            words = await say(text, p)
        else:
            words, seg_files, off = [], [], 0.0
            for k, (fx, stext) in enumerate(segs):
                sp = os.path.join(OUT, f"line{i:03d}_s{k}.mp3")
                raw = sp.replace(".mp3", "_raw.mp3")
                if fx == "announcer":
                    sw = await say(stext, raw, *ANNOUNCER)
                else:
                    sw = await say(stext, raw)
                if fx in ("radio", "announcer"):
                    # static bed + squelch click at the start, then the band-limited voice
                    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", raw,
                                    "-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.05:sample_rate=24000",
                                    "-filter_complex",
                                    f"[0:a]aresample=24000,adelay=220|220,{RADIO_FX}[v];"
                                    "[1:a]highpass=f=700,lowpass=f=5500,volume=0.9[n];"
                                    "[v][n]amix=inputs=2:duration=first:weights='1 0.42':normalize=0,"
                                    "afade=t=in:d=0.04,apad=pad_dur=0.25[o]",
                                    "-map", "[o]", "-b:a", "192k", sp], check=True)
                    lead = 0.22
                else:
                    shutil.copy(raw, sp)
                    lead = 0.0
                sd = dur(sp)
                words += [{**w, "offset_s": w["offset_s"] + off + lead} for w in sw]
                seg_files.append(sp)
                off += sd + 0.12
            fl = []
            for k, sp in enumerate(seg_files):
                fl += ["-i", sp]
            cf = "".join(f"[{k}:a]aresample=24000,apad=pad_dur=0.12[a{k}];" for k in range(len(seg_files)))
            cf += "".join(f"[a{k}]" for k in range(len(seg_files))) + f"concat=n={len(seg_files)}:v=0:a=1[o]"
            subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *fl, "-filter_complex", cf,
                            "-map", "[o]", "-b:a", "192k", p], check=True)
        d = dur(p)
        starts.append(round(t, 3))
        print(f"{i:>3} {t:>7.2f} {d:>6.2f}  {text[:58]}")
        parts.append((p, t))
        all_words += [{**w, "offset_s": round(w["offset_s"] + t, 3), "line": i} for w in words]
        t += d + GAP

    total = round(t - GAP + TAIL, 2)

    inputs, filt, labels = [], "", []
    for i, (p, start) in enumerate(parts):
        inputs += ["-i", p]
        filt += f"[{i}:a]aresample=24000,adelay={int(start*1000)}|{int(start*1000)}[d{i}];"
        labels.append(f"[d{i}]")
    filt += ("".join(labels) + f"amix=inputs={len(parts)}:duration=longest:normalize=0,"
             f"{MASTER},apad,atrim=0:{total},"
             "loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    narration = os.path.join(OUT, "narration.mp3")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *inputs,
                    "-filter_complex", filt, "-map", "[out]", "-b:a", "192k", narration],
                   check=True)

    beats = {"dur": total, "S": starts}
    with open(os.path.join(OUT, "beats.json"), "w", encoding="utf-8") as fh:
        json.dump(beats, fh, indent=1)
    with open(os.path.join(OUT, "words.json"), "w", encoding="utf-8") as fh:
        json.dump(all_words, fh, indent=1)

    words_n = sum(len((" ".join(s[1] for s in l) if isinstance(l, list) else l).split()) for l in LINES)
    print(f"\nnarration: {narration}  ({dur(narration):.2f}s)")
    print(f"beats:     dur={total}s  S={starts}")
    print(f"words:     {words_n} spoken, {len(all_words)} word timings")
    print(f"pace:      {words_n / (total - HEAD - TAIL) * 60:.0f} wpm of actual speech")
    print(f"length:    {total/60:.2f} minutes")


if __name__ == "__main__":
    asyncio.run(main())
