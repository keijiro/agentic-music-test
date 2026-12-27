"""Export three reduced MIDI guides from the existing Five More Minutes score."""

from pathlib import Path

from . import song
from ..midi import PPQ, Score, meta

OUT = Path("dist/guides")


def export(name, start, end, chords=False):
    guide = Score(name)
    guide.tempo(0, song.bpm)
    guide.event(-1, 0, meta(88, bytes([4, 2, 24, 8])))
    guide.event(-1, 0, meta(89, bytes([1, 0])))
    if start < 272 < end:
        guide.event(-1, 272-start, meta(89, bytes([252, 0])))
    guide.event(-1, end-start, meta(6, b'End'))
    guide.event(0, 0, meta(3, b'Vocal melody'))

    # Keep exact pitches, start/end ticks, rests and dynamics. Omit synth controls,
    # guide doubles, harmony vocals, percussion and all orchestration.
    for (channel, pitch), notes in song.s.notes.items():
        if channel == 0:
            for a, b, velocity in notes:
                if start*PPQ <= a < end*PPQ:
                    guide.notes[0, pitch].append((a-start*PPQ, b-start*PPQ, velocity))

    if chords:
        guide.event(1, 0, meta(3, b'Chords'))
        # Each harmony gets a single sustained chord, without a rhythmic pattern.
        chart = ' '.join((song.refrain, song.intro, song.A, song.B,
                          song.refrain, song.answer, 'Em9 B7/D# Em/D A7/C#',
                          song.middle, song.quiet, song.refrain, song.answer)).split()
        assert len(chart)*4 == end and start == 0
        for bar, changes in enumerate(chart):
            names = changes.split(',')
            step = 4 / len(names)
            for index, symbol in enumerate(names):
                beat = 4*bar + index*step
                length = 2 if beat == 268 else step
                for pitch in song.H[symbol]:
                    guide.note(1, beat, pitch + int(beat >= 272), length-.06, 58, 0)
        # The pickup dominant immediately before the last key change.
        for pitch in [39, 46, 55, 61, 65]:
            guide.note(1, 270.5, pitch, .75, 58, 0)

    guide.write(OUT / (name + '.mid'))


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    song.compose()
    export('Melody and chords', 0, 336, chords=True)
    export('Melody', 0, 336)
    export('Chorus', 144, 208)
