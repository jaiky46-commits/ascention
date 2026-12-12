"""Full narration for Cosmic History Ep.1 -- "The Trial of K2-18b".

Same architecture as tools/ep01_open_audio.py: each line is synthesised on its
own and placed at a computed start time (HEAD + running offset), so later the
Remotion picture is cut to the real voice track instead of the voice being
squeezed into guessed slots. Voice is the user's locked choice (2026-10-13):
en-US-ChristopherNeural, mastered.

    .venv\\Scripts\\python tools\\cosmic_ep01_audio.py
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "new-explainer-channel", "cosmic-history", "ep01-the-997-problem")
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
    # --- COLD OPEN: escalating, date-stamped, "stay to the end" hook ---
    "April 2025. A team of astronomers makes an announcement that stops the internet.",
    "A number. Ninety-nine point seven percent.",
    "The claim: the strongest sign of alien life science has ever produced.",
    "If it holds up, this is the single biggest discovery in the history of our species.",
    "It is impossible to read the details and not feel something.",
    "But before you believe it, you need to hear the rest of the story.",
    "Because this exact scene has played out before. And last time, it ended in humiliation.",
    "Stay with me to the end. There is a twist that changes what this number actually means.",

    # --- Ch1: setting the stage -- how you put a planet on trial ---
    "First, let's set the stage. How do you put a planet on trial, when you have never once seen its face?",
    "Here is the part nobody explains well. You cannot see a planet like this. Not with any telescope we have.",
    "It is too small, too dark, too close to a star a billion times brighter than it is.",
    "Picture a single candle, held right next to a lighthouse beam, from thousands of miles away. That is the scale of the problem.",
    "So astronomers do not look for the planet itself. They look for a shadow it casts on its own star's light.",
    "They watch one star, for weeks, for years, waiting for it to blink.",
    "If a planet happens to cross directly between us and its star, it blocks a sliver of that starlight.",
    "Not much. About one part in ten thousand. A dimming so small you would never notice it with your eyes.",
    "But a sensitive enough instrument catches that flicker, over and over, on a steady rhythm. That rhythm is the planet's year.",
    "This is called the transit method, and it depends on pure chance alignment, the planet, the star, and us, lined up almost perfectly.",
    "For years, the telescope doing most of that watching was Kepler, launched in 2009, built for exactly one job. Stare at one small patch of sky, without blinking, for as long as it could.",
    "By the time its mission ended, Kepler alone had confirmed more than two thousand planets. More than half of every exoplanet we had ever found, from one telescope, watching one patch of sky.",
    "It even survived its own equipment failing. When two of its four stabilizing wheels broke in 2013, engineers kept it pointed steady using sunlight itself, pressing on its solar panels like a makeshift third wheel.",
    "It is how, in 2015, a team found the planet this whole case is built on. K2-18b.",

    # --- Ch2: meet the suspect ---
    "Meet the suspect.",
    "K2-18b orbits a small, cool, red dwarf star, less than half the mass of our Sun, barely two percent as bright.",
    "A full year on K2-18b lasts just thirty-three days. It has to orbit that close, because its star gives off so little heat and light to begin with.",
    "The planet itself is strange. About two and a half times the width of Earth. Roughly eight times the mass. Too big to be rocky like Earth. Too small to be a gas giant like Neptune.",
    "It sits in a category astronomers only started naming in 2021. A hycean world. Hydrogen plus ocean.",
    "The idea: a planet with a deep, possibly global ocean, sealed underneath a thick hydrogen atmosphere, warm enough for that water to stay liquid instead of freezing or boiling away.",
    "K2-18b was one of the first real candidates ever proposed for this category. And these worlds are useful. Bigger planets with thick atmospheres block more starlight, and leave a stronger chemical fingerprint for a telescope to read.",
    "Which is exactly why, of every strange, half-understood planet out there, this is one of the handful we can actually study in real detail.",
    "Motive, means, opportunity. On paper, K2-18b looked like a very good suspect.",

    # --- Ch3: the prior case -- Venus, 2020 (placed early, like a proof-of-mechanism) ---
    "Before we look at the evidence against K2-18b, you should know astronomers have been here before.",
    "In 2020, a team announced they had found phosphine gas in the clouds of Venus. On a rocky, hostile planet, with no known easy way to make that much of it without life.",
    "It was treated as one of the biggest science stories of the year.",
    "Then other astronomers reprocessed the same radio data. The signal was far weaker than first reported. Possibly not there at all. More likely an artifact of how the original data had been mathematically smoothed.",
    "The phosphine claim did not survive. Astronomers learned an expensive lesson about exactly how much proof an accusation this big actually requires.",
    "That lesson has a name. Five-sigma.",

    # --- Ch4: the sigma standard, explained via a myth ---
    "Think of it like the old story of the boy who cried wolf.",
    "Cry wolf once, wrongly, and people still come running. Cry wolf enough times, and the day a real wolf shows up, nobody comes.",
    "Science treats its biggest claims the same way. Announce life on another planet, get it wrong, and the next real signal gets a little harder for everyone, scientists included, to believe.",
    "So physics sets the bar brutally high. Five-sigma. A one in roughly three and a half million chance the result is just noise.",
    "Anything less is interesting. It is not proof.",

    # --- Ch5: the evidence against K2-18b ---
    "Which brings us back to the case against K2-18b.",
    "In 2023, the James Webb Space Telescope looked at starlight passing through K2-18b's atmosphere during a transit, and found methane and carbon dioxide. A real, solid result.",
    "Webb returned to this one planet again and again, through 2024 and into early 2025, using three different instruments tuned to different colors of infrared light.",
    "Then, in April 2025, the team announced the big one. A possible signature of dimethyl sulfide.",
    "On Earth, that gas has one dominant source. Marine life. Plankton, mostly. We did not know a clean, lifeless way to make much of it.",
    "Why this gas specifically: unlike oxygen, which volcanoes and some lifeless chemistry can also produce, nobody had found a convincing, large-scale, lifeless way to make dimethyl sulfide. At least, not yet.",
    "If confirmed in meaningful amounts, it would be the strongest biosignature ever proposed.",
    "So here is the number, exactly as the team reported it. Three-sigma confidence. A one in roughly three hundred and seventy chance of being a fluke.",
    "Ninety-nine point seven percent. A very good number.",
    "Compared against a five-sigma bar, built from a lesson Venus already taught us the hard way, it is nowhere near enough to close the case.",

    # --- Ch6: cross-examination ---
    "So, within weeks, other astronomers cross-examined the same data. And they did not all agree.",
    "One re-analysis confirmed methane again, at four-sigma. Solid. But found no statistically significant trace of dimethyl sulfide, or of carbon dioxide, in the same observations.",
    "Other teams showed the original result depended heavily on how the raw data was grouped and processed, and that small, defensible changes made the signal disappear.",
    "One astronomer publicly called the original three-sigma claim statistically unstable, by name.",
    "This is not a scandal. This is what real science is supposed to look like out loud, for once, instead of happening quietly behind closed doors.",
    "The case against K2-18b was not closed. It was reopened, by the same community that filed it.",

    # --- Ch7: the twist ---
    "And then, while that argument was still running, something else surfaced.",
    "Something that had been sitting quietly in old data for over a year.",
    "Dimethyl sulfide, the exact molecule this entire case depends on, was found somewhere else. Somewhere that is definitely not alive.",
    "A comet. Sixty-seven P, Churyumov-Gerasimenko, visited years earlier by the Rosetta spacecraft.",
    "Buried in that old cometary data was a chemical signature matching dimethyl sulfide. Made by ice and starlight, drifting through space, with no biology anywhere near it.",
    "For years, scientists said Earth had no known lifeless way to make this gas in quantity.",
    "A comet just proved that assumption wrong.",
    "Which means even if K2-18b's number someday reaches five-sigma, even if it survives every reanalysis, it would still not prove life. Not on its own. Not anymore.",

    # --- Ch8: the verdict, zoomed out ---
    "So did we find the first sign of life outside Earth. No.",
    "Did we find nothing. Also no.",
    "We found a planet, a number, and a molecule, all still very much in play, being tested harder than almost anything else in modern astronomy.",
    "And we found out, in public, exactly how good evidence has to be before scientists are allowed to believe something this big. Ninety-nine point seven percent is not that good. Not yet.",

    # --- CLOSE: good note (trees/gold), then tease Ep.2 ---
    "Here is a strange, comforting way to think about why this search still matters.",
    "Every atom inside a tree, carbon, hydrogen, oxygen, is common. You can find them scattered across almost any star system.",
    "Gold is rare. It takes something as violent as two dead stars colliding to make it. And still, by some scientists' reckoning, gold is not the rarest thing we know of.",
    "Arranging those common atoms into something that grows, breathes, and turns sunlight into wood needed a planet patient enough, and lucky enough, to let life happen at all.",
    "By that measure, an ordinary tree may be rarer in this universe than gold will ever be.",
    "Every forest you have ever walked through, every single leaf, is already one of the rarest things physics knows how to make.",
    "So if K2-18b, or some planet like it, ever gives us a real answer, it will not just be a planet with an interesting gas in its sky.",
    "It will mean the universe has managed the rare thing twice.",
    "The case is still open. The telescopes keep watching. And this is only the first trial. There is a bigger one waiting.",
    "Because if proving life on one planet is this hard, you have to ask a bigger question. How much do we actually know, for certain, about the universe that planet sits inside?",
    "To find out, we have to go back further than any planet. Back far enough to watch the universe's own birth certificate get questioned.",
]

async def say(text, path):
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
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
    for i, text in enumerate(LINES):
        p = os.path.join(OUT, f"line{i:03d}.mp3")
        words = await say(text, p)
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

    words_n = sum(len(l.split()) for l in LINES)
    print(f"\nnarration: {narration}  ({dur(narration):.2f}s)")
    print(f"beats:     dur={total}s  S={starts}")
    print(f"words:     {words_n} spoken, {len(all_words)} word timings")
    print(f"pace:      {words_n / (total - HEAD - TAIL) * 60:.0f} wpm of actual speech")
    print(f"length:    {total/60:.2f} minutes")


if __name__ == "__main__":
    asyncio.run(main())
