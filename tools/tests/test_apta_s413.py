# SPDX-License-Identifier: Apache-2.0
from itertools import accumulate
import unittest

from apta_s413_intervals import inspect
from apta_s413_score import summarize


def trace(intervals):
    return inspect(list(accumulate(intervals, initial=0)), sum(intervals))


class Intervals(unittest.TestCase):
    def test_isolated(self):
        events = [i/2 for i in range(120) if i != 15]
        original = events.copy()
        x = inspect(events, 60)
        self.assertEqual(events, original)
        self.assertEqual((x['gap'], x['split']), (1, 0))
        self.assertIsNone(x['before'])
        self.assertAlmostEqual(x['after'], 120)
        events.insert(15, 7.5)
        events.insert(16, 7.75)
        y = inspect(events, 60)
        self.assertEqual((y['gap'], y['split']), (0, 1))
        self.assertAlmostEqual(y['after'], 120)

    def test_flanks_and_switch(self):
        self.assertEqual(trace([1]*4+[2]+[1]*4)['gap'], 1)
        self.assertEqual(trace([1]*3+[2]+[1]*4)['gap'], 0)
        self.assertFalse(trace([1]*8+[2]*7)['switch'])
        for a, b in ((1, 2), (2, 1)):
            x = trace([a]*8+[b]*8)
            self.assertTrue(x['switch'])
            self.assertFalse(x['drift'] or x['gap'] or x['split'])

    def test_drift(self):
        for seq in ([100, 102, 104, 106], [106, 104, 102, 100]):
            self.assertTrue(trace([v for v in seq for _ in range(8)])['drift'])
        self.assertFalse(trace([1]*40)['drift'])
        with self.assertRaises(ValueError):
            inspect([0, 1, 1], 2)

    def test_losses_and_unknown(self):
        x = dict(gap=1, split=0, switch=False, drift=False)
        row = dict(streams=[dict(x, before=90, after=None), dict(x, before=None, after=90)])
        prior = dict(group='unknown', rates=[90, None])
        counts = summarize([row], [prior])
        self.assertEqual(counts['beat_this stable unknown']['lost'], 1)
        self.assertEqual(counts['madmom unstable']['recovered'], 1)
        with self.assertRaises(ValueError):
            summarize([row], [dict(prior, rates=[None, None])])
