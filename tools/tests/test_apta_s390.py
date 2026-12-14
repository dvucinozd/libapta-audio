# SPDX-License-Identifier: Apache-2.0
import json
import unittest

import numpy as np

from apta_s390_capture import analyze, veto
from apta_s390_score import gate


class WholeTrack(unittest.TestCase):
    def test_octave_and_rate(self):
        self.assertEqual(veto(8800, (88, -.02)), 8800)
        self.assertEqual(veto(17600, (88, .02)), 17600)
        self.assertEqual(veto(17600, (88, -.02)), 0)
        self.assertEqual(veto(8800, (90, -.02)), 0)
        self.assertEqual(veto(8800, (88, -.009)), 0)
        self.assertEqual(veto(0, (88, .1)), 0)

    def test_broadband_pulses_cannot_establish_spectral_contrast(self):
        x = np.zeros((9000, 8))
        x[::128] = 4
        x[64::128] = 1
        result = analyze(x)
        self.assertTrue(result['paired'])
        self.assertEqual(result['parts'], json.loads(json.dumps(result['parts'])))
        self.assertEqual(result['cues'][0][1], 0)
        self.assertEqual(result['joint'], 0)
        self.assertEqual(result, analyze(x+3))

    def test_veto_and_exclusions(self):
        rows = [dict(group=g, matched=True, before='absent', paired='correct',
                     joint='correct') for g in ('slow', 'fast') for _ in range(8)]
        self.assertTrue(gate(rows))
        for before, paired, joint in [('absent', 'correct', 'absent'),
                                      ('absent', 'unknown', 'unknown'),
                                      ('half', 'half', 'absent')]:
            self.assertFalse(gate(rows+[dict(group='slow', matched=False, before=before,
                                             paired=paired, joint=joint)]))
