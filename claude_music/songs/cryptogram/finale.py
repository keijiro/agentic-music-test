"""VIII. Finale - C major, true pitch. Orchestra, rock band and the 176 bpm break together, while every earlier room
returns for two beats. The bass climbs from F to A flat, then the name is spelled in six major triads, each letter the
third of its chord: C/A flat - E/C - A/F - G/E flat - D/B flat - E/C."""
from claude_music import harmony as hm
from claude_music.mix import comp, crush
from claude_music.score import Section, pitch

from .theme import THEME

CHART = ("Fmaj9 Em7:2 Am7:2 Dm9 G7sus:2 G7:2 Am9:3 D9/F#:1 C/G:2 Am7:2 Dm9:2 G13:2 C:2 C7:2 |"
         " Fmaj9 Em7/G:2 E7/G#:2 F/A C7/Bb:2 G7/B:2 Am7/C:3 D9:1 Ebmaj7:2 C/E:2 Dm9/F:2 G13:2 |"
         " Ab:2 C/G:2 F:4 F:2 Eb:2 Bb/D:4 C:12")
BASS = ("F2:4 E2:2 A2:2 D2:4 G2:2 G2:2 A2:3 F#2:1 G2:2 A2:2 D2:2 G2:2 C2:2 C2:2"
        " F2:4 G2:2 G#2:2 A2:4 Bb2:2 B2:2 C3:3 D3:1 Eb3:2 E3:2 F2:2 G2:2 Ab2:2 G2:2 F2:4 F2:2 Eb2:2 D2:4 C2:12")
LETTERS = 60.0      # beat at which the spelling starts (bar 16)


def make():
    s = Section("finale", title="VIII. Finale", meter=4, bars=22, space="hall", loud=-11.8, wet=0.85, chart=CHART,
                tempo=[(0, 88), (59, 88), (60, 84), (68, 82), (72, 76), (76, 66), (77, 66), (88, 58)])
    V = dict(expr=True, legato=True, human=(8, 4))
    tp = s.part("trumpets", (0, 56), level=-1, pan=0.12, rev=0.4, vib=14, eq=[("hp", 200), ("pk", 2500, 1.5, 0.8)], **V)
    vn = s.part("violins", (0, 48), level=-2, pan=-0.35, rev=0.4, eq=[("hp", 200), ("pk", 3000, 2, 0.8)], **V)
    vb = s.part("violins_b", (0, 49), level=-6, pan=-0.2, rev=0.5, eq=[("hp", 200), ("hs", 6000, 3)], **V)
    fl = s.part("flutes", (0, 73), level=-10, pan=-0.1, rev=0.45, vib=20, **V)
    run = s.part("strings_run", (0, 48), level=-6, pan=0.3, rev=0.3, gate=0.8, human=(6, 5), eq=[("hp", 180), ("pk", 2500, 2, 0.8)])
    hn = s.part("horns", (0, 60), level=-4, pan=-0.15, rev=0.5, eq=[("hp", 100)], **V)
    ch = s.part("choir", (0, 52), level=-6, rev=0.6, width=1.3, eq=[("hp", 180), ("hs", 5000, 5)], **V)
    tb = s.part("trombones", (0, 57), level=-6, pan=0.3, rev=0.4, eq=[("hp", 70)], **V)
    lo = s.part("contrabass", (0, 43), level=-9, pan=0.15, rev=0.25, eq=[("hp", 34), ("lp", 3000)], **V)
    tu = s.part("tuba", (0, 58), level=-10, pan=0.2, rev=0.3, eq=[("hp", 34)], **V)
    eb = s.part("electric_bass", (0, 34), level=-6, rev=0.02, human=(3, 4), gate=0.9, drive=5, duck=0.25, eq=[("hp", 34), ("pk", 80, 2, 0.8)], comp=(-18, 3.5))
    gl = s.part("guitar_l", (0, 30), level=-8.5, pan=-0.8, rev=0.1, human=(5, 5), eq=[("hp", 110), ("pk", 400, -2, 1), ("lp", 7500)])
    gr = s.part("guitar_r", (0, 30), level=-8.5, pan=0.8, rev=0.1, human=(8, 6), push=9, eq=[("hp", 110), ("pk", 500, -2, 1), ("lp", 7000)])
    pn = s.part("piano", (0, 1), level=-8, pan=0.05, rev=0.25, human=(4, 4), eq=[("hp", 150), ("hs", 4000, 3)])
    ti = s.part("timpani", (0, 47), level=-7, rev=0.4, eq=[("hp", 40)])
    be = s.part("bells", (0, 14), level=-11, pan=-0.3, rev=0.6)
    gk = s.part("glock", (0, 9), level=-15, pan=0.35, rev=0.5)
    kick = s.part("kick", (128, 16), drum=True, level=-5.5, rev=0.04, human=(1, 3), eq=[("pk", 58, 2, 0.9), ("pk", 350, -4, 1), ("pk", 3800, 3, 0.9)], comp=(-12, 3))
    sn = s.part("snare", (128, 16), drum=True, level=-5, rev=0.22, human=(1, 5), eq=[("hp", 130), ("pk", 208, -5, 4), ("hs", 5000, 3)], comp=(-14, 3), drive=3)
    hat = s.part("hats", (128, 24), drum=True, level=-11, pan=0.25, rev=0.05, human=(1, 6), eq=[("hp", 600)])
    cy = s.part("cymbals", (128, 48), drum=True, level=-8.5, pan=-0.1, rev=0.4, eq=[("hp", 250)])
    tom = s.part("toms", (128, 16), drum=True, level=-7, rev=0.3)
    # guests from the earlier rooms
    hc = s.part("guest_harpsichord", (8, 6), level=-3, pan=0.35, rev=0.3, accent=0, eq=[("hp", 200), ("pk", 3000, 2, 0.8)])
    jz = s.part("guest_sax", (0, 66), level=-2, pan=-0.3, rev=0.25, vib=30, expr=True, eq=[("hp", 150), ("pk", 2000, 2, 0.8)])
    jt = s.part("guest_muted_tpt", (0, 59), level=-5, pan=0.3, rev=0.25, expr=True, eq=[("hp", 250)])
    cp = s.part("guest_chip", (1, 80), level=-4, pan=0.25, rev=0.1, human=(0, 0), fx=[lambda x: crush(x, 3, 5)], eq=[("hp", 250)])
    ws = s.part("guest_wind_synth", (0, 81), level=-3, pan=-0.2, rev=0.3, expr=True, legato=True, delay=(0.75, 0.3, 0.2), eq=[("hp", 250), ("lp", 8000)])
    tp.mix["lead"] = vn.mix["lead"] = True

    # ---- the theme, twice; the second time its last note becomes the first letter of the spelling ----------------------------------------
    second = ("C5:.5 E5 A5:1.5 G5:.5 D5:1 | E5:3 C5:.5 D5 | A4:.5 C5 F5:1.5 E5:.5 B4:1 | C5:2 B4:1 D5:.5 G5 |"
              " E5:.5 G5 C6:1.5 B5:.5 F#5:1 | G5:3 C5:.5 E5 | A5:1.5 G5:.5 D5:1 E5 |"
              " C5:2 E5:2 | A5:4 | _:2 G5:2 | D5:4 | E5:4 | _:4 | _:4 |")
    d1, d2 = (100, 96, 98, 100, 112, 106, 108, 96), (106, 104, 106, 106, 118, 112, 114, 112, 122, 118, 122, 116, 70, 20)
    for p, tr in ((tp, 0), (vn, 12), (vb, 12), (fl, 12)):
        p.mel(1, THEME, dyn=d1, tr=tr)
        p.mel(9, second, dyn=d2, tr=tr)
    vn.mel(1, THEME, dyn=d1)
    vn.mel(9, second, dyn=d2)
    hn.mel(1, "A3:2 C4 | B3:1 D4 E4 G4 | F4:3 E4:1 | D4:1 E4 F4 D4 | E4:2 C4:1 D4 | C4:1 D4 E4 G4 | F4:2 B3 | C4:1 E4 G4 Bb4 |"
              " C5:2 A4 | B4:2 G#4 | A4:2 F4:1 G4 | G4:1 E4 F4 D4 | E4:1 G4 A4 F#4 | G4:2 G4 | A4:2 B4 |"
              " Ab4+C5:2 G4+E5 | A4+C5:4 | A4+C5:2 G4+Bb4 | F4+Bb4:4 | G4+C5:4 | _:4 | _:4 |",
           dyn=(90, 98, 92, 96, 102, 98, 100, 108, 104, 106, 104, 106, 108, 104, 110, 114, 120, 116, 120, 112, 60, 16))

    # ---- harmony -------------------------------------------------------------------------------------------------------------------------
    prev, b = None, 0.0
    for tok in BASS.split():
        n, d = tok.split(":")
        p, d = pitch(n), float(d)
        for q in (lo, tu):
            q.add(b, d, p - 12 if p > 40 else p, 100)
        if b < LETTERS:                                  # eighths with an octave kick, borrowed from the slap line
            for i in range(int(d * 4)):
                if i % 4 != 1:
                    eb.add(b + i / 4, 0.25, p - 12 + (12 if i % 8 in (3, 6) else 0) if p - 12 >= 28 else p + (12 if i % 8 == 6 else 0), 104 if i % 4 == 0 else 86)
        else:
            eb.add(b, d, p - 12 if p - 12 >= 28 else p, 108)
        if b >= 32 or b % 8 == 0:
            ti.add(b, 1.5, p if p >= 40 else p + 12, 100)
        b += d
    for q in (lo, tu):
        q.dyns.append((0, 88, [96, 100, 104, 110, 116, 120, 110, 24]))
    for t, d, sym in s.chart:
        r, q, _ = hm.parse(sym)
        triad = [(r + i) % 12 for i in hm.Q[q][0] if i not in (2, 9)][:4]
        pool = [p for p in range(55, 80) if p % 12 in triad]
        v = min(([a, *[x for x in pool if x > a][:3]] for a in pool[:-3]),
                key=lambda v: sum(abs(x - y) for x, y in zip(v, prev or [60, 64, 67, 72])))
        prev = v
        for n in v:
            ch.add(t, d, n, 100)
        root = 40 + (r - 40) % 12
        tb.add(t, d, root + 12 * (root < 43), 100)
        third = 4 if 4 in hm.Q[q][0] else 3 if 3 in hm.Q[q][0] else 5
        tb.add(t, d, root + 12 * (root < 43) + 7, 96)
        tb.add(t, d, root + 12 * (root < 43) + 12 + third, 96)
        for g in (gl, gr):
            for n in (root, root + 7, root + 12):
                g.add(t, d, n, 100)
        if t >= LETTERS and sym != "C":
            for n in v:
                pn.add(t, d, n, 108)
                pn.add(t, d, n + 12, 108)
    ch.dyns.append((0, 88, [80, 92, 100, 108, 118, 122, 110, 14]))
    tb.dyns.append((0, 88, [84, 94, 100, 108, 116, 122, 104, 14]))

    # ---- counterpoint: the tail of the fugue subject (x x+1 x+2 x | high low) on every harmony, then unbroken sixteenths --------------------
    here = 64
    for h in range(0, 60, 2):
        sym = s.chord_at(h)
        tones, sc = hm.tones(sym), sorted(hm.scale(sym))
        base = min((p for p in range(57, 72) if p % 12 in tones), key=lambda p: abs(p - here))
        up = lambda p, k: [x for x in range(p, p + 25) if x % 12 in sc][k]
        top = next(p for p in range(base + 5, base + 20) if p % 12 in tones)
        for i, p in enumerate((base, up(base, 1), up(base, 2), base)):
            run.add(h + i / 4, 0.25, p + 12 * (h >= 32), 96)
        sym2 = s.chord_at(h + 1)
        if sym2 != sym:
            top = next(p for p in range(base + 4, base + 20) if p % 12 in hm.tones(sym2))
        if h < 32:
            run.add(h + 1, 0.5, top, 100)
            run.add(h + 1.5, 0.5, top - 12, 92)
        else:
            for i, k in enumerate((0, -12, 0, -12)):
                run.add(h + 1 + i / 4, 0.25, top + 12 + k, 98)
        here = base + (2 if (h // 8) % 2 == 0 else -2)
    for h in range(0, 60):                               # piano: the prologue's broken chords in sixteenths
        sym = s.chord_at(h)
        pool = [p for p in range(60, 97) if p % 12 in {(hm.parse(sym)[0] + i) % 12 for i in hm.Q[hm.parse(sym)[1]][0]}]
        k = (h % 4) * 2
        for i, j in enumerate((0, 2, 1, 3)):
            pn.add(h + i / 4, 0.25, pool[min(len(pool) - 1, k + j)], 92 if i == 0 else 78)

    # ---- the other rooms look in while the melody holds its breath -------------------------------------------------------------------------------
    hc.mel(2, "r:1 G5:.25 A5 B5 G5 E6:.5 E5 A5:.25 B5 C6 A5 |", vel=100)
    jz.mel(4, "r:.75 D4:.25 F4 A4 C5:.5< B4:.25 D5 C5 Ab4 G4 F4 D4:.5> |", vel=108)
    jt.mel(4, "r:.75 D5:.25 F5 A5 C6:.5 B5:.25 D6 C6 Ab5 G5 F5 D5:.5 |", vel=100)
    cp.mel(6, "r:.5 " + "G5:.125 C6 E6 G6 C6 E6 G6 C7 " * 1 + "G5:.125 C6 E6 G6 " + "A5:.125 C6 E6 G6 C6 E6 G6 A6 " + "A5:.125 C6 E6 A6 r:.5 |", vel=100)
    ws.mel(8, "r:.5 G5:.25 A5 C6:.5< G5:.25 E5 G5 Bb5 C6 D6 E6 G6 Bb6 C7 |", vel=108)

    # ---- drums ------------------------------------------------------------------------------------------------------------------------------------------
    A = ("X.x.......xx....", "....X..g.g..X..g")
    B = ("X.x.......x...x.", "....X..g.g..X.g.")
    F = ("X.x.......x.x...", "....X..gx.gxXxXX")
    for i in range(30):
        k, n = F if i in (15, 29) else (A, B)[i % 2]
        t = 1 + i / 2
        bar, beat = int(t), (t % 1) * 4
        kick.grid(bar, k, 36, 108, step=0.125, beat=beat)
        sn.grid(bar, n, 38, 104, step=0.125, beat=beat)
        hat.grid(bar, "x.o.x.o.x.o.x.oo", 42, 84, step=0.125, beat=beat)
    for bar in (1, 5, 9, 11, 13, 15):
        cy.add(cy.at(bar), 4, 49, 112)
        cy.add(cy.at(bar), 4, 57, 96)
    for t in (60, 62, 64, 70, 72, 76):                    # the letters
        kick.add(t, 1, 36, 122)
        sn.add(t, 1, 38, 112)
        cy.add(t, 4, 49 if t != 62 else 57, 116)
        cy.add(t, 4, 36, 112)
        ti.add(t, 1.0, pitch({60: "Ab2", 62: "G2", 64: "F2", 70: "Eb2", 72: "D2", 76: "C2"}[t]) + (12 if t == 76 else 0), 118)
    for t in (66, 68, 74):
        sn.add(t, 1, 38, 112)
        kick.add(t - .5, .5, 36, 104)
        kick.add(t + 1, .5, 36, 108)
    tom.mel(16, "r:3 D3:.25 D3 B2 B2 |", vel=112)
    tom.mel(17, "r:2.5 D3:.25 D3 B2 B2 G2 G2 | r:3 B2:.25 B2 G2 G2 | r:2 D3:.25 D3 D3 B2 B2 G2 G2 F2 |", vel=112)
    cy.roll(19, 0, 4, 38, 24, 112, step=0.125)
    ti.roll(19, 1, 3, "G2", 50, 118, step=0.125)
    ti.roll(20, 0, 7, "C3", 104, 20, step=0.125)
    for i, n in enumerate("C5 E5 A5 G5 D5 E5".split()):   # bells and glockenspiel spell it with the brass
        t, d = [(60, 2), (62, 2), (64, 6), (70, 2), (72, 4), (76, 8)][i]
        be.add(t, d, pitch(n), 112)
        gk.add(t, d, pitch(n) + 24, 100)
    pn.mel(20, "C3+G3+C4+E4+G4+C5+E5:10 |".replace(" |", ""), vel=112)
    for i in range(8):
        gk.add(77 + i / 2, 0.5, pitch(["C6", "E6", "A6", "G6", "D6", "E6", "C7", "E7"][i]), 92 - i * 7)
    return s
