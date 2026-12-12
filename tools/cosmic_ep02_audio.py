"""Full narration for Cosmic History Ep.2 -- "The Impossible Galaxies".

Same architecture as tools/ep01_open_audio.py: each line is synthesised on its
own and placed at a computed start time (HEAD + running offset), so later the
Remotion picture is cut to the real voice track instead of the voice being
squeezed into guessed slots. Voice is the user's locked choice (2026-10-13):
en-US-ChristopherNeural, mastered.

    .venv\\Scripts\\python tools\\cosmic_ep02_audio.py
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "new-explainer-channel", "cosmic-history", "ep02-the-impossible-galaxies")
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
    [("radio", "July 2022."),
     ("norm", "The most powerful telescope ever built releases its first picture. And within weeks, astronomers start whispering a sentence nobody expected to say out loud.")],
    "These galaxies should not exist.",
    "Not far away. Not recently. They appear when the universe was only a few hundred million years old. Too early. Too big. Too bright.",
    [("norm", "Here is what happened in the headlines."),
     ("announcer", "Breaking news. The James Webb Space Telescope has found galaxies that should not exist. Some scientists are now asking, has the Big Bang just been broken?")],
    "Other scientists said it was nothing. Both sides were looking at the same pictures.",
    "So here is the question this whole video is built around. How do you build a galaxy faster than the universe seems to allow?",
    "I will answer it at the end. But fair warning. The real answer is stranger than the Big Bang being wrong.",
    "And there is a twist involving black holes that most of the coverage skipped completely.",
    # --- CH1: THE TIME MACHINE ---
    "Start with something that sounds like a trick. Every telescope is a time machine.",
    "Light does not arrive instantly. Sunlight takes eight minutes to reach you. So you never see the Sun as it is. You see it as it was, eight minutes ago.",
    "Go further. The nearest big galaxy, Andromeda, is two and a half million light years away. The light you see tonight left before humans existed.",
    "So if you want to look at the early universe, you do not need a time machine. You only need a telescope big enough to catch light that has been travelling for over thirteen billion years.",
    "That number is the age of the universe. About thirteen point eight billion years. We know it from how fast space is expanding, and from a faint glow left over from the beginning, spread across the entire sky.",
    "That glow is the oldest light there is. A baby photo of the universe, taken about three hundred and eighty thousand years after the start.",
    "In that photo, there are no stars. No galaxies. Just a smooth, hot fog of gas, with ripples a thousand times fainter than anything you could ever see.",
    "Those ripples are the whole story. Gravity pulls on the denser patches. Slowly, they gather more gas. And eventually, they light up.",
    # --- CH2: THE RECIPE ---
    "This is the recipe cosmologists trust. Gravity first. Then gas falls in. Then the first stars switch on. Then small galaxies crash together, again and again, into bigger ones.",
    "Think of baking bread. You can speed it up a little with heat. But the dough still needs time to rise.",
    "Our own Milky Way took billions of years to grow to its size. That is exactly what the recipe predicted. Early galaxies should be small, dim, and messy.",
    "For decades, that is what telescopes showed. Hubble could look back to about four hundred million years after the beginning, and what it saw was small and faint. Just as expected.",
    "Which is why nobody was ready for what came next.",
    # --- CH3: WEBB ---
    "James Webb launched on Christmas Day, 2021. Its mirror is six and a half metres wide, built from gold-coated segments, and it sees in infrared.",
    "Infrared matters here for a simple reason. As space expands, the light from the earliest galaxies gets stretched. Blue turns red. Then it stretches past red, into infrared. Your eyes cannot see it. Webb was built to.",
    "In its very first deep image, a patch of sky the size of a grain of sand held at arm's length, thousands of galaxies appeared. And some of them looked wrong.",
    "They were too bright to be that young. Candidates, at first. Dots of light that might be extremely distant, or might be something much closer, dressed up as something distant.",
    "Astronomers hate that kind of ambiguity. So they did the careful thing. They split the light into a spectrum, and measured the distances properly.",
    "And the distances held up. The most distant galaxy confirmed so far is seen as it was about two hundred and ninety million years after the Big Bang. About two percent of the universe's current age.",
    "It is already large. Already bright. Already full of newborn stars.",
    "Then a network of dishes in the Chilean desert found something stranger in it. Oxygen.",
    "Oxygen is not made in the Big Bang. It is forged inside stars, and scattered when they die. So in a galaxy only two hundred and ninety million years old, whole generations of stars had already lived, and exploded.",
    "It is like photographing a maternity ward, and finding an adult in the room.",
    "And it was not alone. When astronomers counted the bright galaxies in the first few hundred million years, there were far more than the standard model predicted. Several times more. In some surveys, much more.",
    # --- CH4: DID IT BREAK THE BIG BANG? ---
    "So did Webb break the Big Bang? This is where most headlines went wrong.",
    "The Big Bang model rests on several pillars. Space is expanding. The universe was once hot and dense. The leftover glow exists. And the early universe made mostly hydrogen and helium, in exactly the amounts we measure. Webb touched none of that.",
    "What Webb stressed is something smaller, and messier. Not how the universe began. How galaxies get built once it is running.",
    "And that stress is real. To make some of these early galaxies as massive as measured, a huge fraction of the available gas, roughly half in some estimates, had to be turned into stars. Two or three times more efficient than anything we see later.",
    "Imagine a bakery where the bread rises in an hour, and your recipe says a day.",
    "When a recipe fails, there are only so many possible reasons. And scientists, who are paid to doubt, lined up a set of suspects.",
    # --- CH5: THE SUSPECTS ---
    "Suspect number one. The measurements. Maybe these galaxies are not as massive as we think.",
    "We cannot weigh a galaxy directly. We estimate its mass from how bright it is. If something other than stars is adding light, we overcount the stars, and the galaxy looks heavier than it really is.",
    "Suspect number two. The stars themselves. In the early universe there were almost no heavy elements. Stars made from pure hydrogen and helium may have been born bigger, and shone far brighter for their weight. A crowd of giants.",
    "That would make early galaxies look more massive than they are. It is plausible. It is not proven.",
    "Suspect number three. The recipe is right, but one ingredient is missing. Gas falling in so densely, so fast, that stars form before their own explosions can blow the cloud apart.",
    "Normally, stars sabotage their own nursery. Massive stars die, explode, and shove the gas away, which slows everything down. But a theory proposed in 2023 argues that in the dense early universe, clouds could collapse faster than the first stars could die. A burst of star formation, with no brakes.",
    "It is called a feedback-free starburst. It fits a lot of the data. It is also still a theory, not a result.",
    "Suspect number four, and the wildest. New physics. Maybe dark matter behaves differently than we think. Maybe the universe expanded differently, early on. Papers exist. Evidence, so far, does not.",
    "Notice what the honest answer looks like. Several suspects. None convicted. And they could all be partly guilty.",
    # --- CH6: THE DEBATE ---
    "In April 2025, a major physics conference held a session with a title that said everything. Does JWST break cosmology?",
    "Notice the question mark. Real scientists do not agree. Some say the standard model is fine, and our galaxy formation physics just needs a patch. Others say the pile of surprises is getting too tall to ignore.",
    "Here is the point almost no one makes clearly. A model breaking is not a disaster. It is the goal. Science does not move forward by confirming recipes. It moves forward by finding the exact place where the recipe fails.",
    # --- CH7: THE BLACK HOLE TWIST ---
    "Now, the twist I promised.",
    "While astronomers argued about stars, Webb kept finding strange red dots. Small, compact, and very red. Hundreds of them. They are called, quite plainly, little red dots.",
    "At first, they looked like monster galaxies, packed with ancient stars. Another impossible discovery.",
    "But when the light was studied closely, the signature looked different. Not stars. Gas spiralling down into a black hole, wrapped in a thick cocoon of its own gas.",
    "If that is right, many of those impossibly massive galaxies were not as massive as they looked. A feeding black hole can outshine its host.",
    "That would quietly relieve one of the biggest tensions. And replace it with a new one.",
    "Because black holes have to grow too. And Webb, together with the Chandra X-ray telescope, found one in a galaxy called U-H-Z-one, only four hundred and seventy million years after the beginning. Roughly forty million times the mass of our Sun.",
    "Black holes grow by eating. Eating takes time. Starting from the remains of one dead star, there is simply not enough time to reach that size.",
    "Unless it did not start small. One idea says that, in the early universe, giant clouds of gas could collapse straight into a black hole, skipping the star stage entirely. A heavy seed, born big.",
    "That is the twist. The impossible galaxies might not be a galaxy problem at all. They might be a black hole problem, hiding inside a galaxy problem.",
    "And we still do not know which.",
    # --- CH8: THE ANSWER ---
    "So, back to the question. How do you build a galaxy faster than the universe seems to allow?",
    "Our best answer, right now, is this. Maybe you do not. Some of those galaxies may be lighter than they look, because a black hole is faking the weight. Some of them may really have formed faster, because early gas behaved in a way our recipe never allowed for.",
    "And somewhere in the middle, there may be something nobody has thought of yet.",
    "The Big Bang is fine. Our confidence about how the universe grew up was a little too high.",
    "That is not a failure. That is the most useful thing a telescope can do. Tell us exactly where we were wrong.",
    # --- CLOSE + TEASE ---
    "But notice something about all of these galaxies. Every one of them is made of the same raw material. Hydrogen and helium from the Big Bang, cooked inside stars into everything else.",
    "The oxygen Webb found in a galaxy only two hundred and ninety million years old is the same oxygen in your lungs right now.",
    "Which raises a question that sounds simple, and is not. Where did the gold in your phone, the iron in your blood, and the ground under your feet actually come from?",
    "Because the answer is not just a star. It involves a collision so violent, we only caught it for the first time in 2017.",
    "And the story of the planet you are standing on is wilder still.",
    "Next time. The planet still inside you.",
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
