# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import unittest

from apta_s424_score import outcome, passed, replay


class Windows(unittest.TestCase):
    def test_partial_uses_first(self):
        for v in ([0, 120, 120.3, 0], [120, 120.3, 120.5, 0]):
            self.assertEqual(replay(v, 120700), 120700)

    def test_full_uses_mean(self):
        self.assertEqual(replay([119.5, 120, 120, 120.5], 120700), 120000)

    def test_all_supported_required(self):
        for v in ([0, 0, 120, 0], [120, 120, 122, 0], [120, 120, 120, 122]):
            self.assertEqual(replay(v, 120000), 0)

    def test_controls(self):
        self.assertEqual(outcome(10000, 0, []), 'lost')
        self.assertEqual(outcome(10000, 10001, []), 'changed')
        self.assertEqual(outcome(0, 12000, []), 'unknown')
        self.assertEqual(outcome(0, 12000, [(0, 500, 4)]), 'correct')

    def test_external_gain_and_veto(self):
        self.assertFalse(passed({'S356': Counter(correct=1)}))
        self.assertTrue(passed({'DJ': Counter(correct=1, kept=10)}))
        for bad in ('lost', 'unknown', 'changed', 'half', 'double', 'other'):
            self.assertFalse(passed({'DJ': Counter(correct=1), 'S356': Counter([bad])}))
