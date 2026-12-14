# SPDX-License-Identifier: Apache-2.0
import unittest

import mido
import numpy as np

from apta_s384_align import align
from apta_s384_score import gate, reference


def shift(x, amount):
    y = np.zeros_like(x)
    idx = np.flatnonzero(x)
    dest = idx+amount
    valid = (dest >= 0) & (dest < len(x))
    np.add.at(y, dest[valid], x[idx[valid]])
    return y


def example(seed):
    rng = np.random.default_rng(seed)
    y = np.zeros(12000)
    y[::25] = 2.
    idx = rng.choice(np.flatnonzero(y == 0), 400, replace=False)
    y[idx] = rng.uniform(.7, 1.4, len(idx))
    x = y*rng.uniform(.85, 1.15, len(y))+rng.uniform(0, .04, len(y))
    return x, y


class Changes(unittest.TestCase):
    def test_reference(self):
        x, y = example(2)
        song = mido.MidiFile(ticks_per_beat=500)
        track = song.add_track()
        track.append(mido.MetaMessage('set_tempo', tempo=500000))
        prev = 0
        for i in np.flatnonzero(y):
            track.append(mido.Message('note_on', time=int(i-prev)*10,
                                      velocity=round(y[i]**2*25)))
            prev = i
        track.append(mido.MetaMessage('end_of_track', time=int(len(y)-prev)*10))
        self.assertEqual(reference(song, 130*48000, np.pad(x, (0, 1000)))[0], 500000)
        self.assertIsNone(reference(song, 119*48000, x[:-100])[0])
        track.insert(1, mido.MetaMessage('set_tempo', tempo=501000))
        del song.merged_track
        self.assertIsNone(reference(song, 120*48000, x)[0])

    def test_gate(self):
        good = dict(reason='accepted', prior=False, after='correct')
        self.assertTrue(gate([good]*6))
        self.assertFalse(gate([good]*5+[dict(good, after='unknown')]))
        self.assertFalse(gate([good]*6+[dict(reason='bypass', prior=True, supported=False)]))

    def test_known_shifts(self):
        for seed in range(20):
            x, y = example(seed)
            for lag in (-15, -5, 0, 5, 15):
                result = align(shift(x, lag), y)
                self.assertEqual(result['failures'], [] if abs(lag) <= 7 else ['lag'])
                for q in result['quarters']:
                    self.assertLessEqual(abs(q['lag']-lag*10), 10)

    def test_rate_change_and_gaps(self):
        for seed in range(20):
            x, y = example(seed)
            for rate in (.001, .01):
                offsets = np.rint(np.arange(len(x))*rate).astype(int)
                self.assertTrue(align(shift(x, offsets), y)['failures'])
            x[3000:6000] = 0
            self.assertTrue(align(x, y)['failures'])

    def test_repeated_and_silent(self):
        x = np.zeros(12000)
        x[::25] = 1.
        self.assertIn('few changes', align(x, x)['failures'])
        self.assertIn('repetition', align(x*0, x)['failures'])
        self.assertIn('sparse', align(x, x*0)['failures'])
        with self.assertRaises(ValueError):
            align(x, x[:-1])
