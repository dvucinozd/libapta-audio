# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s371_drift import analyze, unwrap
from apta_s371_pulse import periodicity


class DriftTests(unittest.TestCase):
    def test_flux_period(self):
        x = np.zeros(1500)
        x[::48] = 1
        self.assertAlmostEqual(periodicity(x, 126)['bpm'], 125)
        self.assertIsNone(periodicity(x[:100], 126))
        self.assertIsNone(periodicity(np.zeros(1500), 126))

    def setUp(self):
        self.grid = list(range(0, 256000, 500))

    def test_constant_rate_error_and_gap(self):
        events = [i*501 for i in range(512)]
        other = events[:100]+events[101:]
        result = analyze(self.grid, [events, other], 256000)
        self.assertEqual(result['verdict'], 'constant compatible')
        self.assertEqual(result['models'][1]['skipped'], 1)
        self.assertGreater(result['blocks'][-1]['models'][0]['offset'], 480)

    def test_coherent_time_change(self):
        events = [round(t+200*np.sin(t/24000)) for t in self.grid]
        result = analyze(self.grid, [events, events], 256000)
        self.assertEqual(result['verdict'], 'nonlinear')

    def test_unsupported(self):
        for other in ([], self.grid[::2], [t+250 for t in self.grid]):
            result = analyze(self.grid, [self.grid, other], 256000)
            self.assertEqual(result['verdict'], 'unsupported')
        with self.assertRaises(ValueError):
            unwrap([0, 500, 300], 500)
