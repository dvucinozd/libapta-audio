# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s378_flanks import inspect, profile, runs, vetoes
from apta_s378_score import apply_vetoes, score_gap


class FlankTests(unittest.TestCase):
    def test_selective_fill_and_scoring(self):
        side = dict(phase=.1, count=20, strength=1, parity=.8, midpoint=.1)
        path = [None]+[120]*7+[None]+[120]*8
        proposal = dict(median=120, out=[120]*17)
        edge = dict(start=0, stop=1, sides=[None, side], veto=['edge'])
        middle = dict(start=8, stop=9, sides=[side, side], veto=[])
        out = apply_vetoes(path, proposal, [edge, middle])
        self.assertEqual(out, [None]+[120]*16)
        truth = list(range(0, 60000, 500))
        self.assertEqual(score_gap(middle, out, truth, 60000)['counts']['ok'], 1)
        self.assertEqual(score_gap(middle, out, None, 60000)['counts'], {'unknown': 1})
        with self.assertRaises(ValueError):
            apply_vetoes(path, proposal, [dict(edge, veto=[]), middle])

    def test_pulses(self):
        env = np.zeros((1197, 2))
        env[18::50] = 1
        left = profile(env, 0, 120)
        right = profile(env, 1200, 120)
        self.assertEqual(vetoes([left, right], [120]*2, 120), [])
        slow = profile(env, 0, 60)
        fast = profile(env, 0, 240)
        self.assertIn('subdivision', vetoes([slow, slow], [60]*2, 60))
        self.assertIn('alternating', vetoes([fast, fast], [240]*2, 240))
        self.assertIn('weak', vetoes([profile(env*0, 0, 120), None], [120, None], 120))

    def test_circular_phase(self):
        a = dict(phase=.97, count=20, strength=1, parity=.8, midpoint=.1)
        self.assertFalse(vetoes([a, dict(a, phase=.05)], [120]*2, 120))
        self.assertEqual(vetoes([a, dict(a, phase=.25)], [125, 120], 120), ['phase', 'rate'])
        self.assertEqual(vetoes([None, a], [None, 120], 120), ['edge'])

    def test_union_is_excluded(self):
        path = [120]*4+[None]*2+[120]*4
        self.assertEqual(list(runs(path)), [(4, 6)])
        pcm = bytearray(39*48000*4)
        baseline = inspect(pcm, path, 120)
        pcm[12*192000:27*192000] = bytes([123])*(15*192000)
        self.assertEqual(inspect(pcm, path, 120), baseline)
        self.assertNotIn('edge', baseline[0]['veto'])
