"""あと五分だけ | Five More Minutes. Each sung syllable is tied to an SMF lyric event."""
import re
from pathlib import Path

from ..midi import Score, meta, pitch

title = 'Five More Minutes'
bpm = 134
s = Score(title, seed=605)
n, hit = s.note, s.chord

# program, level, pan, reverb, chorus (GeneralUser GS, zero-based)
parts = [
    ('Guide',          80, 116, 64, 40, 12),
    ('Breath',         73,  83, 65, 35,  0),
    ('Piano',           0, 116, 53, 26,  0),
    ('Violins',        48,  91, 79, 43,  7),
    ('Inner strings',  49,  81, 43, 44,  0),
    ('Pizzicato',      45,  98, 88, 32,  0),
    ('Electric bass',  33, 106, 64,  5,  0),
    ('Chops',          28,  82, 31, 19,  0),
    ('Electric piano',  4,  90, 79, 35, 16),
    ('Kit',            26, 107, 64, 13,  0),
    ('Bells',           9,  67, 87, 48,  0),
    ('Sub',            38,  72, 64,  1,  0),
    ('Clean guitar',   27,  74, 97, 22,  8),
    ('Guide echo',     80,  58, 83, 52, 10),
    ('Harmony',        53,  81, 44, 34,  5),
    ('Piano answer',    0, 111, 70, 37,  0),
]
for ch,(name,*settings) in enumerate(parts):
    s.event(ch,0,meta(3,name.encode()),-4)
    s.setup(0,ch,*settings)

# Left hand bass + four-note right hand. Voicings move independently of the bass.
voicings = {
 'Cmaj9': 'C2 E3 B3 D4 G4',     'D6':     'D2 F#3 A3 B3 E4',
 'Bm7':   'B1 F#3 A3 D4 F#4',   'Em9':    'E2 G3 B3 D4 F#4',
 'Am9':   'A1 G3 B3 C4 E4',     'B7':     'B1 F#3 A3 C4 D#4',
 'Em7':   'E2 G3 B3 D4 E4',     'G7/D':   'D2 F3 B3 D4 G4',
 'Cm6':   'C2 Eb3 A3 C4 G4',    'Bb0':    'Bb1 G3 Bb3 C#4 E4',
 'D7':    'D2 F#3 A3 C4 E4',   'G69':    'G2 E3 A3 B3 D4',
 'G/B':   'B1 G3 B3 D4 G4',     'Am7':    'A1 G3 A3 C4 E4',
 'C/D':   'D2 G3 B3 C4 E4',     'D#0':    'D#2 F#3 A3 C4 D#4',
 'D/C':   'C2 F#3 A3 D4 F#4',  'E7':     'E2 G#3 B3 D4 F4',
 'A9':    'A1 G3 B3 C#4 E4',    'D/F#':   'F#2 F#3 A3 D4 E4',
 'F9':    'F2 Eb3 A3 C4 G4',    'B7/D#':  'D#2 F#3 A3 B3 F#4',
 'Em/D':  'D2 G3 B3 E4 G4',     'A7/C#':  'C#2 G3 A3 C#4 E4',
 'Gm9':   'G2 F3 A3 Bb3 D4',    'EbM7':   'Eb2 G3 Bb3 D4 G4',
 'Dm9':   'D2 F3 A3 C4 E4',     'Fm6':    'F2 F3 Ab3 C4 D4',
 'F#m7b5':'F#2 E3 A3 C4 E4',    'F#7':    'F#2 E3 A#3 C#4 F#4',
 'C#m7b5':'C#2 G3 B3 C#4 E4',  'G/D':    'D2 G3 A3 B3 D4',
}
H = {k: list(map(pitch,v.split())) for k,v in voicings.items()}

# Each bar has 16 slots. A number after a note is its duration in sixteenths.
# Japanese underlay separates syllables with spaces. Long vowels and ん may share one note.
hook = [
 ('G42 A42 D53 C53 B42 G44',          'あ と ご ふん だ け'),
 ('A42 B42 D56 -2 D52 E52',           'あ め よ や ま'),
 ('D53 B43 A46 -4',                   'な い で'),
 ('-8 G42 A42 B44',                   'き み の'),
 ('C43 B41 A42 G42 A44 -2 E42',       'ひ だ り か た が'),
 ('F#42 G42 A43 B41 D#52 B42 A44',    'ま だ こ こ に あ ~'),
 ('G412 -4',                          'る'),
 ('-16',                              ''),
]
# Alternate resolution after the opening refrain.
tail = [
 ('G42 A42 D53 C53 B42 G42 A42',      'と お ま わ り し よう'),
 ('G42 A42 C53 -1 C52 D52 Eb52 D52',  'わ ら って ご ま か し'),
 ('D56 B42 A44 -4',                   'て ~ ~'),
 ('-6 G42 F#42 G42 A42 G42',          'つ ぎ の あ お'),
 ('E44 G42 A42 B43 A41 G42 E42',      'も ふ た り で み お'),
 ('F#42 G42 A44 B42 D53 B43',     'く ~ ろ ~ ~ ~'),
 ('G412 -4',                          'う'),
 ('-16',                              ''),
]
verse = [
 ('-2 B32 E42 G43 E41 D42 E44',      'か ばん の そ こ を'),
 ('-4 D42 E42 F#43 A41 G44',         'さ が す ふ り'),
 ('-2 E41 F#41 G42 G42 B43 A41 G44', 'お り た た み の か'),
 ('F#42 E42 D46 -6',                 'さ を ~'),
 ('-2 E42 A43 G41 F#42 E42 D44',     'み え な い よ う'),
 ('E44 -2 F#42 A42 G42 F#42 D42',    'に お く の ほ う'),
 ('E42 G42 F#42 E42 D42 B32 E44',       'へ と お し こ ん だ'),
 ('-16',                             ''),
 ('-4 B32 E42 G44 F#42 E42',         'は い って く と'),
 ('D42 F#42 A44 G42 F#42 D44',       'き み が わ ら う'),
 ('-2 E42 G42 B43 A41 G42 E44',      'た った そ れ だ け'),
 ('F#42 G42 A46 -6',                 'な の に'),
 ('G42 G41 A41 B42 A42 G44 E42 D42','な ん で も な い か お'),
 ('E44 -2 G42 A42 B42 D52 B42',      'が う ま く で き'),
 ('A43 G43 E46 -4',                  'な い よ'),
 ('-16',                             ''),
]
lift = [
 ('E42 G42 A43 B41 C54 B42 G42',      'ビ ニ ー ル ご し の'),
 ('F#42 G42 A42 D54 A42 -4',          'ま ち が に じん'),
 ('B44 -2 B42 C52 B42 A42 G42',       'で ち か い ほ う'),
 ('F#44 E42 F#42 G46 -2',             'の て を ~'),
 ('A42 B42 C53 B41 A42 G42 A43 -1',   'ど こ に お こ う か'),
 ('B42 C52 D54 B42 G42 F#42 E42',     'あ め の お と に ま'),
 ('G42 A42 B44 C52 B42 A44',          'ぎ れ て そ っと ね'),
 ('A48 -8',                           'え'),
]
bridge = [
 ('-2 B42 B42 C52 D56 -2',            'ねえ ほん と は'),
 ('D52 D52 C52 A42 G46 -2',           'さ と き み が'),
 ('A42 Bb42 A42 G42 F44 D44',         'い い か け た と'),
 ('G48 -8',                           'き'),
 ('G42 A42 B44 A42 G42 E44',          'か ばん の な か で'),
 ('G42 A42 B42 D52 C52 B42 A44',      'か さ が こ と り と'),
 ('A42 G42 A42 B42 C56 B42',          'な って ふ た り わ'),
 ('A42 F#42 G46 -6',                  'ら った んだ'),
]
drop = [
 ('G42 A42 D53 C53 B42 G44',          'あ と ご ふん だ け'),
 ('A42 B42 D56 -2 D52 E52',           'あ め が や ん'),
 ('D53 B43 A46 -4',                   'だ って ~'),
 ('-16',                              ''),
]
last = hook[:1] + [
 ('A42 B42 D55 B41 D52 E52 D52',      'か さ を と じ た ま'),
 ('D53 B43 A46 -4',                   'ま ~ ~'),
 ('-8 G42 A42 B44',                   'き み の'),
 ('C43 B41 A42 G42 A44 -2 E42',       'ひ だ り て ま で'),
 ('F#42 G42 A43 B41 D#52 B42 A44',    'あ と す う ~ セ ン'),
 ('G412 -4',                          'チ'),
 ('-16',                              ''),
 ('G42 A42 D53 C53 B42 G42 A42',      'も う す こ し だ け'),
 ('G42 A42 C54 C52 D52 Eb52 D52',     'あ る い て い か な'),
 ('D56 B42 A44 -4',                   'い ~ ~'),
 ('-6 G42 F#42 G42 A42 G42',          'つ ぎ の あ お'),
 ('E44 G42 A42 B43 A41 G42 E42',      'で き み と て を つ'),
 ('F#42 G42 A42 B42 D54 E54',         'な ~ い ~ ~ ~'),
 ('D512 -4',                          'だ'),
 ('-16',                              ''),
]

def bend(t, value):
    value = round(8192+4096*value)
    s.event(0,t,(224,value%128,value//128))


def vocal(t, bars, level, swing, shift):
    for i,(mel,words) in enumerate(bars):
        pos=0
        syllables=iter(words.split())
        def clock(j):
            return t+4*i+.25*j+swing*(j%2)
        for token in mel.split():
            rest = token.startswith('-')
            name, length = re.fullmatch(r'(-|[A-G][b#]?\d)(\d+)', token).groups()
            count = int(length)
            a,b=clock(pos),clock(pos+count)
            if not rest:
                p=pitch(name)+shift
                lyric=next(syllables)
                s.event(0,a,meta(5,lyric.encode()))
                dur=(b-a)-(.035 if count<4 else .079)
                v=level+(4 if pos==0 else 0)-(6 if count==1 else 0)
                n(0,a,p,dur,v,0)
                n(1,a+.015,p,dur*.95,v-12)
                if count>=4:
                    bend(a,-.46)
                    bend(a+.045,-.16)
                    bend(a+.095,0)
                if count>=6:
                    s.cc(0,a+.71,1,25)
                    s.cc(0,b-.045,1,0)
                    n(13,a+.75,p,dur*.59,v-22)
                if count>=3 and level>=96 and i%4 in (1,2):
                    third={0:-3,2:-3,4:-4,6:-4,7:-3,9:-3,11:-4}
                    n(14,a,p+third.get((p-shift)%12,-3),dur*.97,72)
            pos+=count
        assert pos==16 and next(syllables,None) is None,(i,mel,words,pos)

# Whitespace separates bars. A slash denotes a bass note, a comma splits a bar.
refrain = 'Cmaj9 D6 Bm7 Em9 Am9 B7 Em7 G7/D'
answer = 'Cmaj9 Cm6 Bm7 Bb0 Am9 C/D,D7 G69 G69'
intro = 'Cmaj9 D/C Bm7,E7 Am9,D7'
A = ('G69 D/F# Em9 Bm7 Cmaj9 G/B Am9 C/D,D7 '
     'G69 F#7 Bm7 Em9 Cmaj9 G/B Am9 D#0')
B = 'Am9 D7 Bm7 Em7 Am9,Cmaj9 G/B,Em7 C/D D7'
middle = 'Em9 D/C EbM7 Cm6 G/B Cmaj9 Am9 D7'
quiet = 'Cmaj9 D/C Bm7 C/D'

def drum(t,p,v,d=.15):
    n(9,t,p,d,v,.004)


def groove(t,style,i,sw,stop,shift,keys,next_key):
    four = style in ('hook','last','link')
    light = style in ('verse','bridge')
    def q(j):
        return t+j/4+(j%2)*sw
    if style=='quiet' or (style=='bridge' and i<4): return
    if i%8==0 and not light and style!='lift':
        drum(t,49,91,1.67)
    kicks = ([0,4,8,12] if four else
             [(0,6,10),(0,3,8,11),(0,7,10),(0,6,8,14)][i%4])
    for j in range(stop):
        a=q(j)
        if j in kicks:
            drum(a,36,117 if four else 101,.33)
        if j in (4,12):
            drum(a+.023,38,107 if four else 92)
            if four or style=='lift':
                drum(a+.033,39,81)
        if j in (3,9,11,15) and (j+i)%3==0:
            drum(a,38,44)
        if j%2==0 or (j+i)%4==3 or (light and j in (1,7,13)):
            op = (four and j%4==2) or (j==14 and i%2==1)
            drum(a,46 if op else 42,([67,34,78,42] if four else [74,49,63,40])[j%4],.35 if op else .12)
        if style=='last' or (style=='hook' and i>=8):
            if j%2: drum(a,70,49 if j%4==3 else 36)
        if i%8==7 and j>=13 and not light:
            drum(a,[50,47,45][j-13],71+(j-13)*10)
    # Octave answers and a chromatic pickup into the following bass note.
    for j,d,interval in ([(0,2.8,0),(3,.82,12),(6,1.6,12),(8,2.7,0),(11,.7,7),(12,1.6,12),(15,.86,None)]
                         if four else [(0,4.9,0),(6,1.37,12),(8,2.54,0),(11,2.85,7),(15,.79,None)]):
        if j>=stop or (j==15 and i%4==3): break
        k=keys[0] if j<8 else keys[-1]
        r=H[k][0]
        if interval==7 and '/' in k: interval=12
        if interval==7 and k.endswith('0'): interval=6
        p=r+interval if interval is not None else H[next_key][0]+(1 if i%2 else -1)
        n(6,q(j),p+shift,min(d,stop-j)*.25,99 if j%4==0 else 82)
        if four and j in (0,8):
            n(11,q(j),r+shift,.82,86)


def keys_and_strings(t,style,i,sw,stop,shift,keys):
    four=style in ('hook','last','link')
    for idx,k in enumerate(keys):
        size = 16//len(keys)
        limit = min(size,stop-idx*size)
        if limit<=0: break
        a=t+idx*size/4
        r,*h=[p+shift for p in H[k]]
        hi=[p+12 for p in h]
        if four:
            hit(2,a,[r+12,*h],.69,91,.008)
            for j in ([3,6,10,12,15] if i%2==0 else [2,6,9,11,14]):
                if j>=limit: break
                ps=h[1:] if j in (3,9,12) else h[2:]+[next(p for p in hi if p>h[-1])]
                hit(2,a+j/4+(j%2)*sw,ps,.21 if j%2 else .38,74 if j%2 else 83,.007)
            for j in (2,5,7,10,13,15):
                if j<limit:
                    hit(7,a+j/4+(j%2)*sw,hi[1:3],.132,70 if j%2 else 81,.004)
            if style=='last':
                for j,p in enumerate([h[1],h[3],hi[0],h[3],hi[1],h[3],hi[0],hi[1]]):
                    if 2*j<limit: n(12,a+j/2,p,.34,78)
        elif style=='quiet' or style=='bridge':
            n(2,a,r+12,limit/4-.06,77)
            for j,p in enumerate([h[0],h[2],h[3],hi[1],hi[0],h[3],h[2],h[1]]):
                if j*2<limit:
                    n(2,a+j*.5,p,min(1.43,(limit-j*2)/4),67+(j%4)*4)
        else:
            hit(2,a,[r+12,*h[:3]],.78,78,.013)
            for j in ([3,6,11,14] if i%2 else [2,7,10,13]):
                if j<limit:
                    hit(2,a+j*.25+(j%2)*sw,h[1:] if j%2 else h[2:]+[next(p for p in hi if p>h[-1])],.34,69 if j%2 else 77)
            hit(8,a,h[1:],limit/4-.1,59)
            for j in (2,6,10,14):
                if j<limit:
                    p=hi[(j//4+i)%4]
                    n(5,a+j/4,p,.28,73 if j%8==2 else 57)
            if style=='lift' or i>=8:
                for j in [3,7,10,15]:
                    if j<limit: hit(7,a+j*.25+(j%2)*sw,h[2:],.145,76)
        if four or style in ('lift','bridge') or (style=='verse' and i>=12):
            hit(4,a,h[:3],limit/4-.06,64 if four else 56)
        if style=='lift':
            for j in range(0,limit,2):
                n(3,a+j*.25,hi[j//4],.39,60+i*3)

# Independent top line. Long contrary motion under the singer, runs between phrases.
strings=[
    'E5:4 G5:2 B5 A5','F#5:3 E5 D5:2 C5:2',
    'B4:4 D5:2 F#5:2','G5:2 F#5 E5 D5 B4 A4 G4',
    'E5:3 D5 C5:2 E5:2','B4:2 F#5:2 A5:2 F#5:2',
    'E5:2 B4 D5 E5 G5 F#5 E5','D5:2 B4 D5 F5:2 D5 B4',
    'E5:3 D5 E5:2 G5:2','A5:3 G5 Eb5:2 C5:2',
    'F#5:2 D5:2 B4:2 D5:2','E5:2 G5 E5 C#5:2 Bb4:2',
    'C5:2 E5:2 G5:2 E5:2','D5:2 E5:2 F#5:2 A5:2',
    'B5:3 A5 G5:2 D5:2','B4:2 D5 G5 A5:2 B5:2',
]
riff=[
    'G5 B5 A5:2 - G5 D5 E5','F#5:2 A5 D6:2 A5 F#5 E5',
    'D5 F#5 B5 A5 G#5:2 E5 B4','C5:2 E5 G5 F#5:2 D5:2'
]

def play(t,style,chart,mel=None,shift=0,cut=False):
    sw={'verse':.060,'lift':.047,'bridge':.040}.get(style,.033)
    bars=chart.split()
    if mel:
        assert len(mel)==len(bars)
        vocal(t,mel,96 if style in ('hook','last') else 86,sw,shift)
    for i,bar in enumerate(bars):
        a=t+4*i
        keys=bar.split(',')
        next_key=bars[(i+1)%len(bars)].split(',')[0]
        end=i==len(bars)-1
        stop=8 if (cut and end) else 16
        groove(a,style,i,sw,stop,shift,keys,next_key)
        keys_and_strings(a,style,i,sw,stop,shift,keys)
        if style in ('hook','last'):
            # Pull the counterline back for the lyric, then let it swell across each rest.
            for j,v in enumerate([106,109,113,119] if i%4<2 else [119,123,127,127]):
                s.cc(3,a+j,11,v)
            s.line(3,a,strings[i],78 if i%4<2 else 85,shift=shift,gate=.97)
            if i%4==2:
                fill = ['B5 A5 F#5 D5','B5 G5 E5 D5','F#5 D5 B4 A4','B5 A5 G5 D5'][i//4]
                s.line(15,a+2,fill,84,shift=shift)
            if style=='last' and i in (0,4,8,12,14):
                n(10,a,H[keys[0]][-1]+24+shift,1.9,75)
        if style=='link':
            s.cc(3,a,11,127)
            for ch,v,d in [(15,110,0),(3,92,-12),(10,81,0)]:
                s.line(ch,a,riff[i],v,shift=d+shift)
        if style=='verse' and i%4==3:
            l=['- D5 F#5 B5 A5:2 F#5 D5','- E5 G5 A5 C6:2 A5 F#5',
               'B4 D5 E5 G5 B5:2 G5 D5','F#5 A5 C6 A5 F#5:2 D#5:2'][i//4]
            s.line(15,a,l,83,gate=.77)
            s.line(5,a,l,70,shift=-12)
        if cut and end and style not in ('quiet','lift'):
            for j,p in enumerate([38,38,50,45]):
                drum(a+2+j*.25,p,75+j*10)

def interlude(t):
    # A descending bass under the piano's variation of the hook.
    harmony='Em9 B7/D# Em/D A7/C#'.split()
    solo=['G5 A5 D6:2 B5 A5 G5 F#5','F#5 B5 A5 F#5 D#5 F#5 B4 A4',
          'G4 B4 D5 E5 G5 B5 D6 G6','E6:2 C#6 B5 A5 G5 E5 C#5']
    for i,k in enumerate(harmony):
        a=t+4*i
        r,*h=H[k]
        n(6,a,r,3.7,92)
        hit(2,a,[r+12,*h],1.3,89,.026)
        hit(2,a+1.5,h[1:],.45,76)
        hit(2,a+2.5,h[:3],.71,73)
        s.line(15,a,solo[i],101,gate=.92,swing=.032)
        s.line(3,a,solo[i],77,shift=-12)
        for j in ([0,3,6,8,12] if i<3 else [0,3,6]):
            drum(a+j/4,36 if j in (0,6,8) else 38,92)
        if i<3:
            for j in range(8): drum(a+j*.5,42,55 if j%2==0 else 73)
    drum(t+14,49,77,1.5)


def outro(t):
    play(t,'link',intro,shift=1)
    a=t+16
    s.tempo(a,124)
    hit(2,a,[44,51,58,60,65,70],4.8,85,.028)
    n(6,a,44,2,96)
    hit(3,a,[68,72,75],3.8,72)
    drum(a,36,105)
    drum(a,49,83,2.4)
    s.line(15,a,'G4 A4 D5:2 C5 B4 G4:5',76,shift=1)
    n(10,a+3,80,2.5,64)
    for j in range(51):
        s.cc(3,a+1+j*.055,11,round(127*(1-j/50)))


def compose():
    s.section(0,'Opening chorus',bpm)
    s.event(-1,0,meta(89,bytes([1,0])))  # G major
    play(0,'hook',refrain,hook)
    s.section(32,'Piano and strings',bpm)
    play(32,'link',intro)
    s.section(48,'Verse',bpm)
    s.setup(48,9,0,108,64,16)
    play(48,'verse',A,verse)
    s.section(112,'Pre-chorus',bpm)
    play(112,'lift',B,lift,cut=True)
    for j in range(6):
        drum(142+j/6,38,60+j*9)
    s.section(144,'Chorus',bpm)
    s.setup(144,9,26,107,64,13)
    play(144,'hook',refrain+' '+answer,hook+tail)
    s.section(208,'Piano solo',bpm)
    interlude(208)
    s.section(224,'Bridge',bpm)
    play(224,'bridge',middle,bridge,cut=True)
    s.section(256,'Quiet chorus',bpm)
    play(256,'quiet',quiet,drop,cut=True)
    # Slide the dominant up by a semitone before the last refrain.
    hit(2,270.5,[39,46,55,61,65],.75,92,.012)
    for j,k in enumerate([38,38,47,45]):
        drum(270+j/4,k,79+j*9)
    s.section(272,'Final chorus (+1)',bpm)
    s.event(-1,272,meta(89,bytes([252,0])))  # A-flat major
    play(272,'last',refrain+' '+answer,last,shift=1)
    s.section(336,'Outro',bpm)
    outro(336)


if __name__=='__main__':
    import copy
    from . import lyrics

    Path("dist").mkdir(exist_ok=True)
    compose()
    lyrics.export(s,'dist/five-more-minutes')
    backing=copy.deepcopy(s)
    guide={0,1,13,14}
    for ch in guide:
        del backing.tracks[ch]
    for key in list(backing.notes):
        if key[0] in guide:
            del backing.notes[key]
    backing.markers.clear()
    s.write('dist/five-more-minutes.mid')
    backing.write('dist/five-more-minutes-offvocal.mid')
