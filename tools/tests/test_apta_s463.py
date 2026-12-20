# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s463_advance import advance, metrics, predict, verdict


class AdvanceTest(unittest.TestCase):
    def test_interpolation(self):
        times = list(range(0, 13000, 500))
        self.assertEqual(advance(times, 500), 24)
        self.assertIsNone(advance(times, 501))
        times[-1] += 500
        self.assertEqual(advance(times, 250), 23.75)
        self.assertIsNone(advance(times[:5]+times[12:], 0))

    def test_predictions(self):
        self.assertEqual(predict([120]*5), [24, 24])
        self.assertEqual(predict([120, 120, 140, 120, 120]), [24, 25])
        self.assertIsNone(predict([120, 120, None, 120, 120]))

    def test_gate(self):
        t = dict(eligible=34, better=18)
        self.assertEqual(verdict(t, metrics([(1, .49)])), 'investigate')
        self.assertEqual(verdict(t, metrics([(.49, .5)])), 'close')
        t['better'] = 17
        self.assertEqual(verdict(t, metrics([(1, .49)])), 'close')
