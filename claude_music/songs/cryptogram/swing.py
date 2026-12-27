"""IV. Swing - the fugue's eighth becomes the walking quarter. Harpsichord hands over to a hard-bop quintet."""
import random

from claude_music import harmony as hm
from claude_music.score import Section, pitch

INTRO = "D7b9 Eb/D F/D Gm/D Ab/D D7alt D7alt D7alt"
HEAD = "Gm7:2 Cm7:2 Eb9 Am7b5 D7alt Gm7 C13 Fm9 Bb13 Ebmaj7 Cm9 Am7b5 D7alt Gm7:2 Cm7:2 Em7b5 Eb9:2 D7alt:2 Gm6"
SOLO = "Gm9 C13 Fm9 Bb13 Ebmaj7 Am7b5 D7alt Gm6"
TAG = "Gm9:1.5 Am7b5:1.5 Bb13:1.5 G7b9/B:1.5 C7alt:3 Dbmaj7:1.5 C7alt:1.5"


def make():
    s = Section("swing", title="IV. Swing", meter=4, bars=43, tempo=176, swing=0.635, space="club", loud=-15.5, wet=0.8,
                chart=" ".join([INTRO, HEAD, SOLO.replace("Gm9", "Gm7"), SOLO.replace("Gm9", "Gm7:2 Cm7:2"), TAG]))
    rng = random.Random(9)
    K = (128, 32)
    sax = s.part("tenor_sax", (0, 66), level=-1.5, pan=-0.12, rev=0.3, vib=46, expr=True, human=(9, 5), push=10, gate=0.97,
                 eq=[("hp", 110), ("pk", 1800, 2, 0.8)], comp=(-20, 2.2))
    tpt = s.part("muted_trumpet", (0, 59), level=-5, pan=0.22, rev=0.32, vib=22, expr=True, human=(8, 5), push=8, eq=[("hp", 220)])
    pno = s.part("piano_solo", (0, 1), level=-1, pan=0.18, rev=0.22, human=(7, 5), push=5, width=0.7, eq=[("hp", 120), ("hs", 4000, 2)])
    cmp_ = s.part("piano_comp", (0, 0), level=-6, pan=0.18, rev=0.22, human=(8, 6), strum=4, width=0.7,
                  eq=[("hp", 130), ("pk", 350, -2.5, 0.9), ("hs", 3000, 3)])
    bass = s.part("upright", (0, 32), level=-5.5, pan=-0.03, rev=0.1, human=(4, 5), push=-3, gate=0.93,
                  eq=[("hp", 38), ("pk", 90, 1.5, 0.8), ("pk", 900, 2, 1)], comp=(-20, 3))
    ride = s.part("ride", K, drum=True, level=-9.5, pan=0.3, rev=0.18, human=(4, 6), eq=[("hp", 350), ("pk", 501, -9, 7), ("pk", 2139, -7, 9)])
    hat = s.part("hihat", K, drum=True, level=-16, pan=-0.3, rev=0.15, human=(3, 4), eq=[("hp", 400)])
    sn = s.part("snare", K, drum=True, level=-11, pan=-0.05, rev=0.25, human=(6, 7), eq=[("hp", 120)])
    kick = s.part("kick_jazz", K, drum=True, level=-13, rev=0.12, human=(4, 4))
    crash = s.part("crash", K, drum=True, level=-15, pan=-0.35, rev=0.25)
    hs = s.part("harpsichord_s", (0, 6), level=-4, pan=0.25, rev=0.4, human=(4, 0), accent=0, gate=0.86, eq=[("hp", 180), ("hs", 7000, -2)])
    ha = s.part("harpsichord_a", (8, 6), level=-6, pan=-0.25, rev=0.4, human=(4, 0), accent=0, gate=0.86, eq=[("hp", 120), ("hs", 7000, -2)])
    vn = s.part("strings", (0, 48), level=-10, pan=0.1, rev=0.5, expr=True, eq=[("hp", 180)])
    sax.mix["lead"] = pno.mix["lead"] = True

    # ---- 1-8: harpsichord over the dominant pedal while the rhythm section walks in ----------------------------------------
    hs.mel(1, "F#4:1 A4 D5:2 | G4:1 Bb4 Eb5:2 | A4:1 C5 F5:2 | Bb4:1 D5 G5:2 | C5:1 Eb5 Ab5:2 | C6:.5 A5 F#5 Eb5 C5 A4 F#4 Eb4 | D4+F#4+C5+F5:1' r:3 |", vel=90)
    ha.mel(1, "A3:2 D4:.5 C4 Bb3 A3 | Bb3:2 Eb4:.5 D4 C4 Bb3 | C4:2 F4:.5 Eb4 D4 C4 | D4:2 G4:.5 F4 Eb4 D4 | Eb4:2 Ab4:.5 G4 F4 Eb4 |", vel=84)
    vn.mel(1, "F#4+A4:4 | G4+Bb4:4 | A4+C5:4 | Bb4+D5:4 | C5+Eb5:4 | F#5+C6:3 r:1 |", dyn=(40, 60, 84, 112))
    bass.mel(1, "D2:1 D2 D3 D2 | D2 D2 D3 D2 | D2 D3 D2 D2 | D2 D2 D3 D3 | D2 D2 D3 D2 | D2 Eb2 E2 F2 | F#2+C3:1^ r:3 |", dyn=(66, 96))

    # ---- walking and time -----------------------------------------------------------------------------------------------------
    chart = [c for c in s.chart if 32 <= c[0] < 160]
    for t, p in hm.walk(chart, lo=29, hi=52, seed=20, start=38):
        bass.add(t, 1, p, 88 + rng.random() * 8)
        if rng.random() < 0.09 and t % 4 != 3:           # skipped eighth
            bass.add(t + 0.5, 0.45, p, 58)
    fills = (24, 32, 40)
    for b in range(1, 41):
        if b in (7, 8):
            continue
        lvl = 0.55 + 0.45 * min(1, (b - 1) / 5)
        busy = b in fills
        for beat, v in ((0, 88), (1, 100), (1.5, 62), (2, 86), (3, 102), (3.5, 66)):
            if beat == 1.5 and rng.random() < 0.14:
                continue
            ride.add(ride.at(b, beat), 0.5, 51, v * lvl)
        for beat in (1, 3):
            hat.add(hat.at(b, beat), 0.5, 44, 84 * lvl)
        for beat in range(4):
            kick.add(kick.at(b, beat), 0.5, 36, 42 * lvl)
        if b > 4 and not busy:
            for beat in rng.sample([0.5, 1.5, 2.5, 3.5, 2.0], rng.choice([1, 1, 2])):
                sn.add(sn.at(b, beat), 0.4, 38, rng.choice([34, 40, 48, 66]))
            if rng.random() < 0.3:
                kick.add(kick.at(b, rng.choice([1.5, 2.5, 3.5])), 0.5, 36, 84)
    # the two-bar break
    crash.add(crash.at(7), 4, 49, 104)
    kick.add(kick.at(7), 1, 36, 112)
    sn.mel(7, "D2:1^ r:.5 D2:.5? D2:1/3 D2 D2 D2:.5! D2? | D2:1/3 D2! D2? D2 D2 D2! D2:.5? D2! r:.5 D2:.5! |", vel=84)
    for b, beat, p, v in ((7, 1, 50, 90), (7, 1.5, 47, 84), (8, 1, 47, 96), (8, 1.67, 45, 92), (8, 2.5, 43, 104)):
        sn.add(sn.at(b, beat), 0.5, p, v)
    for b, beat in ((7, 1), (7, 3), (8, 1), (8, 3)):
        hat.add(hat.at(b, beat), 0.5, 44, 92)
    kick.add(kick.at(8, 3), 1, 36, 104)
    for b in (9, 25, 33):
        crash.add(crash.at(b), 4, 57 if b == 33 else 49, 92)
        kick.add(kick.at(b), 0.5, 36, 96)
    for b in fills:
        sn.mel(b, "r:.5 D2:.5? D2:1/3 D2 D2! D2:.5? D2! D2:1/3 D2 D2! |", vel=74)

    # ---- comping ----------------------------------------------------------------------------------------------------------------
    pats = [[(0, .6), (1.5, .5)], [(0.5, .4), (2.5, .6)], [(1.5, 1.6)], [(0, 1.2), (2.5, .5)], [(1.5, .5), (3.5, .5)], [(0.5, 1.8)]]
    prev = None
    for t, d, sym in chart:
        prev = hm.voicing(sym, prev, centre=59, lo=48, hi=71)
        solo = 128 <= t
        for a, l in ([(0, .6)] if d < 4 else pats[2] if solo and rng.random() < .5 else rng.choice(pats)):
            for n in (prev[:3] if solo else prev):
                cmp_.add(t + a, l, n, 62 + rng.random() * 14)

    # ---- the head: motif in sequence down the circle, tenor and Harmon-muted trumpet in octaves, then in thirds ------------------------
    h1 = ("r:.5 G4:.5 Bb4:1' Eb5:1.5! D5:.5 | A4:1 Bb4:2.5 r:.5 | r:.5 C5:.5 Eb5:1' A5:1.5! G5:.5 | D5:1 Eb5:2.5> r:.5 |"
          " r:.5 Bb4:.5 D5:1' G5:1.5! F5:.5 | C5:1 D5:2.5 r:.5 | r:.5 Ab4:.5 C5:1' F5:1.5! Eb5:.5 | Bb4:1 C5:2.5> r:.5 |")
    h2 = ("r:.5 G4:.5 Bb4 D5 F5:1 G5:1 | Bb5:1.5! G5:.5 Eb5:1 C5:1 | r:.5 Eb5:.5 C5 A4 G4:1 C5:1 | Bb4:1.5! F#4:.5 r:1 D5:.5 F5:.5 |"
          " r:.5 G4:.5 Bb4:1' Eb5:1.5! D5:.5 | A4:1 Bb4:1 G4:1.5 r:.5 | F4:1 G4:.5 F4:.5 F#4:.5 C5:1 A4:.5 | Bb4:.5 G4:1.5' r:2 |")
    h2s = ("r:.5 Eb4:.5 G4 Bb4 D5:1 Eb5:1 | G5:1.5! Eb5:.5 C5:1 G4:1 | r:.5 C5:.5 A4 G4 Eb4:1 A4:1 | F#4:1.5! C4:.5 r:1 Bb4:.5 C5:.5 |"
           " r:.5 D4:.5 G4:1' Bb4:1.5! A4:.5 | G4:1 G4:1 E4:1.5 r:.5 | Db4:1 Eb4:.5 Db4:.5 C4:.5 F#4:1 F#4:.5 | G4:.5 E4:1.5' r:2 |")
    tpt.mel(9, h1, dyn=(82, 96, 88, 100))
    sax.mel(9, h1, dyn=(84, 98, 90, 102), tr=-12)
    tpt.mel(17, h2, dyn=(92, 106, 90, 88))
    sax.mel(17, h2s, dyn=(92, 106, 90, 88), tr=-12)

    # ---- choruses --------------------------------------------------------------------------------------------------------------------
    sax.mel(24, "r:2.5 D4:.5 F4< G4 |", vel=92)
    sax.mel(25, "Bb4:1.5< A4:.5 G4 F4 D4 F4 | G4:.5 E4 C4 D4 E4 G4 Bb4 A4 | Ab4:.5 C5 Eb5:1! C5:.5 Ab4? F4 G4? | D4:.5 F4 Ab4 C5 Bb4 Ab4? F4 E4 |"
                " Eb4:1 r:.5 G4:.5 Bb4 D5< C5 Bb4? | A4:.5 C5 Eb5! D5 C5 A4? G4 Eb4 | F#4:.5 Bb4 C5 Eb5! D5 C5? Ab4 F#4 | G4:1.5< E4:.5 D4:1> r:1 |",
            dyn=(88, 98, 104, 92, 98, 106, 104, 86))
    pno.mel(33, "r:1 G5:.5 Bb5 Eb6:1! D6:.5 A5 | Bb5:.5 A5? G5 E5 D5 C5? Bb4 A4 | Ab4:.5 C5 Eb5 G5 F5:1! r:.5 F5:.5 | Ab5:.5! F5 D5? B4 C5 D5 F5 G5 |"
                " Bb5:1/3 C6 Bb5 G5:.5 F5? Eb5 D5? Bb4:1 | r:.5 C5:.5 Eb5 G5 A5 C6 Eb6! D6 | C6:.5 Bb5? Ab5 F#5 F5 Eb5? C5 Bb4 |"
                " Bb4+D5:.5! G4:.5? D5+G5:1' E5+Bb5:1! r:1 |", dyn=(84, 98, 92, 88, 94, 104, 96, 100))

    # ---- tag: eight dotted quarters = the next section's eight quarters -------------------------------------------------------------------
    hits = [160 + 1.5 * k for k in range(8)]
    tops = "Bb4 C5 D5 D5 Eb5 E5 F5 E5".split()
    mids = "F4 G4 Ab4 Ab4 Bb4 Bb4 C5 Bb4".split()
    lows = "G2 A2 Bb2 B2 C3 C3 Db3 C3".split()
    prev = None
    for k, t in enumerate(hits):
        v = 90 + 3.5 * k
        prev = hm.voicing(s.chord_at(t), prev, centre=62, lo=50, hi=76)
        tpt.add(t, 0.9, pitch(tops[k]) + 12 * (k > 3), v, "^=")
        sax.add(t, 0.9, pitch(mids[k]), v, "^=")
        bass.add(t, 1.0, pitch(lows[k]) - 12 * (k > 3), v, "=")
        kick.add(t, 0.5, 36, v + 8, "=")
        sn.add(t, 0.5, 38, v - 4, "=")
        for n in prev:
            cmp_.add(t, 0.8, n, v, "^=")
        if k in (0, 4):
            crash.add(t, 2, 49, 90 + 4 * k, "=")
    for i in range(32):          # sixteenths of the coming tempo creep in on the hi-hat
        hat.add(160 + i * 0.375, 0.2, 42, 34 + i * 2 + (18 if i % 4 == 2 else 0), "=")
    return s
