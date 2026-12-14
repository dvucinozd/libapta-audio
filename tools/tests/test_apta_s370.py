# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s370_phase import attribution, compare, timing
from apta_s370_trace import parse


class PhaseAuditTests(unittest.TestCase):
    def setUp(self):
        self.grid = list(range(0, 40000, 500))
        self.middle = [t + 250 for t in self.grid]

    def test_midpoint_and_clock_direction(self):
        dat = [t + 90 for t in self.middle]
        result = compare(self.grid, dat, 90, 40000, [self.middle, self.middle])
        self.assertEqual({k for k, v in result.items() if v['both']}, {'middle', 'aligned'})

    def test_disagreement(self):
        result = compare(self.grid, self.grid, 0, 40000, [self.grid, self.middle])
        self.assertFalse(any(v['both'] for v in result.values()))

    def test_local_loss(self):
        events = self.grid[:70] + self.middle[70:]
        result = timing(events, self.grid, 40000)
        self.assertGreater(result['whole'], .8)
        self.assertFalse(result['passed'])

    def test_boundaries(self):
        self.assertTrue(timing([t+70 for t in self.grid], self.grid, 40000)['passed'])
        with self.assertRaises(ValueError):
            timing([0, 0], self.grid, 40000)

    def test_rejected_rival(self):
        trace = parse('peak 48 50\nsupport 2 2\nproduct 1\n'
                      'peak 22 50\nsupport 0.9 2\nproduct 0\nwinner 48 50 24000')
        self.assertFalse(trace['peaks'][0]['midpoint'])
        self.assertTrue(trace['peaks'][1]['midpoint'])
        self.assertEqual(trace['peaks'][1]['product'], 0)
        self.assertEqual(attribution(trace), 'weak')
        trace['peaks'][1]['support'] = [[1.3, 3]]
        self.assertEqual(attribution(trace), 'relative')
        trace['peaks'][1]['product'] = .4
        self.assertEqual(attribution(trace), 'outscored')
        trace['peaks'][1]['midpoint'] = False
        self.assertEqual(attribution(trace), 'no midpoint')
        with self.assertRaises(ValueError):
            parse('peak 0 50\nproduct 0\nwinner 0 50 24000')
