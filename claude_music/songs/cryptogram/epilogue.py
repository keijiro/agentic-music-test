"""IX. Epilogue - the piano again, and a music box that keeps the last letter back."""
from claude_music.score import Section

P = 176 / 3


def make():
    s = Section("epilogue", title="IX. Epilogue", meter=4, bars=8, space="hall", loud=-23.5, wet=1.0,
                tempo=[(0, P * .92), (4, P), (8, P), (12, P * .96), (14, P * .8), (16, P * .74), (18, P * .82), (20, P * .8), (24, P * .72), (28, P * .62), (32, P * .62)],
                chart="Fmaj9 Em7:2 Am7:2 Dm9 G7sus:2 G7:2 Dm7b5/C:2 C:2 C C C")
    rh = s.part("piano_rh", (0, 0), level=0, pan=0.06, rev=0.45, human=(10, 3), legato=True, strum=9, width=0.8,
                eq=[("hp", 60), ("pk", 420, -3, 0.9), ("hs", 2600, 5)], cc={67: 0})
    lh = s.part("piano_lh", (0, 0), level=-5, pan=-0.08, rev=0.4, human=(10, 4), legato=True, strum=12, width=0.8,
                eq=[("hp", 32), ("pk", 300, -3.5, 0.9), ("hs", 2600, 4)])
    mb = s.part("music_box", (0, 10), level=-1, pan=0.25, rev=0.7, human=(6, 3), eq=[("hp", 300)])
    st = s.part("strings", (0, 49), level=-11, rev=0.7, expr=True, legato=True, width=1.2, eq=[("hp", 150), ("hs", 4000, -3)])
    rh.mix["lead"] = mb.mix["lead"] = True

    rh.mel(1, "C5:.5 E5 A5:1.5 G5:.5 D5:1 | E5:3 C5:.5 D5 | A4:.5 C5 F5:1.5 E5:.5 B4:1 | C5:2 B4 | C5:4 |", dyn=(74, 88, 76, 72, 82, 68, 62, 54))
    rh.mel(2, "r:1 B4:.5 G4 A4:1 G4 | r:2 A4:1 r | F4:2 F4 | F4+Ab4:2 E4+G4 |", dyn=(58, 60, 56, 50))
    lh.mel(1, "F2:.5 C3 G3 A3 E4 A3 G3 C3 | E2 B2 G3 B3 A2 E3 G3 C4 | D2 A2 F3 A3 C4 A3 F3 A2 | G2 D3 F3 C4 G2 D3 F3 G3 | C2:.5 C3 F3 Ab3 C3:2 | C2+G2+E3:4 |",
           dyn=(58, 64, 62, 54, 48))
    # the box spells the name; the piano answers with the letter it was waiting for
    mb.mel(6, "C6:.5 E6 A6:1.5 G6:.5 D6:1 | r:2 E6:2 |", dyn=(84, 92, 78, 70))
    lh.mel(7, "r:2 C3+G3+D4:2 |", vel=38)
    rh.mel(7, "r:2 G4+C5+E5:2 |", vel=38)
    rh.pedal(0, 4, 6, 8, 12, 14, 16, 18, 20, 31.5)
    lh.pedal(0, 4, 6, 8, 12, 14, 16, 18, 20, 31.5)
    st.mel(1, "C4+A4:4 | B3+G4:2 C4+G4 | A3+F4:4 | C4+F4:2 B3+F4 | Ab3+F4:2 G3+E4 | G3+E4:4 | G3+D4+E4:4 | _:4 |", dyn=(40, 60, 70, 62, 54, 44, 34, 8))
    return s
