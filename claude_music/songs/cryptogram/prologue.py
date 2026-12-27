"""I. Prologue - solo piano, C major. The name is spelled out, reharmonised letter by letter, then sung."""
from claude_music.score import Section

P = 176 / 3     # the quarter note equals one bar of the waltz that follows


def make():
    rub = [(0, P * .92), (3, P * .98), (4, P * .8), (7, P * .86), (8, P * .9),                    # spelling
           (11, P), (12, P * 1.0), (15, P * .88), (16, P * .72),
           (16.5, P * 1.02), (20, P * 1.08), (23.5, P * .96), (25, P * 1.1), (29, P * 1.12), (31.7, P * .84),
           (33, P * 1.1), (35, P * 1.16), (36.2, P * .94), (37.5, P * 1.08), (40, P * 1.04), (43, P * .92),
           (45, P * .98), (47.5, P * .72), (48, P * .82), (50, P * .95), (52, P * 1.0)]
    rub = [(b, v * (1.12 if b < 50 else 1.0)) for b, v in rub]
    s = Section("prologue", title="I. Prologue", meter=4, bars=13, tempo=rub, space="hall", loud=-21, wet=0.9,
                chart="C:8 | Abmaj7:1 Gm6:1 D9/F#:2 | Fmaj9:1 Em7:1 Dm9:1 13sus:1 |".replace("13sus", "G13sus")
                      + " Fmaj9 | Em7:2 Am7:2 | Dm9 | G7sus:2 G7:2 | Am9:3 D9/F#:1 | C/G:2 Am7:2 | Dm9:2 G13:2 | Abmaj7:4 | Bb13sus:4")

    rh = s.part("piano_rh", (0, 0), level=0, pan=0.06, rev=0.42, human=(9, 3), legato=True, strum=7, width=0.8,
                eq=[("hp", 60), ("pk", 420, -3, 0.9), ("hs", 2600, 5)], cc={67: 0})
    lh = s.part("piano_lh", (0, 0), level=-5.5, pan=-0.08, rev=0.38, human=(10, 4), legato=True, strum=9, width=0.8,
                eq=[("hp", 32), ("pk", 300, -3.5, 0.9), ("hs", 2600, 4)])
    rh.mix["lead"] = True

    # bars 1-2: six letters, nothing else
    rh.mel(1, "C5:1 E5:1 A5:2 | G5:1 D5:1 E5:2 |", dyn=(50, 60, 48, 54, 44))
    lh.mel(2, "r:2.5 C3:.5 G3:.5 D4:.5 |", vel=30)
    # bars 3-4: the same letters over a falling chromatic bass, each one a different colour
    rh.mel(3, "C5:1 E5:1 A5:2 | G5:1 D5:1 E5:1 D5:1 |", dyn=(56, 66, 72, 60, 54))
    lh.mel(3, "Ab2+Eb3+G3+C4:1 G2+D3+Bb3+E4:1 F#2+C3+E3+C4:2 | F2+C3+A3+E4:1 E2+B2+G3+D4:1 D2+A2+F3+C4:1 G2+F3+A3+C4:1 |",
           dyn=(44, 52, 56, 46, 42))

    # bars 5-12: the whole theme
    rh.mel(5, "C5:.5 E5:.5 A5:1.5 G5:.5 D5:1 | E5:3 C5:.5 D5:.5 |", dyn=(58, 74, 60))
    rh.mel(7, "A4:.5 C5:.5 F5:1.5 E5:.5 B4:1 | C5:2 B4:1 D5:.5 G5:.5 |", dyn=(56, 68, 58, 66))
    rh.mel(9, "E5:.5 G5:.5 C6:1.5 B5:.5 F#5:1 | G5:3 C5:.5 E5:.5 |", dyn=(70, 88, 78, 64))
    rh.mel(11, "A5:1.5 G5:.5 D5:1 E5:1 | C5:3 _:1 |", dyn=(74, 64, 54, 46))
    # inner voice, in the gaps of the melody
    rh.mel(6, "r:1 B4:.5 G4:.5 A4:1 r:1 |", vel=40)
    rh.mel(8, "F4:1.5 E4:.5 F4:1 G4+B4:1 |", vel=40)
    rh.mel(9, "r:1 E5+G5:1.5 r:.5 A4+C5:1 | E5:1 D5:.5 C5:.5 B4:.5 G4:.5 A4:1 |", vel=48)
    rh.mel(11, "C5+F5:1.5 r:.5 F4+B4:1 G4+B4:1 |", vel=42)

    lh.mel(5, "F2:.5 C3 G3 A3 E4 A3 G3 C3 | E2 B2 G3 B3 A2 E3 G3 C4 |", dyn=(44, 50, 44, 46, 40))
    lh.mel(7, "D2:.5 A2 F3 A3 C4 A3 F3 A2 | G2 D3 F3 C4 F3 B3 F3 D3 |", dyn=(42, 50, 44))
    lh.mel(9, "A1:.25 E2 C3 E3 G3 B3 C4 E4 G4 E4 C4 B3 F#2 D3 A3 C4 | G2:.5 E3 C4 E4 A2 E3 G3 C4 |", dyn=(56, 68, 58, 50))
    lh.mel(11, "D2:.5 A2 F3 C4 G2 F3 B3 E4 |", dyn=(50, 44))
    # bar 12: deceptive cadence to the flat side; the C that should have closed the theme becomes a third
    lh.mel(12, "Ab1:.5 Eb2 C3 G3 C4 Eb4 G4 C5 |", dyn=(42, 34))
    rh.mel(12, "r:3 Eb5:.5 G5:.5 |", vel=38)
    # bar 13: Bb13sus, the dominant of the waltz
    rh.mel(13, "C6:2 Bb5:1 F5:1 |", dyn=(48, 38))
    lh.mel(13, "Bb1:.5 F2 D3+Ab3:.5 C4 Eb4:.5 C4 Ab3 F3 |".replace("D3+", ""), dyn=(40, 34))

    rh.pedal(0, 4, 6, 8, 9, 10, 12, 13, 14, 15, 16, 20, 22, 24, 28, 30, 32, 35, 36, 38, 40, 42, 44, 48, 51.9)
    lh.pedal(6.4, 8, 9, 10, 12, 13, 14, 15, 16, 20, 22, 24, 28, 30, 32, 35, 36, 38, 40, 42, 44, 48, 51.9)

    for p in (rh, lh):          # play further into the keys: this piano only opens up above mezzo-forte
        for n in p.notes:
            n.v = 24 + n.v * 0.92

    # the orchestra breathes in underneath the last two bars
    st = s.part("strings", (0, 49), level=-13, rev=0.6, expr=True, legato=True, width=1.2, eq=[("hp", 120), ("hs", 5000, -2)])
    st.mel(11, "F4+A4+C5:2 F4+B4+E5:2 | Ab3+Eb4+G4+C5:4 | Bb3+F4+Ab4+C5:4 |", dyn=(12, 22, 48, 74))
    bs = s.part("basses", (0, 43), level=-15, rev=0.45, expr=True, legato=True, eq=[("lp", 3000)])
    bs.mel(12, "Ab1+Ab2:4 | Bb1+Bb2:4 |", dyn=(30, 72))
    return s
