# SPDX-License-Identifier: Apache-2.0
import unittest
import numpy as np

from apta_s459_binding import timing, matches, controls


class BindingTest(unittest.TestCase):
    def test_alignment(self):
        ticks = np.sort(np.random.default_rng(42).choice(np.arange(100, 8900), 160, replace=False))
        env = np.zeros(9000)
        env[ticks+30] = 1
        times = (ticks+2)/100
        self.assertEqual(timing(env, times, 90), 'consistent')
        env[6000:] = np.roll(env[6000:], 10)
        self.assertEqual(timing(env, times, 90), 'inconsistent')
        self.assertEqual(timing(env*0, times, 90), 'weak')
        env = np.zeros(9000)
        env[::50] = 1
        self.assertEqual(timing(env, np.arange(0, 90, .5), 90), 'ambiguous')

    def test_match(self):
        row = dict(Artist='The Band', Title='My Song', Duration='220', BPM='150')
        item = dict(path='Band - My Song.wav', title='', artist='')
        self.assertTrue(matches(row, item))
        self.assertFalse(matches(row, dict(item, path='Other - My Song.wav')))
        c = dict(row, Artist='Another')
        self.assertEqual(controls(row, [row, c, dict(c, BPM='91')]), [c])
