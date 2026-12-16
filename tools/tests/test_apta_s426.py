# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s426_pairs import pairs
from apta_s426_score import compare, match


def control(*rates):
    return dict(chosen=9000, rivals=[dict(rate=r, gaps=dict(first=0)) for r in rates])


class Rivals(unittest.TestCase):
    def test_relative_boundary(self):
        self.assertIsNotNone(match(7000, 14000, control(18360)))
        self.assertIsNone(match(7000, 14000, control(18361)))
        self.assertIsNone(match(7000, 14000, control(4500)))

    def test_tie_earlier_rank(self):
        self.assertEqual(match(7000, 14000, control(18100, 17900))['rate'], 18100)

    def test_signed_gaps(self):
        row = dict(choice=8000, rates=[8000, 16000], first=160000)
        rival, = pairs(row, [[16000, 8000, 16000, 0], [0, 0, 0, 0]], [160000, 80000])
        self.assertEqual(rival['gaps'], dict(path=.5, peak=-.5, any_peak=0,
                                             first=1, rank=-1, native=0))

    def test_missing_and_reuse(self):
        a = (7000, dict(rate=14000, gaps=dict(first=1)))
        b = (7000, dict(rate=10500, gaps=dict(first=1)))
        out = compare([a, a, b], [control(18000)])
        self.assertEqual(out['counts']['used'], 1)
        self.assertEqual(out['counts']['unmatched'], 1)
        self.assertEqual(out['signals']['first']['above'], 2)

    def test_inside(self):
        a = (7000, dict(rate=14000, gaps=dict(first=0)))
        out = compare([a], [control(18000), control(18000)])
        self.assertEqual(out['signals']['first']['inside'], 1)
