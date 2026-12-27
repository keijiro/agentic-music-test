"""VI. Arcade -> Drum & Bass. The theme is squeezed through an 8-bit console, then released at full bandwidth."""
from claude_music import harmony as hm
from claude_music.mix import crush, sweep
from claude_music.render import PRE
from claude_music.score import Section, pitch

from .theme import THEME, stretch

CHART = ("Em C G D Em C Am B7 | Am9:8 Bm7:8 Cmaj9:8 D:4 D7sus:4 |"
         " Cmaj9:8 Bm7:4 Em7:4 Am7:8 D7sus:4 D7:4 Em7:6 A9/C#:2 G/D:4 Em7:4 Am7:4 D13:4 Em7:8")
DROP = 64.0


def make():
    s = Section("arcade", title="VI. Arcade / Drum & Bass", meter=4, bars=32, tempo=176, space="plate", loud=-13.2, wet=0.7, chart=CHART)
    sec = lambda beat: PRE + s.time(beat)
    chip = dict(human=(0, 0), accent=0, rev=0.03)
    p1 = s.part("pulse1", (1, 80), level=0, pan=-0.1, vib=20, gate=0.8, fx=[lambda x: crush(x, 3, 5)], eq=[("hp", 150)], **chip)
    p2 = s.part("pulse2", (1, 80), level=-9, pan=0.45, gate=0.6, fx=[lambda x: crush(x, 3, 5)], eq=[("hp", 150)], **chip)
    arp = s.part("chip_arp", (12, 80), level=-6.5, pan=0.2, gate=0.7, delay=(0.75, 0.3, 0.18), eq=[("hp", 200)], **{**chip, "rev": 0.12},
                 fx=[lambda x: crush(x, 3, 5), lambda x: sweep(x, [(sec(0), 9000), (sec(32), 9000), (sec(36), 900), (sec(56), 2600), (sec(63.5), 9000), (sec(DROP), 5200), (sec(128), 7000)], res=1.0)])
    tri = s.part("triangle", (8, 80), level=-4, gate=0.75, drive=4, fx=[lambda x: crush(x, 3, 4)], eq=[("hp", 40)], **chip)
    nz = s.part("noise_drums", (128, 25), drum=True, level=-6, fx=[lambda x: crush(x, 6, 4)], eq=[("hp", 60)], **chip)

    lead = s.part("saw_lead", (11, 100), level=0, rev=0.3, expr=True, legato=True, human=(3, 3), chorus=0.3, delay=(1.5, 0.35, 0.25), width=1.2,
                  duck=0.22, eq=[("hp", 220), ("pk", 2500, 1.5, 0.8)])
    lead2 = s.part("lead_core", (0, 81), level=-4, rev=0.2, vib=24, expr=True, legato=True, human=(3, 3), duck=0.15, eq=[("hp", 200), ("lp", 9000)])
    pad = s.part("pad", (0, 89), level=-6.5, rev=0.5, expr=True, legato=True, width=1.4, duck=0.45, eq=[("hp", 180), ("hs", 5000, 4)])
    saw = s.part("supersaw", (0, 90), level=-7, rev=0.35, expr=True, width=1.4, duck=0.5, eq=[("hp", 220)])
    bell = s.part("bell", (1, 98), level=-3, pan=0.15, rev=0.55, delay=(1.5, 0.45, 0.4), eq=[("hp", 300)])
    vox = s.part("choir", (0, 52), level=-9, rev=0.6, expr=True, legato=True, width=1.3, duck=0.35, eq=[("hp", 200), ("hs", 5000, 3)])
    reese = s.part("reese", (12, 38), level=-4.5, rev=0.03, legato=True, human=(0, 3), drive=5, chorus=0.5, duck=0.45, eq=[("hp", 70), ("pk", 700, 2, 0.8)],
                   fx=[lambda x: sweep(x, [(sec(DROP + i * 2), [500, 1500, 750, 2600][i % 4]) for i in range(33)], res=0.9)])
    sub = s.part("sub", (8, 80), level=-6, human=(0, 0), rev=0, duck=0.5, eq=[("lp", 160)])
    kick = s.part("kick", (128, 26), drum=True, level=-5, rev=0.02, human=(0, 3), eq=[("pk", 55, 2, 0.9), ("pk", 300, -4, 1), ("pk", 4000, 3, 0.9)], comp=(-12, 3))
    sn = s.part("snare", (128, 16), drum=True, level=-4.5, rev=0.16, human=(1, 5), eq=[("hp", 140), ("pk", 208, -5, 4), ("hs", 5000, 4)], comp=(-14, 3), drive=3)
    sn2 = s.part("snare_top", (128, 26), drum=True, level=-10, rev=0.12, human=(1, 5), eq=[("hp", 250)])
    hat = s.part("hats", (128, 24), drum=True, level=-9, pan=0.2, rev=0.05, human=(1, 7), eq=[("hp", 700)])
    ride = s.part("ride", (128, 16), drum=True, level=-13, pan=-0.3, rev=0.12, human=(1, 6), eq=[("hp", 600)])
    cr = s.part("crash", (128, 16), drum=True, level=-11, pan=-0.1, rev=0.35, eq=[("hp", 300)])
    riser = s.part("riser", (12, 122), level=-10, rev=0.3, expr=True, legato=True, eq=[("hp", 300)],
                   fx=[lambda x: sweep(x, [(sec(32), 300), (sec(63), 11000), (sec(64), 9000), (sec(70), 500)], res=1.8)])
    riser.mix["ignore"] = p2.mix["ignore"] = True
    p1.mix["lead"] = lead.mix["lead"] = True

    # ---- 1-8: 8-bit ---------------------------------------------------------------------------------------------------------------
    tune = ("E5:.5 G5 C6:1 B5:.5 F#5 G5:1 | _:.5 G5:.5 E5 G5 C6:1 B5:.5 A5 | G5:.5 B5 E6:1 D6:.5 A5 B5:1 | A5:.5 F#5 D5 F#5 A5 B5 C6 A5 |"
            " B5:.5 D6 G6:1 F#6:.5 C#6 D6:1 | E6:.5 D6 C6 B5 C6:1 G5 | A5:.5 C6 E6:1 D6:.5 C6 B5 A5 | B5:.25 D#6 F#6 B6 A6 F#6 D#6 B5 A5 F#5 D#5 B4 D#5 F#5 A5 B5 |")
    p1.mel(1, tune, vel=100)
    p2.mel(1, tune.replace("|", " "), vel=80, beat=0.75)
    for t, d, sym in [c for c in s.chart if c[0] < 128]:
        r, q, b = hm.parse(sym)
        n = sorted({(r + i) % 12 for i in hm.Q[q][0]})
        v = hm.voicing(sym, centre=69, lo=60, hi=84)[:4] if len(n) > 3 else [60 + (r + i) % 12 for i in hm.Q[q][0]] + [72 + r % 12]
        v = sorted(v)
        v = v + [v[0] + 12]
        order = [0, 1, 2, 3, 4, 3, 2, 1] if t >= 32 else [0, 2, 1, 3]
        for i in range(int(d * 4)):
            arp.add(t + i / 4, 0.25, v[order[i % len(order)] % len(v)], 92 if i % 4 == 0 else 74)
        if t < 32:
            low = 36 + (b - 36) % 12
            for i, iv in enumerate((0, 0, 12, 0, 0, 12, 7, 12)):
                tri.add(t + i / 2, 0.5, low + iv, 100)
    nz.grid(1, "X.......X.x.....", 36, 110, times=7)
    nz.grid(1, "....X.......X...", 38, 100, times=7)
    nz.grid(1, "x.o.x.o.x.o.x.ox", 42, 66, times=7)
    nz.grid(8, "X...X...X.X.X.X.", 36, 110)
    nz.grid(8, "..x.X.x.xxxxXXXX", 38, 96)

    # ---- 9-16: the walls of the console dissolve ----------------------------------------------------------------------------------------
    bell.mel(9, "r:4 | " + "B5:1 D6:1 E6:2 | F#5:1 A5 D6:2 | r:4 | G5:1 B5 E6:3 D6:1 A5:2 | D6:3 r:1 | r:4 |", dyn=(72, 84, 96, 80))
    prev = None
    for t, d, sym in s.chart:
        if t < 32:
            continue
        prev = hm.voicing(sym, prev, centre=64, lo=55, hi=78)
        for n in prev:
            pad.add(t, d, n, 80)
            if t < 60 or t >= DROP:
                vox.add(t, d, n + (12 if n < 60 else 0), 74)
        if t >= DROP:       # off-beat stabs
            for bar in range(int(d // 4) or 1):
                for a, l in ((0.0, 0.9), (1.5, 0.5), (2.5, 0.75), (3.5, 0.45)):
                    if bar * 4 + a < d:
                        for n in prev:
                            saw.add(t + bar * 4 + a, min(l, d - bar * 4 - a), n + (12 if n < 62 else 0), 88)
    pad.dyns.append((32, 128, [50, 84, 100, 92, 96, 100, 104, 90]))
    vox.dyns.append((32, 128, [30, 76, 100, 84, 90, 96, 104, 90]))
    kick.grid(9, "X...............", 36, 90, times=4)
    kick.grid(13, "X...X...X...X...", 36, 92, times=2)
    kick.grid(15, "X.X.X.X.X.X.X.X.", 36, 92)
    sn.roll(13, 0, 8, 38, 30, 66, step=0.5)
    sn.roll(15, 0, 4, 38, 62, 96, step=0.25)
    sn2.roll(15, 0, 4, 38, 50, 96, step=0.125)
    hat.grid(11, "..x...x...x...x.", 42, 76, times=5)
    riser.mel(9, "C4:32 | C4:6 r:2 |", vel=100)
    riser.dyns.append((32, 72, [14, 30, 60, 112, 60, 10]))
    # bar 16: one bar of air, only the bell speaks
    p1.mel(16, "r:2 D5:.25 F#5 G5 A5 B5 D6 E6 F#6 |", vel=96)
    cr.add(60, 4, 49, 70)

    # ---- 17-32: drop. The whole theme in G at half speed over a 176 bpm break -----------------------------------------------------------------
    slow = stretch(THEME, 2)
    lead.mel(17, slow, tr=-5, dyn=(104, 100, 104, 98, 116, 110, 112, 88))
    lead2.mel(17, slow, tr=7, dyn=(100, 98, 100, 96, 114, 108, 110, 84))
    A_K, A_S = "X.x.......xx....", "....X..g.g..X..g"
    B_K, B_S = "X.x.......x...x.", "....X..g.g..X.g."
    C_K, C_S = "X.........xX....", "....X..g.g....Xg"
    for i in range(16):
        b = 17 + i
        k, n = ((A_K, A_S), (B_K, B_S), (A_K, A_S), (C_K, C_S))[i % 4]
        if i in (7, 15):
            k, n = "X.x.......x.x...", "....X..gx.gxXxXX"
        kick.grid(b, k, 36, 108)
        sn.grid(b, n, 38, 104)
        sn2.grid(b, n.replace("g", "."), 40, 100)
        hat.grid(b, "x.o.x.o.x.o.x.oo" if i % 2 else "xoo.x.o.xoo.x.o.", 42, 84)
        hat.grid(b, "..............x." if i % 2 else "......x.........", 46, 80)
        ride.grid(b, "x...x...x...x..." if i >= 8 else "................", 51, 84)
    for b, n in ((17, 49), (25, 57), (31, 49)):
        cr.add(cr.at(b), 4, n, 112)
    for t, d, sym in s.chart:
        if t < DROP:
            continue
        r, q, b = hm.parse(sym)
        low = 28 + (b - 28) % 12
        sub.add(t, d * 0.97, low if low >= 31 else low + 12, 100)
        x = t
        cells = ((0, 1.5, 0), (1.5, 1.0, 0), (2.5, .5, 12), (3, .5, 0), (3.5, .5, 7))
        while x < t + d - 1e-6:
            for a, l, iv in cells:
                if x + a < t + d:
                    reese.add(x + a, l, low + 12 + iv - (12 if low >= 36 else 0), 100)
            x += 4
    return s
