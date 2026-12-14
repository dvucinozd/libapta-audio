# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s387_capture import decide, evidence
from apta_s387_score import matched, gate


class Octaves(unittest.TestCase):
    def test_patterns(self):
        for lag, expected in [(140, 17140), (280, 8570), (70, 0)]:
            x = np.zeros((4200, 8))
            x[::lag] = 1
            self.assertEqual(decide([evidence(x)]*4), expected)
        self.assertEqual(decide([evidence(np.zeros((4000, 8)))]*4), 0)

    def test_disagreement(self):
        self.assertEqual(decide([(87, .1)]*2+[(87, -.1)]*2), 0)
        self.assertEqual(decide([(87, .1)]*2+[(92, .1)]*2), 0)
        self.assertEqual(decide([(87, .02)]*3+[(87, -.3)]), 17400)

    def test_pairing(self):
        self.assertTrue(matched(87, 174, 87))
        self.assertFalse(matched(86.3, 175.5, 87))
        self.assertFalse(matched(None, 174, 87))

    def test_veto(self):
        rows = [dict(group=g, matched=True, before='absent', after='correct')
                for g in ('slow', 'fast') for _ in range(8)]
        self.assertTrue(gate(rows))
        self.assertFalse(gate(rows[:-1]))
        self.assertFalse(gate(rows+[dict(rows[0], matched=False, after='unknown')]))
        self.assertFalse(gate(rows+[dict(rows[0], before='half')]))
