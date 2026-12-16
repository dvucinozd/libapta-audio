# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s406_score import bounds
from apta_s428_double import access, compatible, measure
from apta_s428_score import compare


class Doubled(unittest.TestCase):
    def test_rounding(self):
        for lag in (19, 51, 140):
            lo, hi = bounds(20000, lag)
            for x in (lo-.5, hi+.5):
                rate = round(5625000*x/80000)
                self.assertIn(lag, compatible(20000, hi-lo+1, rate))

    def test_uncertain_first(self):
        self.assertIsNone(access([{False, True}, {True}]))
        self.assertEqual(access([{True}, {False, True}]), 1)
        self.assertEqual(access([{False}, {False}]), 0)

    def test_inconsistent_width(self):
        with self.assertRaises(ValueError):
            compatible(20000, 100000, 120000)

    def test_empty_windows_count(self):
        lo, hi = bounds(20000, 35)
        r = dict(pcm='fixture', value=8000, rates=[8000, 16000], bins=[hi-lo+1], scans=[160000])
        out = measure(r, [[0, 8000, 16000, 0], [0]*4], 19999*512, None)
        self.assertEqual((out['rank'], out['hit'], out['any_peak']), (2, 1, .5))

    def test_collision_and_missing(self):
        a = dict(rank=2, access=3, hit=0, path=0, peak=0, any_peak=1)
        self.assertEqual(compare([a], [a])['shared_errors'], 1)
        b = dict(a, access=None)
        self.assertIsNone(compare([a], [b])['access'])
        self.assertEqual(compare([a], [b])['shared_errors'], 0)
        self.assertFalse(compare([a], [a])['any_peak'])
