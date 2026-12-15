# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s420_audit import classify


NO = 'track=input\nabstained\n'
BPM = 'track=input\nresult=1 48000 9000 0 0\n'
GRID = 'track=input\nbeat=0 0 9000\nresult=1 48000 9000 4 1\n'


class Inventory(unittest.TestCase):
    def test_fractional_clock(self):
        r = classify(BPM, [(0, 60000/135, 4)], None)
        self.assertEqual((r['ratio'], r['label']), ('2/3', 'other'))
        self.assertNotIn('ratio', classify(BPM, None, None))

    def test_keep_abstention(self):
        r = classify(NO, [(0, 1000/3, 4)], dict(path='resolved', raw=BPM))
        self.assertEqual((r['kind'], r['label'], r['retry']), ('absent', 'known', 'half'))
        self.assertEqual(classify(NO, None, None)['label'], 'unknown')
        self.assertEqual(classify(BPM, None, None)['kind'], 'tempo')

    def test_bypass(self):
        r = classify(GRID, [(0, 2000/3, 4)], dict(path='prior', raw=GRID))
        self.assertEqual((r['kind'], r['label']), ('grid', 'correct'))
        self.assertNotIn('retry', r)
        with self.assertRaises(ValueError):
            classify(GRID, None, dict(path='prior', raw=BPM))
        with self.assertRaises(ValueError):
            classify(NO, None, dict(path='resolved', raw=GRID))
