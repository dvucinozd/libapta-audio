# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s429_score import project
from apta_s449_score import compare, conversion, direction


class AnchorAudit(unittest.TestCase):
    def test_seconds_and_bpm_round_trip(self):
        frame, staged, period = conversion(1.235, 123.45)
        self.assertEqual(frame, '59280')
        self.assertEqual(staged, '23329.283111')
        self.assertEqual(period, '23329.2831')
        with self.assertRaises(ValueError):
            conversion(-1, 120)

    def test_no_vote(self):
        for values in ([[1, 1]]*7, [[1, -1]]*8, [[0, 0]]*8, [[0, 1]]*8):
            self.assertEqual(direction(values), 'unknown')

    def test_local_reference_and_track_are_separate(self):
        ref = project(48000*40, 48000*10, 24000, 4)
        env = np.zeros((4000, 2))
        env[48::50] = 1
        for offset, phase, full in [(0, 'grid', 'first'), (250, 'middle', 'second')]:
            grid = [t+offset for t in ref.beats]
            result = compare(env, grid, ref, 10000, 500)
            self.assertEqual((result['anchor'], result['direct'], result['local'], result['full']),
                             (phase, 'first', 'first', full))

    def test_edge_and_quarter_veto(self):
        ref = project(48000*40, 0, 24000, 4)
        env = np.zeros((4000, 2))
        env[48:3000:50] = 1
        env[3023::50] = 1
        r = compare(env, ref.beats, ref, 0, 500)
        self.assertEqual(r['direct'], 'edge')
        self.assertEqual(r['quarter'], ['first']*3+['second'])
        self.assertEqual(r['full'], 'unknown')
