"""Both answers to one prompt in a single film: uv run python -m viz.story [--still 5 190] [--range 180 210] [--height 1080] [--fps 60]

prompt -> Night Loop -> how C-L-A-U-D-E becomes notes -> Cryptogram -> credits.
"""
import argparse
import time

import moderngl
import numpy as np
from PIL import Image

from .render import CODECS, OUT, Film, encoder, smooth

MIX = 1.6                                        # seconds of a cross-fade
OPENING, CIPHER, CREDITS = 19., 17.5, 7.         # seconds of the cards, cross-fades included
GAIN = -1.3                                      # dB on Cryptogram: -14.0 LUFS against Night Loop's -15.3
GPT, OPUS = "GPT 6.3 Astra", "Opus 5.6"

# (section or None, seconds from there, caption)
NIGHT = [
    (None, 2.5, "Night Loop, composed by GPT 6.3 Astra (Codex), 88 bars"),
    (None, 10, "The opening motif, A–D–E–F, is recast in every genre"),
    (1, 0, "Bossa nova"),
    (2, 0, "Funk"),
    (3, 0, "Swing jazz"),
    (4, 0, "Drum and bass"),
    (5, 0, "From minor to major at last, like night giving way to dawn"),
]
SPELL = 7, 40.                                   # the finale spells the name from here on
CRYPT = [
    (None, 1.2, "The piano spells the name, one note at a time"),
    (None, 8.7, "The same six notes over new chords"),
    (None, 16.6, "A full theme grows out of the six notes"),
    (1, 0, "Orchestral waltz"),
    (2, 0, "The six notes turn minor in a three-voice fugue"),
    (3, 0, "Swing: the fugue's eighth notes become the bass's quarters"),
    (4, 0, "Japanese fusion and city pop"),
    (5, 0, "8-bit, then drum and bass with the theme stretched to double"),
    (6, 0, "11/8 time: five letters plus six"),
    (7, 0, "Full ensemble, with guests from the earlier genres"),
    (*SPELL, "The name spelled in six major triads, one per letter"),
    (8, 0, "Back to the piano"),
    (8, 22.2, "A music box spells the name and holds back the last E"),
]
TRIADS = ["A♭", "C", "F", "E♭", "B♭", "C"]       # each letter is the third of its chord
NAME, TONES = "CLAUDE", "CEAGDE"
LAND = -.6                                       # Cryptogram's clock when the name has reached its place under the roll


def ramp(t, a, d=.6): return float(smooth((t - a) / d))


class Story:
    def __init__(self, height):
        ctx = moderngl.create_standalone_context(require=410)
        self.night, self.crypt = (Film(k, height, "simple", ctx, self) for k in ("night-loop", "cryptogram"))
        self.size = self.night.size
        self.t1 = OPENING                                               # when each song starts
        self.card = self.t1 + self.night.duration - .8                  # when the cipher card starts to come in
        self.t2 = self.card + CIPHER
        self.end = self.t2 + self.crypt.duration - 1.
        self.duration = self.end + CREDITS
        self.captions = {}
        for f, table, model in ((self.night, NIGHT, GPT), (self.crypt, CRYPT, OPUS)):
            at = [(0 if sec is None else f.starts[sec]) + dt for sec, dt, *_ in table]
            self.captions[f] = list(zip(at, at[1:] + [1e9], [r[2] for r in table])), model
            for *_, caption in table:
                w = f.glyphs(caption, 22, "demi")[1] / f.k
                assert w < 740, (round(w), caption)
        c = self.crypt
        hits = sorted((float(c.song.t0[i]), int(i), n) for i, (_, n) in c.motif.items())
        self.first, self.spell = hits[:6], []
        assert [n for *_, n in self.first] == list(range(6))
        t = c.starts[SPELL[0]] + SPELL[1]
        for n in range(6):
            t = next(h[0] for h in hits if h[0] > t and h[2] == n)
            self.spell.append(t)
        self.fly = {i: max(.35 + .1 * n, t0 - 4.2) for t0, i, n in self.first}      # when a letter reaches its first note

    # ---- hooks called while a roll is drawn ------------------------------------------------------------------------------
    def hides(self, f, i, t): return f is self.crypt and i in self.fly and t < self.fly[i]

    def owns_name(self, t): return t < LAND

    def over(self, f, t):
        rows, model = self.captions[f]
        w = f.glyphs(f.cfg["title"], 30, "bold")[1] / f.k
        f.text(model, 60 + w + 16, 72, 21, "medium", f.col[0])
        for a, b, caption in rows:
            v = ramp(t, a, .5) * (1 - ramp(t, b - .3, .3))
            f.text(caption, 1860, 962, 22, "demi", a=v, align=1)
        if f is not self.crypt: return
        self.name(t)
        # letters leave the name for the first six notes
        if t < 4:
            f0 = 24 / 46
            for t0, i, n in self.first:
                p = ramp(t, self.fly[i] - .95, .95)
                if not 0 < p < 1: continue
                x0, y0 = 960 + (n - 2.5) * 62 - f.glyphs(NAME[n], 46, "bold")[1] / f.k / 2, 944
                x1, y1 = self.where(t0 - t, float(f.row(f.song.pitch[i], -1)), f.layer[i])
                f.text(NAME[n], x0 + (x1 + 4 - x0) * p, y0 + (y1 - 17 - y0) * p, 46, "bold", f.rgb[i] * p + f.col[0] * (1 - p), .85, 0,
                       scale=1 + (f0 - 1) * p)
        a, b = self.spell[0] - .3, f.starts[8]
        v = ramp(t, a, .4) * (1 - ramp(t, b - .4, .4))
        if v > 0:
            f.text("Chords", 60, 969, 19, "medium", a=.8 * v)
            for n, (s, ch) in enumerate(zip(self.spell, TRIADS)):
                hot = float(t >= s) * np.exp(-max(0, t - s) * .5)
                f.text(ch, 240 + n * 84, 969, 38, "bold", f.col[0] * hot + f.ink * (1 - hot), v * ramp(t, s - .06, .12))

    def where(self, u, q, z):
        """Screen position (design px) of a point of the flat roll."""
        x = np.array([u * 1.22 - 1.75, (q - .5) * 4.6 + .2, z * .02, 1.]) @ np.frombuffer(self.crypt.cam, "f4").reshape(4, 4)
        return (x[0] / x[3] * .5 + .5) * 1920, (.5 - x[1] / x[3] * .5) * 1080

    # ---- cards ---------------------------------------------------------------------------------------------------------
    def opening(self, t):
        f = self.night
        red = f.col[0]
        out = 1 - ramp(t, 11.6, .5)
        if out > 0:
            f.text("Prompt (excerpt)", 240, 296, 26, "bold", red, out * ramp(t, .4))
            swap = ramp(t, 6.6, .6)
            def slot(x, y, size, face, a):                               # the only words that differ between the two prompts
                w0, w1 = (f.glyphs(n, size, face)[1] / f.k + 6 for n in ("Codex", OPUS))
                w = w0 + (w1 - w0) * swap
                f.text("Codex", x + w / 2, y - 14 * swap, size, face, red, a * (1 - swap), .5)
                f.text(OPUS, x + w / 2, y + 14 * (1 - swap), size, face, red, a * swap, .5)
                return w
            def row(y, size, face, a, *parts):
                x = 240
                for p in parts:
                    x += slot(x, y, size, face, a) if p is None else f.glyphs(p, size, face)[1] / f.k
                    if p is not None and a > .004: f.text(p, x - f.glyphs(p, size, face)[1] / f.k, y, size, face, a=a)
            for n, parts in enumerate((
                    ("I'd like to try building an environment where you (", None, ") make music."),
                    ("Using GeneralUser GS and FluidSynth, write a demo that shows your skill as a composer.",),
                    ("Something like a medley that moves across several genres would be good.",))):
                row(445 + 145 * n, 32, "demi", out * ramp(t, .9 + 1.1 * n, .8), *parts)
        v = lambda a: ramp(t, a, .8)
        f.text("One prompt, two models, two pieces of music", 960, 435, 46, "bold", a=v(12.1), align=.5)
        for x, name, tool, a in ((640, GPT, "Codex", 13.2), (1280, OPUS, "Claude Code", 13.7)):
            f.text(name, x, 640, 60, "bold", red, v(a), .5)
            f.text(tool, x, 692, 28, "medium", a=.8 * v(a), align=.5)

    def cipher(self, c):
        """c: seconds since the card appeared."""
        f, red, ink = self.crypt, self.crypt.col[0], self.crypt.ink
        t = c - CIPHER                                                   # Cryptogram's clock
        v = lambda a, d=.7: ramp(c, a, d) * (1 - ramp(t, LAND - 1.6, .6))
        f.text("Cryptogram", 960, 108, 52, "bold", a=v(.9), align=.5)
        f.text("Composed by Opus 5.6 (Claude Code)", 960, 150, 24, "bold", red, v(.9), .5)
        f.text("Write the alphabet in rows of seven and read the note at the top of each column.", 960, 276, 25, "medium",
               a=.8 * v(1.8), align=.5)
        hit = [5.2 + 1.15 * n for n in range(6)]
        x, y = lambda col: 960 + (col - 3) * 96, lambda r: 368 + r * 62
        f.text("Note names", x(0) - 96, y(0) + 10, 18, "medium", a=.8 * v(3), align=1)
        f.rect(x(0) - 48, y(0) + 17, 96 * 7, 2, ink, .35 * v(3))
        for n, h in enumerate(hit):                                      # the column that is being read
            g = ord(NAME[n]) - 65
            e = v(h, .25) * (1 - ramp(c, h + .95, .3))
            f.rect(x(g % 7) - 38, y(0) - 40, 76, 62 * (g // 7) + 56, red, .16 * e)
        for g in range(26):
            r, col = divmod(g, 7)
            e = max([v(h, .25) * (1 - ramp(c, h + .95, .3)) for n, h in enumerate(hit)
                     if g == ord(NAME[n]) - 65 or chr(65 + g) == TONES[n]] or [0])
            f.text(chr(65 + g), x(col), y(r), 38, "bold" if r == 0 else "medium", red if e > .02 else ink,
                   max(e, (.95 if r == 0 else .5)) * v(3 + .2 * r), .5)
        for n, h in enumerate(hit):
            x = 960 + (n - 2.5) * 150
            f.text("↓", x, 748, 30, "medium", a=.6 * v(h + .3, .3), align=.5)
            f.text(["do", "mi", "la", "sol", "re", "mi"][n], x, 930, 21, "medium", a=.7 * v(h + .4, .3), align=.5)
        f.text("A French musical cryptogram", 960, 1008, 26, "demi", a=.8 * v(12.3), align=.5)
        self.name(t)

    def name(self, t):
        """The name and its notes, on the way from the card to their place under the roll."""
        if t >= LAND: return
        f, c = self.crypt, t + CIPHER
        p = ramp(t, LAND - 1.5, 1.5)
        mix = lambda a, b: a + (b - a) * p
        for n in range(6):
            h, x = 5.2 + 1.15 * n, 960 + (n - 2.5) * mix(150, 62)
            f.text(NAME[n], x, mix(700, 944), 92, "bold", f.ink, mix(1, .3) * max(ramp(c, 4.2, .6) * .3, ramp(c, h, .3)), .5, scale=mix(1, .5))
            f.text(TONES[n], x, mix(854, 973), 92, "bold", f.col[0] * (1 - p) + f.ink * p, mix(1, .6) * ramp(c, h + .3, .3), .5,
                   scale=mix(1, 20 / 92))

    def credits(self, c):
        f = self.crypt
        v = lambda a: ramp(c, a, .8)
        for x, title, sub, model, tool, a in ((600, "Night Loop", "A–D–E–F", GPT, "Codex", 1.), (1320, "Cryptogram", "C-L-A-U-D-E", OPUS, "Claude Code", 1.5)):
            f.text(title, x, 430, 62, "bold", a=v(a), align=.5)
            f.text(sub, x, 482, 28, "bold", a=.8 * v(a), align=.5)
            f.text(model, x, 578, 38, "bold", f.col[0], v(a), .5)
            f.text(tool, x, 620, 25, "medium", a=.8 * v(a), align=.5)
        f.text("GeneralUser GS played by FluidSynth", 960, 854, 21, "medium", a=.8 * v(2.2), align=.5)

    # ---- the whole film --------------------------------------------------------------------------------------------------
    def frame(self, t):
        """16 bit pixels of one frame, bottom row first."""
        n, c = self.night, self.crypt
        song1, song2 = lambda: n.frame(t - self.t1), lambda: c.frame(t - self.t2)
        shots = [(-9., n, lambda: n.page(0, lambda: self.opening(t))), (self.t1 - 2., n, song1),
                 (self.card, c, lambda: c.page(0, lambda: self.cipher(t - self.card))), (self.t2 + LAND - 1.6, c, song2),
                 (self.end, c, lambda: c.page(0, lambda: self.credits(t - self.end)))]
        i = max(j for j, s in enumerate(shots) if s[0] <= t)
        def shoot(s):
            s[2]()
            return np.frombuffer(s[1].out[1].read(components=3, alignment=1, dtype="nu2"), "u2")
        px, m = shoot(shots[i]), ramp(t, shots[i][0], MIX)
        if i and m < 1: px = (shoot(shots[i - 1]) * np.float32(1 - m) + px * np.float32(m) + .5).astype("u2")
        dark = min(1., t / .5, (self.duration - t) / 1.)
        return px if dark >= 1 else (px * np.float32(max(0, dark))).astype("u2")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--still", type=float, nargs="*", help="write PNGs at these seconds of the film")
    ap.add_argument("--range", type=float, nargs=2, help="render only this part")
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--codec", choices=list(CODECS), default="hevc")
    ap.add_argument("--crf", type=int, default=16)
    a = ap.parse_args()
    st = Story(a.height)
    if a.codec == "h264": st.night.dither = st.crypt.dither = 1 / 255
    out = OUT / "story"
    out.mkdir(parents=True, exist_ok=True)
    print(f"Night Loop {st.t1:.2f}  cipher {st.card:.2f}  Cryptogram {st.t2:.2f}  credits {st.end:.2f}  end {st.duration:.2f}", flush=True)
    if a.still is not None:
        for t in a.still:
            px = st.frame(t).reshape(st.size[1], st.size[0], 3)[::-1]
            Image.fromarray((px / 257 + .5).astype("u1")).save(out / f"{t:06.1f}.png")
        return
    t0, t1 = a.range or (0, st.duration)
    dst = out / f"one-prompt-two-models{'.part' if a.range else ''}.mp4"
    delay = lambda t: f"aresample=48000,adelay={round(t * 48000)}S:all=1"
    graph = (f"[1:a]{delay(st.t1)}[a];[2:a]volume={GAIN}dB,{delay(st.t2)}[b];"
             f"[a][b]amix=inputs=2:normalize=0:duration=longest,apad,atrim={t0}:{t1},asetpts=PTS-STARTPTS[m]")
    enc = encoder(dst, st.size, a.fps, t1 - t0, a.codec, a.crf, ["-i", st.night.cfg["audio"], "-i", st.crypt.cfg["audio"]],
                  ["-filter_complex", graph, "-map", "[m]"], "Night Loop / Cryptogram", f"{GPT} / {OPUS}")
    n, began = round((t1 - t0) * a.fps), time.time()
    for i in range(n):
        enc.stdin.write(st.frame(t0 + i / a.fps))
        if i % 1800 == 1799: print(f"{i + 1}/{n} {(i + 1) / (time.time() - began):.0f} fps", flush=True)
    enc.stdin.close()
    if enc.wait(): raise SystemExit("ffmpeg failed")
    print(dst)


if __name__ == "__main__":
    main()
