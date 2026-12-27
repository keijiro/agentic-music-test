"""VII. Eleven - 11/8 progressive rock. Five letters plus six: C-L-A-U-D | C-L-A-U-D-E, climbing by minor thirds to G."""
from claude_music.score import Section, pitch, name

KEYS = [0] * 4 + [3] * 2 + [6] * 2      # E, G, B flat minor
RIFF = "E G C B F# E G C B F# G".split()


def make():
    s = Section("eleven", title="VII. Eleven", meter=5.5, bars=12, tempo=176, space="room", loud=-12.8, wet=0.8,
                chart="Em Em Em Em Gm Gm Bbm Bbm C/G C/G Dm7/G G7sus:2.5 C13:3")
    K = (128, 16)
    gl = s.part("guitar_l", (0, 30), level=-3, pan=-0.75, rev=0.1, human=(5, 5), gate=0.9, eq=[("hp", 90), ("pk", 400, -2, 1), ("lp", 8000)])
    gr = s.part("guitar_r", (0, 29), level=-3, pan=0.75, rev=0.1, human=(6, 5), push=5, gate=0.9, drive=6, eq=[("hp", 90), ("lp", 7500)])
    bass = s.part("bass", (0, 34), level=-6, rev=0.02, human=(3, 4), gate=0.9, drive=6, eq=[("hp", 36), ("pk", 90, 2, 0.8), ("pk", 1200, 2, 0.8)], comp=(-18, 3.5))
    org = s.part("organ", (0, 18), level=-6, pan=0.15, rev=0.3, gate=0.88, drive=3, eq=[("hp", 180)])
    syn = s.part("synth_lead", (0, 81), level=-2, pan=-0.05, rev=0.3, expr=True, legato=True, human=(4, 3), delay=(1.0, 0.3, 0.2), eq=[("hp", 250), ("lp", 9000)])
    br = s.part("brass", (0, 61), level=-3.5, pan=0.1, rev=0.4, expr=True, legato=True, eq=[("hp", 150)])
    st = s.part("strings", (0, 48), level=-5, pan=-0.1, rev=0.5, expr=True, legato=True, eq=[("hp", 200)])
    ch = s.part("choir", (0, 52), level=-6, rev=0.6, expr=True, legato=True, width=1.3, eq=[("hp", 200), ("hs", 5000, 4)])
    kick = s.part("kick", K, drum=True, level=-6, rev=0.04, human=(2, 3), eq=[("pk", 60, 2, 0.9), ("pk", 350, -4, 1), ("pk", 3500, 4, 0.9)], comp=(-14, 3))
    sn = s.part("snare", K, drum=True, level=-5, rev=0.25, human=(2, 5), eq=[("hp", 120), ("pk", 208, -3, 4), ("hs", 5000, 3)], comp=(-14, 3), drive=2)
    cy = s.part("cymbals", K, drum=True, level=-8, pan=0.25, rev=0.15, human=(3, 6), eq=[("hp", 400)])
    tom = s.part("toms", K, drum=True, level=-7, rev=0.25, human=(3, 5))
    ti = s.part("timpani", (0, 47), level=-10, rev=0.4)
    br.mix["lead"] = syn.mix["lead"] = True

    line = lambda o, k: [pitch(n + str(o + (n == "C"))) + k for n in RIFF]
    for b, k in enumerate(KEYS, 1):
        for i in range(11):
            t, v = s.meter * (b - 1) + i / 2, 104 if i in (0, 3, 5, 7, 9) else 88
            gl.add(t, 0.5, line(2, k)[i], v)
            gr.add(t, 0.5, line(2, k)[i] + (12 if b > 2 else 0), v)
            bass.add(t, 0.5, line(1, k)[i], v)
            if b > 2:
                org.add(t, 0.5, line(4, k)[i], v - 8)
            if b % 2 == 0 and i >= 5:
                org.add(t, 0.5, line(5, k)[i], v - 8)
    # over it: two broad notes per bar, 5 + 6
    top = ("B4+E5:2.5 C5+E5:3 | B4+G5:2.5 C5+F#5:3 | D5+Bb5:2.5 Eb5+Bb5:3 | D5+G5:2.5 Eb5+A5:3 | F5+Db6:2.5 Gb5+Db6:3 | F5+Bb5:2.5 Gb5+C6:3 |")
    br.mel(3, top, dyn=(92, 100, 104, 112), tr=-12)
    st.mel(3, top, dyn=(84, 96, 102, 112))
    syn.mel(4, "r:2.5 E5:.25 F#5 G5 A5 B5 C6 D6 E6 F#6 G6 A6 B6 |", dyn=(80, 108))
    syn.mel(6, "r:2.5 G5:.25 A5 Bb5 C6 D6 Eb6 F6 G6 A6 Bb6 C7 D7 |", dyn=(84, 110))
    syn.mel(8, "r:2.5 Bb5:.25 C6 Db6 Eb6 F6 Gb6 Ab6 Bb6 Ab6 Gb6 F6 Eb6 |", dyn=(88, 112))

    # 9-12: G pedal. The riff turns major and lands on its true pitches: C E A G D | C E A G D E
    true = "C5:.5 E5 A5 G5 D5 C5 E5 A5 G5 D5 E5 |"
    for b in range(9, 13):
        syn.mel(b, true, vel=100 + 3 * (b - 9))
        org.mel(b, true, vel=92, tr=0)
        gr.mel(b, true, vel=96, tr=-12)
        for i in range(11):
            t, v = s.meter * (b - 1) + i / 2, 104 if i in (0, 3, 5, 7, 9) else 84
            root = 36 if b == 12 and i >= 5 else 31      # the pedal finally moves: G - C - (F)
            bass.add(t, 0.5, root, v)
            gl.add(t, 0.5, root + 12, v)
            if i in (0, 5):
                gl.add(t, 0.5, root + 19, v)
    ch.mel(9, "E4+G4+C5:2.5 E4+G4+C5:3 | F4+A4+C5:2.5 G4+C5+E5:3 | A4+D5+F5:2.5 A4+C5+F5:3 | C5+D5+G5:2.5 Bb4+E5+G5:3 |", dyn=(64, 84, 104, 122))
    st.mel(9, "C5+C6:2.5 C5+C6:3 | C5+C6:2.5 E5+E6:3 | F5+F6:2.5 F5+F6:3 | G5+G6:2.5 G5+G6:3 |", dyn=(64, 84, 104, 122))
    br.mel(9, "G3+C4+E4:2.5 G3+C4+E4:3 | A3+C4+F4:2.5 C4+E4+G4:3 | D4+F4+A4:2.5 D4+F4+A4:3 | D4+G4+C5:2.5 C4+E4+Bb4:3 |", dyn=(64, 84, 106, 122))
    ti.roll(11, 0, 11, "G2", 40, 116, step=0.25)

    # ---- drums: 3+2 | 2+2+2 ----------------------------------------------------------------------------------------------------------------
    for b in range(1, 13):
        kick.grid(b, "X.x..Xx..x." if b % 2 else "X.x..X.x.x.", 36, 106, step=0.5)
        if b < 11:
            sn.grid(b, "...X...X..x" if b % 2 else "...X...X.xX", 38, 102, step=0.5)
        cy.grid(b, "X.xX.X.X.X." if b > 2 else "XoxXoXoXoXo", 53 if b > 2 else 42, 92, step=0.5)
        if b in (1, 3, 5, 7, 9, 11):
            cy.add(cy.at(b), 3, 49 if b % 4 == 1 else 57, 112)
    sn.roll(11, 0, 5.5, 38, 46, 80, step=0.25)
    sn.roll(12, 0, 5.5, 38, 80, 118, step=0.25)
    for b, seq in ((4, "D3 D3 B2 B2 G2 G2"), (8, "D3 B2 B2 G2 G2 F2"), (12, "D3 D3 B2 B2 G2 F2")):
        tom.mel(b, "r:2.5 " + " ".join(f"{n}:.5" for n in seq.split()) + " |", dyn=(90, 116))
    return s
