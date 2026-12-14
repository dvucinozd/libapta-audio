# SPDX-License-Identifier: Apache-2.0
import unittest

import mido
import numpy as np

from apta_s383_render import onset
from apta_s383_score import align, check, gate


class Alignment(unittest.TestCase):
    def setUp(self):
        self.idx = np.random.default_rng(42).choice(np.arange(20, 960), 45, replace=False)
        self.notes = np.concatenate([self.idx+1000*i for i in range(4)])/100

    def delays(self, changes):
        x = np.zeros(4200)
        for i, dt in enumerate(changes):
            x[self.idx+1000*i+dt] = 1
        return align(x, self.notes, 40)

    def test_constant_and_drifting_lag(self):
        result = self.delays([7, 7, 7, 7])
        self.assertEqual(result['failures'], [])
        self.assertEqual([q['lag'] for q in result['quarters']], [70]*4)
        self.assertEqual(self.delays([8]*4)['failures'], ['lag'])
        self.assertEqual(self.delays([-2, 0, 1, 3])['failures'], ['spread'])
        self.assertEqual(self.delays([-2, 0, 1, 2])['failures'], [])

    def test_gaps_and_simultaneous_notes(self):
        result = self.delays([0]*3)
        self.assertIn('weak', result['failures'])
        self.assertIn('sparse', align(np.zeros(4000), [1.0]*25, 40)['failures'])

    def test_clock_and_tail(self):
        song = mido.MidiFile(ticks_per_beat=500)
        track = song.add_track()
        track.append(mido.MetaMessage('set_tempo', tempo=500000))
        x = np.zeros(5200)
        prev = 0
        for t in sorted(np.rint(self.notes*100).astype(int)):
            x[t] = 1
            track.append(mido.Message('note_on', time=int(t-prev)*10))
            prev = t
        track.append(mido.MetaMessage('end_of_track', time=int(4000-prev)*10))
        self.assertEqual(check(song, dict(n=52*48000), x)[0], 500000)
        self.assertIsNone(check(song, dict(n=39*48000), x[:3900])[0])
        track.insert(1, mido.MetaMessage('set_tempo', tempo=499000))
        del song.merged_track
        self.assertIsNone(check(song, dict(n=52*48000), x)[0])

    def test_chunk_boundary(self):
        pcm = np.zeros((480*1002+1, 2), dtype='<i2')
        pcm[480*999:] = 500
        a = onset(pcm.tobytes())
        self.assertEqual(len(a), 1002)
        self.assertEqual(np.flatnonzero(a).tolist(), [999])

    def test_six_required(self):
        good = dict(reason='accepted', after='correct')
        self.assertTrue(gate([good]*6))
        self.assertFalse(gate([good]*5))
        for value in ('unknown', 'half', 'double', 'other'):
            self.assertFalse(gate([good]*5+[dict(good, after=value)]))
