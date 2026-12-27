"""Render one song: uv run python -m viz.render night-loop [--still 12.5 40] [--range 30 45] [--height 1080] [--fps 60]"""
from __future__ import annotations

import argparse
import subprocess
import time
from pathlib import Path

import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import midi, shaders as S
from .songs import SONGS, THEMES, load_song

OUT = Path(__file__).resolve().parents[1] / "out"
W, H = 1920, 1080                       # design size, everything in px is scaled from here
MODES = ["flat", "disc", "tunnel", "highway", "oblique"]
WINDOW = np.array([[2.1, 7.0], [5.2, 6.6], [1.5, 8.5], [1.2, 8.0], [2.3, 9.5]])
EYE = np.array([[0, 0, 10], [0, -3.6, 8.9], [0, 0, 9.3], [0, 2.7, 8.4], [-5.2, 2.6, 8.4]], float)
AIM = np.array([[0, 0, 0], [0, -.12, 0], [0, 0, -4], [0, -1.3, -1.5], [.9, -.15, 0]], float)
# depth of the families, back to front from -1 to 1
LAYER = np.array([1, -.1, .55, -.55, .75, .1, .4, -.35, .25, -.8, -1.])
PRE, TURN = 3.0, 1.6                    # seconds of title before the music; seconds of a scene change
SANS, JP = "/System/Library/Fonts/Avenir Next.ttc", "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
FACES = {"bold": 0, "demi": 2, "medium": 5, "regular": 7}
KEYS = ["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B"]


def rgb(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def look_at(eye, aim, aspect, fov=35):
    f = aim - eye
    f = f / np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0])
    r = r / np.linalg.norm(r)
    v = np.eye(4)
    v[:3, :3] = [r, np.cross(r, f), -f]
    v[:3, 3] = -v[:3, :3] @ eye
    n, z, t = .1, 200., 1 / np.tan(np.radians(fov) / 2)
    p = np.array([[t / aspect, 0, 0, 0], [0, t, 0, 0], [0, 0, (z + n) / (n - z), 2 * z * n / (n - z)], [0, 0, -1, 0]])
    return (p @ v).T.astype("f4").tobytes()


class Batch:
    """Instanced quads with a growing instance buffer."""

    def __init__(self, ctx, vs, fs, segments, layout, names):
        self.ctx, self.prog = ctx, ctx.program(vertex_shader=vs, fragment_shader=fs)
        xs = np.linspace(0, 1, segments + 1)
        strip = np.array([(x, y) for x in xs for y in (-1, 1)], "f4")
        if segments == 0: strip = np.array([(-1, -1), (-1, 1), (1, -1), (1, 1)], "f4")
        self.count, self.stride = len(strip), sum(int(p[0]) for p in layout.split()) * 4
        self.buf = ctx.buffer(reserve=self.stride * 20000, dynamic=True)
        self.vao = ctx.vertex_array(self.prog, [(ctx.buffer(strip.tobytes()), "2f", "corner"), (self.buf, layout + "/i", *names)])

    def draw(self, data):
        data = np.asarray(data, "f4")
        if len(data) == 0: return
        self.buf.write(data[:20000].tobytes())
        self.vao.render(moderngl.TRIANGLE_STRIP, self.count, instances=min(len(data), 20000))


class Film:
    def __init__(self, key, height, style="full", ctx=None, story=None):
        self.story = story                  # a compilation: no title or fades here, and it draws its own layer over the roll
        self.cfg = cfg = load_song(key, style)
        self.song = s = midi.load(cfg["midi"], cfg)
        th = THEMES[cfg["theme"]]
        self.light = th["light"]
        self.dither = 1 / 1023
        self.col = np.array([rgb(c) for c in th["colors"].split()])
        self.top, self.bottom, self.grid, self.ink = (rgb(th[k]) for k in ("top", "bottom", "grid", "ink"))
        self.duration = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", cfg["audio"]],
                                             capture_output=True, text=True, check=True).stdout)
        self.k = height / H
        self.size = (round(W * self.k), height)
        self.sections()
        self.notes()
        self.words = cfg["words"]([m for _, m in s.lyrics]) if "words" in cfg else []
        self.motif = midi.motif(s) if cfg.get("motif") else {}
        self.gl(ctx)

    # ---- preparation ---------------------------------------------------------------------------------------------------
    def sections(self):
        s, cfg = self.song, self.cfg
        marks = [(t, n) for t, n in cfg.get("sections") or s.markers]
        self.starts = np.array([t for t, _ in marks])
        self.starts[0] = -1e3
        self.labels = [n.replace("  ", " · ") for _, n in marks]
        self.scene = [MODES.index(m) for m in cfg["scenes"]]
        assert len(self.scene) == len(marks), (len(self.scene), marks)
        self.ranges, self.roster = [], []
        ends = list(self.starts[1:]) + [1e9]
        names = cfg.get("names", {})
        for a, b in zip(self.starts, ends):
            i = (s.t0 >= a - .15) & (s.t0 < b - .15)
            p = s.pitch[i & (s.lane < 0)]
            lo, hi = (p.min() - 1, p.max() + 1) if len(p) else (48, 72)
            if hi - lo < 36: lo, hi = lo - (36 - hi + lo) / 2, hi + (36 - hi + lo) / 2
            drums = (i & (s.lane >= 0)).sum()
            self.ranges.append((lo, hi, .2 if drums > 12 else .0001))
            rows = {}
            for j in dict.fromkeys(s.part[i].tolist()):
                q = s.parts[j]
                if q.drum: continue
                if (i & (s.part == j)).sum() < 3 and i.sum() > 200: continue      # a stray pickup
                rows.setdefault(names.get(q.name) or midi.pretty(q.name), []).append(j)
            order = sorted(rows.items(), key=lambda r: (s.parts[r[1][0]].family, -s.pitch[i & (s.part == r[1][0])].mean()))
            self.roster.append((order, drums > 0))
        self.ranges = np.array(self.ranges)

    def notes(self):
        s = self.song
        n = len(s.t0)
        self.lead = np.array([p.lead for p in s.parts])[s.part]
        drum = s.lane >= 0
        # drum hits are all attack: give them a fixed length on screen
        self.t1 = np.where(drum, s.t0 + .085, np.maximum(s.t1, s.t0 + .05)).astype("f4")
        self.vel = s.vel / 127
        fam = s.fam
        layer = LAYER[fam]
        self.layer = layer
        half = np.where(drum, .12 + .36 * self.vel, .26 + .42 * self.vel) + self.lead * .42
        self.rgb = self.col[fam]
        self.static = np.column_stack([self.vel, layer, half, np.arange(n) % 16000, self.rgb])
        assert n <= 16000
        self.long = float((self.t1 - s.t0).max())
        # melodic lines: join the notes of the lead parts
        joins = []
        for p, q in enumerate(s.parts):
            if not q.lead: continue
            ids = np.nonzero(s.part == p)[0]
            for a, b in zip(ids, ids[1:]):
                if .02 < s.t0[b] - s.t0[a] and s.t0[b] - s.t1[a] < .35: joins.append((a, b))
        self.joins = np.array(joins, int).reshape(-1, 2)
        self.kicks = np.nonzero(s.lane == 0)[0]
        self.rain = np.nonzero(np.isin(s.lane, (3, 4, 5, 6)))[0] if self.cfg.get("rain") else np.array([], int)
        self.seed = np.random.default_rng(7).random((n, 8))
        self.bart = np.array([b[0] for b in s.bars])

    def gl(self, ctx=None):
        self.ctx = c = ctx or moderngl.create_standalone_context(require=410)
        self.note_b = Batch(c, S.NOTE_V, S.NOTE_F, 48, "4f 4f 3f", ("time_", "look", "color"))
        self.line_b = Batch(c, S.LINE_V, S.LINE_F, 48, "4f 4f 3f", ("ends", "style", "color"))
        self.spr_b = Batch(c, S.SPRITE_V, S.SPRITE_F, 0, "4f 4f 4f", ("at", "shape", "color"))
        strip = c.buffer(np.array([(0, -1), (0, 1), (1, -1), (1, 1)], "f4").tobytes())
        self.text_p = c.program(vertex_shader=S.TEXT_V, fragment_shader=S.TEXT_F)
        self.text_v = c.vertex_array(self.text_p, [(strip, "2f", "corner")])
        quad = lambda f: (lambda p: (p, c.vertex_array(p, [(strip, "2f", "corner")])))(c.program(vertex_shader=S.QUAD_V, fragment_shader=f))
        self.back, self.down, self.up, self.final = map(quad, (S.BACK_F, S.DOWN_F, S.UP_F, S.FINAL_F))
        tex = np.stack([self.song.width, self.song.bend], -1).astype("f4")
        self.curves = c.texture((midi.SAMPLES, len(tex)), 2, tex.tobytes(), dtype="f4")
        self.curves.filter = (moderngl.LINEAR, moderngl.LINEAR)
        w, h = self.size

        def target(w, h, comps=4, dtype="f2"):
            t = c.texture((w, h), comps, dtype=dtype)
            t.filter = (moderngl.LINEAR, moderngl.LINEAR)
            t.repeat_x = t.repeat_y = False
            return t, c.framebuffer([t])

        self.ms = c.framebuffer([c.renderbuffer((w, h), 4, samples=4, dtype="f2")])
        self.scene_t, self.hud, self.out = target(w, h), target(w, h), target(w, h, 4, "nu2")
        self.mips = [target(max(1, w >> i), max(1, h >> i)) for i in range(1, 7)]
        self.cache = {}
        c.enable(moderngl.BLEND)
        c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        self.over = self.overview()

    def overview(self):
        """The whole piece as a tiny roll."""
        w, h = round(1800 * self.k), round(46 * self.k)
        s, img = self.song, np.zeros((h, w, 4), np.float32)
        lo, hi = np.percentile(s.pitch[s.lane < 0], (.2, 99.8))
        for i in np.argsort(self.layer, kind="stable"):
            if s.lane[i] >= 0: continue
            x0, x1 = int(s.t0[i] / self.duration * w), int(s.t1[i] / self.duration * w) + 1
            y = int(np.clip(1 - (s.pitch[i] - lo) / (hi - lo), 0, 1) * (h - 2))
            c = self.rgb[i]
            img[y:y + (2 if self.lead[i] else 1), max(0, x0):x1] = [*c, .55 + .45 * self.vel[i]]
        t = self.ctx.texture((w, h), 4, img.astype("f4").tobytes(), dtype="f4")
        t.filter = (moderngl.LINEAR, moderngl.LINEAR)
        return t

    # ---- text ----------------------------------------------------------------------------------------------------------
    def glyphs(self, text, size, face):
        key = (text, size, face)
        if key not in self.cache:
            japanese = any(ord(ch) > 0x2fff or ch in "↓→" for ch in text)
            px = size * self.k
            f = ImageFont.truetype(JP, px * .92) if japanese else ImageFont.truetype(SANS, px, index=FACES[face])
            # Avenir has no musical accidentals
            alt = ImageFont.truetype("/System/Library/Fonts/Apple Symbols.ttf", px)
            runs, x = [], 0
            for ch in ([text] if not any(a in text for a in "♯♭") else text):
                g = alt if ch in "♯♭" else f
                runs.append((x, ch, g))
                x += g.getlength(ch)
            pad = 2
            im = Image.new("L", (int(x) + 2 * pad + 2, int(px * 1.5) + 2 * pad))
            d = ImageDraw.Draw(im)
            for rx, ch, g in runs: d.text((pad + rx, pad + px * 1.12), ch, 255, font=g, anchor="ls")
            t = self.ctx.texture(im.size, 1, im.tobytes(), alignment=1)
            t.filter = (moderngl.LINEAR, moderngl.LINEAR)
            self.cache[key] = (t, x, pad)
        return self.cache[key]

    def text(self, s, x, y, size, face="medium", color=None, a=1., align=0., at=None, crop=(0, 1), scale=1.):
        """Baseline at y (px of the design size); align 0 left, .5 centre, 1 right. scale resizes the finished glyphs smoothly."""
        if a <= .004 or not s: return 0
        t, w, pad = self.glyphs(s, size, face)
        k = self.k
        box = [x * k - w * align - pad, y * k - size * k * 1.12 - pad, t.width, t.height]
        if scale != 1.: box = [x * k - (w * align + pad) * scale, y * k - (size * k * 1.12 + pad) * scale, t.width * scale, t.height * scale]
        elif at is None: box[:2] = [round(b) for b in box[:2]]
        self.quad(t, box, self.ink if color is None else color, a, at, crop)
        return w / k

    def quad(self, t, box, color, a, at=None, crop=(0, 1), rgba=0.):
        p = self.text_p
        t.use(0)
        p["box"], p["anchor"], p["crop"] = tuple(box), (*at, 1.) if at else (0, 0, 0, 0), crop
        p["tint"], p["rgba"] = (*color, a), rgba
        self.text_v.render(moderngl.TRIANGLE_STRIP)

    def rect(self, x, y, w, h, color, a):
        if "white" not in self.cache: self.cache["white"] = self.ctx.texture((1, 1), 1, b"\xff")
        k = self.k
        self.quad(self.cache["white"], (x * k, y * k, w * k, h * k), color, a)

    # ---- one frame -----------------------------------------------------------------------------------------------------
    def row(self, pitch, lane):
        lo, hi, dh = self.rng
        return np.where(lane >= 0, dh * (lane + .5) / 7.6, dh + (1 - dh) * (pitch - lo + .5) / (hi - lo + 1))

    def setup(self, t):
        j = int(np.searchsorted(self.starts, t + TURN * .6, side="right")) - 1
        i = max(0, j - 1)
        m = smooth((t + TURN * .6 - self.starts[j]) / TURN) if j else 1.
        self.sec, self.mode, self.m = int(np.searchsorted(self.starts, t + .02, side="right")) - 1, (self.scene[i], self.scene[j]), float(m)
        a, b = self.mode
        blend = lambda v, p, q: v[p] * (1 - m) + v[q] * m
        self.rng, self.win = blend(self.ranges, i, j), blend(WINDOW, a, b)
        s, ks = self.song, self.kicks
        lo, hi = np.searchsorted(s.t0[ks], (t - 1, t))
        self.kick = float(min(1.3, (np.exp(-(t - s.t0[ks[lo:hi]]) * 9) * self.vel[ks[lo:hi]]).sum()))
        eye, aim = blend(EYE, a, b).copy(), blend(AIM, a, b)
        sway = np.array([np.sin(t * .21), np.sin(t * .17 + 1), 0]) * (.05 + .3 * sum(w for w, k in ((1 - m, a), (m, b)) if k))
        if (a == 4) or (b == 4): eye[0] += 1.1 * np.sin(t * .13) * (m if b == 4 else 1 - m)
        eye += sway
        eye[2] -= .07 * self.kick
        if (a == 3) != (b == 3):                               # swing over the roll while it is being laid down, or it is seen edge-on
            eye += np.array([-3.2, 5.6, .6]) * np.sin(np.pi * m) ** 1.5
        flat = (a == 0) * (1 - m) + (b == 0) * m
        puddle = bool(self.cfg.get("puddle"))
        self.water = .185 * flat if puddle else 0.
        self.cam = cam = look_at(eye, aim, W / H)
        for p in (self.note_b.prog, self.line_b.prog, self.spr_b.prog, self.text_p):
            for name, v in dict(cam=cam, res=self.size, mode=self.mode, mixv=self.m, range=tuple(self.rng), clock=t, window=tuple(self.win),
                                speed=1.22, plane=(.27, 4.35) if puddle or self.words else (.2, 4.6), light=float(self.light),
                                paper=tuple(self.bottom)).items():
                if name in p:
                    if name == "cam": p[name].write(v)
                    else: p[name] = v

    def frame(self, t):
        s, c, k = self.song, self.ctx, self.k
        self.setup(t)
        back, ahead = self.win
        a, b = np.searchsorted(s.t0, (t - back - self.long, t + ahead))
        ids = np.arange(a, b)
        ids = ids[self.t1[ids] > t - back]
        if self.story:                                         # keep notes of the next section out of the captions until the range follows
            q = self.row(s.pitch[ids], s.lane[ids])
            ids = ids[(q > -.01) & (q < 1.02)]
        z = -s.t0[ids] if self.mode[self.m > .5] in (2, 3) else self.layer[ids] * 100 + s.t0[ids] * .01
        ids = ids[np.argsort(z, kind="stable")]
        self.ms.use()
        p, v = self.back
        p["top"], p["bottom"], p["kick"], p["light"] = tuple(self.top), tuple(self.bottom), self.kick, float(self.light)
        v.render(moderngl.TRIANGLE_STRIP)
        self.lines(t, ids)
        self.curves.use(0)
        self.note_b.draw(np.column_stack([s.t0[ids] - t, self.t1[ids] - t, s.pitch[ids], s.lane[ids], self.static[ids]]))
        self.sprites(t, ids)
        self.finish(t, lambda: self.head_up(t, ids))

    def page(self, t, draw):
        """The paper with nothing but text on it."""
        self.setup(t)
        self.kick = 0.
        self.ms.use()
        p, v = self.back
        p["top"], p["bottom"], p["kick"], p["light"] = tuple(self.top), tuple(self.bottom), 0., float(self.light)
        v.render(moderngl.TRIANGLE_STRIP)
        self.finish(t, draw)

    def finish(self, t, draw):
        """Resolve, bloom, text layer, tone and dither."""
        c = self.ctx
        c.copy_framebuffer(self.scene_t[1], self.ms)
        c.disable(moderngl.BLEND)
        src = self.scene_t[0]
        p, v = self.down
        for i, (tx, fb) in enumerate(self.mips):
            fb.use(); src.use(0)
            p["cut"] = (.0 if self.light else .12) if i == 0 else 0.
            v.render(moderngl.TRIANGLE_STRIP)
            src = tx
        c.enable(moderngl.BLEND)
        c.blend_func = moderngl.ONE, moderngl.ONE
        p, v = self.up
        for (tx, _), (_, fb) in zip(self.mips[:0:-1], self.mips[-2::-1]):
            fb.use(); tx.use(0)
            v.render(moderngl.TRIANGLE_STRIP)
        c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        self.hud[1].use()
        c.clear(0, 0, 0, 0)
        draw()
        c.disable(moderngl.BLEND)
        self.out[1].use()
        p, v = self.final
        for i, (n, tx) in enumerate((("scene", self.scene_t[0]), ("bloom", self.mips[0][0]), ("hud", self.hud[0]))):
            tx.use(i)
            p[n] = i
        fade = float(np.clip((t + PRE) / .8, 0, 1) * np.clip((self.duration - t) / 2., 0, 1)) if not self.story else 1.
        for n, x in dict(glow=0. if self.light else .16, clock=t, water=self.water, fade=fade, dither=self.dither, deep=tuple(self.top * 1.6)).items():
            p[n] = x
        v.render(moderngl.TRIANGLE_STRIP)
        c.enable(moderngl.BLEND)

    def lines(self, t, ids):
        s, g, out = self.song, self.grid, []
        back, ahead = self.win
        dh = self.rng[2]
        lo, hi = self.rng[:2]
        soft = 1.5 if self.light else 1.
        def add(u0, q0, u1, q1, w, a, col, layer=-1., fade=1.): out.append([u0, q0, u1, q1, layer, w * self.k, min(1, a * soft), fade, *col])
        for n in range(int(np.ceil(lo)), int(hi) + 1):
            if n % 12 in (0, 5):                                                   # C strong, F faint
                q = float(self.row(n - .5, -1))
                add(-back, q, ahead, q, 1, .20 if n % 12 == 0 else .07, g)
        if dh > .01:
            add(-back, dh * .965, ahead, dh * .965, 1, .22 * min(1, dh * 5), g)
        for x in s.beats[(s.beats > t - back) & (s.beats < t + ahead)]: add(x - t, 0, x - t, 1, 1, .06, g)
        for x in self.bart[(self.bart > t - back) & (self.bart < t + ahead)]: add(x - t, 0, x - t, 1, 1.4, .24, g)
        a, b = self.mode
        deep = (a == 4) * (1 - self.m) + (b == 4) * self.m
        add(0, 0, 0, 1, 2, (.55 + .3 * self.kick) * (1 - deep), self.ink, 0, 0)
        if deep > .01:                                         # every layer has its own "now"
            rows, drums = self.roster[self.sec]
            fams = {s.parts[p].family for _, ps in rows for p in ps}
            for f in sorted(fams, key=lambda f: LAYER[f]):
                add(0, dh, 0, 1, 1.6, .6 * deep, self.col[f], LAYER[f], 0)
            if drums: add(0, 0, 0, dh, 1.6, .6 * deep, self.col[-1], -1, 0)
        # the melody drawn as one line
        if len(self.joins):
            i, j = self.joins.T
            near = (s.t0[j] > t - back) & (s.t1[i] < t + ahead)
            for x, y in self.joins[near]:
                played = s.t0[y] <= t
                add(s.t1[x] - t, float(self.row(s.pitch[x], -1)), s.t0[y] - t + .01, float(self.row(s.pitch[y], -1)), 2, .85 if played else .4,
                    self.rgb[x], 1.)
        self.line_b.draw(out)

    def sprites(self, t, ids):
        s, k, out = self.song, self.k, []
        if len(self.rain):                                     # every hi-hat, shaker and cymbal stroke is one drop
            r0, r1 = np.searchsorted(s.t0[self.rain], (t - .9, t + .32))
            tint = self.grid if self.light else self.ink
            for i in self.rain[r0:r1]:
                age, e, v = t - s.t0[i], self.seed[i], self.vel[i]
                x, y = e[0] * W * k, (.835 + .15 * e[1]) * H * k
                if age < 0: out.append([x, y + age * 3300 * k, 0, 3, 46 * k * (.5 + v), 0, 0, 0, *tint, .22 + .3 * v])
                else:
                    f = 1 - np.exp(-age * 4)
                    out.append([x, y, 0, 4, (8 + 70 * f * v) * k, f, 0, 0, *tint, .5 * v * max(0, 1 - age / .9) ** 1.5])
        near = ids[(s.t0[ids] <= t) & (s.t0[ids] > t - .6)]
        for i in near:
            age, v, d = t - s.t0[i], self.vel[i], s.lane[i] >= 0
            q, col = float(self.row(s.pitch[i], s.lane[i])), self.rgb[i]
            big = 1.6 if self.lead[i] else (2.2 if s.lane[i] == 0 else 1.3 if s.lane[i] in (2, 6) else .8 if d else 1.)
            f = 1 - (1 - age / .6) ** 3
            out.append([0, q, self.layer[i], 1, (10 + 52 * v * big * f) * k, f, 0, 0, *col, (1 - f) * (.9 if self.lead[i] or d else .55)])
            if v > .45 and (self.lead[i] or self.seed[i, 7] < .5):
                for j in range(4):
                    an, sp = self.seed[i, j] * 2 * np.pi, (30 + 85 * self.seed[i, 7 - j]) * v * big
                    out.append([0, q, self.layer[i], 2, 2.6 * (1 - age / .6) * k, 0, np.cos(an) * sp * f * k, np.sin(an) * sp * f * k, *col,
                                (1 - age / .6) * .9])
        held = ids[(s.t0[ids] <= t) & (self.t1[ids] > t) & (s.lane[ids] < 0)]
        calm = min(1., 2.2 / max(1, len(held)) ** .75)         # full chords must not add up to white
        for i in held:
            f = (t - s.t0[i]) / max(self.t1[i] - s.t0[i], 1e-3) * (midi.SAMPLES - 1)
            e, bend = s.width[i, int(f)], s.bend[i, int(f)]
            q = float(self.row(s.pitch[i] + bend, -1))
            size = (22 + 58 * self.vel[i] * e) * (1.5 if self.lead[i] else 1)
            out.append([0, q, self.layer[i], 0, size * k, 0, 0, 0, *self.rgb[i], (.22 if self.light else .5) * (max(calm, .6) if self.lead[i] else calm)])
        self.spr_b.draw(out)

    def head_up(self, t, ids):
        s, ink, k = self.song, self.ink, self.k
        intro = 0. if self.story else float(1 - smooth((t + .7) / 1.2))      # 1 while the title is up
        on = 1 - intro
        flat = (self.mode[0] == 0) * (1 - self.m) + (self.mode[1] == 0) * self.m
        # labels that live on the roll
        lo, hi, dh = self.rng
        for n in range(int(np.ceil(lo)), int(hi) + 1):
            if n % 12 == 0: self.text(f"C{n // 12 - 1}", -10, 5, 15, "demi", self.grid, .8 * on, 1, (0, float(self.row(n, -1)), 0))
        sounding = ids[(s.t0[ids] <= t) & (self.t1[ids] > t)]
        for i in ids[self.lead[ids]]:
            u = s.t0[i] - t
            if s.t0[i] <= t < self.t1[i] and not s.lyrics and i not in self.motif:
                self.text(self.key(s.pitch[i]), 0, -46, 27, "bold", ink, on, .5, (0, float(self.row(s.pitch[i], -1)), 1.))
        back, ahead = self.win
        far = sum(w for w, m in ((1 - self.m, self.mode[0]), (self.m, self.mode[1])) if m in (2, 3))
        ahead -= 3.6 * far                                     # letters pile up at the vanishing point
        def edge(u): return float(np.clip((u + back) / back * 2.2, 0, 1) * np.clip((ahead - u) / ahead * 3, 0, 1))
        lyr = {i: m for i, m in s.lyrics} if not hasattr(self, "lyr") else self.lyr
        self.lyr = lyr
        shown = set()
        for i in ids[::-1]:
            if i in lyr or i in self.motif:
                spot = (int(s.pitch[i]), round(float(s.t0[i]) * 6))
                if spot in shown or (spot[0], spot[1] + 1) in shown or (spot[0], spot[1] - 1) in shown: continue
                shown.add(spot)
                u = s.t0[i] - t
                live = s.t0[i] <= t < self.t1[i]
                word = (lyr.get(i) or self.motif[i][0]).replace("~", "ー")
                if i in self.motif and not self.lead[i] and self.vel[i] < .3: continue
                if self.story and self.story.hides(self, i, t): continue
                at = (max(u, 0) if live else u, float(self.row(s.pitch[i], -1)), self.layer[i])
                c = ink if live else self.rgb[i]
                self.text(word, 4, -17, 34 if live else 24, "bold", c, (1 if live else .85 if u > 0 else .5) * edge(u) * on, 0, at)
        if "shade" not in self.cache:
            ramp = (np.linspace(0, 1, 64) ** 1.3 * 255).astype("u1")
            self.cache["shade"] = self.ctx.texture((1, 64), 1, ramp.tobytes(), alignment=1)
            self.cache["side"] = self.ctx.texture((64, 1), 1, ramp[::-1].tobytes(), alignment=1)
            for x in ("shade", "side"):
                self.cache[x].filter = (moderngl.LINEAR, moderngl.LINEAR)
                self.cache[x].repeat_x = self.cache[x].repeat_y = False
        self.quad(self.cache["side"], (0, 0, 520 * k, H * k), self.bottom * (1 if self.light else .6), .8 * on * far)
        self.quad(self.cache["shade"], (0, 850 * k, W * k, 230 * k), self.bottom * (1 if self.light else .6), .85 * on * (1 - flat * .5))
        # head
        self.text(self.cfg["title"], 60, 72, 30, "bold", a=on)
        self.text(self.labels[self.sec], 60, 106, 21, "medium", a=.75 * on)
        j = max(0, int(np.searchsorted(self.bart, t + .01, side="right")) - 1)
        bt, number, num, den = s.bars[j]
        beat = int(((s.beats > bt + .01) & (s.beats <= t + .01)).sum())
        tempo = [b for x, b in s.tempo if x <= max(t, 0) + .01] or [s.tempo[0][1]]
        self.text(f"{number:03d}", 1860, 78, 40, "demi", a=on, align=1)
        self.text(f"{num}/{den}   {tempo[-1]:.0f} BPM", 1860, 108, 19, "medium", a=.75 * on, align=1)
        for b in range(num):
            here = b == beat and t >= bt
            self.rect(1766 - (num - b) * 17, 62, 11, 11, self.col[0] if here else ink, (1. if here else .22) * on)
        # who is playing, and which keys
        rows, drums = self.roster[self.sec]
        size, gap = (17, 27) if len(rows) <= 15 else (15, 22)
        y = 176
        held = {}
        for i in sounding: held.setdefault(int(s.part[i]), []).append(i)
        for name, ps in rows[:26]:
            hs = [i for p in ps for i in held.get(p, [])]
            level = max((float(self.vel[i]) * float(np.exp(-(t - s.t0[i]) * 1.2)) for i in hs), default=0)
            c = self.col[s.parts[ps[0]].family]
            self.rect(60, y - 11, 5, 13, c, (1. if hs else .4) * on)
            if hs: self.rect(60, y - 11, 5 + 26 * level, 13, c, on)
            w = self.text(name, 98, y, size, "demi" if hs else "medium", a=(1. if hs else .6 if self.light else .42) * on)
            keys = list(dict.fromkeys(int(s.pitch[i]) for i in sorted(hs, key=lambda i: s.pitch[i])))[:6]
            x = 98 + w + 12
            for key in keys: x += self.text(self.key(key), x, y, size - 2, "medium", c, .95 * on) + 7
            y += gap
        if drums:
            y += 6
            near = ids[(s.lane[ids] >= 0) & (s.t0[ids] <= t) & (s.t0[ids] > t - .5)]
            x = 60
            for n, label in enumerate(midi.LANES):
                e = max((float(self.vel[i]) * float(np.exp(-(t - s.t0[i]) * 9)) for i in near if s.lane[i] == n), default=0)
                self.rect(x, y - 8, 25, 10, self.col[-1], (.16 + .84 * min(1, e * 1.3)) * on)
                self.text(label[0] if n not in (6,) else "Cy", x + 12.5, y + 19, 12, "demi", a=.5 * on, align=.5)
                x += 30
        # words
        gone = -1e9
        for a, n, line in self.words:
            i0, i1 = s.lyrics[a][0], s.lyrics[a + n - 1][0]
            t0, t1 = s.t0[i0], self.t1[i1]
            nxt = next((s.t0[s.lyrics[b][0]] for b, _, _ in self.words if b == a + n), 1e9)
            # one line at a time: the next one comes in only when this one has gone
            leave, enter = min(t1 + .5, nxt - .14), max(t0 - .45, gone)
            gone = leave
            v = float(np.clip((t - enter) / min(.3, t0 - enter), 0, 1) * np.clip((leave - t) / .12, 0, 1)) * on
            if v <= 0: continue
            times = [s.t0[i] for i, _ in s.lyrics[a:a + n]] + [t1]
            f = float(np.interp(t, times, np.linspace(0, 1, n + 1)))
            w = self.glyphs(line, 44, "bold")
            c = self.col[0]
            self.text(line, 960, 962, 44, "bold", a=.45 * v, align=.5)
            self.text(line, 960, 962, 44, "bold", c if self.light else c * 1.0, v, .5, crop=(0, (f * w[1] + w[2]) / w[0].width))
        if self.motif and not (self.story and self.story.owns_name(t)):      # the six letters light up when the motif is heard
            lit = [0.] * 6
            for i in ids:
                if i in self.motif and s.t0[i] <= t:
                    n = self.motif[i][1]
                    lit[n] = max(lit[n], float(np.exp(-max(0, t - self.t1[i]) * 2.2)))
            idle = .3 if self.light else .13
            for n, ch in enumerate("CLAUDE"):
                c, a, x = self.col[0] if lit[n] > .02 else ink, (idle + (1 - idle) * lit[n]) * on, 960 + (n - 2.5) * 62
                self.text(ch, x, 944 if self.story else 960, 46, "bold", c, a, .5)
                if self.story: self.text("CEAGDE"[n], x, 973, 20, "demi", c, max(a, .6), .5)
        # the whole piece
        x0, y0, w, h = 60, 996, 1800, 46
        f = float(np.clip(t / self.duration, 0, 1))
        k = self.k
        self.quad(self.over, (x0 * k, y0 * k, w * k, h * k), ink, .28 * on, rgba=1.)
        self.quad(self.over, (x0 * k, y0 * k, w * k, h * k), ink, on, crop=(0, f), rgba=1.)
        for x in self.starts[1:]: self.rect(x0 + x / self.duration * w, y0 - 5, 1.5, h + 10, ink, .35 * on)
        self.rect(x0 + f * w - 1, y0 - 7, 2.5, h + 14, ink, on)
        m, sec = divmod(int(max(0, t)), 60)
        self.text(f"{m}:{sec:02d}", x0, 1066, 14, "medium", a=.6 * on)
        self.text(f"{int(self.duration) // 60}:{int(self.duration) % 60:02d}", 1860, 1066, 14, "medium", a=.6 * on, align=1)
        # title
        if intro > 0:
            a = intro * float(np.clip((t + PRE - .2) / .7, 0, 1))
            self.rect(0, 0, W, H, self.bottom, .72 * intro)
            self.text(self.cfg["title"], 960, 530, 104, "bold", a=a, align=.5)
            self.text(self.cfg["sub"], 960, 600, 36, "medium", a=.85 * a, align=.5)
            self.text(f"Composed by {self.cfg['artist']}", 960, 690, 26, "medium", self.col[0], a, .5)
        if self.story: self.story.over(self, t)

    @staticmethod
    def key(p):
        return f"{KEYS[int(p) % 12]}{int(p) // 12 - 1}"


CODECS = {"hevc": ["-pix_fmt", "yuv420p10le", "-c:v", "libx265", "-tag:v", "hvc1", "-x265-params", "log-level=error:aq-mode=3"],
          # x264 smooths an 8 bit dither into blocky steps unless it is told to keep grain
          "h264": ["-pix_fmt", "yuv420p", "-c:v", "libx264", "-tune", "grain", "-x264-params", "aq-mode=3"]}


def encoder(dst, size, fps, seconds, codec, crf, audio, sound, title, artist):
    """FFmpeg waiting for raw 16 bit frames on stdin, bottom row first."""
    return subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{size[0]}x{size[1]}", "-r", str(fps),
         "-i", "-", *audio, "-map", "0:v", *sound, "-vf", "vflip,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int",
         *CODECS[codec], "-preset", "medium", "-crf", str(crf), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart",
         "-metadata", f"title={title}", "-metadata", f"artist={artist}", "-t", f"{seconds:.3f}", str(dst)], stdin=subprocess.PIPE)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("song", choices=list(SONGS))
    ap.add_argument("--style", choices=["full", "simple"], default="full")
    ap.add_argument("--still", type=float, nargs="*", help="write PNGs at these seconds of the music")
    ap.add_argument("--range", type=float, nargs=2, help="render only this part")
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--codec", choices=["hevc", "h264"], default="hevc", help="hevc is 10 bit: no banding; h264 is for old players")
    ap.add_argument("--crf", type=int, default=16)
    a = ap.parse_args()
    film = Film(a.song, a.height, a.style)
    if a.codec == "h264": film.dither = 1 / 255
    out = OUT / "simple" if a.style == "simple" else OUT
    out.mkdir(parents=True, exist_ok=True)
    read = lambda: film.out[1].read(components=3, alignment=1, dtype="nu2")
    if a.still is not None:
        for t in a.still:
            film.frame(t)
            px = np.frombuffer(read(), "u2").reshape(film.size[1], film.size[0], 3)[::-1]
            Image.fromarray((px / 257 + .5).astype("u1")).save(out / f"{a.song}.{t:06.1f}.png")
        return
    t0, t1 = a.range or (-PRE, film.duration)
    dst = out / f"{a.song}{'.part' if a.range else ''}.mp4"
    audio = ["-itsoffset", f"{max(0, -t0)}", "-ss", f"{max(0, t0)}", "-i", film.cfg["audio"]]
    enc = encoder(dst, film.size, a.fps, t1 - t0, a.codec, a.crf, audio, ["-map", "1:a", "-af", "aresample=async=1:first_pts=0"],
                  film.cfg["title"], film.cfg["artist"])
    n, began = round((t1 - t0) * a.fps), time.time()
    for i in range(n):
        film.frame(t0 + i / a.fps)
        enc.stdin.write(read())
        if i % 600 == 599: print(f"{a.song} {i + 1}/{n} {(i + 1) / (time.time() - began):.0f} fps", flush=True)
    enc.stdin.close()
    if enc.wait(): raise SystemExit("ffmpeg failed")
    print(dst)


if __name__ == "__main__":
    main()
