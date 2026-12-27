"""MIDI file -> performed notes on the audio time axis, with the expression curves of every note."""
from __future__ import annotations

import re
from bisect import bisect_right
from dataclasses import dataclass, field

import mido
import numpy as np

SAMPLES = 96        # points per note for the width and bend curves
LANES = ["Kick", "Tom", "Snare", "Perc", "Hat", "Ride", "Crash"]
FAMILIES = ["lead", "keys", "mallets", "strings", "voice", "guitar", "winds", "brass", "synth", "bass", "drums"]
F = {n: i for i, n in enumerate(FAMILIES)}
GM = {0: "Piano", 4: "Electric piano", 5: "FM piano", 7: "Clavinet", 8: "Celesta", 11: "Vibraphone", 24: "Nylon guitar",
      28: "Muted guitar", 32: "Upright bass", 33: "Finger bass", 38: "Synth bass", 42: "Cello", 46: "Harp", 48: "Strings",
      49: "Slow strings", 59: "Muted trumpet", 61: "Brass", 65: "Alto sax", 66: "Tenor sax", 73: "Flute", 80: "Square lead",
      89: "Warm pad", 98: "Crystal"}


def family(program):
    for end, name in [(8, "keys"), (16, "mallets"), (24, "keys"), (32, "guitar"), (40, "bass"), (46, "strings"), (47, "mallets"),
                      (48, "bass"), (52, "strings"), (55, "voice"), (56, "synth"), (64, "brass"), (80, "winds")]:
        if program < end:
            return F[name]
    return F["synth"]


def lane(key):
    if key in (35, 36): return 0
    if key in (41, 43, 45, 47, 48, 50): return 1
    if key in (37, 38, 39, 40): return 2
    if key in (42, 44, 46): return 4
    if key in (51, 53, 59, 69, 70, 82): return 5
    if key in (49, 52, 55, 57): return 6
    return 3


@dataclass
class Part:
    name: str
    family: int
    program: int
    drum: bool
    lead: bool = False
    notes: list = field(default_factory=list)


@dataclass
class Song:
    parts: list
    t0: np.ndarray
    t1: np.ndarray
    pitch: np.ndarray
    vel: np.ndarray
    part: np.ndarray
    lane: np.ndarray        # -1 for pitched notes
    fam: np.ndarray
    width: np.ndarray       # notes x SAMPLES, 0..1
    bend: np.ndarray        # notes x SAMPLES, semitones
    lyrics: list            # (note index, mora) of the main vocal in order
    bars: list              # (time, number, numerator, denominator)
    beats: np.ndarray
    tempo: list             # (time, bpm)
    markers: list           # (time, text)


def step(xs, ys, x, default):
    """Value of a stepwise controller at times x."""
    if not xs:
        return np.full(len(x), float(default))
    return np.concatenate([[default], ys])[np.searchsorted(xs, x, side="right")]


def load(path, cfg):
    mid = mido.MidiFile(path, charset="utf-8")
    ppq = mid.ticks_per_beat
    ticks, usec, sigs, marks, now = [0], [500000], [], [], 0
    for m in mid.tracks[0]:
        now += m.time
        if m.type == "set_tempo":
            if now == ticks[-1]: usec[-1] = m.tempo
            else: ticks.append(now); usec.append(m.tempo)
        elif m.type == "time_signature": sigs.append((now, m.numerator, m.denominator))
        elif m.type == "marker": marks.append((now, m.text))
    secs = [0.0]
    for i in range(1, len(ticks)):
        secs.append(secs[-1] + (ticks[i] - ticks[i - 1]) * usec[i - 1] / ppq / 1e6)

    def midi_time(t):
        i = bisect_right(ticks, t) - 1
        return secs[i] + (t - ticks[i]) * usec[i] / ppq / 1e6

    # The rendered audio may place each MIDI section elsewhere: cfg["offsets"] holds the audio time of every marker.
    mt = [t for t, _ in marks]
    offs = cfg.get("offsets") or [midi_time(t) for t in mt]
    assert len(offs) == len(mt), (offs, marks)
    shift = [o - midi_time(t) for o, t in zip(offs, mt)]

    def section(t):
        return max(0, bisect_right(mt, t) - 1)

    def clock(t, sec=None):
        return midi_time(t) + shift[section(t) if sec is None else sec]

    parts, rows, lyr = [], [], []
    curves = []
    for tr in mid.tracks[1:]:
        now, title = 0, ""
        cc = {1: ([], []), 11: ([], [])}
        pb = ([], [])
        rng, prog, cur, open_, mora, sec = 2.0, 0, None, {}, None, None
        local = []
        for m in tr:
            now += m.time
            if m.type == "track_name":
                title = m.name
                continue
            if m.is_meta:
                if m.type == "lyrics": mora = m.text
                continue
            if sec is None or len(marks) == 1 or " - " not in title:
                sec = section(now)
            t = clock(now, sec)
            if m.type == "program_change":
                prog, cur = m.program, None
            elif m.type == "control_change":
                if m.control in cc:
                    cc[m.control][0].append(t); cc[m.control][1].append(m.value)
                elif m.control == 6: rng = float(m.value)
            elif m.type == "pitchwheel":
                pb[0].append(t); pb[1].append(m.pitch / 8192 * rng)
            elif m.type in ("note_on", "note_off"):
                if m.type == "note_on" and m.velocity:
                    drum = m.channel == 9 or prog >= 112
                    if cur is None:
                        raw = title.split(" - ")[-1] if title else GM.get(prog, f"Program {prog}")
                        cur = Part(raw, F["drums"] if drum else family(prog), prog, drum)
                        parts.append(cur)
                    n = [t, t, m.note, m.velocity, cur, mora]
                    mora = None
                    open_[m.note] = n
                    local.append(n)
                elif m.note in open_:
                    open_.pop(m.note)[1] = t
        for n in local:
            n[5] and lyr.append((n, n[5], title))
            curves.append((cc, pb))
        rows += local

    drop, leads = cfg.get("drop", ()), cfg.get("leads", {})
    for p in parts:
        p.lead = p.name in leads
        if p.lead: p.family = F["lead"]
        elif p.name in cfg.get("family", {}): p.family = F[cfg["family"][p.name]]
    keep = [i for i, r in enumerate(rows) if r[4].name not in drop]
    keep.sort(key=lambda i: (rows[i][0], rows[i][2]))
    n = len(keep)
    width, bend = np.ones((n, SAMPLES), np.float32), np.zeros((n, SAMPLES), np.float32)
    x = np.linspace(0, 1, SAMPLES)
    idx = {}
    for k, i in enumerate(keep):
        t0, t1, key, vel, p, _ = rows[i]
        idx[id(rows[i])] = k
        cc, pb = curves[i]
        ts = t0 + (t1 - t0) * x
        # slow patches are played early so that they speak on the beat: show them where they are heard
        late = cfg.get("latency", {}).get(p.program, 0) / 1000 if not p.drum else 0
        rows[i][0] += late
        rows[i][1] += late
        if p.drum: continue
        if p.family in (F["keys"], F["mallets"], F["guitar"], F["bass"]) or p.program == 45:
            tau = 2.2 * 2 ** ((60 - key) / 24)
            width[k] = 0.32 + 0.68 * np.exp(-(ts - t0) / tau)
        else:
            width[k] = 0.25 + 0.75 * step(*cc[11], ts, 110) / 127
        bend[k] = step(*pb, ts, 0)
        mod = step(*cc[1], ts, 0) / 127
        bend[k] += np.sin((ts - t0) * 2 * np.pi * 5.3) * mod * 0.9
    r = [rows[i] for i in keep]
    pid = {id(p): i for i, p in enumerate(parts)}
    main = cfg.get("vocal")
    lyrics = sorted((idx[id(a)], b) for a, b, title in lyr if main and title.endswith(main))
    # bars and beats
    end = max(int(sum(m.time for m in tr)) for tr in mid.tracks[1:])
    bars, beats, number = [], [], 1
    edges = sorted({t for t, _, _ in sigs} | set(mt))
    for j, start in enumerate(edges):
        num, den = [(a, b) for t, a, b in sigs if t <= start][-1]
        stop = edges[j + 1] if j + 1 < len(edges) else end
        limit = clock(stop) if stop != end else 1e9
        size, t = ppq * 4 * num // den, start
        while t < stop - 1:
            if clock(t, section(start)) < limit - 0.05:
                bars.append((clock(t, section(start)), number, num, den))
                beats += [clock(t + b * ppq * 4 // den, section(start)) for b in range(1, num)]
            number += 1
            t += size
    return Song(parts, *(np.array([q[c] for q in r], np.float32) for c in range(4)),
                np.array([pid[id(q[4])] for q in r]),
                np.array([lane(int(q[2])) if q[4].drum else -1 for q in r]),
                np.array([q[4].family for q in r]), width, bend, lyrics, bars, np.array(sorted(beats)),
                [(clock(t), 6e7 / u) for t, u in zip(ticks, usec)], [(clock(t), s) for t, s in marks])


def motif(song, labels="CLAUDE", steps=((3, 4), (5,), (-2, -1), (-5,), (1, 2))):
    """Find the six-note motif in every melodic line -> {note index: letter}."""
    out = {}
    for p in range(len(song.parts)):
        if song.parts[p].drum: continue
        ids = np.nonzero(song.part == p)[0]
        line = []
        for i in ids:           # the top note of every chord
            if line and song.t0[i] - song.t0[line[-1]] < 0.03:
                if song.pitch[i] > song.pitch[line[-1]]: line[-1] = i
            else: line.append(i)
        d = np.diff(song.pitch[line]).astype(int)
        for k in range(len(d) - len(steps) + 1):
            if all(d[k + j] in s for j, s in enumerate(steps)):
                if song.t0[line[k + 5]] - song.t0[line[k]] < 14:
                    for j, c in enumerate(labels): out[line[k + j]] = (c, j)
    return out


def pretty(name):
    name = re.sub(r"^guest_|_(l|r|b)$", "", name).replace("_", " ").replace("rh", "RH").replace("lh", "LH")
    return name[:1].upper() + name[1:]
