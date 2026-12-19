# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s448_score import diagnose, model_votes, support


class PulseAudit(unittest.TestCase):
    ref = list(range(0, 40000, 500))

    def test_constant_delay(self):
        r = diagnose([t+110 for t in self.ref], self.ref, 40000)
        self.assertFalse(r['original']['passed'])
        self.assertFalse(r['drift'] or r['midpoint'])
        self.assertTrue(r['constant'])

    def test_half_cycle_crossing_is_not_a_period_of_drift(self):
        grid = [t+240+i//4 for i, t in enumerate(self.ref)]
        r = diagnose(grid, self.ref, 40000)
        self.assertLess(abs(r['offsets'][-1]-r['offsets'][0]), 20)
        self.assertTrue(r['midpoint'] and r['constant'])
        self.assertFalse(r['drift'])

    def test_real_drift_not_wrapped(self):
        grid = list(range(0, 40000, 508))
        r = diagnose(grid, self.ref, 40000)
        self.assertTrue(r['drift'])
        self.assertFalse(r['constant'])
        self.assertGreater(r['offsets'][-1], 500)

    def test_missing_first_reference_index(self):
        r = diagnose(self.ref[2:], self.ref, 40000)
        self.assertEqual(r['offsets'], [0]*4)

    def test_two_models_required(self):
        alt = [t+250 for t in self.ref]
        r = support(model_votes([self.ref, alt], self.ref, alt, 40000))
        self.assertFalse(any(r.values()))
        r = support(model_votes([alt, alt], self.ref, alt, 40000))
        self.assertFalse(r['grid'])
        self.assertTrue(r['middle'] and r['reference'])
