"""Arrangement. Piano and strings lead; the drums skip in swung sixteenths and go four-on-the-floor in the choruses."""
import random

from claude_music import harmony as hm
from claude_music.mix import eq
from claude_music.score import Section, pitch

from . import material as m

BPM = 118
# (first bar, label, key, changes)
FORM = [(2, "Opening chorus", -2, m.CHORUS_1.split("|")[0:4] + m.CHORUS_2.split("|")[4:8]),
        (10, "Intro", -2, m.RIFF_A + "|" + m.RIFF_B),
        (18, "Verse 1", -2, m.VERSE_1 + "|" + m.VERSE_2),
        (34, "Pre-chorus", -2, m.BRIDGE),
        (42, "Chorus", -2, m.CHORUS_1 + "|" + m.CHORUS_2),
        (58, "Interlude", -2, m.SOLO),
        (66, "Verse 2", -2, m.VERSE_1E),
        (74, "Bridge", -2, m.MIDDLE),
        (82, "Quiet chorus", -2, m.CHORUS_1D),
        (90, "Final chorus", 1, m.CHORUS_1X + "|" + m.CHORUS_2),
        (106, "Outro", 1, m.OUTRO)]
BARS = 113


def build_chart():
    out = ["G7sus".replace("G", "F")]                       # bar 1: dominant of B flat under the pickup
    for _, _, key, ch in FORM:
        bars = ch if isinstance(ch, list) else ch.split("|")
        out += [" ".join(hm.transpose(c.split(":")[0], key) + (":" + c.split(":")[1] if ":" in c else "") for c in b.split()) for b in bars]
    assert len(out) == BARS, len(out)
    return " | ".join(out)


def make():
    s = Section("track", title="通り雨ステップ", meter=4, bars=BARS, tempo=[(0, BPM), (440, BPM), (447, BPM * .93), (452, BPM * .9)],
                swing=0.595, swing_unit=0.5, space="plate", loud=-13, wet=0.75, bus=[lambda x: eq(x, [("pk", 290, -2.5, 0.7), ("hs", 4200, 2.5)])], chart=build_chart(), marks=[(1, "Pickup")] + [(b, n) for b, n, *_ in FORM])
    rng = random.Random(118)
    KIT, DANCE = (128, 2), (128, 26)
    sus = dict(expr=True, legato=True, human=(7, 4))

    # ---- voices ------------------------------------------------------------------------------------------------------------
    vo = s.part("vocal", (1, 81), level=-2, rev=0.2, expr=True, vib=42, glide=55, gate=0.95, human=(7, 3), push=4, accent=3,
                eq=[("hp", 170), ("pk", 420, -3, 0.9), ("pk", 3200, 2.5, 0.8)], comp=(-20, 2.5, 0.006, 0.12), delay=(0.75, 0.25, 0.12))
    ooh = s.part("vocal_air", (0, 53), level=-11, rev=0.35, expr=True, vib=30, glide=45, gate=0.97, human=(7, 3), eq=[("hp", 200)])
    har = s.part("harmony_low", (1, 81), level=-11, pan=-0.7, rev=0.3, expr=True, vib=30, glide=45, gate=0.95, human=(12, 4), push=8,
                 eq=[("hp", 200), ("lp", 7000)], comp=(-20, 2.5))
    hah = s.part("harmony_high", (1, 81), level=-13, pan=0.7, rev=0.35, expr=True, vib=30, glide=45, gate=0.95, human=(12, 4), push=10,
                 eq=[("hp", 250), ("lp", 7000)], comp=(-20, 2.5))
    cho = s.part("chorus_oohs", (0, 53), level=-14, rev=0.5, width=1.3, eq=[("hp", 220)], **sus)
    for p in (vo, ooh, har, hah):
        p.mix["vocal"] = True
    vo.mix["lead"] = True

    # ---- keys --------------------------------------------------------------------------------------------------------------------
    pr = s.part("piano_rh", (0, 1), level=-5, pan=0.1, rev=0.16, human=(5, 5), strum=2, width=1.5, eq=[("hp", 190), ("pk", 400, -4, 0.8), ("hs", 3000, 5)], comp=(-20, 2.2))
    pl = s.part("piano_lh", (0, 1), level=-11, pan=-0.1, rev=0.12, human=(5, 5), strum=2, width=0.8, eq=[("hp", 90), ("pk", 300, -2, 1), ("hs", 4000, 2)])
    pf = s.part("piano_fill", (0, 1), level=-6, pan=0.15, rev=0.22, human=(6, 5), width=1.5, eq=[("hp", 220), ("hs", 3000, 5)])
    ep = s.part("tine_ep", (8, 4), level=-13, pan=-0.3, rev=0.25, human=(6, 5), strum=4, width=1.2, duck=0.12, eq=[("hp", 180)])
    gk = s.part("glockenspiel", (0, 9), level=-19, pan=0.4, rev=0.4)
    pad = s.part("pad", (0, 89), level=-17, rev=0.4, width=1.4, duck=0.25, eq=[("hp", 250)], **sus)

    # ---- strings -------------------------------------------------------------------------------------------------------------------
    v1 = s.part("violins", (0, 48), level=-5.5, pan=-0.5, rev=0.3, vib=12, width=1.4, eq=[("hp", 220), ("pk", 2800, 1.5, 0.8), ("hs", 7000, 2)], **sus)
    v1s = s.part("violins_soft", (0, 49), level=-9.5, pan=0.45, rev=0.4, width=1.4, eq=[("hp", 220), ("hs", 7000, 3)], **sus)
    v2 = s.part("violins_2", (0, 48), level=-9.5, pan=0.65, width=1.3, rev=0.3, eq=[("hp", 180), ("hs", 7000, 2)], **sus)
    va = s.part("violas", (0, 48), level=-13, pan=0.4, rev=0.35, eq=[("hp", 150)], **sus)
    vc = s.part("celli", (0, 42), level=-11, pan=0.2, rev=0.3, vib=20, eq=[("hp", 80)], **sus)
    pz = s.part("pizzicato", (0, 45), level=-9, pan=-0.35, rev=0.3, human=(5, 5), eq=[("hp", 180)])

    # ---- bass, guitar ------------------------------------------------------------------------------------------------------------------
    ba = s.part("bass", (0, 33), level=-5, rev=0.02, human=(3, 4), gate=0.9, eq=[("hp", 36), ("pk", 80, 1.5, 0.8), ("pk", 900, 2, 0.8)], comp=(-18, 3.5, 0.005, 0.1), drive=3, duck=0.15)
    g1 = s.part("cutting_guitar", (8, 28), level=-11, pan=-0.85, rev=0.12, human=(4, 7), strum=3, gate=0.7, eq=[("hp", 320), ("pk", 2500, 2, 0.8)])
    g2 = s.part("clean_guitar", (12, 27), level=-12, pan=0.85, rev=0.2, human=(5, 6), strum=5, chorus=0.3, eq=[("hp", 250)])

    # ---- drums ----------------------------------------------------------------------------------------------------------------------------
    k1 = s.part("kick", KIT, drum=True, level=-8, rev=0.03, human=(2, 4), eq=[("pk", 60, 2, 0.9), ("pk", 350, -4, 1), ("pk", 3500, 3, 0.9)], comp=(-14, 3))
    k4 = s.part("kick_four", DANCE, drum=True, level=-5.5, rev=0.02, human=(0, 2), eq=[("pk", 55, 1.5, 0.9), ("pk", 300, -4, 1), ("pk", 4000, 3, 0.9)], comp=(-12, 3))
    sn = s.part("snare", KIT, drum=True, level=-8, rev=0.14, human=(3, 5), eq=[("hp", 120), ("hs", 5000, 3)], comp=(-14, 3))
    rim = s.part("sidestick", KIT, drum=True, level=-13, pan=-0.1, rev=0.2, human=(3, 5), eq=[("hp", 250)])
    cl = s.part("claps", (128, 25), drum=True, level=-11, rev=0.2, width=1.3, human=(4, 4), eq=[("hp", 400)])
    hh = s.part("hats", KIT, drum=True, level=-11.5, pan=0.35, rev=0.04, human=(3, 6), eq=[("hp", 600)])
    oh = s.part("open_hats", KIT, drum=True, level=-12, pan=0.35, rev=0.05, gate=0.8, human=(2, 5), eq=[("hp", 600)])
    sh = s.part("shaker", KIT, drum=True, level=-17, pan=-0.6, rev=0.08, human=(4, 7), eq=[("hp", 1500)])
    tb = s.part("tambourine", KIT, drum=True, level=-16.5, pan=0.6, rev=0.15, human=(4, 6), eq=[("hp", 1200)])
    cy = s.part("cymbals", KIT, drum=True, level=-14, pan=-0.2, rev=0.25, eq=[("hp", 300)])
    tm = s.part("toms", KIT, drum=True, level=-10, rev=0.2, human=(3, 5))

    # ================================================ tools ====================================================================================
    where = {n: (b, k) for b, n, k, _ in FORM}
    sym = lambda t: s.chord_at(min(t, s.beats - 0.01))
    chords = lambda a, z: [c for c in s.chart if (a - 1) * 4 <= c[0] < (z - 1) * 4]

    def comp(p, a, z, pats, centre=66, lo=55, hi=80, vel=84, top=False, notes=None):
        """Chord hits on a sixteenth grid: x staccato, - holds the previous hit, a = anticipates the next chord."""
        prev = None
        for i, b in enumerate(range(a, z)):
            pat = pats[i % len(pats)].replace(" ", "")
            j = 0
            while j < 16:
                c = pat[j]
                if c in "xXa":
                    l = 1
                    while j + l < 16 and pat[j + l] == "-":
                        l += 1
                    t = (b - 1) * 4 + j / 4
                    ch = sym(t + (0.5 if c == "a" else 0))
                    prev = hm.voicing(ch, prev, centre=centre, lo=lo, hi=hi)
                    v = prev[-notes:] if notes else prev
                    v = v + ([v[-1] + 12 if v[-1] + 12 <= hi + 8 else v[0] + 12] if top else [])
                    for n in v:
                        p.add(t, l / 4 * (0.6 if l == 1 else 0.95), n, vel + (12 if c == "X" else 0) - (5 if j % 4 else 0) + rng.random() * 5)
                    j += l
                else:
                    j += 1

    def pads(p, a, z, dyn, centre=66, lo=55, hi=80, pick=None, tr=0):
        """Sustained, voice-led chords; pick selects one voice so that divisi parts stay independent lines."""
        prev = None
        for t, d, c in chords(a, z):
            prev = hm.voicing(c, prev, centre=centre, lo=lo, hi=hi)
            for n in (prev if pick is None else [prev[pick]]):
                last = p.notes[-1] if p.notes else None
                if pick is not None and last and last.p == n + tr and abs(last.t + last.d - t) < 1e-6:
                    last.d += d
                else:
                    p.add(t, d, n + tr, 84)
        p.dyns.append(((a - 1) * 4, (z - 1) * 4, list(dyn)))

    low = lambda pc, floor=28: floor + (pc - floor) % 12

    def bass(a, z, style):
        cs = chords(a, z)
        for t, d, c in cs:
            r = low(hm.parse(c)[2])
            ch = sym(t + d + 0.01)
            nx = low(hm.parse(ch)[2])
            q = hm.Q[hm.parse(c)[1]][0]
            fifth = r + (7 if 7 in q or 6 not in q else 6) if hm.parse(c)[2] == hm.parse(c)[0] else r + 12
            up = nx - 1 if nx > r else nx + 1                       # chromatic approach
            up = up if up != r else r + 12
            if style == "long":
                ba.add(t, d, r, 86)
            elif style == "four":                                   # disco octaves with a skipped sixteenth
                for i in range(int(d)):
                    ba.add(t + i, .45, r, 104)
                    last = i == int(d) - 1
                    ba.add(t + i + .5, .24 if last or i % 2 else .42, r + 12, 92)
                    if last:
                        ba.add(t + i + .75, .24, up, 88)
                    elif i % 2:
                        ba.add(t + i + .75, .22, fifth, 78)
            else:                                                   # verse: short, with air between the notes
                cell = [(0, .7, r, 104), (.75, .2, r + 12, 84), (1.5, .3, fifth, 86), (1.75, .22, up if d == 2 else r, 82)]
                if d >= 3:
                    cell = cell[:3] + [(2.25, .22, r + 12, 88), (2.5, .5, r, 98), (3.25, .2, fifth, 80), (3.5, .24, up - 1 if nx > r else up + 1, 84), (3.75, .22, up, 90)]
                    cell = [x for x in cell if x[0] < d]
                for o, l, n, v in cell:
                    ba.add(t + o, l, n, v)

    def groove(a, z, kind, fill=True):
        for i, b in enumerate(range(a, z)):
            last = fill and b == z - 1
            if kind == "skip":                                      # verse: side-stick or snare with ghosts, broken kick
                k1.grid(b, ["X.....gx..x.....", "X..x...x..x...x."][i % 2], 36, 100)
                hh.grid(b, ["x.oxg.xgx.oxg.xo", "x.oxg.xgx.oxgxxg"][i % 2] if not last else "x.oxg.xgx.o.....", 42, 84)
                if not last:
                    sn.grid(b, ["....X..g.g..X...", "....X..g.g..X..g"][i % 2], 38, 92)
            elif kind == "rim":
                k1.grid(b, ["X.....gx..x.....", "X..x...x..x....."][i % 2], 36, 94)
                hh.grid(b, "x.oxg.xgx.oxg.xo", 42, 76)
                rim.grid(b, ["....x.....x.x...", "....x..o....x..o"][i % 2], 37, 96)
            elif kind == "four":
                k4.grid(b, "X...X...X...X..." if not last else "X...X...X...X.x.", 36, 106)
                k1.grid(b, "X...X...X...X...", 36, 90)           # the acoustic kick adds the weight below 60 Hz
                cl.grid(b, "....X.......X...", 39, 100)
                hh.grid(b, "x.g.x.gxx.g.x.gx", 42, 70)
                if not last:
                    sn.grid(b, ["....X.......X..g", "....X..g....X.g."][i % 2], 38, 98)
                oh.grid(b, "..X...X...X...X.", 46, 88)
                sh.grid(b, "xgogxgogxgogxgog", 70, 88)
                tb.grid(b, "....x..o....x...", 54, 88)
            elif kind == "half":
                k1.grid(b, "X.......g.x.....", 36, 94)
                rim.grid(b, "........X.......", 37, 100)
                hh.grid(b, "x.o.x.oxx.o.x.o.", 42, 66)
            if last:
                sn.grid(b, rng.choice(["....X..g.gX.XxXX", "....X..xg.xxX.XX"]), 38, 98)
                tm.mel(b, "r:2.5 D3:.25 r r B2:.25 r G2 |", vel=98)

    crash = lambda b, v=104, n=49: cy.add(cy.at(b), 3, n, v)
    har_iv = {}

    def sing(bar, tune, words, key, dyn, harmony="", air=True):
        vo.mel(bar, tune, tr=key, dyn=dyn, lyric=words)
        if air:
            ooh.mel(bar, tune, tr=key, dyn=dyn)
        for part, sign in ((har, -1), (hah, 1)):                 # diatonic thirds, checked against the chord
            if ("l" if sign < 0 else "h") not in harmony:
                continue
            prev = None
            fresh = [n for n in vo.notes if n.t >= vo.at(bar) - 1e-6]
            for n in sorted(fresh, key=lambda n: n.t):
                c = sym(n.t + (n.d * .5 if n.d > 1 else min(n.d, .5) * .5))
                sc, tn = hm.scale(c), hm.tones(c)
                opts = [q for q in (n.p + sign * k for k in range(3, 10)) if q % 12 in sc]
                best = min(opts, key=lambda q: abs(abs(q - n.p) - 4) * (1 if abs(q - n.p) < 6 else .8) + (0 if q % 12 in tn else 1.6 if n.d < 1 else 4)
                           + (0.25 * abs(q - prev) if prev else 0))
                prev = best
                part.add(n.t, n.d, best, n.v, n.tag)
                part.notes[-1].lyric = n.lyric
            part.dyns.append((vo.at(bar), vo._end, list(dyn)))

    # ================================================ the song ====================================================================================
    # ---- Opening chorus: voice and piano; the beat fades up underneath from the fifth bar --------------------------------------------------------------
    b, k = where["Opening chorus"]
    sing(1, m.OPENING, m.OPENING_L, k, (84, 92, 88, 98, 104, 98, 100, 96), harmony="")
    comp(pr, b, b + 4, ["X-----x-----x---", "X-----x-----x-x-"], centre=65, vel=76)
    comp(pr, b + 4, b + 7, ["X--x--x-X--x--x-"], centre=66, vel=84)
    comp(pr, b + 7, b + 8, ["X-------x-x-X-X-"], centre=68, vel=96, top=True)
    for i in range(4):
        cl.grid(b + i, "....x.......x...", 39, 70)
    k4.grid(b + 4, "X...X...X...X...", 36, 96, times=3)
    k4.grid(b + 7, "X...X...X.......", 36, 100)
    cl.grid(b + 4, "....X.......X...", 39, 92, times=3)
    hh.grid(b + 4, "..x...x...x...x.", 42, 76, times=3)
    sn.grid(b + 7, "........g.xxX.XX", 38, 96)
    tm.mel(b + 7, "r:2.5 D3:.25 D3 B2:.5 G2:.25 G2 |", vel=100)
    bass(b + 4, b + 7, "long")
    ba.mel(b + 7, "C2:1 r:1 G2:.5 A2:.25 B2 C3:.25 G2 A2 B2 |".replace("C2", "C2"), vel=100, tr=k)
    pads(v1s, b + 2, b + 7, (24, 50, 74, 90), centre=72, lo=60, hi=86, pick=-1)
    pads(va, b + 2, b + 7, (24, 50, 74, 90), centre=62, lo=53, hi=74)
    v1.mel(b + 6, "F5:.25 A5 C6 D6 E6:1 D6 G6 | E6:1 r:1 G5:.25 A5 B5 C6 D6 E6 F#6 G6 |", tr=k, dyn=(80, 104, 90, 112))

    # ---- Intro ----------------------------------------------------------------------------------------------------------------------------------
    b, k = where["Intro"]
    crash(b), crash(b + 4, 96, 57)
    hook = m.HOOK_A + m.HOOK_B
    pf.mel(b, hook, tr=k, vel=100)
    pf.mel(b, hook, tr=k - 12, vel=88)
    gk.mel(b, m.HOOK_A, tr=k, vel=84)
    v1.mel(b, "r:4 | r:3 E5:.25 F#5 G#5 B5 | C6:3 B5:.5 A5 | Bb5:2 E5:.25 G5 A5 Bb5 C6 D6 E6 G6 |" + m.HOOK_B, tr=k, dyn=(78, 88, 96, 112, 100, 108, 112))
    v2.mel(b + 4, m.HOOK_B, tr=k - 12, dyn=(96, 108))
    pads(va, b, b + 7, (70, 88, 96), centre=62, lo=53, hi=74)
    comp(pr, b, b + 7, ["X--x--x---x-x---", "X--x--x-..x--xa-"], centre=62, lo=52, hi=74, vel=78)
    comp(g1, b, b + 7, ["..x..xx...x..x.x", "x.x..xx..xx..x.x"], centre=70, lo=60, hi=82, vel=80, notes=3)
    groove(b, b + 7, "four", fill=False)
    bass(b, b + 7, "four")
    hits = "X..xX..xX..xX.X."                                      # eighth bar: the band locks together
    for p, n, v in ((k4, 36, 108), (sn, 38, 96), (cy, 57, 60)):
        p.grid(b + 7, hits, n, v)
    hh.grid(b + 7, "x.xxx.xxx.xxx...", 42, 80)
    comp(pr, b + 7, b + 8, [hits.replace("X.X.", "X-X-")], centre=66, vel=96, top=True)
    comp(g1, b + 7, b + 8, [hits], centre=70, lo=60, hi=82, vel=92, notes=3)
    ba.mel(b + 7, "D2:.5 r:.25 D2:.25 E2:.5 r:.25 E2:.25 F2:.5 r:.25 F2:.25 G2:.5 G1 |", tr=k, vel=104)

    # ---- 1A -------------------------------------------------------------------------------------------------------------------------------------------
    b, k = where["Verse 1"]
    sing(b, m.V1, m.V1_L, k, (82, 88, 84, 90, 86, 90, 88, 84), air=False)
    sing(b + 8, m.V2, m.V2_L, k, (84, 90, 88, 92, 92, 98, 100, 100))
    crash(b, 84)
    groove(b, b + 8, "rim")
    groove(b + 8, b + 16, "skip")
    bass(b, b + 15, "bounce")
    ba.mel(b + 15, "C2:.75 C3:.25 r:.5 G2:.5 C2:.5 r:.5 Bb1:.5 G2:.25 G#1 |".replace("G#1", "G1"), tr=k, vel=98)
    comp(pr, b, b + 8, ["x.....x....x..x.", "x..x....x..x...."], centre=63, lo=53, hi=76, vel=80)
    comp(pr, b + 8, b + 16, ["x..x..x...x..x..", "x..x..x.x..x..a."], centre=64, lo=53, hi=76, vel=84)
    # the piano answers every line while the singer breathes
    pf.mel(b, "r:3 D5:.25 E5 G5 B5 | r:3 F5:.25 G#5 B5 D6 | r:3 B5:.25 A5 G5 E5 | r:4 | r:3 G5:.25 A5 C6 E6 | r:3 Bb5:.25 G5 E5 C#5 | r:3 B4:.25 D5 F5 Ab5 |"
              " r:2.5 G5:.25 E5 C6:.5 A5:.25 F5 |", tr=k, vel=84)
    pf.mel(b + 8, "r:3 E5:.25 G5 B5 D6 | r:3 G#5:.25 B5 D6 F6 | r:3 F#5:.25 A5 C6 E6 | r:4 | r:3 A5:.25 C6 Eb6 F#6 | r:3 F#6:.25 Eb6 C6 A5 | r:3 F5:.25 G5 C6 D6 |"
                  " r:2.5 E6:.25 D6 B5 G5 E5 D5 |", tr=k, vel=88)
    comp(ep, b + 8, b + 16, ["X-------x-------"], centre=60, lo=50, hi=74, vel=74)
    comp(g1, b + 8, b + 15, ["..x..x....x..x..", "..x..x..x....xx."], centre=70, lo=60, hi=82, vel=76, notes=3)
    comp(pz, b + 8, b + 12, ["..x...x...x...x."], centre=72, lo=62, hi=84, vel=84, notes=2)
    vc.mel(b + 8, "r:4 | r:4 | E3:2 F#3 | G3:2 Bb3 | A3:2 C4 | B3:2 C4 | A3:1 C4 D4 F4 | E4:3 r:1 |", tr=k, dyn=(50, 70, 84, 96, 90))
    v1.mel(b + 12, "r:4 | r:2 A4:.5 C5 Eb5 F#5 | A5:2 G5:.5 A5 C6 D6 | C6:1.5 B5:.5 G5:.25 A5 B5 C6 D6 Eb6 F6 G6 |".replace("D6 Eb6 F6 G6", "D6 E6 F6 G6"), tr=k, dyn=(50, 70, 90, 108))
    v2.mel(b + 14, "F5:2 C5:.5 D5 F5 G5 | E5:1.5 D5:.5 r:2 |", tr=k, dyn=(76, 90))

    # ---- 1B: up a minor third, half-time, chromatic air ---------------------------------------------------------------------------------------------------
    b, k = where["Pre-chorus"]
    sing(b, m.PRE, m.PRE_L, k, (90, 94, 98, 98, 94, 102, 110, 104), harmony="")
    crash(b, 92)
    groove(b, b + 4, "half", fill=False)
    groove(b + 4, b + 6, "skip", fill=False)
    bass(b, b + 4, "long")
    bass(b + 4, b + 6, "bounce")
    ba.mel(b + 6, "D2:.5 D2 D2 D2 G1:.5 G1 G1 G1 | G1:.5' G1' G1' G1' r:2 |", tr=k, vel=104)
    arp = "0123212301232123"
    for bar in range(b, b + 6):                                     # rolling piano sixteenths, like rain on a window
        for j, i in enumerate(arp):
            t = (bar - 1) * 4 + j / 4
            v = hm.voicing(sym(t), None, centre=70, lo=60, hi=86)
            pr.add(t, .24, v[int(i)], 82 if j % 4 == 0 else 66 + rng.random() * 6)
    comp(pl, b, b + 6, ["X-------x-------"], centre=54, lo=46, hi=66, vel=70, notes=2)
    comp(pr, b + 6, b + 7, ["X-X-X-X-X-X-X-X-"], centre=68, vel=92, top=True)
    pads(v2, b, b + 7, (52, 70, 86, 108), centre=70, lo=60, hi=84, pick=-1)
    pads(va, b, b + 7, (52, 70, 86, 108), centre=62, lo=53, hi=76, pick=1)
    pads(vc, b, b + 7, (52, 70, 86, 108), centre=54, lo=45, hi=68, pick=0)
    v1.mel(b, "G5:3 Eb5:1 | F5:2 G5:1 D5 | D6:3 Bb5:1 | Bb5:2 Db6:1 C6 | C6:1.5 Ab5:.5 G5 Ab5 C6 Eb6 | F6:2 Eb6:1 C6 |"
              " D6:.5 F6 Ab6 F6 Eb6 F6 G6 B6 | C6+D6:.5' C6+D6' C6+D6' C6+D6' r:2 |".replace("G6 B6", "G6 Ab6"), tr=k, dyn=(58, 74, 84, 90, 100, 116, 112))
    pads(cho, b, b + 7, (40, 66, 88, 104), centre=66, lo=57, hi=80)
    sn.roll(b + 6, 0, 4, 38, 34, 104, step=0.25)
    k1.grid(b + 6, "X...X...X...X...", 36, 100)
    cl.mel(b + 7, "Eb2:.5 Eb2 Eb2 Eb2 r:2 |", vel=108)               # せーので: only claps, strings and bass
    comp(pr, b + 7, b + 8, ["x.x.x.x........."], centre=68, vel=100, top=True)
    k1.grid(b + 7, "X.X.X.X.........", 36, 104)
    sn.grid(b + 7, "............x.XX", 38, 98)

    # ---- choruses -----------------------------------------------------------------------------------------------------------------------------------------------
    def chorus(b, k, words, dyn, big):
        sing(b, m.CHORUS, words, k, dyn, harmony="lh" if big else "l")
        for x, n in ((b, 49), (b + 4, 57), (b + 8, 49), (b + 12, 57)):
            crash(x, 108 if big else 100, n)
        groove(b, b + 8, "four")
        groove(b + 8, b + 16, "four", fill=not big)
        bass(b, b + 15, "four")
        ba.mel(b + 15, "C2:.45 r:.05 C3:.5 C2:.45 r:.05 C3:.25 G2 C2:.45 r:.05 C3:.25 G2 A2 G2 E2 D2 |", tr=k, vel=102)
        comp(pr, b, b + 16, ["X--x--x-x--x--a-", "X--x--x-x--x-xa-"], centre=62, lo=52, hi=75, vel=92 if big else 88, top=True)
        comp(pl, b, b + 16, ["X-----x-X-----x-"], centre=52, lo=43, hi=64, vel=80, notes=2)
        comp(g1, b, b + 16, ["..x..xx...x..x.x", "x.x..xx..xx..x.x"], centre=70, lo=60, hi=82, vel=84, notes=3)
        comp(g2, b, b + 16, ["X-------x-----x-"], centre=64, lo=55, hi=78, vel=78)
        ob = m.OBBLIGATO_1 + m.OBBLIGATO_2
        v1.mel(b, ob, tr=k, dyn=(96, 104, 100, 112, 104, 108, 114, 104))
        v1s.mel(b, ob, tr=k, dyn=(96, 104, 100, 112, 104, 108, 114, 104))
        pads(v2, b, b + 16, (84, 100, 94, 104, 100), centre=70, lo=60, hi=84, pick=-1)
        pads(va, b, b + 16, (84, 100, 94, 104, 100), centre=62, lo=53, hi=76, pick=1)
        pads(vc, b, b + 16, (84, 100, 94, 104, 100), centre=54, lo=45, hi=68, pick=0)
        pads(pad, b, b + 16, (80, 96, 90), centre=59, lo=50, hi=72)
        if big:
            pads(cho, b, b + 16, (84, 104, 96, 108), centre=60, lo=52, hi=71)
            gk.mel(b, "C6:.75 B5 G5:.5 r:2 | B5:.75 C6 D6:.5 r:2 | D6:.75 B5 G5:.5 r:2 | C6:.75 E6:1.25 r:2 |", tr=k, vel=86)

    b, k = where["Chorus"]
    chorus(b, k, m.CHORUS_L, (100, 106, 102, 110, 104, 112, 108, 100), big=False)

    # ---- Interlude: piano solo, then the strings in thirds and sixths ------------------------------------------------------------------------------------------------------
    b, k = where["Interlude"]
    crash(b, 104)
    groove(b, b + 4, "skip", fill=False)
    groove(b + 4, b + 8, "four")
    bass(b, b + 4, "bounce")
    bass(b + 4, b + 7, "four")
    ba.mel(b + 7, "Ab1:.75 Ab2:.25 Ab1:.5 Eb2:.5 Db2:.75 Db3:.25 Db2:.5 Db2:.5 |", tr=k, vel=102)
    pf.mel(b, m.PIANO_SOLO, tr=k, dyn=(96, 108, 104, 112, 98))
    comp(pl, b, b + 4, ["x..x..x...x..x..", "x..x..x.x..x...."], centre=56, lo=47, hi=68, vel=82, notes=3)
    comp(g1, b, b + 8, ["..x..xx...x..x.x"], centre=70, lo=60, hi=82, vel=78, notes=3)
    comp(ep, b, b + 8, ["X-------X-------"], centre=60, lo=50, hi=74, vel=76)
    v1.mel(b + 4, m.STRING_SOLI, tr=k, dyn=(100, 106, 110, 116, 100))
    v1s.mel(b + 4, m.STRING_SOLI, tr=k, dyn=(100, 106, 110, 116, 100))
    prev = None
    for n in [n for n in v1.notes if (b + 3) * 4 <= n.t < (b + 7) * 4]:
        c = hm.tones(sym(n.t)) if n.d >= .5 else hm.scale(sym(n.t))
        q = min((x for x in range(n.p - 9, n.p - 2) if x % 12 in c), key=lambda x: abs(n.p - x - 4) + (0.2 * abs(x - prev) if prev else 0))
        prev = q
        v2.add(n.t, n.d, q, n.v)
    v2.dyns.append(((b + 3) * 4, (b + 7) * 4, [100, 106, 110, 116, 100]))
    pads(vc, b + 4, b + 8, (90, 104), centre=54, lo=45, hi=68, pick=0)
    comp(pr, b + 4, b + 8, ["X--x--x-X--x--x-"], centre=66, vel=88, top=True)

    # ---- 2A: the floor drops out; claps, bass, pizzicato --------------------------------------------------------------------------------------------------------------------
    b, k = where["Verse 2"]
    sing(b, m.V1, m.V3_L, k, (88, 92, 90, 94, 92, 96, 94, 98))
    crash(b, 88)
    for i in range(4):
        k1.grid(b + i, ["X.....gx..x.....", "X..x...x..x...x."][i % 2], 36, 100)
        cl.grid(b + i, ["....X..o....X...", "....X.......X.oo"][i % 2], 39, 92)
        sh.grid(b + i, "xgogxgogxgogxgog", 70, 84)
    groove(b + 4, b + 8, "skip")
    bass(b, b + 8, "bounce")
    comp(pz, b, b + 8, ["..x..x....x..x..", "..x...x.x...x.x."], centre=72, lo=62, hi=86, vel=90, notes=3)
    comp(ep, b, b + 4, ["X-----x---------"], centre=60, lo=50, hi=74, vel=78)
    comp(pr, b + 4, b + 8, ["x..x..x...x..x..", "x..x..x.x..x..a."], centre=64, lo=53, hi=76, vel=86)
    comp(g2, b + 4, b + 8, ["..x-....x-..x-.."], centre=68, lo=58, hi=80, vel=80, notes=3)
    pf.mel(b, "r:3 G5:.25 B5 D6 E6 | r:3 D6:.25 B5 G#5 F5 | r:3 E5:.25 G5 B5 C6 | r:4 | r:3 E6:.25 C6 A5 G5 | r:3 C#5:.25 E5 G5 Bb5 | r:3 Ab5:.25 F5 D5 B4 | r:4 |", tr=k, vel=88)
    hah.mel(b + 3, "r:.5 D5:.5 C5 Bb4 G4 C5:1.5 |", tr=k, vel=84)

    # ---- Bridge: E major, half-time, strings in full ---------------------------------------------------------------------------------------------------------------------------------
    b, k = where["Bridge"]
    sing(b, m.MID, m.MID_L, k, (84, 88, 94, 96, 94, 102, 108, 92), harmony="")
    har.mel(b + 4, "r:4 | r:4 | C#5:.75 B4 G#4:.5 E4 G#4 E4:1 | r:4 |", tr=k, vel=90)
    crash(b, 80, 57)
    groove(b + 4, b + 7, "half", fill=False)
    k1.grid(b, "X...............", 36, 84, times=4)
    bass(b, b + 8, "long")
    for bar in range(b, b + 8):
        for j, i in enumerate("0.1.2.3.2.3.2.1." if bar < b + 4 else "0123212301232123"):
            if i == ".":
                continue
            t = (bar - 1) * 4 + j / 4
            v = hm.voicing(sym(t), None, centre=68, lo=58, hi=84)
            pr.add(t, .5, v[int(i)], 74 if j % 4 == 0 else 62 + rng.random() * 6)
    comp(pl, b, b + 8, ["X-------X-------"], centre=54, lo=45, hi=66, vel=68, notes=2)
    pads(v2, b, b + 8, (56, 72, 90, 104, 70), centre=72, lo=62, hi=86, pick=-1)
    pads(va, b, b + 8, (56, 72, 90, 104, 70), centre=64, lo=55, hi=78, pick=1)
    pads(cho, b, b + 8, (50, 70, 90, 96, 50), centre=66, lo=57, hi=80)
    vc.mel(b, "E4:3 C#4:1 | B3:2 F3 | A3:3 C#4:1 | E4:2 D#4:1 A3 | B3:3 G#3:1 | A3:2 C4 | E4:2 D#4:1 C#4 | F4:2 C4 |", tr=k, dyn=(64, 80, 92, 104, 72))
    v1.mel(b, "r:3 G#5:.5 B5 | C#6:2 B5:1 G#5 | C#6:2 E6 | C#6:2 A5:.5 B5 C6 D#6 | E6:2.5 D#6:.5 B5 G#5 | C#6:2 D#6:1 F#6 | G#5:1.5 B5:.5 C#6 B5 G#5 E5 | A5:2 G5 |",
           tr=k, dyn=(50, 74, 86, 98, 110, 112, 84, 50))
    cy.roll(b + 3, 2, 2, 59, 20, 60, step=0.25)

    # ---- Quiet chorus: one piano, one voice; then everything gathers towards the new key --------------------------------------------------------------------------------------------------------------
    b, k = where["Quiet chorus"]
    sing(b - 1, m.SOFT, m.SOFT_L, k, (76, 80, 78, 88, 92, 98, 104, 112), harmony="")
    comp(pr, b, b + 4, ["X-------x---x---"], centre=65, vel=68)
    comp(pr, b + 4, b + 7, ["X--x--x-X--x--x-"], centre=66, vel=82)
    comp(pr, b + 7, b + 8, ["X-X-X-X-X-X-X-X-"], centre=68, vel=94, top=True)
    pads(v1s, b + 2, b + 7, (20, 50, 80, 104), centre=74, lo=62, hi=88, pick=-1)
    pads(va, b + 2, b + 8, (20, 50, 80, 110), centre=62, lo=53, hi=76)
    pads(vc, b + 4, b + 8, (50, 80, 110), centre=54, lo=45, hi=68, pick=0)
    v1.mel(b + 5, "D6:2 B5:.5 D#6 G6:1 | E6:2.5 D6:.5 B5 G5 | F5:.25 Ab5 Bb5 C6 Db6 Eb6 F6 Ab6 G5 Bb5 C6 Db6 Eb6 F6 G6 Bb6 |", tr=k, dyn=(78, 100, 118))
    bass(b + 4, b + 7, "long")
    ba.mel(b + 7, "Bb1:.5 Bb1 Bb1 Bb1 Eb2 Eb2 Eb2 Eb2 |", tr=k, vel=102)
    k4.grid(b + 4, "X...X...X...X...", 36, 98, times=3)
    k4.grid(b + 7, "X.X.X.X.XXXXXXXX", 36, 96)
    cl.grid(b + 4, "....X.......X...", 39, 92, times=2)
    cl.grid(b + 6, "....X...X...X...", 39, 96)
    sn.roll(b + 6, 2, 2, 38, 30, 60, step=0.25)
    sn.roll(b + 7, 0, 4, 38, 60, 112, step=0.25)
    cy.roll(b + 7, 0, 4, 59, 16, 80, step=0.25)

    # ---- Final chorus, a minor third higher ------------------------------------------------------------------------------------------------------------------------------------------------------------
    b, k = where["Final chorus"]
    chorus(b, k, m.LAST_L, (108, 112, 108, 116, 110, 118, 114, 106), big=True)

    # ---- Outro --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    b, k = where["Outro"]
    crash(b, 108), crash(b + 4, 104, 57)
    sing(b + 3, m.TAG, m.TAG_L, k, (108, 112, 106, 104, 96), harmony="lh")
    pf.mel(b, m.HOOK_A, tr=k, vel=104)
    pf.mel(b, m.HOOK_A, tr=k - 12, vel=92)
    gk.mel(b, m.HOOK_A, tr=k, vel=86)
    v1.mel(b, m.HOOK_A + "E6:2 D6:1 C6:.5 Ab5 | B5:2 C#6:.5 Bb5 G5 E5 | F5:.25 A5 C6 E6 F6:1 E6 D6 | E6:3 r:1 |", tr=k, dyn=(108, 112, 108, 112, 100))
    v2.mel(b, m.HOOK_A, tr=k - 12, dyn=(100, 108))
    pads(v2, b + 4, b + 8, (100, 104, 90), centre=70, lo=60, hi=84, pick=-1)
    pads(va, b, b + 8, (90, 100, 90), centre=62, lo=53, hi=76, pick=1)
    pads(vc, b, b + 8, (90, 100, 90), centre=54, lo=45, hi=68, pick=0)
    groove(b, b + 6, "four", fill=False)
    bass(b, b + 6, "four")
    comp(pr, b, b + 6, ["X--x--x-x--x--a-"], centre=67, lo=56, hi=82, vel=90, top=True)
    comp(g1, b, b + 6, ["..x..xx...x..x.x"], centre=70, lo=60, hi=82, vel=84, notes=3)
    pads(pad, b, b + 8, (90, 96, 70), centre=64, lo=55, hi=78)
    end = "X..x..X.X...X..."                                        # last bar but one: stabs, then the held tonic
    for p, n, v in ((k4, 36, 108), (sn, 38, 100)):
        p.grid(b + 6, end, n, v)
    hh.grid(b + 6, "x.xxx.xxx.xxx.xx", 42, 78)
    comp(pr, b + 6, b + 7, ["X--x--X-X---X---"], centre=68, vel=98, top=True)
    comp(g1, b + 6, b + 7, [end], centre=70, lo=60, hi=82, vel=92, notes=3)
    ba.mel(b + 6, "D2:.75 D2 D2:.5 G2:1 Bb1:1 | C2:3 r:1 |", tr=k, vel=106)
    crash(b + 7, 112)
    k4.grid(b + 7, "X...............", 36, 112)
    for n in "E4 G4 A4 D5 G5".split():
        pr.add(pr.at(b + 7), 3.5, pitch(n) + k, 96)
    pf.mel(b + 7, "r:1 G5:.25 A5 D6 E6 G6 A6 D7:1.5 |", tr=k, dyn=(84, 60))
    return s
