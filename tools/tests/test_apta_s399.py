# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s399_consensus import choose, route
from apta_s399_score import assess


class Consensus(unittest.TestCase):
    def test_runner_and_silence(self):
        w = [9000, 18000, 9000, 0]
        blank = [0]*4
        rates = [9000, 18000]
        self.assertEqual(choose([w, w, blank]*4, rates), 18000)
        self.assertEqual(choose([w]*9+[blank]*3, rates), 0)
        self.assertEqual(choose([w]*9+[[9000, 9000, 18000, 0]]*3, rates), 0)
        self.assertEqual(choose([w]*8+[[9000, 9000, 18000, 0]], rates), 0)
        p = dict(raw='abstained', pcm='x', rates=rates, windows=[w]*12)
        for hit, expected in [('2', 'correct'), ('1', 'wrong'), ('unknown', 'unknown')]:
            self.assertEqual(assess(p, dict(prior=False, hit=hit), route(p)), (expected, 2))

    def test_bypass(self):
        p = dict(raw='result=1 48000 9500 0 0', pcm='x')
        self.assertEqual(assess(p, dict(prior=True), route(p)), ('prior', 0))
