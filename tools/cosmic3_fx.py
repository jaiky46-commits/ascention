"""Sound design for Ep.3 (numpy synth; copied from cosmic2_fx.py and extended). Mixed later under the unchanged narration with
sidechain ducking. New for Ep.3: the rising gravitational-wave chirp (cold open + ch.3), a gamma-ray flash hit, deep rumble under the
Earth scenes (ch.5-7), risers into every chapter change, heartbeat pulse under the question beats, sparkles on gold, word-synced hits."""
import wave
import numpy as np
from cosmic2_fx import SR, band, whoosh, boom, thump, chime, tick, riser, shimmer


def chirp_sig(length, f0=35, f1=420):
    """A rising 'chirp' like the 2017 signal made audible: frequency and amplitude climb, then stop dead."""
    n = int(length * SR); t = np.arange(n) / SR
    tau = np.clip(1 - t / length, 1e-3, 1)
    f = f0 + (f1 - f0) * (1 - tau ** (3 / 8)) / (1 - 1e-3 ** (3 / 8))
    f = np.clip(f0 * tau ** (-3 / 8), f0, f1)
    a = np.clip(tau ** (-1 / 4) / 6, 0, 1) ** 1.2
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + .35 * np.sin(2 * ph)) * a
    y[-int(.01 * SR):] *= np.linspace(1, 0, int(.01 * SR))
    return y * .55


def rumble(length, rng):
    n = int(length * SR)
    y = band(n, 25, 110, rng)
    k = np.linspace(0, 1, n)
    return y * np.sin(np.pi * k) ** .6 * (0.7 + .3 * np.sin(2 * np.pi * 0.13 * np.arange(n) / SR))


def heartbeat(beats, rng, bpm=62):
    n = int(beats * 60 / bpm * SR) + SR; y = np.zeros(n, np.float32)
    for b in range(beats):
        for off, g in ((0, 1.0), (.22, .6)):
            i = int((b * 60 / bpm + off) * SR); L = int(.25 * SR); t = np.arange(L) / SR
            seg = np.sin(2 * np.pi * (48 + 30 * np.exp(-t * 30)) * t) * np.exp(-t * 18) * g
            y[i:i + L] += seg[: max(0, min(L, n - i))]
    return y * .8


def hum(length, f=120.0):
    n = int(length * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * .5 + np.sin(2 * np.pi * f * 2 * t) * .2) * np.sin(np.pi * np.linspace(0, 1, n)) ** .3 * .25


def synth(shots, path, dur, words=None, wt=None, segments=()):
    rng = np.random.default_rng(13)
    n = int((dur + 3) * SR)
    L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)
    cues = [0]

    def put(sig, t, pan=0.0, g=1.0):
        i = int(max(0, t) * SR)
        if i >= n: return
        sig = np.asarray(sig[: n - i], np.float32)
        L[i:i + len(sig)] += sig * g * (1 - max(0, pan)); R[i:i + len(sig)] += sig * g * (1 + min(0, pan))
        cues[0] += 1

    # deep-space hum bed in 10 s blocks
    blk = 10 * SR
    for i in range(0, n, blk):
        t = (np.arange(i, min(n, i + blk)) / SR)
        drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(55, .5, 0), (82.4, .28, 1.2), (110, .16, 2.1), (164.8, .06, 3.3)]) * (.7 + .3 * np.sin(2 * np.pi * .05 * t))
        fade = np.clip(t / 4, 0, 1) * np.clip((dur + 2 - t) / 4, 0, 1)
        L[i:i + len(t)] += drone * .09 * fade; R[i:i + len(t)] += np.roll(drone, 300) * .09 * fade
    air = band(n, 150, 900, rng) * .045
    L += air; R += np.roll(air, 900)

    def W(line, word):
        return wt(line, word)

    # ---- cold open: detector hum, date hit, the chirp, the gamma flash
    put(hum(9.0), 0.0, 0, .5)
    put(riser(1.2, rng, 200, 1400), max(0, W(0, "August") - 1.2), 0, .5); put(boom(rng, True), W(0, "August"), 0, .9)
    for q, w in enumerate(("Twelve", "forty-one", "Universal", "Time")):
        put(tick(1500 + q * 150) * 2, W(0, w), 0, .6)
    for q, w in enumerate(("Two", "America", "Italy")):
        put(chime(660 + q * 110, 1.4), W(0, w), (-.5, -.3, .5)[q], .5)
    put(whoosh(1.0, rng, True), W(0, "stretch") - .2, -.4, .6); put(whoosh(1.0, rng, False), W(0, "squeeze") - .1, .4, .6)
    put(chime(1760, 2.0), W(0, "proton"), 0, .5)
    t0, t1 = W(1, "rises"), W(1, "stops")
    put(band(int((t1 - t0 + 1.5) * SR), 300, 4000, rng) * .07, t0 - 1.0, 0, 1.0)   # detector noise
    put(chirp_sig(t1 - t0 + .05), t0, 0, 1.0)
    put(thump(rng), t1 + .05, 0, .5)
    put(heartbeat(3, rng), W(2, "One") - .1, 0, .6)
    put(riser(1.6, rng, 300, 2600), W(2, "flash") - 1.6, 0, .55); put(boom(rng, True), W(2, "flash"), 0, 1.0); put(shimmer(2.5, rng), W(2, "flash"), 0, .8)
    for q, w in enumerate(("gold#2", "iron", "ground")):
        put(chime(880 if q == 0 else 520, 2.2), W(4, w), (-.4, 0, .4)[q], .6)
    put(heartbeat(5, rng), W(5, "Where") - .2, 0, .55)
    put(heartbeat(4, rng), W(44, "If") - .2, 0, .5)
    put(heartbeat(4, rng), W(59, "Where") - .2, 0, .5)
    # ---- ch.3 chirp again
    put(chirp_sig(2.6), W(21, "exactly") + .1, 0, .7); put(boom(rng, False), W(21, "collided"), 0, .7)
    # ---- word-synced hits
    HITS = [(11, "iron", "boomBIG"), (11, "gold", "thump"), (12, "Iron", "boom"), (13, "gold", "thump"), (13, "Platinum", "thump"), (13, "Uranium", "thump"),
            (14, "In 1957", "chime"), (15, "rapid", "whoosh"), (17, "collision", "boom"), (19, "colliding", "boomBIG"), (20, "beautiful", "stamp"), (20, "violent", "stamp"),
            (20, "unproven", "stamp"), (22, "gamma-ray", "chime"), (22, "Gravity", "chime"), (24, "blue", "chime"), (24, "red", "chime"), (24, "kilonova", "chimeHI"),
            (25, "fingerprints", "sparkle"), (26, "thirteen", "ticks"), (27, "watched", "sparkle"), (28, "Not", "stamp"), (31, "April 2025", "boom"),
            (32, "giant", "boom"), (33, "third", "chime"), (34, "ten", "thump"), (35, "once", "chime"), (39, "slammed", "boomBIG"), (39, "Theia", "chime"),
            (40, "Moon", "chime"), (42, "identical", "stamp"), (43, "None", "stamp"), (45, "In 2023", "boom"), (46, "slow", "riserS"), (47, "Africa", "thump"),
            (47, "Pacific", "thump"), (50, "percent", "ticks"), (52, "proof", "stamp"), (53, "twist", "boom"), (54, "gold", "sparkle"), (55, "Unreachable", "stamp"),
            (57, "late", "sparkle"), (58, "collision", "chime"), (58, "flung", "chime"), (58, "folded", "chime"), (58, "delivered", "chime"), (58, "lifted", "chimeHI"),
            (60, "Bang", "chime"), (60, "stars", "chime"), (60, "exploded", "thump"), (60, "gold", "sparkle"), (64, "case", "stamp"), (65, "Unsolved", "chimeHI")]
    for ln, w, fx in HITS:
        t = W(ln, w)
        if fx == "boomBIG": put(boom(rng, True), t, 0, 1.0)
        elif fx == "boom": put(boom(rng, False), t, 0, .85)
        elif fx == "thump": put(thump(rng), t, float(rng.uniform(-.3, .3)), .8)
        elif fx == "stamp": put(thump(rng), t + .05, 0, 1.0); put(boom(rng, False), t + .05, 0, .5)
        elif fx == "chime": put(chime(float(rng.choice([660, 740, 880, 990]))), t, float(rng.uniform(-.3, .3)), .6)
        elif fx == "chimeHI": put(chime(1320, 3.0), t, 0, .7); put(shimmer(2.0, rng), t, 0, .6)
        elif fx == "sparkle": put(shimmer(2.5, rng), t, float(rng.uniform(-.4, .4)), 1.0)
        elif fx == "whoosh": put(whoosh(.6, rng, True), t - .2, 0, .6)
        elif fx == "riserS": put(riser(1.6, rng), t - 1.4, 0, .45)
        elif fx == "ticks":
            for q in range(10): put(tick(1800 + (q % 3) * 200), t - 1.4 + q * .14, float(rng.uniform(-.4, .4)), .45)
    # ---- risers into chapter changes
    for nm, t in segments[1:]:
        put(riser(2.2, rng, 90, 1400), t - 2.2, 0, .5); put(boom(rng, False), t, 0, .55)
    # ---- rumble under the Earth scenes (lines 38-58)
    a, b = W(38, "And"), W(58, "The")
    k = a
    while k < b:
        put(rumble(min(12.0, b - k + 2), rng), k, 0, .5); k += 10.0
    # ---- per shot: transition whooshes + particle shimmer
    PARTK = {"rprocess", "neutronneed", "atomdrift", "moonform", "sinkblobs", "coresink", "veneer", "onlyway", "lateveneer", "goldtwist", "notmadehere"}
    for s in shots:
        t0, t1 = s["t0"], s["t1"]; d = t1 - t0; p = s["params"]; pan = float(rng.uniform(-.5, .5))
        tr = p.get("tr", "fade")
        if s["i"] == 0: continue
        if tr == "whip": put(whoosh(.55, rng, True), t0 - .2, pan, .8)
        elif tr in ("zoom", "push"): put(whoosh(.8, rng, True), t0 - .45, pan, .6)
        elif tr == "flash": put(riser(1.2, rng), t0 - 1.2, 0, .4); put(boom(rng, False), t0, 0, .7)
        elif tr in ("iris", "wipe", "blur"): put(whoosh(.6, rng, False), t0 - .05, pan, .45)
        else: put(whoosh(.7, rng, False), t0 - .1, pan, .3)
        if (s["kind"] == "f" and p.get("t") == "particles") or (s["kind"] == "x" and s["name"] in PARTK):
            put(shimmer(d, rng), t0, -pan, .7)
        for c in p.get("co") or []:
            if isinstance(c[3], str): put(chime(1320, 1.2), wt(s["line"], c[3]), -.2, .25)
    for ch in (L, R):
        wet = np.zeros_like(ch)
        for dl, g in ((.031, .35), (.047, .28), (.071, .22), (.113, .16), (.167, .1)):
            k = int(dl * SR); wet[k:] += ch[:-k] * g
        ch += wet * .5
    peak = max(np.abs(L).max(), np.abs(R).max())
    out = (np.stack([L, R], 1) / peak * .9 * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(out.tobytes())
    print("sfx ->", path, "cues:", cues[0])
