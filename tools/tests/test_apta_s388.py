# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s388_capture import analyze
from apta_s388_score import apply, gate


def pattern(period):
    x = np.zeros((12000, 2))
    x[::2*period, 0] = 1
    x[period::2*period, 1] = 1
    return x


class Alternating(unittest.TestCase):
    def test_octaves(self):
        for period, correct, wrong in [(35, 17140, 8570), (70, 8570, 17140)]:
            x = pattern(period)
            self.assertFalse(analyze(x, correct)['veto'])
            self.assertTrue(analyze(x, wrong)['veto'])
            self.assertTrue(analyze(x*[1, .01], wrong)['veto'])

    def test_silence_and_shared_attacks(self):
        x = pattern(35)
        self.assertFalse(analyze(x*0, 8570)['veto'])
        x[:, 1] = x[:, 0]
        self.assertFalse(analyze(x, 8570)['veto'])

    def test_quarter_consensus(self):
        x = pattern(35)
        x[:3000] = 0
        self.assertTrue(analyze(x, 8570)['veto'])
        x[:6000] = 0
        self.assertFalse(analyze(x, 8570)['veto'])

    def test_immutable(self):
        p = dict(pcm='a', paired=8700, raw='old', reason='bypass')
        r = dict(pcm='a', paired=8700, raw='old', veto=False)
        self.assertEqual(apply(p, r), p)
        for change in (dict(raw='new'), dict(veto=True), dict(paired=17400)):
            with self.assertRaises(ValueError):
                apply(p, dict(r, **change))

    def test_gate(self):
        labels = ['correct']*13+['absent']*6+['half', 'double']
        rows = [dict(prior='absent', matched=True, before=x,
                     after='correct' if x == 'correct' else 'absent') for x in labels]
        self.assertTrue(gate(rows))
        self.assertFalse(gate(rows[:-1]+[dict(rows[-1], after='double')]))
        self.assertFalse(gate([dict(rows[0], after='absent')]+rows[1:]))
