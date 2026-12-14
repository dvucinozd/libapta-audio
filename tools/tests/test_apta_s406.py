# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s406_capture import peaks
from apta_s406_score import assess, bounds, reachable


class LagCompetition(unittest.TestCase):
    def test_ties_and_edges(self):
        self.assertEqual(peaks([1, 1, 0, 3, 0, 1]), [22, 19, 24])
        self.assertEqual(peaks([-2, 0, 0]), [])
        with self.assertRaises(ValueError):
            peaks([float('nan')])

    def test_access_and_hit(self):
        n = 8438
        self.assertEqual(bounds(n, 47), [701, 736])
        self.assertTrue(reachable(n, 47, 120))
        self.assertFalse(reachable(n, 47, 180))
        raw, weighted = [0]*122, [0]*122
        raw[28], raw[75] = .5, .6
        weighted[28], weighted[75] = .5, .2
        p = dict(raw=raw, weighted=weighted,
                 scans=[[47, 701, 736, 720, 120000], [94, 351, 368, 360, 59999]])
        self.assertEqual(assess(p, n, 60), dict(raw=1, weighted=2, hit=2, shifted=True))
        self.assertEqual(assess(p, n, 180)['weighted'], 0)
        self.assertEqual(assess(p, n, None), {})
