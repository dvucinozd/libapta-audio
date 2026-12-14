# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s373_score import evaluate, reference_type, verdict
from apta_s373_oracle import seed


class TransferTests(unittest.TestCase):
    def test_seed_extrapolates_to_file_bounds(self):
        d = seed(list(range(1050, 10000, 500)), 11000)
        self.assertEqual(d.bpm_x100, 12000)
        self.assertEqual([b[0] for b in d.beats], list(range(50, 11000, 500)))
        self.assertIsNone(seed([500]*30, 20000))
        self.assertIsNone(seed(list(range(0, 20000, 100)), 20000))

    def test_linear_clock_and_change(self):
        grid = list(range(0, 100000, 500))
        self.assertEqual(reference_type(grid), 'stable')
        self.assertEqual(reference_type(grid[:100]+[t+500 for t in grid[100:]]), 'variable')
        with self.assertRaises(ValueError):
            reference_type(grid+[0])

    def test_no_delivery(self):
        row = dict(n=4800000, raw='abstained', beats=[], info=dict(reason='short'))
        result = evaluate(row, list(range(0, 100000, 500)))
        self.assertEqual([s['whole'] for s in result['scores']], [0, 0])

    def test_no_pooling_and_veto(self):
        fail, ok = dict(passed=False), dict(passed=True)
        gain = dict(reference='variable', scores=[fail, ok], changed=True)
        stable = dict(reference='stable', scores=[ok, ok], changed=True)
        self.assertEqual(verdict(dict(live=[], music=[gain])), 'no qualifying gain')
        self.assertEqual(verdict(dict(live=[gain])), 'development pass')
        self.assertEqual(verdict(dict(live=[gain], baby=[stable])), 'stable regression')
        self.assertEqual(verdict(dict(live=[gain, dict(gain, scores=[ok, fail])])), 'lost grid')
        self.assertEqual(verdict(dict(live=[gain, dict(changed=True)])), 'unsupported change')
