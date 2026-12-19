# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_rekordbox_grid import Delivery
from apta_s450_score import grade, meter, starts


class IndependentMeter(unittest.TestCase):
    def test_constant_quarter_signature_only(self):
        def signature(n, d):
            return f'<time><beats>{n}</beats><beat-type>{d}</beat-type></time>'
        for n in (3, 4):
            self.assertEqual(meter('<score>'+signature(n, 4)*2+'</score>'), n)
        self.assertIsNone(meter('<score>'+signature(3, 4)+signature(4, 4)+'</score>'))
        self.assertIsNone(meter('<score>'+signature(3, 8)+'</score>'))

    def test_pickup_and_end_are_not_downbeats(self):
        p = [(0., .833), (.5, 1.), (2., 2.), (3., 2.666)]
        self.assertEqual(starts(p, 3.1), [500, 2000])
        with self.assertRaises(ValueError):
            starts(p[:2]+p[-1:], 3.1)
        with self.assertRaises(ValueError):
            starts(p, 1.99)
        self.assertEqual(starts(p, 2.996), [500, 2000])

    def test_correct_numerator_wrong_rotation(self):
        truth = list(range(0, 12000, 1500))
        beats = tuple((500*i, (i+1) % 3, 12000) for i in range(24))
        g = grade(Delivery(12000, 3, beats), 3, truth, 12000)
        self.assertEqual((g['correct'], g['bar_pass'], g['both']), (1, 0, 0))

    def test_abstention(self):
        g = grade(Delivery(0, 0, ()), 4, [0, 2000], 4000)
        self.assertEqual((g['missing'], g['wrong'], g['bar_pass']), (1, 0, 0))
