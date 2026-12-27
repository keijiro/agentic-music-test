"""III. Fugato - three voices in G minor on the minor form of the motif, with countersubject and a three-part stretto."""
from claude_music.score import Section

SUBJECT = "G4:.5 Bb4 Eb5:1 D5:.5 A4 Bb4:1 | A4:.25 Bb4 C5 A4 D5:.5 D4 G4:.25 A4 Bb4 G4 C5:.5 A4 |"
COUNTER = "F4:.5 A4 G4:.25 A4 Bb4 A4 C#5:.5 G4 F4:.25 E4 F4 D4 | C#4:.5 E4 F4 D4 Bb4 A4 Bb4 G4 |"     # against the answer (D minor)


def make():
    s = Section("fugue", title="III. Fugato", meter=4, bars=11, space="chamber", loud=-18, tempo=[(0, 84), (4, 88), (44, 88)],
                chart="Gm:2 D7b9:1 Gm:1 | D7b9:2 Gm:1 Am7b5:1 | Dm:1 Gm:1 A7b9:1 Dm:1 | A7b9:1 Dm:1 Dm:1 C7:1 | F:1 Bb:1 Cm:1 D7b9:1 |"
                      " Gm:1 Cm:1 D7b9:1 Gm:1 | D7b9:1 Gm:1 Gm:1 Cm7:1 | Bb:2 Eb:2 | Am7b5:2 D7b9:2 |"
                      " Gm:1 Cm:1 Gm:1 Gm:1 | F7:1 Bb:1 Eb:1 Am7b5:1 |")
    H = dict(human=(4, 0), gate=0.86, accent=0, rev=0.34)
    # register is the phrasing on a harpsichord: each voice gets its own instrument and place
    S = s.part("soprano", (0, 6), level=-1, pan=0.22, eq=[("hp", 200), ("hs", 7000, -2)], **H)
    A = s.part("alto", (0, 6), level=-1, pan=-0.22, eq=[("hp", 150), ("hs", 7000, -2)], **H)
    B = s.part("bass", (8, 6), level=-2, pan=0.0, eq=[("hp", 60)], **H)
    A.mix["lead"] = True

    A.mel(1, SUBJECT, vel=88)
    S.mel(3, SUBJECT, vel=88, tr=7)
    A.mel(3, COUNTER, vel=80)
    # codetta: the subject's own tail turned into a sequence
    S.mel(5, "F5:.25 G5 A5 F5 Bb5:.5 Bb4 Eb5:.25 F5 G5 Eb5 A5:.5 F#5 |", vel=84)
    A.mel(5, "A4:.5 F4 D4:.25 Eb4 F4 D4 G4:.5 Eb4 C4 D4 |", vel=80)
    B.mel(6, SUBJECT, vel=92, tr=-24)
    S.mel(6, COUNTER, vel=82, tr=5)
    A.mel(6, "D4:1 G4 A4:.5 D4 G4 D4 | C4:1 Bb3:.5 D4 C4 Bb3 G4 F4 |", vel=76)
    # episode: the head of the motif in imitation round the circle of fifths
    S.mel(8, "D5:.5 F5 Bb5:1 G5:.25 F5 Eb5 F5 G5 F5 Eb5 D5 | C5:.5 Eb5 A5:1 C5:.25 D5 Eb5 C5 F#5:.5 A5 |", vel=86)
    A.mel(8, "Bb4:.5 F4 D4:.25 Eb4 F4 D4 G4:.5 Bb4 Eb5:1 | C5:.25 Bb4 A4 Bb4 C5:.5 A4 F#4 A4 D5:1 |", vel=84)
    B.mel(8, "Bb2:.5 D3 F3 D3 Eb3 G2 Bb2 G2 | A2:.5 C3 Eb3 C3 D3 C3 Bb2 A2 |", vel=86)
    # stretto: G, B flat, A - three entries half a bar apart
    S.mel(10, SUBJECT, vel=96, tr=12)
    A.mel(10, "D5:1 C5:.5 G4 Bb4 D5 G5:1 | F5:.5 C5 D5 F5 Bb4 Eb5 Eb5 C5 |", vel=92)
    B.mel(10, "Bb2:.5 G2 C3 A2 Bb2 F#2 G2:1 | A2:.5 C3 F3:1 Eb3:.5 Bb2 C3:1 |", vel=96)

    # strings join voice by voice
    V = dict(human=(7, 4), gate=0.8, rev=0.4, expr=True)
    vc = s.part("cello", (0, 42), level=-7, pan=0.12, eq=[("hp", 60)], **V)
    bn = s.part("bassoon", (0, 70), level=-11, pan=-0.05, eq=[("hp", 60)], **V)
    vn = s.part("violin", (0, 40), level=-7, pan=0.4, vib=18, eq=[("hp", 190)], **V)
    va = s.part("viola", (0, 41), level=-8, pan=-0.4, vib=18, eq=[("hp", 130)], **V)
    ob = s.part("oboe", (0, 68), level=-10, pan=0.3, vib=15, eq=[("hp", 220)], **V)
    copy = lambda dst, src, a, z: [dst.add(n.t, n.d, n.p, n.v - 6, n.tag) for n in src.notes if (a - 1) * 4 <= n.t < (z - 1) * 4]
    copy(vc, B, 6, 12)
    copy(bn, B, 6, 12)
    copy(vn, S, 8, 12)
    copy(va, A, 8, 12)
    copy(ob, S, 10, 12)
    for p, a in ((vc, 6), (bn, 6), (vn, 8), (va, 8), (ob, 10)):
        p.dyns.append(((a - 1) * 4, 44, [70, 78, 104]))
    return s


VOICES = ["soprano", "alto", "bass"]
