# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import unittest

from apta_s415_votes import inspect, majority, joint
from apta_s415_score import impact, passes


class LocalVotes(unittest.TestCase):
    def test_octaves(self):
        for factor, label in ((.5, 'half'), (1, 'original'), (2, 'double')):
            beats = [i/(2*factor) for i in range(int(50*factor))]
            x = inspect([beats, beats], 25, 120)
            self.assertEqual(x['paired'], [label, label])
            self.assertEqual(x['decision'], label)

    def test_coverage(self):
        beats = list(range(24))
        x = inspect([beats, beats[:12]+[24]], 24, 60)
        self.assertEqual(x['paired'], ['original', 'missing'])
        self.assertEqual(x['decision'], 'abstain')
        self.assertEqual(inspect([beats, beats], 24, 100)['decision'], 'abstain')
        self.assertEqual(joint('half', 'double'), 'conflict')
        self.assertEqual(joint('half', 'outside'), 'outside')
        self.assertEqual(majority(['half', 'half', 'missing', 'conflict']), 'abstain')
        with self.assertRaises(ValueError):
            inspect([[1, 1], []], 24, 60)

    def test_impact(self):
        self.assertEqual(impact('half', 24000, 120), 'fix')
        self.assertEqual(impact('double', 12000, 120), 'lost')
        self.assertEqual(impact('original', 12000, 60), 'wrong')
        self.assertEqual(impact('original', 12000, None), 'unverified')
        self.assertEqual(impact('abstain', 12000, 60), 'abstain')
        self.assertFalse(passes(Counter()))
        self.assertTrue(passes(Counter(fix=1)))
        for key in ('unverified', 'wrong', 'lost'):
            self.assertFalse(passes(Counter(fix=1, **{key: 1})))
