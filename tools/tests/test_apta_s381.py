# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s381_capture import encode
from apta_s381_score import grade, gate


class FinalTempoTests(unittest.TestCase):
    def test_numeric_only(self):
        win = dict(path=120.25, peaks=[60, 120.25], label='ignored', source='ignored')
        self.assertEqual(encode(100, [win]), '100 12025 6000 12025 0')

    def test_threshold(self):
        truth = list(range(0, 60000, 500))
        self.assertEqual(grade(12120, 12000, truth, 60000), 'correct')
        self.assertEqual(grade(12121, 12000, truth, 60000), 'wrong')
        self.assertEqual(grade(12000, None, truth, 60000), 'correct')
        self.assertEqual(grade(12000, None, None, 60000), 'unknown')

    def test_gate(self):
        good = dict(reason='accepted', name='full', after='correct')
        self.assertTrue(gate([good]))
        self.assertFalse(gate([]))
        for v in ['wrong', 'unknown']:
            self.assertFalse(gate([good, dict(good, after=v)]))
