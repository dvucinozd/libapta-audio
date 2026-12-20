# SPDX-License-Identifier: Apache-2.0
import unittest

import mido

from apta_s450_drum_score import reference
from apta_s450_drums import select


class DrumClock(unittest.TestCase):
    def test_matched_controls(self):
        def row(i, m, player, split='train', bpm=120):
            return dict(id=i, time_signature=m, drummer=player, duration=90, split=split,
                        bpm=bpm, beat_type='beat')

        pool = [row(i, '3-4', i) for i in range(4)]
        pool.append(row(100, '4-4', 0, 'test'))
        pool.append(row(101, '4-4', 1, 'validation'))
        for i in range(4):
            pool.extend(row((i, j), '4-4', i, bpm=125-j) for j in range(4))
        result = select(pool)
        self.assertEqual([r['id'] for r in result[4:]],
                         [(i, j) for i in range(4) for j in (3, 2, 1)])

    def test_clock_and_alignment(self):
        midi = mido.MidiFile(ticks_per_beat=480)
        events = midi.add_track()
        events.append(mido.MetaMessage('time_signature', numerator=3, denominator=4))
        events.append(mido.MetaMessage('set_tempo', tempo=500000))
        for t in (0, 480, 960, 480, 480):
            events.append(mido.Message('note_on', note=36, velocity=100, time=t))
        row = dict(n=3*48000, onset=[int(t in (0, 50, 150, 200, 250)) for t in range(300)])
        meta = dict(time_signature='3-4', bpm=120)
        ref, status = reference(midi, meta, row)
        self.assertEqual(status, 'aligned')
        self.assertEqual(ref.bars, (0, 1500))
        self.assertEqual(ref.beats, tuple(range(0, 3000, 500)))
        self.assertEqual(reference(midi, dict(meta, bpm=100), row)[1], 'tempo')
        self.assertEqual(reference(midi, dict(meta, time_signature='4-4'), row)[1], 'clock')
        row['onset'] = [0]*300
        self.assertEqual(reference(midi, meta, row)[1], 'alignment')
