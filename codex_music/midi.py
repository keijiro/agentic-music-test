"""Small Standard MIDI File writer. Times are in quarter notes, pitches in scientific notation."""
import random
import struct
from collections import defaultdict
from pathlib import Path

PPQ = 960


def pitch(p):
    if isinstance(p, int):
        return p
    return 12 * (int(p[-1]) + 1) + 'C D EF G A B'.index(p[0]) + p.count('#') - p.count('b')


def vlq(n):
    out = [n & 127]
    while n > 127:
        n >>= 7
        out.insert(0, 128 | (n & 127))
    return bytes(out)


def meta(kind, data):
    return bytes((255, kind)) + vlq(len(data)) + data


class Score:
    def __init__(self, title, seed=173):
        self.rng = random.Random(seed)
        self.tracks = defaultdict(list)
        self.notes = defaultdict(list)
        self.tempos = {}
        self.markers = []
        self.event(-1, 0, meta(3, title.encode()))

    def event(self, ch, beat, data, order=0):
        self.tracks[ch].append((round(beat * PPQ), order, bytes(data)))

    def tempo(self, beat, bpm):
        self.tempos[beat] = round(60_000_000 / bpm)

    def section(self, beat, name, bpm, meter=(4, 4)):
        self.markers.append((beat, name))
        self.event(-1, beat, meta(6, name.encode()))
        n, d = meter
        self.event(-1, beat, meta(88, bytes([n, d.bit_length()-1, 36 if d == 8 else 24, 8])))
        self.tempo(beat, bpm)

    def seconds(self, beat):
        starts = sorted(k for k in self.tempos if k < beat)
        return sum((end-start)*self.tempos[start] for start, end in
                   zip(starts, starts[1:]+[beat])) / 1e6

    def cc(self, ch, beat, num, value):
        self.event(ch, beat, (176+ch, num, round(value)))

    def setup(self, t, ch, program, volume, pan=64, room=32, chorus=0):
        # Set the patch a little before the pickup, after the previous release.
        t = max(0, t-.06)
        self.event(ch, t, (192+ch, program), -1)
        for num, value in [(7,volume),(10,pan),(91,room),(93,chorus),(11,127),(1,0)]:
            self.cc(ch, t, num, value)

    def note(self, ch, t, p, length, vel, jitter=.009):
        p = pitch(p)
        start = round(max(0, t+self.rng.uniform(-jitter,jitter))*PPQ)
        end = start + round(length*PPQ)
        assert 0 <= p <= 127 and end > start
        v = max(1, min(127, round(vel)+self.rng.randint(-3,3)))
        self.notes[ch, p].append((start, end, v))

    def chord(self, ch, t, ps, length, vel, roll=.009):
        for i, p in enumerate(ps):
            self.note(ch, t+i*roll, p, length-i*roll, vel, .004)

    def line(self, ch, t, phrase, vel, step=.5, gate=.91, shift=0, swing=0):
        """Each token lasts one step unless suffixed with :count. ! accents, . shortens."""
        cursor = 0
        def time(i):
            return t+i*step+(swing if i%2 else 0)
        for token in phrase.split():
            name, _, count = token.partition(':')
            nxt = cursor + int(count or 1)
            if name != '-':
                p = pitch(name.strip('!.')) + shift
                v = vel + (8 if '!' in name else 0) - (4 if cursor%2 else 0)
                self.note(ch, time(cursor), p, (time(nxt)-time(cursor))*(.46 if '.' in name else gate), v)
            cursor = nxt
        return time(cursor)-t

    def write(self, file):
        for t, us in self.tempos.items():
            self.event(-1, t, meta(81, us.to_bytes(3,'big')))
        for (ch, p), seq in self.notes.items():
            seq.sort()
            for (s,e,v),(ns,_,_) in zip(seq, seq[1:]+[(1<<40,0,0)]):
                assert ns > s, (ch,p,s/PPQ)
                self.tracks[ch].extend([(s,1,bytes([144+ch,p,v])),
                                        (min(e,ns-1),-2,bytes([128+ch,p,0]))])
        data = bytearray(struct.pack('>4sIHHH', b'MThd',6,1,len(self.tracks),PPQ))
        for ch, events in sorted(self.tracks.items()):
            raw = bytearray()
            last = 0
            for tick, _, msg in sorted(events):
                raw += vlq(tick-last) + msg
                last = tick
            raw += vlq(0) + meta(47,b'')
            data += b'MTrk' + struct.pack('>I', len(raw)) + raw
        Path(file).write_bytes(data)
        for t, name in self.markers:
            m, sec = divmod(self.seconds(t),60)
            print(f'{int(m):02}:{sec:04.1f}  {name}')
