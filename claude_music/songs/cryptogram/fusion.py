"""V. City Lights - Japanese fusion / city pop in A flat. Royal-road changes, slap bass, wind-synth lead."""
from claude_music import harmony as hm
from claude_music.mix import tape_stop
from claude_music.render import PRE
from claude_music.score import Section, pitch

BPM = 176 * 2 / 3
CHART = ("Dbmaj9 C7alt | Dbmaj9 C7alt Fm7 Ebm9:2 Ab13:2 | Dbmaj9 C7alt Fm7 Bb9 |"
         " Dbmaj9 Eb9 Cm7 Fm9 | Bbm7 Eb7sus:1.5 Eb9:2.5 Abmaj9 F#m7b5:2 B7alt:2 | B7alt B7alt")
# slap patterns: (sixteenth, length, interval above the root, velocity)
SLAP = [[(0, 3, 0, 108), (3, 1, 12, 112), (6, 1, 0, 88), (7, 1, 0, 70), (10, 1, 12, 114), (11, 2, 7, 86), (13, 1, 10, 84)],
        [(0, 2, 0, 108), (2, 1, 0, 60), (3, 1, 12, 110), (6, 2, 7, 92), (8, 1, 12, 104), (10, 2, 0, 96), (12, 1, 12, 112)]]


def make():
    s = Section("fusion", title="V. City Lights", meter=4, bars=20, tempo=BPM, space="plate", loud=-13.8, wet=0.75, chart=CHART)
    K = (128, 16)
    lead = s.part("wind_synth", (0, 81), level=0, pan=0.0, rev=0.26, vib=34, expr=True, legato=True, human=(6, 3), push=6, chorus=0.35,
                  delay=(0.75, 0.35, 0.22), eq=[("hp", 220), ("lp", 7500), ("pk", 1500, 1.5, 0.8)], comp=(-18, 2))
    body = s.part("wind_synth_body", (0, 80), level=-6, pan=0.0, rev=0.2, vib=34, expr=True, legato=True, human=(6, 3), push=6, eq=[("hp", 220), ("lp", 6000)])
    gtr2 = s.part("lead_guitar", (0, 29), level=-6, pan=-0.3, rev=0.28, vib=30, legato=True, eq=[("hp", 200), ("lp", 6500)], comp=(-18, 2.5))
    bass = s.part("slap_bass", (0, 36), level=-3.5, rev=0.04, human=(3, 4), gate=0.85, eq=[("hp", 36), ("pk", 80, 2, 0.8), ("pk", 2600, 2.5, 0.9)],
                  comp=(-18, 3.5, 0.004, 0.09), drive=3)
    ep = s.part("fm_ep", (8, 5), level=-6, pan=-0.12, rev=0.25, human=(5, 5), strum=2, width=1.2, eq=[("hp", 160), ("hs", 5000, 2)])
    fg = s.part("funk_guitar", (8, 28), level=-9, pan=0.55, rev=0.15, human=(4, 7), strum=3, gate=0.7, eq=[("hp", 300), ("pk", 2500, 2, 0.8)])
    pad = s.part("synth_strings", (0, 50), level=-10, rev=0.4, expr=True, legato=True, width=1.4, eq=[("hp", 250)])
    vn = s.part("strings_hi", (0, 48), level=-7, pan=-0.2, rev=0.35, expr=True, gate=0.95, eq=[("hp", 300), ("hs", 6000, 2)])
    br = s.part("brass", (8, 61), level=-5.5, pan=0.12, rev=0.28, expr=True, human=(4, 4), eq=[("hp", 180), ("pk", 3000, 1.5, 0.8)])
    kick = s.part("kick", K, drum=True, level=-7, rev=0.03, human=(2, 3), eq=[("pk", 60, 2, 0.9), ("pk", 350, -4, 1), ("pk", 3500, 3, 0.9)], comp=(-14, 3))
    sn = s.part("snare", K, drum=True, level=-6, rev=0.3, human=(3, 5), eq=[("hp", 110), ("pk", 208, -3, 4), ("hs", 5000, 3)], comp=(-14, 3))
    hat = s.part("hats", K, drum=True, level=-14, pan=-0.28, rev=0.06, human=(3, 6), eq=[("hp", 500)])
    cr = s.part("cymbals", K, drum=True, level=-14, pan=0.25, rev=0.2, eq=[("hp", 350)])
    tom = s.part("toms", K, drum=True, level=-9, pan=0.1, rev=0.25, human=(3, 5))
    tb = s.part("tambourine", (12, 119), level=-19, pan=0.45, rev=0.2, human=(4, 8), eq=[("hp", 800)])
    lead.mix["lead"] = tb.mix["ignore"] = True

    # ---- rhythm section -------------------------------------------------------------------------------------------------------
    chart = s.chart
    for b in range(1, 19):
        t = (b - 1) * 4
        cs = [c for c in chart if t <= c[0] < t + 4]
        fill = b in (2, 10, 18)
        for i, l, iv, v in SLAP[b % 2]:
            at = t + i / 4
            r, q, bp = hm.parse(s.chord_at(at))
            low = 28 + (r - 28) % 12
            tone = {7: 7 if 7 in hm.Q[q][0] or "sus" in q or q == "13" else 6 if q == "m7b5" else 8, 10: 10 if 10 in hm.Q[q][0] else 11}.get(iv, iv)
            bass.add(at, l / 4, low + tone, v)
        nxt = hm.parse(s.chord_at(min(t + 4, 76)))[0]           # chromatic step into the next bar
        low = 28 + (nxt - 28) % 12
        bass.add(t + 3.5, 0.24, low - 2 if low > 30 else low + 2, 88)
        bass.add(t + 3.75, 0.24, low - 1 if low > 29 else low + 1, 100)
        kick.grid(b, "X.....x...X....." if b % 2 else "X..x..x...X..x..", 36, 104)
        sn.grid(b, "....X..g.g..X..g" if not fill else "....X..g.g..X.xX", 38, 102)
        sn.grid(b, "....x.......x...", 39, 62)
        hat.grid(b, "xoXoxoXoxoXoxoXo" if b > 2 else "xoXoxoXoxoXoxoXx", 42, 78)
        if b % 2 == 0:
            hat.add(t + 3.5, 0.5, 46, 84)
        if b > 10:
            tb.grid(b, "oXoXoXoXoXoXoXoX".replace("o", "o"), 60, 74)
    for b in (1, 3, 11, 15):
        cr.add(cr.at(b), 2, 49 if b != 15 else 57, 108)
    tom.mel(2, "r:2.5 D3:.25 D3 B2 B2 G2 G2 |", vel=104)
    tom.mel(10, "r:2 D3:.25 D3 B2:.5 B2:.25 G2 G2:.5 |", vel=108)
    tom.mel(14, "r:3 D3:.25 B2 B2 G2 |", vel=100)

    prev = prev2 = None
    for t, d, sym in chart:
        if t >= 72:
            break
        prev = hm.voicing(sym, prev, centre=62, lo=52, hi=76)
        prev2 = hm.voicing(sym, prev2, centre=71, lo=62, hi=84)
        ks = [(0, 3), (6, 2), (11, 3)] if (t // 4) % 2 == 0 else [(0, 2), (3, 2), (10, 4)]
        for i, l in ks:
            if i / 4 < d:
                for n in prev:
                    ep.add(t + i / 4, min(l / 4, d - i / 4), n, 84 if i else 92)
        for i, c in enumerate("..x..xx...x.xx.." if (t // 4) % 2 else "x.x..xx...x..x.x"):
            if c == "x" and i / 4 < d:
                for n in prev2[-3:]:
                    fg.add(t + i / 4, 0.2, n, 92 if i % 4 == 2 else 74)
        if t >= 8:
            for n in prev:
                pad.add(t, d, n + 12 * (n < 58), 78)
    pad.dyns.append((0, 72, [60, 74, 70, 96, 104, 98]))

    # ---- melody -----------------------------------------------------------------------------------------------------------------------
    verse = ("Ab4:.5 C5:.5 F5:1.25< Eb5:.25 Bb4:.5 C5:1 | _:1 r:.5 E5:.25 G5 Ab5:.5 G5:.25 E5:.75 C5:.5 |"
             " C5:.5 Eb5:.5 Ab5:1.25< G5:.25 D5:.5 Eb5:1 | _:1 r:.5 Eb5:.25 F5 Gb5:.5 F5 Db5 C5 |"
             " Ab4:.25 C5 F5:1< Eb5:.25 F5 Eb5 Bb4:.75 C5:1 | r:.5 C5:.25 E5 G5:.5 Bb5 Ab5 G5:.25 F5 E5:.5 G5 |"
             " Ab5:1.5< G5:.5 F5 Eb5 C5:1 | D5:1 F5:.5 G5 Ab5:.75 Bb5:.25 C6:1 |")
    chorus = ("F5:.5 Ab5 C6:1.5< Bb5:.5 Ab5:1 | Bb5:1.5< G5:.5 Eb5:1 F5:1 | G5:1.5 Bb5:.5 G5 F5 Eb5:1 | C5:2 r:.5 Ab4:.5 C5 Eb5 |"
              " F5:1.5< Eb5:.5 Db5 C5 Db5 F5 | Ab5:1.5 G5:.5 F5:1 Bb5:1 | C6:3< Bb5:.5 G5 | C6:1 A5:.5 E5 D#5 G5 A5 B5 |")
    kime = "E5:.25 G5 C6 B5 F#5 G5 D#5 F#5 B5 A5 E5 F#5 C5 E5 A5 G5 |"
    for p in (lead, body):
        p.mel(3, verse, dyn=(86, 92, 88, 96, 90, 96, 98, 108))
        p.mel(11, chorus, dyn=(108, 110, 106, 100, 108, 112, 114, 110))
        p.mel(19, kime, vel=112)
    # guitar takes the lower third in the chorus
    gtr2.mel(11, "Db5:.5 F5 Ab5:1.5 Gb5:.5 F5:1 | G5:1.5 Eb5:.5 Bb4:1 Db5:1 | Eb5:1.5 G5:.5 Eb5 D5 C5:1 | Ab4:2 r:2 |"
                 " Db5:1.5 C5:.5 Bb4 Ab4 Bb4 Db5 | F5:1.5 Eb5:.5 Db5:1 F5:1 | G5:3 G5:.5 Eb5 | A5:1 E5:.5 C5 A4 D#5 F#5 G5 |".replace("Gb5", "G5"), vel=92)
    gtr2.mel(19, kime, vel=104, tr=-12)

    # ---- answers ------------------------------------------------------------------------------------------------------------------------
    br.mel(4, "r:2.75 Bb4+E5+Ab5:.25' r:.5 Bb4+E5+Ab5:.5^ |", vel=100)
    br.mel(6, "Db5+F5+Gb5:.5^ r:.25 Db5+F5+Gb5:.25' r:3 |", vel=96)
    br.mel(8, "Bb4+E5+Ab5:.5^ r:3.5 |", vel=98)
    br.mel(9, "r:2.5 Ab4+C5+Eb5:.5' Ab4+C5+G5:1 | Ab4+D5+F5:.25' r:.5 Ab4+D5+F5:.25' r:1 C5+D5+G5:.25' r:.5 C5+D5+Ab5:.25' C5+D5+G5:.5 D5+F5+Bb5:.5 |", dyn=(92, 112))
    br.mel(11, "Ab4+C5+F5:.75^ Ab4+C5+F5:.25' r:3 | r:1.5 G4+Db5+F5:.5' r:.5 G4+Db5+F5:.25' G4+Db5+G5:.75 r:.5 | G4+Bb4+Eb5:.75^ G4+Bb4+Eb5:.25' r:3 | r:2 Ab4+C5+G5:.25' r:.25 Ab4+C5+G5:.5^ G4+C5+Eb5:.5' r:.5 |"
               " Ab4+Db5+F5:.75^ Ab4+Db5+F5:.25' r:3 | r:1.5 Ab4+Db5+F5:.5' r:.5 Ab4+Db5+F5:.25' Bb4+Db5+G5:.75 r:.5 | G4+C5+Eb5:3 Bb4+Eb5+G5:1 | A4+C5+E5:1.5 r:.5 A4+D#5+G5:.5^ r:.25 A4+D#5+G5:.25' A4+D5+G5:1 |",
           dyn=(108, 112, 104, 108, 116))
    br.mel(19, kime, vel=108, tr=-12)
    vn.mel(10, "r:2 F4:.25 G4 Ab4 Bb4 C5 D5 Eb5 F5 |", dyn=(70, 104))
    vn.mel(11, "C5+C6:3 Ab5:.5 Bb5 | Eb5+Eb6:3 r:1 | Bb4+Bb5:2 G4+G5:2 | C5+C6:2 Eb5:.25 F5 G5 Ab5 Bb5 C6 D6 Eb6 | F5+F6:4 | Eb5+Eb6:2 Eb5:.25 F5 G5 Ab5 Bb5 C6 Db6 D6 | Eb5+Eb6:4 | E5+E6:2 G5+G6:2 |",
           dyn=(92, 98, 90, 104, 100, 112, 110, 108))

    # ---- kime: everyone in unison, then three quarter-note triplets that turn out to be the next tempo -----------------------------------------
    bass.mel(19, kime, vel=108, tr=-24)
    ep.mel(19, kime, vel=104)
    kick.grid(19, "X..x..X..x..X..x", 36, 108)
    sn.grid(19, "..x..x..x..x..xX", 38, 96)
    hat.grid(19, "xxxxxxxxxxxxxxxx", 42, 84)
    third = 2 / 3
    for k in range(4):
        t, d = 76 + k * third, 0.5 if k < 3 else 2.0
        for p, ch, v in ((br, "A4 D#5 G5 D6", 114), (ep, "B3 D#4 A4 D5", 110), (gtr2, "B3 B4", 106), (vn, "D#5 G5 D6", 110), (bass, "B1", 112), (lead, "D6", 110), (body, "D6", 108)):
            for n in ch.split():
                p.add(t, d, pitch(n), v)
        kick.add(t, 0.5, 36, 118)
        sn.add(t, 0.5, 38, 110)
        cr.add(t, 1.0, 49 if k % 2 == 0 else 57, 100)
    stop = PRE + s.time(78.05)
    for p in s.parts:
        p.mix["fx"].append(lambda x: tape_stop(x, stop, 0.9))
    return s
