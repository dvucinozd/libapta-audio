# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

import mido
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s369_score import assess, clock, sync


class ClockTests(unittest.TestCase):
    def test_conflicting_tempo_at_same_tick(self):
        midi = mido.MidiFile()
        track = midi.add_track()
        track.append(mido.MetaMessage('time_signature', numerator=4, denominator=4))
        for tempo in (500000, 600000):
            track.append(mido.MetaMessage('set_tempo', tempo=tempo))
        row = dict(n=64*48000, hide=False, raw='result=3072000 48000 12000 0 0')
        self.assertEqual(assess(row, [midi])['status'], 'missing or conflicting tempo')

    def test_tempo_change(self):
        actual = clock([(0, 500000), (4, 600000)], [0, 1, 4, 5])
        np.testing.assert_allclose(actual, [0, .5, 2, 2.6])

    def test_sync(self):
        notes = [1., 1.65, 2.1, 3.2, 3.95]
        x = np.zeros(600)
        x[[109, 174, 219, 329, 404]] = 1
        self.assertEqual(sync(x, notes)[0], 90)
        self.assertIsNone(sync(np.zeros(600), notes)[0])

    def test_pair(self):
        m = mido.MidiFile(ticks_per_beat=480)
        t = m.add_track()
        t.append(mido.MetaMessage('time_signature', numerator=4, denominator=4))
        t.append(mido.MetaMessage('set_tempo', tempo=500000))
        for i in range(128):
            t.append(mido.Message('note_on', note=60, velocity=100, time=480 if i else 0))
        env = np.zeros(6400)
        env[::50] = 1
        r = dict(n=64*48000, hide=False, onset=env.tolist(), injected=[True]*3)
        for shift in range(4):
            beats = [f'beat={i*500} {(i+shift)%4} 12000' for i in range(128)]
            r['raw'] = '\n'.join(beats+['result=3072000 48000 12000 4 128'])
            result = assess(r, [m])
            self.assertTrue(result['beat_ok'])
            self.assertEqual(result['joint'], shift == 0)
        t[0].numerator = 3
        self.assertEqual(assess(r, [m])['status'], 'other meter')
        t.pop(0)
        self.assertEqual(assess(r, [m])['status'], 'missing meter')
