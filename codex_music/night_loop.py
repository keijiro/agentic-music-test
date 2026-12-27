"""Night Loop. Run with python -m codex_music.night_loop to export the score."""
from pathlib import Path

from .midi import Score, pitch

s = Score('Night Loop')
note, chord, line, setup = s.note, s.chord, s.line, s.setup
# Bass, second bass note and compact upper structure, bottom to top.
changes = {
    'd':  'D2 A2 F3 A3 C4 E4',     'D': 'D2 A2 F#3 A3 B3 E4',
    'D7': 'D2 A2 F#3 C4 Eb4 A4',   'd6':'D2 A2 F3 A3 B3 E4',
    'G':  'G2 D2 F3 B3 E4 A4',     'g': 'G2 D2 F3 A3 Bb3 D4',
    'C':  'C2 G2 E3 B3 D4 G4',     'C7':'C2 G2 E3 Bb3 D4 A4',
    'F':  'F2 C3 E3 A3 C4 G4',     'B': 'Bb1 F2 F3 A3 C4 D4',
    'E':  'E2 Bb2 G3 Bb3 D4 F4',   'A': 'A1 E2 G3 Bb3 C#4 E4',
    'As': 'A1 E2 G3 B3 D4 E4',     'Ab':'Ab2 Eb2 Gb3 C4 Eb4 Bb4',
    'a':  'A1 E2 G3 B3 C4 E4',     'Eb':'Eb2 Bb2 G3 Bb3 D4 A4',
    'f':  'F2 C3 Eb3 Ab3 C4 G4',   'Bb':'Bb1 F2 Ab3 C4 D4 G4',
    'Gm6':'G2 D2 E3 G3 Bb3 D4',    'b': 'B1 F#2 F#3 A3 C#4 D4',
    'e':  'E2 B2 G3 B3 D4 F#4',    'A7':'A1 E2 G3 B3 C#4 F#4',
    'dc': 'C2 G2 F3 A3 D4 E4',     'db':'B1 F2 F3 A3 D4 E4',
    'Af': 'A1 E2 G3 Bb3 C#4 F4',   'ds':'D2 A2 G3 A3 C4 E4',
}
H = {k: list(map(pitch,v.split())) for k,v in changes.items()}


def drum(t, key, v, duration=.17):
    note(9,t,key,duration,v,.004)


def phrase(ch, t, bars, vel, **kw):
    for i, bar in enumerate(bars):
        assert line(ch, t+4*i, bar, vel, **kw) == 4, bar


def prelude(t, home=False):
    s.section(t, '06  First light' if home else '01  Platform', 84 if home else 78, (6,8))
    setup(t,0,0,120,62,53)
    setup(t,1,46,86,35,56)
    setup(t,2,49,86,76,50)
    setup(t,3,8,87,83,60)
    setup(t,4,42,91,52,41)
    if not home:
        harmony = 'd B g A d dc db Af'
        melody = ['A4 D5:2 E5 F5:2','E5 C5:2 A4:2 -','G4 Bb4:2 D5 A5:2','G5:2 E5 C#5:2 -',
                  'A4 D5:2 E5 F5:2','E5 C5:2 A4 G4 E4','F4:2 A4 D5:2 F5','E5:3 C#5:2 -']
    else:
        harmony = 'D b e A7 D G Gm6 D'
        melody = ['A4 D5:2 E5 F#5:2','E5 C#5:2 A4:2 -','G4 B4:2 D5 F#5:2','E5:2 C#5 A4:3',
                  'D5:2 E5 F#5:2 A5','B5 A5:2 E5:2 D5','Bb4:2 A4 G4:2 E4','D4:6']
    for i, k in enumerate(harmony.split()):
        a = t+3*i
        r, f, *h = H[k]
        if home and i == 7:
            s.tempo(a,56)
            chord(0,a,[38,45,54,62,64,69,73],6,62,.049)
            chord(2,a,[57,62,66,76],5.0,51,.02)
            for j in range(81):
                s.cc(2,a+.86+j*.05,11,127*(1-(j/80)**1.5))
            line(3,a+1,'A5 D6:5',54)
            return
        if i == 4:
            s.tempo(a,78 if home else 82)
        if i >= 6:
            s.tempo(a,([70,60] if home else [86,90])[i-6])
        strength = [76,68,73,69,80,73,70,66][i] + (6 if home else 7)
        line(0,a,melody[i],strength,gate=.98)
        note(0,a,r+12,2.82,strength-14)
        for j,p in enumerate([f+12, h[1], h[3], h[2], h[1]]):
            note(0,a+.5*j+.51,p,1.05,strength-26+(6 if j==2 else 0))
        if i >= 2 or home:
            chord(2,a,[h[0],h[2],h[3]],3.04,48+(i%4)*4)
        if i >= 4:
            note(4,a,r+12,2.8,61)
            chord(1,a+1.49,[h[1]+12,h[2]+12,h[3]+12],1.38,50,.075)
        if i in (1,3,5):
            line(3,a+1.5,['- F5 A5','- E5 C#5','- G5 E5'][i//2],53)
    setup(t+21,9,40,102,64,18)
    for j in range(4):
        drum(t+22+j*.5, 37 if j%2==0 else 69, 47+j*8)


def bossa(t):
    s.section(t,'02  Sea breeze',120)
    setup(t,1,24,105,41,28)
    setup(t,2,32,111,64,12)
    setup(t,3,73,98,70,43)
    setup(t,4,11,103,82,40)
    setup(t,5,4,89,72,32,16)
    keys = 'd G C F B E As A d D7 g C7 F B E A'.split()
    for i,k in enumerate(keys):
        a=t+4*i
        r,f,*h=H[k]
        cut = i in (7,15)
        for pos,p,d,v in [(0,r,1.31,95),(1.5,r,.34,72),(2,f,1.32,86),(3.5,f,.33,68)]:
            if not cut or pos<2:
                note(2,a+pos,p,d,v)
                note(1,a+pos,p+12,.65,v-21)
                drum(a+pos,36,v-20)
        rhythm = [0,1.5,2.5,3.5] if i%2==0 else [1,2,3.5]
        for pos in rhythm:
            if not cut or pos<2:
                chord(1,a+pos+.018,h,.39 if pos%1 else .65,73 if pos==1.5 else 66)
                if i>=4 and pos in (1,2.5):
                    chord(5,a+pos,h[1:],1.16,54)
        for j in range(8 if not cut else 4):
            drum(a+j*.5,69,[44,33,49,36][j%4])
            if i>=4:
                drum(a+j*.5,42,40 if j%2 else 56)
        for pos in ([0,1.5,3] if i%2==0 else [1,2]):
            drum(a+pos,37,77)
        if cut:
            for j,key in enumerate([64,63,62,64,63]):
                drum(a+2+[0,.5,.75,1,1.5][j],key,72+j*5)
    phrase(3,t,[
        '- A4 D5:2 E5 F5:2 E5','- B4:2 A4:2 G4 E4 D4','E4 G4:2 B4 D5:2 - G5','E5:3 C5 A4:3 -',
        '- F4 Bb4:2 C5 D5:2 A4','G4:2 Bb4 D5 F5:2 E5 D5','E5:2 B4:2 - A4 D5:2','C#5:3 -:5'],83)
    phrase(4,t+32,[
        'A4. - D5 E5 F5 A5:2 C6','Bb5 A5 F#5 D5:2 Eb5. - A4','Bb4 D5 F5:2 A5. G5:2 -',
        'D5 Bb4 G4 E4:2 - C5 E5','A5:2 G5 E5 C5. -:2 C5','F5 E5:2 D5:2 C5 Bb4 A4',
        'G4 Bb4 D5 F5:2 E5 D5 Bb4','C#5:2 A4. -:5'],93)
    phrase(3,t+48,['-:2 C5:2 - A4:3','-:2 A4:2 - F4:3','-:4 Bb4:2 G4:2','E4:3 -:5'],66)
    line(2,t+62,'A2. - E2 G2 G#2 A2 C3 C#3',88,.25)


def funk(t):
    s.section(t,'03  Turnstiles',112)
    setup(t,1,7,88,40,16)
    setup(t,2,33,104,64,8)
    setup(t,3,65,108,68,38)
    setup(t,4,61,87,53,27)
    setup(t,5,4,101,85,30,12)
    setup(t,6,28,80,90,18)
    setup(t,9,0,112,64,17)
    keys='d6 G d6 G d6 G B A g C7 F D7 g Gm6 E A'.split()
    for i,k in enumerate(keys):
        a=t+i*4
        r,f,*h=H[k]
        root=H[keys[(i+1)%16]][0]
        def grid(j):
            return a + j*.25 + (j%2)*.027
        stop=10 if i==15 else 12 if i==7 else 16
        kicks=([0,3,6,10,11],[0,2,7,10,14],[0,6,9,11,15],[0,3,7,10])[i%4]
        for j in range(stop):
            if j in kicks:
                drum(grid(j),36,113 if j==0 else 99)
            if j in (4,12):
                drum(grid(j)+.022,38,107)
            if j in (3,9,13) and j not in kicks:
                drum(grid(j),38,41)
            if j%2==0 or j in (3,7,15):
                op = j==14 and i%4 in (1,3)
                drum(grid(j),46 if op else 42,[79,44,64,48][j%4],.36 if op else .1)
        if i in (0,8,12):
            drum(a,49,88,1.8)
        if i in (3,7,11,15):
            for j,p in enumerate([38,38,50,45] if i!=15 else [38,47,45,41]):
                drum(grid(12+j),p,73+8*j)
        bass = [(0,r,2.5),(3,r+12,.76),(5,f,.76),(6,r,2.6),(10,r+10,.8),(11,r+12,2.2),(14,root-2,.7),(15,root-1,.8)]
        if i%2:
            bass = [(0,r,1.3),(2,r,2.2),(6,f,.7),(7,r+12,2.6),(10,r,1.7),(13,f,.7),(14,root+1,1.5)]
        if i>=8:
            bass = [(0,r,3.2),(5,f,.7),(6,r+12,2.3),(9,f,1.5),(11,r,2.1),(14,root-1,1.5)]
        for j,p,d in bass:
            if j<stop:
                note(2,grid(j),p if p>=28 else p+12,d/4,105 if j in kicks else 86)
        for j in ([2,5,7,10,13] if i%2 else [0,3,6,9,14]):
            if j<stop:
                chord(1,grid(j),h[1:] if j%2 else h[:3],.16 if j%2 else .29,74,.005)
        for j in [2,3,7,11,14]:
            if j<stop:
                chord(6,grid(j),[h[-2]+12,h[-1]+12],.106,64 if j%2 else 80)
        if i>=6:
            chord(5,a,h,1.38,73)
            if stop==16:
                chord(5,grid(7),h,1.06,63)
        if i%2 or i in (6,14):
            for j in ([0,6,8] if stop<16 else [6,11,14] if i%4==1 else [0,3,10,14]):
                chord(4,grid(j),[h[0],h[2],h[3]],.34 if j==6 else .19,87,.004)
    phrase(3,t,[
        '- A4 D5. - E5 F5:2 E5','B4:2 A4. -:5','- A4 D5:2 F5. E5 C5 A4','B4:2 D5. -:5',
        '- D5. - A4 C5 D5 F5 A5','G5:2 E5:2 D5. -:3','F5:2 D5 C5 A4:2 F4. -','E4:2 - C#5. E5. -:3'],88,swing=.035)
    phrase(3,t+32,[
        'D5:3 Bb4 D5 F5:2 A5','G5:2 E5. - D5:2 Bb4 G4','A4:2 C5:2 E5:2 - A4','C5:2 Eb5. - F#5:2 A5. -',
        'Bb5:2 A5 G5:2 F5 D5. -','E5:2 D5 Bb4 G4:2 -:2','G4. - Bb4 D5. - F5 E5 D5','C#5:2 - A4. C#5. -:3'],85,swing=.03)
    for a in [t+32,t+48]:
        for j,v in enumerate([0,12,29,36,0]):
            s.cc(3,a+.46+j*.071,1,v)


def swing(t):
    # Three triplet subdivisions of the previous half-note become the new pulse.
    s.section(t,'04  Blue hour',168)
    setup(t,0,0,106,47,37)
    setup(t,1,59,106,71,43)
    setup(t,2,32,115,64,15)
    setup(t,3,66,89,50,33)
    setup(t,9,32,100,68,24)
    keys='d G g C7 F Bb E A d D7 g C7 F B E A'.split()
    walk=['D2 F2 A2 Ab2','G2 B2 D3 Db3','G2 A2 Bb2 B2','C3 Bb2 G2 Gb2',
          'F2 A2 C3 B2','Bb2 Ab2 F2 Eb2','E2 G2 Bb2 B2','A2 G2 F2 E2',
          'D2 E2 F2 A2','D3 C3 A2 F#2','G2 Bb2 D3 Db3','C3 Bb2 A2 G2',
          'F2 G2 A2 B2','Bb2 A2 F2 Eb2','E2 G2 Bb2 B2','A2 E2 A1 C#2']
    for i,k in enumerate(keys):
        a=t+4*i
        _,_,*h=H[k]
        line(2,a,walk[i],94,1,.945)
        for j in range(4):
            if i==15 and j>0: break
            drum(a+j,51,80 if j%2 else 72,.82)
            if j%2:
                drum(a+j,44,83)
                drum(a+j+2/3,51,59,.32)
            if j in (0,2):
                drum(a+j,36,53)
        if i in (0,8): drum(a,49,80,1.4)
        for j in ([2/3,2,3+2/3],[1,2+2/3],[1+2/3,3],[0,2+2/3])[i%4]:
            if i!=15:
                drum(a+j,38,58 if j<2 else 68)
        for pos,d in [[(0,1.2),(1+2/3,.33)],[(2/3,.48),(2,1.25)],[(1,.5),(2+2/3,.81)],[(0,.4),(1+2/3,1.6)]][i%4]:
            if i<15 or pos==0:
                chord(0,a+pos,h,d,83 if i<8 else 72,.012)
        if i in (7,15):
            for j,p in enumerate([38,38,47,45,38,41]):
                drum(a+2+j/3,p,65+j*7)
    phrase(1,t,[
        'A4. - D5:2 E5 F5:2 D5','B4 D5. - E5:2 -:3','Bb4 D5 F5 A5:2 G5 F5 D5',
        'E5:2 C5. -:5','A4 C5 E5 G5 A5:2 G5 E5','D5:3 C5 Ab4:2 - F4',
        'G4 Bb4 D5 F5 E5 D5 Bb4 G4','C#5:3 -:5'],87,swing=1/6)
    for i,lick in [(1,'G3 A3 B3 D4'),(3,'Bb3 A3 G3 E3'),(7,'E4 C#4 Bb3 A3')]:
        line(3,t+i*4+2,lick,78,swing=1/6)
    phrase(0,t+32,[
        '- A4 D5 E5 F5 A5 C6:2','- C6 A5 F#5 Eb5 D5 C5 A4',
        'Bb4 D5 F5 A5 G5:2 - D5','E5 G5 Bb5 D6 C6 Bb5 G5 E5',
        'A5:2 G5 E5 C5 A4 G4 E4','F4 A4 C5 D5 F5:2 - A5',
        'G5 F5 E5 D5 Bb4 G4 E4 D4','C#4. -:7'],96,swing=1/6)
    for i in (8,10,12,14,15):
        a=t+i*4
        for pos in ([0] if i==15 else [1+2/3,3]):
            note(1,a+pos,H[keys[i]][-1]+12,.39,74)
            note(3,a+pos,H[keys[i]][-2],.39,79)


def breaks(t):
    s.section(t,'05  Tunnel lights',168)
    setup(t,0,0,101,60,49)
    setup(t,1,5,95,39,30,16)
    setup(t,2,38,106,64,3)
    setup(t,3,80,109,62,45,13)
    setup(t,4,48,79,72,47)
    setup(t,5,89,94,64,35,12)
    setup(t,6,98,86,94,39)
    setup(t,7,80,79,94,53)
    setup(t,9,26,106,64,12)
    keys='d dc db B d B F C g B As A d dc B A d B F C g B As Af'.split()
    for i,k in enumerate(keys):
        a=t+4*i
        r,f,*h=H[k]
        full=4<=i<12 or i>=16
        end=8 if i==23 else 12 if i in (3,11,15) else 16
        if i in (0,4,12,16,20): drum(a,49,87,2)
        if full:
            for j in range(end):
                b=a+j*.25
                if j in [(0,10),(0,7,10),(0,6,10,15),(0,3,10,11)][i%4]:
                    drum(b,36,116 if j%2==0 else 93,.31)
                if j in (4,12):
                    drum(b+.012,38,114,.31)
                    drum(b+.024,39,81)
                elif j in (7,9,13,15) and (j+i)%3:
                    drum(b,38,57 if j==7 else 46)
                if j%2==0 or j in (3,7,13):
                    drum(b,46 if j==6 else 42,[85,49,71,54][j%4],.23)
                if i>=16 and j%4==2:
                    drum(b,51,69,.5)
            for j,p,d in [(0,r,1.38),(1.5,r+12,.33),(2.5,r,1.33)]:
                if j*4<end: note(2,a+j,p,d,106)
            for j in (0,1.5,2.75):
                if j*4<end: chord(1,a+j,h,.77,80)
        else:
            drum(a,36,98)
            drum(a+2,38,87)
            note(2,a,r,3.33,87)
            for j in range(8):
                drum(a+j*.5,42,38+7*(i%4)+j%2*9)
            chord(1,a+.5,h,2.85,70,.054)
        if i in (3,11,15):
            for j in range(4):
                drum(a+3+j*.25,38,68+14*j)
        if i==23:
            drum(a+2,49,96,2)
            note(2,a+2,r,1.6,87)
        chord(5,a,h,3.88,77)
        if full:
            # A short pumping envelope on the sustained pad.
            for j in (0,2.5):
                for x,v in enumerate([63,83,105,119]):
                    s.cc(5,a+j+x*.165,11,v)
        else:
            s.cc(5,a,11,110)
        if i>=8:
            chord(4,a,[h[1]+12,h[3]+12],3.86,67 if full else 52)
        for j,n in enumerate([1,3,2,0,3,1,2,3]):
            if j*2>=end: break
            note(6,a+j*.5,h[n]+(24 if j in (3,6) else 12),.37,61 if full else 74)
    phrase(0,t,[
        'A4:2 D5:2 - E5 F5:2','E5:2 C5:2 A4:3 -','G4:2 A4:2 D5:3 E5','F5:4 -:4'],88)
    hook=['- A4 D5:2 - E5 F5:2','E5 C5:2 A4:3 -:2','- A4 C5:2 - E5 G5:2','E5 D5:3 - G4 C5 E5',
          'F5:3 D5 A4:2 Bb4 D5','A5:2 G5 F5:2 E5 D5:2','E5:2 B4:2 - A4 D5:2','C#5:4 -:4']
    final=hook[:4]+['Bb5:3 A5 G5:2 F5 D5','F5:2 E5 D5:2 C5 A4:2',
                    'B4 D5 E5:2 A5:3 G5','F5:2 E5:2 C#5:3 -']
    for start, bars in [(t+16,hook),(t+64,final)]:
        phrase(3,start,bars,92,gate=.84)
        phrase(7,start+.75,bars,68,gate=.66)
    phrase(0,t+48,[
        'A5:2 - D6:2 E6 F6:2','E6:2 C6:2 A5:2 - G5','F5 A5:2 C6 D6:2 A5 F5','E5:3 C#5:2 -:3'],90)
    phrase(0,t+64,final,86,gate=.84,shift=-12)


if __name__ == '__main__':
    Path("dist").mkdir(exist_ok=True)
    prelude(0)
    bossa(24)
    funk(88)
    swing(152)
    breaks(216)
    prelude(312,home=True)
    s.write('dist/night-loop.mid')
