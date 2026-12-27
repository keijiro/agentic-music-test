"""II. Valse - full orchestra, E flat major, 3/4. The B section walks through major thirds (B - G - E flat)."""
from claude_music.mix import comp, eq
from claude_music.score import Section, pitch

A1 = ["Abmaj9", "Abmaj9", "Gm7", "Cm7", "Fm9", "Fm9", "Bb7sus", "Bb7", "Cm9", "F9", "Eb/Bb", "Cm7", "Fm9", "Bb13", "Eb", "Eb6:2 F#7:1"]
A2 = ["Abmaj9", "Abmaj9", "G7b9", "Cm7", "Fm9", "Fm9", "Bb7sus", "Bb7", "Cm9", "F9", "Eb/Bb", "Cm7", "Fm9", "Bb13", "Bmaj7", "Bmaj7"]
CH = ["Eb6", "Eb6", "Cm7", "Bb7sus"] + A1 + \
     ["Bmaj7", "Bmaj7:2 D7:1", "Gmaj7", "Gmaj7:2 Bb7:1", "Ebmaj7", "C9", "F13", "Bb7sus"] + A2 + ["Am7b5", "D7b9", "D7b9", "D7b9"]

# bass note(s) and the off-beat chord for each symbol
ACC = {
    "Eb6": ("Eb2", "G3 C4 Eb4"), "Cm7": ("C3", "Bb3 Eb4 G4"), "Bb7sus": ("Bb2", "Ab3 Eb4 F4"), "Abmaj9": ("Ab2", "C4 Eb4 G4"),
    "Gm7": ("G2", "Bb3 D4 F4"), "Fm9": ("F2", "Ab3 C4 Eb4"), "Bb7": ("Bb2", "Ab3 D4 F4"), "Cm9": ("C3", "Bb3 Eb4 G4"),
    "F9": ("F2", "A3 Eb4 G4"), "Eb/Bb": ("Bb2", "G3 Bb3 Eb4"), "Bb13": ("Bb2", "Ab3 D4 G4"), "Eb": ("Eb2", "G3 Bb3 Eb4"),
    "Bmaj7": ("B2", "A#3 D#4 F#4"), "Gmaj7": ("G2", "B3 D4 F#4"), "Ebmaj7": ("Eb3", "Bb3 D4 G4"), "C9": ("C3", "Bb3 D4 E4"),
    "F13": ("F2", "A3 D4 Eb4"), "G7sus": ("G2", "C4 D4 F4"), "G7b9": ("B2", "Ab3 D4 F4"),
    "Am7b5": ("A2", "G3 C4 Eb4"), "D7b9": ("D2", "F#3 C4 Eb4"),
}


def make():
    q = 176
    s = Section("valse", title="II. Valse", meter=3, bars=48, space="hall", loud=-16.5,
                tempo=[(0, q * .84), (9, q * .98), (12, q), (57, q), (59, q * .93), (60, q * .97), (80, q * 1.0), (83.5, q * .9), (84, q * .94),
                       (88, q * 1.02), (128, q * 1.0), (131, q * .9), (136, q * .74), (140, q * .5), (144, q * .42)],
                chart=" ".join(CH), bus=[lambda x: comp(x, -26, 1.9, 0.03, 0.4, knee=12), lambda x: eq(x, [("hs", 7000, 3)])])
    V = dict(expr=True, legato=True, human=(8, 4))
    vn = s.part("violins", (0, 48), level=0, pan=-0.35, rev=0.38, vib=20, eq=[("hp", 180), ("pk", 2800, 1.5, 0.9)], **V)
    vs = s.part("violins_b", (0, 49), level=-5, pan=-0.2, rev=0.45, eq=[("hp", 180), ("hs", 7000, 2)], **V)
    solo = s.part("violin_solo", (0, 40), level=-9, pan=-0.15, rev=0.4, vib=45, eq=[("hp", 180)], **V)
    vc = s.part("celli", (0, 42), level=-6.5, pan=0.35, rev=0.35, vib=35, eq=[("hp", 90)], **V)
    hn = s.part("horns", (0, 60), level=-5, pan=0.2, rev=0.5, vib=10, eq=[("hp", 110)], **V)
    va = s.part("violas_short", (0, 41), level=-9, pan=0.15, rev=0.32, gate=0.42, human=(7, 5), eq=[("hp", 150)])
    pz = s.part("bass_pizz", (0, 45), level=-6, pan=0.25, rev=0.3, gate=0.8, human=(6, 4), eq=[("hp", 38)])
    cb = s.part("bass_arco", (0, 43), level=-12, pan=0.3, rev=0.3, gate=0.7, eq=[("hp", 36), ("lp", 2500)])
    hp = s.part("harp", (0, 46), level=-9, pan=-0.55, rev=0.45, gate=1.6, human=(5, 5), eq=[("hp", 90)])
    fl = s.part("flutes", (0, 73), level=-7, pan=-0.12, rev=0.45, vib=25, eq=[("hp", 250)], **V)
    cl = s.part("clarinets", (0, 71), level=-8, pan=0.12, rev=0.42, eq=[("hp", 160)], **V)
    ob = s.part("oboe", (0, 68), level=-10, pan=0.05, rev=0.42, vib=28, eq=[("hp", 220)], **V)
    pi = s.part("piccolo", (0, 72), level=-15, pan=-0.2, rev=0.45, **V)
    tp = s.part("trumpets", (0, 56), level=-7, pan=0.3, rev=0.42, vib=12, eq=[("hp", 200)], **V)
    tb = s.part("low_brass", (0, 57), level=-8.5, pan=0.4, rev=0.4, expr=True, gate=0.7, eq=[("hp", 60)])
    tu = s.part("tuba", (0, 58), level=-10, pan=0.35, rev=0.3, expr=True, gate=0.6, eq=[("hp", 38)])
    ti = s.part("timpani", (0, 47), level=-9, pan=0.1, rev=0.4, eq=[("hp", 45)])
    gl = s.part("glock", (0, 9), level=-17, pan=-0.4, rev=0.5)
    pc = s.part("percussion", (128, 48), drum=True, level=-11, pan=0.15, rev=0.45)
    vn.mix["lead"] = True

    # ---- the waltz engine: early second beat, as in Vienna -----------------------------------------------------
    syms = [c.split(":")[0] for c in CH]
    for i, sym in enumerate(syms[:44]):
        b, (root, ch) = i + 1, ACC[sym]
        big = 29 <= b
        dyn = 74 if big else 46 if b <= 4 else 56 if b <= 20 else 50
        low = pitch(root)
        if i and syms[i - 1] == sym:                      # second bar of the same harmony: go to the fifth
            low += -5 if low >= 41 else 7
        pz.add(pz.at(b), 1.2, low, dyn + 22)
        cb.add(cb.at(b), 1.0, low if low < 43 else low - 12, dyn)
        if 21 <= b <= 27:
            continue
        for n in ch.split():
            va.add(va.at(b, 0.93), 1, pitch(n), dyn)
        for n in ("A#3 E4 F#4" if b == 20 else ch).split():
            va.add(va.at(b, 2.0), 1, pitch(n), dyn - 9)
        if big:
            tu.add(tu.at(b), 1.0, low if low < 46 else low - 12, 84)

    # ---- A: violins sing, celli answer ---------------------------------------------------------------------------
    theme = ("r:1 Eb5 G5 | C6:2 Bb5:1 | F5:3 | G5:3 | _:1 C5 Eb5 | Ab5:2 G5:1 | D5:3 | Eb5:3 | D5:1 G5 Bb5 |"
             " Eb6:2 D6:1 | A5:3 | Bb5:3 | _:1 Eb5 G5 | C6:2 Bb5:1 | F5:2 G5:1 | Eb5:3 | _:2 r:1 |")
    arc = (52, 74, 60, 62, 72, 58, 70, 92, 84, 78, 70, 54)
    for p in (vn, vs, solo):
        p.mel(4, theme, dyn=arc)
    vc.mel(5, "C4:3 | Eb4:3 | D4:1.5 F4 | Bb4:3 | Ab4:3 | _:1 G4:2 | F4:1.5 G4 | Ab4:1.5 F4 | G4:3 | Eb4:1.5 F4 |"
              " Eb4:1 F4 G4 | Bb4:2 G4:1 | Ab4:3 | D4:3 | Eb4:3 | G4:1.5 Bb4 |", dyn=(58, 70, 62, 74, 64, 80, 66, 60))
    hp.mel(1, "Eb3:.5 G3 Bb3 C4 Eb4 G4 | Bb4:1 r:2 | C3:.5 G3 Bb3 Eb4 G4 Bb4 | Bb2:.5 F3 Ab3 C4 Eb4 F4 |", vel=52)
    arp = {"Abmaj9": "Ab2 Eb3 G3 C4 Eb4 G4", "Gm7": "G2 D3 F3 Bb3 D4 F4", "Fm9": "F2 C3 Eb3 Ab3 C4 G4", "Bb7sus": "Bb2 F3 Ab3 Eb4 F4 Ab4",
           "Bb7": "Bb2 F3 Ab3 D4 F4 Ab4", "Cm9": "C3 G3 Bb3 Eb4 G4 D5", "F9": "F2 C3 A3 Eb4 G4 A4", "Eb/Bb": "Bb2 G3 Bb3 Eb4 G4 Bb4",
           "Cm7": "C3 G3 Bb3 Eb4 G4 Bb4", "Bb13": "Bb2 F3 Ab3 D4 G4 C5", "Eb": "Eb3 Bb3 Eb4 G4 Bb4 Eb5", "Eb6": "Eb3 Bb3 C4 G4 Bb4 C5",
           "G7sus": "G2 D3 F3 C4 D4 F4", "G7b9": "G2 D3 F3 B3 D4 Ab4", "Bmaj7": "B2 F#3 A#3 D#4 F#4 A#4", "Gmaj7": "G2 D3 B3 D4 F#4 B4",
           "Ebmaj7": "Eb3 Bb3 D4 G4 Bb4 D5", "C9": "C3 G3 Bb3 E4 G4 D5", "F13": "F2 C3 Eb3 A3 D4 G4"}
    for b in list(range(6, 20, 2)) + list(range(21, 28)) + list(range(29, 45)):
        ns = arp[syms[b - 1]].split()
        ns[4:] = {22: ["F#4", "C5"], 24: ["Ab4", "D5"]}.get(b, ns[4:])
        hp.mel(b, " ".join(f"{n}:.5" for n in ns), vel=50 if b < 29 else 72)
    # woodwinds colour the long notes
    fl.mel(7, "r:1 D6:.5 Bb5 G5 Bb5 | D6:1 r:2 |", vel=48)
    cl.mel(11, "r:.5 Ab4 Bb4 C5 D5 Eb5 | F5:1.5 r |", vel=52)
    fl.mel(15, "r:1 G5:.5 Bb5 D6 Eb6 | F6:1 Eb6 r |", vel=56)
    cl.mel(15, "r:1 Eb5:.5 G5 Bb5 C6 | D6:1 C6 r |", vel=50)
    ob.mel(19, "r:1.5 G5:.5 Bb5 C6 | D6:.5 C6 Bb5 G5 Bb5 C#6 |", dyn=(48, 66))
    cl.mel(20, "G4:.5 Bb4 C5 Eb5 F#5 A#5 |", dyn=(48, 66))

    # ---- B: the motif upside down, handed around, a major third lower each time ------------------------------------
    fl.mel(21, "D#6:.5 B5 F#5 G#5 C#6 B5 | D#6:2 D6:.5 C6 |", dyn=(74, 82, 66))
    cl.mel(23, "B5:.5 G5 D5 E5 A5 G5 | B5:2 Bb5:.5 Ab5 |", dyn=(74, 82, 66))
    ob.mel(25, "G5:.5 Eb5 Bb4 C5 F5 Eb5 | G5:1.5 A5:.5 Bb5 C6 |", dyn=(76, 84, 80))
    cl.mel(21, "F#4:3 | A#4:2 A4:1 |", vel=44)
    ob.mel(21, "r:3 | F#5:2 F#5:1 |", vel=40)
    fl.mel(23, "r:3 | F#5:2 F5:1 |", vel=42)
    fl.mel(25, "r:3 | E5:3 |", vel=44)
    vc.mel(21, "B3:3 | F#4:2 D4:1 | G3:3 | D4:2 Bb3:1 | Eb4:3 | E4:3 | Eb4:3 | F4:3 |", dyn=(54, 60, 56, 66, 84))
    for p in (vn, vs):
        p.mel(21, "D#5+F#5:3 | _:2 C5+F#5:1 | B4+D5:3 | _:2 Ab4+D5:1 | Bb4+D5:3 | Bb4+E5:3 | A4+D5+G5:3 | Ab4+Bb4+F5:1 Eb5+Eb6 G5+G6 |",
              dyn=(38, 44, 42, 52, 66, 92))
    for p, tr in ((fl, 0), (cl, -12), (pi, 0)):
        p.mel(27, "A5:.5 Bb5 C6 D6 Eb6 F6 | D6:.5 Eb6 F6 G6 Ab6 Bb6 |", dyn=(66, 104), tr=tr)
    hp.mel(28, " ".join(f"{n}:.125" for n in "Bb2 C3 D3 Eb3 F3 G3 Ab3 Bb3 C4 D4 Eb4 F4 G4 Ab4 Bb4 C5 D5 Eb5 F5 G5 Ab5 Bb5 C6 D6".split()),
           dyn=(54, 96))
    pc.roll(27, 0, 6, 38, 14, 78, step=1 / 6)
    ti.roll(27, 0, 6, "Bb2", 36, 100, step=1 / 6)

    # ---- A': everybody ------------------------------------------------------------------------------------------
    big = ("C6:2 Bb5:1 | F5:2 Eb5:.5 F5 | G5:3 | _:1 C5 Eb5 | Ab5:2 G5:1 | D5:2 C5:.5 D5 | Eb5:3 | D5:1 G5 Bb5 |"
           " Eb6:2 D6:1 | A5:2 G5:.5 A5 | Bb5:3 | _:1 Eb5 G5 | C6:2 Bb5:1 | F5:2 G5:1 | D#5:3 | _:3 |")
    arc2 = (108, 100, 104, 96, 104, 98, 112, 122, 112, 106, 108, 84)
    for p in (vn, vs, solo):
        p.mel(29, big, dyn=arc2)
    vn.mel(29, big, dyn=arc2, tr=-12)
    fl.mel(29, big, dyn=arc2)
    pi.mel(29, big, dyn=arc2, tr=12)
    tp.mel(29, big.replace("_:3", "r:3"), dyn=(90, 88, 92, 86, 92, 90, 100, 108, 98, 94, 90, 60), tr=-12)
    gl.mel(29, "C6:3 | F6:3 | G6:3 | r:3 | Ab6:3 | D6:3 | Eb6:3 | r:3 | Eb6:3 | A6:3 | Bb6:3 | r:3 | C6:3 | F6:2 G6:1 | D#6:3 |", vel=84)
    hn.mel(29, "C4:3 | Eb4:3 | D4:1 F4 G4 | G4:2 Eb4:1 | Ab4:3 | _:1 G4:2 | F4:1.5 G4 | Ab4:1 Bb4 Ab4 | G4:3 | Eb4:1.5 F4 |"
               " Eb4:1 F4 G4 | Bb4:2 G4:1 | Ab4:3 | D4:3 | F#4:3 | _:3 |", dyn=(92, 100, 94, 102, 96, 110, 104, 100, 86))
    for p, tr in ((vc, 0),):
        p.mel(29, "C4:3 | Eb4:3 | D4:1 F4 G4 | G4:2 Eb4:1 | Ab4:3 | _:1 G4:2 | F4:1.5 G4 | Ab4:1 Bb4 Ab4 | G4:3 | Eb4:1.5 F4 |"
                  " Eb4:1 F4 G4 | Bb4:2 G4:1 | Ab4:3 | D4:3 | F#4:3 | _:3 |", dyn=(90, 98, 92, 100, 94, 108, 100, 96, 80), tr=tr)
    cl.mel(31, "G5:.5 D5 F5 Ab5 B5 D6 | Eb6:.5 C6 Bb5 G5 Eb5 C5 |", dyn=(88, 96, 80))
    cl.mel(35, "Eb5:.5 F5 Ab5 Bb5 C6 Eb6 | F6:.5 D6 Bb5 Ab5 F5 D5 |", dyn=(88, 98, 84))
    cl.mel(39, "Bb4:.5 Eb5 G5 Bb5 Eb6 G6 | Eb6:.5 Bb5 G5 Eb5 Bb4 G4 |", dyn=(90, 100, 80))
    for b, ch in ((29, "Ab2+Eb3+C4"), (31, "G2+F3+B3"), (32, "C3+G3+Eb4"), (33, "F2+C3+Ab3"), (35, "Bb2+F3+Eb4"), (36, "Bb2+F3+D4"),
                  (37, "C3+G3+Eb4"), (38, "F2+C3+A3"), (39, "Bb2+G3+Eb4"), (41, "F2+C3+Ab3"), (42, "Bb2+Ab3+D4")):
        tb.mel(b, f"{ch}:2.5", vel=92)
    tb.mel(43, "B2+F#3+D#4:3 | _:3 |", dyn=(100, 60))
    for b, p in ((29, "Eb2"), (31, "G2"), (32, "C3"), (33, "F2"), (35, "Bb2"), (37, "C3"), (38, "F2"), (39, "Bb2"), (41, "F2"), (42, "Bb2"), (43, "B2")):
        ti.add(ti.at(b), 1.5, pitch(p), 100)
    ti.roll(36, 0, 3, "Bb2", 50, 108)
    ti.roll(42, 1, 2, "Bb2", 60, 112)
    for b, v in ((29, 112), (37, 116), (43, 108)):
        pc.add(pc.at(b), 3, 49, v)
    for b in range(29, 43):
        pc.add(pc.at(b, 0.95), 1, 81, 44)
        pc.add(pc.at(b, 2), 1, 81, 38)
        if b % 2:
            pc.add(pc.at(b), 1, 36, 78)

    # ---- 45-48: the light goes out on the way to G minor -------------------------------------------------------------
    vn.mel(45, "C5+Eb5:3 | C5+Eb5:3 | A4+C5+D5:3 | _:3 |", dyn=(70, 58, 44, 16))
    vs.mel(45, "G4+Eb5:3 | F#4+Eb5:3 | F#4+D5:3 | _:3 |", dyn=(70, 58, 44, 16))
    vc.mel(45, "A3:3 | A3:1 C4 Eb4 | D4:3 | _:3 |", dyn=(72, 76, 52, 16))
    cl.mel(46, "r:1 A4:.5 C5 Eb5 F#5 | A5:3 | _:1.5 r |", dyn=(56, 58, 30))
    cb.mel(45, "A1:3 | D2:3 | D2:3 | _:2 r:1 |", dyn=(64, 60, 40))
    ti.roll(47, 0, 4, "D2", 40, 14)
    return s
