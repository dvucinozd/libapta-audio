# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_phase_overlap import Delivery
from apta_s372_track import path, track
from apta_s372_score import compare, gate


class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.grid = np.arange(250, 256000, 500)
        self.d = Delivery(12000, 4, tuple((int(t), i % 4, 12000)
                                          for i, t in enumerate(self.grid)))

    def test_constant_and_missing(self):
        x = np.zeros(25600)
        self.assertEqual(track(self.d, x, 256000)[1]['reason'], 'low support')
        x[23::50] = 1
        self.assertEqual(track(self.d, x, 256000)[0], self.d)
        self.assertEqual(track(Delivery(0, 0, ()), x, 256000)[1]['reason'], 'short')

    def test_modulated(self):
        times = self.grid+150*np.sin(np.arange(len(self.grid))*.065)
        x = np.zeros(25600)
        x[np.rint((times-20)/10).astype(int)] = 1
        # Isolated single-bin spikes lose eight-cycle correlation under modulation.
        self.assertEqual(track(self.d, x, 256000)[1]['reason'], 'low support')
        x = np.convolve(x, [.2, .6, 1, .6, .2], mode='same')
        out, info = track(self.d, x, 256000)
        self.assertEqual(info['reason'], 'adapted')
        self.assertEqual([b[1] for b in out.beats], [b[1] for b in self.d.beats])
        adjusted = np.array([b[0] for b in out.beats])
        self.assertLess(np.median(abs(adjusted-times)), 15)
        self.assertLessEqual(max(abs(np.diff(adjusted)-500)), 20)
        self.assertEqual(track(self.d, x, 256000)[0], out)

    def test_gap_and_edges(self):
        grid = np.arange(0, 5000, 500)
        valid = np.ones(10, dtype=bool)
        valid[3:7] = False
        reward = np.zeros((10, 201))
        reward[:3, 98] = 4
        reward[7:, 105] = 4
        delta, _ = path(grid, reward, valid, 500, 4501)
        self.assertGreaterEqual(delta[0], 0)
        self.assertLessEqual(delta[-1], 0)
        self.assertEqual(len(set(delta[2:7])), 1)

    def test_fallback_identity(self):
        record = dict(beats=list(self.d.beats), info=dict(reason='rate gate'))
        self.assertEqual(compare(self.d, record, 256000), self.d)
        record['beats'][0] = (251, 0, 12000)
        with self.assertRaises(ValueError):
            compare(self.d, record, 256000)

    def test_vetoes_are_paired(self):
        good = dict(grid_ok=True, joint=True)
        bad = dict(grid_ok=False, joint=False)
        m = dict(passed=True, whole=.90)
        n = dict(passed=False, whole=.60)
        target = dict(group='drift', changed=True, dat=[bad, bad], models=[[n, m], [n, m]])
        self.assertFalse(gate([target]))
        control = dict(group='control', changed=True, dat=[good, bad], models=[[m, n]])
        self.assertEqual(len(gate([target, control])), 4)
        target['models'][0] = [m, m]
        self.assertEqual(gate([target])['target missed'], 1)
