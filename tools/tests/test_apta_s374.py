# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s374_tempo import decode_run, estimate, RATES, transitions
from apta_s374_score import assess, label, metrics


class LocalTempoTests(unittest.TestCase):
    def test_scoring(self):
        windows = [dict(peaks=[60, 120], path=120)]*17
        out = assess(windows, list(range(0, 60000, 500)), 60000, None)
        self.assertEqual(out['fixed']['counts'], {'missing': 17})
        self.assertEqual(out['raw']['counts'], {'half': 17})
        self.assertTrue(out['top3']['passed'])
        self.assertTrue(out['path']['passed'])
        self.assertEqual(label(240, 120), 'double')
        self.assertEqual(label(102, 100), 'ok')

    def test_reference_gap(self):
        m = metrics([(0, 'missing'), (1, 'unknown'), (2, 'other'), (3, 'half')])
        self.assertEqual(m['longest'], 2)
        self.assertEqual(sum(m['counts'].values()), 3)
        self.assertFalse(metrics([(i, 'ok') for i in range(3)])['passed'])

    def test_constant_and_gap(self):
        env = np.zeros((4800, 2))
        env[:1200:50] = 1
        env[3600::40] = 1
        out = estimate(env, 48*48000)
        self.assertEqual(len(out), 13)
        self.assertEqual(out[0]['path'], 120)
        self.assertIsNone(out[6]['path'])
        self.assertEqual(out[-1]['path'], 150)
        self.assertEqual(out, estimate(env, 48*48000))

    def test_smoothing_and_limit(self):
        scores = [np.zeros(len(RATES)) for _ in range(3)]
        for s in scores:
            s[RATES == 120] = .7
        scores[1][RATES == 240] = 1
        edges = transitions()
        self.assertEqual(decode_run(scores, edges), [120]*3)
        scores[1][RATES == 240] = 10
        a, b, c = decode_run(scores, edges)
        self.assertLessEqual(max(a/b, b/a, c/b, b/c), 1.10)
