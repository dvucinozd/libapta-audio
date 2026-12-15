# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import unittest

from apta_s416_capture import slow
from apta_s416_score import impact, verdict


class Doubling(unittest.TestCase):
    def test_inclusion(self):
        self.assertEqual([slow(i) for i in [0, 9000, 10000, 10001]], [0, 9000, 10000, 0])

    def test_only_double(self):
        for decision in ('half', 'original', 'abstain'):
            self.assertEqual(impact(9000, decision, [(0, 1000/3, 4)]), 'unchanged')
        self.assertEqual(impact(9000, 'double', [(0, 1000/3, 4)]), 'fix')
        self.assertEqual(impact(9000, 'double', [(0, 2000/3, 4)]), 'lost')
        self.assertEqual(impact(9000, 'double', [(0, 500, 4)]), 'wrong')
        self.assertEqual(impact(9000, 'double', None), 'unverified')

    def test_veto(self):
        self.assertEqual(verdict(Counter(half=1, fix=1)), 'inconclusive')
        self.assertEqual(verdict(Counter(half=1, correct=1)), 'reject')
        c = Counter(half=1, correct=1, fix=1)
        self.assertEqual(verdict(c), 'pass')
        for k in ('lost', 'wrong', 'unverified'):
            self.assertEqual(verdict(c+Counter({k: 1})), 'reject')
