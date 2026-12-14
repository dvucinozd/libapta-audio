# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s375_octave import bands, decide, evidence, fallback, route
from apta_s375_score import gate, scaled


class OctaveTests(unittest.TestCase):
    def test_scoring_and_veto(self):
        truth = list(range(0, 60000, 500))
        paths = [60]*17
        half = scaled(paths, 1, truth, 60000)
        correct = scaled(paths, 2, truth, 60000)
        self.assertTrue(correct['passed'])
        self.assertFalse(half['passed'])
        fixed = dict(name='music', preserved=False, known=True, factor=2,
                     baseline=half, candidate=correct)
        live = dict(fixed, name='live', baseline=correct, factor=1)
        rows = [live]*24+[fixed]
        self.assertTrue(gate(rows)['passed'])
        self.assertFalse(gate(rows+[dict(live, candidate=None, factor=None)])['passed'])
        self.assertFalse(gate(rows+[dict(fixed, candidate=half)])['passed'])
        self.assertFalse(gate(rows+[dict(fixed, known=False, baseline=None,
                                       candidate=None)])['passed'])

    def test_existing_tempo_never_reads_audio(self):
        for raw in ('result=2880000 48000 12000 0 0',
                    'beat=20 0 12000\nresult=2880000 48000 12000 4 1'):
            row = dict(raw=raw, pcm='unchanged')
            self.assertEqual(route(row, lambda: self.fail('unexpected decode')), row)

    def test_capture_gaps(self):
        paths = [None]*4+[120]*13
        self.assertEqual(fallback(None, paths, 60000)['reason'], 'coverage')
        self.assertEqual(fallback(None, [None, None]+[120]*15, 60000)['reason'], 'coverage')

    def test_winner(self):
        self.assertEqual(decide(np.array([[.4, .4, .3]])), (None, 'margin'))
        self.assertEqual(decide(np.array([[.1, .6, .2], [.4, .1, .2]])), (None, 'votes'))
        self.assertEqual(decide(np.array([[.1, .6, .2]])), (1., 'selected'))
        self.assertEqual(decide(np.array([[.1, .6, .2]]*4+[[.1, -1, .2]])), (None, 'range'))

    def test_repeated_pattern_and_bounds(self):
        rng = np.random.default_rng(42)
        # A two-second loop alone gives no internal beat cue. This exposes
        # the half-rate bias when two and four periods match the same loop.
        loop = np.tile(rng.normal(size=(200, 8)), (6, 1))
        self.assertGreater(evidence(loop, 120)[1][0], evidence(loop, 120)[1][1])
        z = np.tile(rng.normal(size=(50, 8)), (24, 1))
        for bpm, factor in ((60, 2.), (120, 1.), (240, .5)):
            scores = evidence(z, bpm)[1]
            self.assertEqual(decide(scores[None])[0], factor)
        self.assertEqual(evidence(z, 40)[1][0], -1)
        self.assertEqual(evidence(z, 300)[1][-1], -1)
        self.assertEqual(bands(bytes(48000*4)).shape, (97, 8))
