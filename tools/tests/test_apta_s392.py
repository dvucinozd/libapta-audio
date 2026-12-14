# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s392_range import TARGETS, common, scale, validate


class RangeAudit(unittest.TestCase):
    def test_scale_in_centibpm(self):
        for bpm in (18200, 18400, 18800):
            for target in TARGETS:
                hz, rate = scale(bpm, target)
                self.assertLess(abs(rate-target*100), .2)
                self.assertEqual(hz < 48000, target*100 < bpm)

    def test_missing_and_duplicate(self):
        rows = [dict(name=(i,t), pcm=(i,t), source=i, target=t)
                for i in range(4) for t in TARGETS]
        validate(rows)
        with self.assertRaises(ValueError):
            validate(rows[:-1])
        rows[0]['target'] = 179
        with self.assertRaises(ValueError):
            validate(rows)

    def test_midpoint_does_not_decide(self):
        rows = [dict(target=t, vote='chart' if t < 180 else 'candidate') for t in TARGETS]
        rows[2]['vote'] = 'unknown'
        self.assertTrue(common(rows))
        rows[1]['vote'] = 'candidate'
        self.assertFalse(common(rows))
