"""Sound design v2 for Ep.2 (numpy synth, mixed later under the unchanged narration with sidechain ducking).
Per-scene ambience (radio static, deep-space hum, particle shimmer), pitched risers into reveals, whooshes at cuts,
booms/thumps on big beats, ticks on counters, chimes on discoveries. Light on memory: no full-length FFTs."""
import wave
import numpy as np

SR = 44100


def band(n, lo, hi, rng):
    """Band-limited noise via short FFT blocks (keeps memory small for long signals)."""
    out = np.empty(n, np.float32); blk = 1 << 16
    f = np.fft.rfftfreq(blk, 1 / SR); m = (f >= lo) & (f <= hi)
    for i in range(0, n, blk):
        X = np.fft.rfft(rng.standard_normal(blk)); X[~m] = 0
        y = np.fft.irfft(X, blk)[: min(blk, n - i)]
        out[i:i + len(y)] = y
    return out / (np.abs(out).max() + 1e-9)


def whoosh(length, rng, up=True):
    n = int(length * SR); k = np.linspace(0, 1, n)
    lo, mid, hi = band(n, 80, 500, rng), band(n, 500, 2500, rng), band(n, 2500, 9000, rng)
    if up: e1, e2, e3 = np.sin(np.pi * k ** 1.2) ** 2, np.sin(np.pi * np.clip(k * 1.1, 0, 1)) ** 2 * k, k ** 3
    else: e1, e2, e3 = (1 - k) ** 2, np.sin(np.pi * k) ** 2, np.sin(np.pi * k * .6) ** 2 * (1 - k)
    y = lo * e1 * .9 + mid * e2 * .8 + hi * e3 * .5
    return y / (np.abs(y).max() + 1e-9) * .6


def boom(rng, big=True):
    n = int((3.0 if big else 1.6) * SR); k = np.arange(n) / SR
    f = 32 + (68 if big else 40) * np.exp(-k * 6)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * (1.5 if big else 2.8))
    return sub * (1.0 if big else .7) + band(n, 60, 1600, rng) * np.exp(-k * 16) * (.5 if big else .3)


def thump(rng):
    n = int(.7 * SR); k = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(70 * np.exp(-k * 14) + 40) / SR) * np.exp(-k * 9) + band(n, 200, 3000, rng) * np.exp(-k * 40) * .5


def chime(base=880, length=2.6):
    n = int(length * SR); k = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k) * np.exp(-k * r) * a for f, r, a in [(base, 1.6, 1), (base * 1.5, 2.0, .5), (base * 2, 2.6, .3), (base * 3, 3.4, .15)])
    return s * .14 * np.clip(k / .01, 0, 1)


def tick(f=1800):
    n = int(.08 * SR); k = np.arange(n) / SR
    return np.sin(2 * np.pi * f * k) * np.exp(-k * 90) * .35


def riser(length, rng, f0=120, f1=1100):
    n = int(length * SR); k = np.linspace(0, 1, n)
    tone = np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * k ** 2) / SR) * k ** 2 * .3
    return band(n, 400, 7000, rng) * k ** 2.2 * .6 + tone


def shimmer(length, rng):
    """Granular sparkle for particle scenes."""
    n = int(length * SR); y = np.zeros(n, np.float32)
    for _ in range(int(length * 14)):
        f = rng.uniform(2200, 6500); L = int(rng.uniform(.04, .16) * SR); i = rng.integers(0, max(1, n - L))
        k = np.arange(L) / SR
        y[i:i + L] += np.sin(2 * np.pi * f * k) * np.exp(-k * 30) * rng.uniform(.05, .14)
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** .5
    return y * env


def static(length, rng, level=1.0):
    n = int(length * SR)
    y = band(n, 900, 7000, rng) * .5
    crack = (rng.random(n) < 0.0015) * rng.uniform(-1, 1, n) * 1.4
    hum = np.sin(2 * np.pi * 120 * np.arange(n) / SR) * .08
    return (y + crack + hum) * level


def tune(length, rng):
    n = int(length * SR); k = np.linspace(0, 1, n)
    f = 700 + 900 * np.sin(np.pi * k * 1.5) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * .12 * np.sin(np.pi * k)


def synth(shots, path, dur, env=None):
    rng = np.random.default_rng(11)
    n = int((dur + 3) * SR)
    L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)

    def put(sig, t, pan=0.0, g=1.0):
        i = int(max(0, t) * SR)
        if i >= n: return
        sig = np.asarray(sig[: n - i], np.float32)
        L[i:i + len(sig)] += sig * g * (1 - max(0, pan)); R[i:i + len(sig)] += sig * g * (1 + min(0, pan))

    # deep-space hum bed (slow chord + air), built in 10 s blocks
    blk = 10 * SR
    for i in range(0, n, blk):
        t = (np.arange(i, min(n, i + blk)) / SR)
        drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(55, .5, 0), (82.4, .28, 1.2), (110, .16, 2.1), (164.8, .06, 3.3)]) * (.7 + .3 * np.sin(2 * np.pi * .05 * t))
        fade = np.clip(t / 4, 0, 1) * np.clip((dur + 2 - t) / 4, 0, 1)
        L[i:i + len(t)] += drone * .10 * fade; R[i:i + len(t)] += np.roll(drone, 300) * .10 * fade
    air = band(n, 150, 900, rng) * .05
    L += air; R += np.roll(air, 900)

    # cold open radio: static, dial snap, tuning whine
    put(static(3.1, rng), 0.0, 0, .35); put(tick(900) * 3, 0.32, 0, .9); put(tune(1.0, rng), 0.3, .1, .8)
    put(riser(2.0, rng), 1.0, 0, .55); put(boom(rng, True), 2.98, 0, 1.0); put(chime(660, 3.0), 3.1, -.2, .7)
    put(whoosh(3.6, rng, True), 4.4, 0, .6); put(riser(3.2, rng, 200, 1600), 4.8, 0, .4)
    for s in shots:
        if s["name"] == "radio3":
            put(static(s["t1"] - s["t0"] - 3.6, rng, .9), s["t0"] + 3.3, 0, .28); put(tune(.8, rng), s["t0"] + 2.9, -.2, .7)
            for q, tt in enumerate((3.4, 7.1, 11.5)): put(whoosh(.7, rng, True), s["t0"] + tt, (-.5, .5, 0)[q], .5); put(thump(rng), s["t0"] + tt + .8, 0, .7)

    PART = {"particles"}
    CODEPART = {"clump", "starburst", "cocoon", "seeds", "feedback", "assembly", "reddots_many", "cmbfog"}
    BIG = {"bigword": [(0.05, "boom")], "nobody": [(0.05, "boom")], "twist": [(0.0, "boomBIG")], "headline_wrong": [(0.0, "whoosh"), (.5, "stamp")],
           "verdict": [(.7, "thump"), ("v2", "thump")], "impossible2": [(.55, "stamp")], "lineup": [(.3, "stamps")], "suspect": [(0.05, "whoosh"), (0.9, "chime")],
           "suspects_title": [(.3, "thumps")], "counter13": [(0.3, "ticks")], "lightruler": [(0.5, "ticks")], "uhz1": [(1.2, "ticks"), (0.2, "chime")],
           "agebar": [(0.3, "riserS"), ("f0.55", "chime")], "pctgrid": [(1.2, "thump")], "countbars": [("f0.78", "boom")], "gauge": [(0.5, "ticks")], "qcard": [(0.3, "riserS")],
           "crossout": [(.3, "whoosh"), (.42, "thump")], "answer": [(0.1, "whoosh"), (0.4, "chime")], "finecheck": [(0.1, "chime")], "dontknow": [(0, "riserS")],
           "growth": [(0.8, "riserS"), ("end", "boom")], "tension": [(0.45, "riserS")], "conference": [(0.1, "crowd")], "pile": [(0.3, "thumps")],
           "redshift": [(0, "riserL")], "elements": [(0.3, "chime")], "lungs": [(0.4, "whoosh"), (0.6, "chime")], "wrongwhere": [(0.1, "riserS")], "qmark": [(0, "boom")]}
    for s in shots:
        t0, t1 = s["t0"], s["t1"]; d = t1 - t0; p = s["params"]; pan = float(rng.uniform(-.5, .5))
        tr = p.get("tr", "fade")
        if s["name"] == "open8": continue
        if tr == "whip": put(whoosh(.55, rng, True), t0 - .2, pan, .8)
        elif tr == "zoom": put(whoosh(.8, rng, True), t0 - .45, pan, .6)
        elif tr == "flash": put(riser(1.4, rng), t0 - 1.4, 0, .5); put(boom(rng, False), t0, 0, .8)
        elif tr in ("iris", "wipe"): put(whoosh(.6, rng, False), t0 - .05, pan, .45)
        else: put(whoosh(.7, rng, False), t0 - .1, pan, .3)
        if s["kind"] == "f" and p.get("t") in PART or (s["kind"] == "x" and s["name"] in CODEPART):
            put(shimmer(d, rng), t0, -pan, .8)
        if s["kind"] == "r" and s["name"] in ("gnz11", "ndg9422", "egsy8p7", "jadesz13", "redquasar", "lrd", "pandoradist", "kilonova", "m82", "orion", "sn1987a", "m87"):
            put(chime(float(rng.choice([740, 880, 990]))), t0 + d * .8, .2, .6)  # arrival at the inset
        if s["kind"] == "f" and p.get("co"): put(chime(1320, 1.4), t0 + d * p["co"][0][3], -.2, .35)
        for rel, fx in BIG.get(s["name"], []):
            if rel == "v2": tt = t0 + .7 + max(.9, d * .32)
            elif rel == "end": tt = t0 + d - .3
            elif isinstance(rel, str): tt = t0 + d * float(rel[1:])
            else: tt = t0 + rel
            if fx == "boomBIG": put(boom(rng, True), tt, 0, 1.0)
            elif fx == "boom": put(boom(rng, False), tt, 0, .85)
            elif fx == "thump": put(thump(rng), tt, 0, .85)
            elif fx == "stamp": put(thump(rng), tt + .18, 0, 1.0); put(boom(rng, False), tt + .18, 0, .6)
            elif fx == "stamps":
                for q in range(4): put(thump(rng), t0 + d * .3 + q * .3 + .18, (q - 1.5) / 3, .8)
            elif fx == "thumps":
                for q in range(5): put(thump(rng), tt + q * .4, (q - 2) / 4, .6)
            elif fx == "chime": put(chime(float(rng.choice([660, 880]))), tt, .2, .7)
            elif fx == "ticks":
                for q in range(int(min(d * .6, 6) / .14)): put(tick(1800 + (q % 3) * 200), tt + q * .14, float(rng.uniform(-.4, .4)), .5)
            elif fx == "whoosh": put(whoosh(.6, rng, True), tt, pan, .6)
            elif fx == "riserS": put(riser(1.6, rng), max(0, tt - .2), 0, .45)
            elif fx == "riserL": put(riser(d * .7, rng, 90, 900), tt, 0, .4)
            elif fx == "crowd": put(band(int(min(d, 6) * SR), 200, 2500, rng) * np.sin(np.linspace(0, np.pi, int(min(d, 6) * SR))) * .25, tt, 0, .5)
    # small room: a few feedback-free delay taps (cheap, no long FFT)
    for ch in (L, R):
        wet = np.zeros_like(ch)
        for dl, g in ((.031, .35), (.047, .28), (.071, .22), (.113, .16), (.167, .1)):
            k = int(dl * SR); wet[k:] += ch[:-k] * g
        ch += wet * .5
    peak = max(np.abs(L).max(), np.abs(R).max())
    out = (np.stack([L, R], 1) / peak * .9 * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(out.tobytes())
    print("sfx ->", path)
