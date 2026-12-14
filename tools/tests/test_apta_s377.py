# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s377_stability import confirmation, decide, held_rate, route
from apta_s377_score import verdict


class StabilityTests(unittest.TestCase):
    def test_paired_gate(self):
        good, bad = dict(passed=True), dict(passed=False)
        live = dict(name='live', known=True, status='retain', path=good, candidate=good)
        fill = dict(live, name='full', path=bad, status='fill')
        passing = [live]*28+[fill, dict(status='bypass')]
        self.assertTrue(verdict(passing)['passed'])
        for veto in [dict(fill, known=False), dict(fill, candidate=bad),
                     dict(live, candidate=bad, status='unknown')]:
            self.assertFalse(verdict(passing+[veto])['passed'])

    def test_isolation(self):
        groups = [[90, 90], [120, 120], [120, 120], []]
        self.assertEqual(held_rate(groups, 0), 120)
        groups[0] = [180]*30
        self.assertEqual(held_rate(groups, 0), 120)
        self.assertIsNone(held_rate([[120]*20, [], [], []], 1))

    def test_pulse(self):
        x = np.zeros(1500)
        x[::50] = 1
        self.assertTrue(confirmation(x, 120))
        self.assertFalse(confirmation(x, 124))
        self.assertFalse(confirmation(np.zeros_like(x), 120))

    def test_fill_only_gaps(self):
        path = [None]*5+[120]*11+[129]
        r = decide(path, 60000, lambda _: [True]*3+[False])
        self.assertEqual(r['status'], 'fill')
        self.assertEqual(r['out'], [120]*16+[129])
        r = decide(path, 60000, lambda _: [True]*2+[False]*2)
        self.assertEqual(r['out'], [None]*17)

    def test_variable_and_bypass(self):
        def forbidden(*args):
            self.fail('unexpected PCM check')
        path = [120, 130]*8+[None]
        self.assertEqual(decide(path, 60000, forbidden)['out'], path)
        self.assertEqual(decide([None]*17, 60000, forbidden)['status'], 'unknown')
        for raw in ('result=2880000 48000 12000 0 0',
                    'beat=20 0 12000\nresult=2880000 48000 12000 4 1'):
            r = dict(pcm='same', raw=raw)
            self.assertEqual(route(r, r, forbidden), r)
