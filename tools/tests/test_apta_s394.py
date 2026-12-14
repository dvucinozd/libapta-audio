# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s394_capture import lanczos, precise, replay


class FractionalLags(unittest.TestCase):
    def test_integer_dc_and_boundaries(self):
        ac = np.cos(np.arange(617))
        q = np.array([[63., 100., 600.]])
        np.testing.assert_allclose(lanczos(q, ac), ac[q.astype(int)], atol=1e-14)
        np.testing.assert_allclose(lanczos(q-.4, np.ones(617)), 1, atol=1e-14)
        with self.assertRaises(ValueError):
            lanczos(q+1, ac)

    def test_fractional_sinusoid(self):
        q = np.arange(64.5, 600, 1)
        ac = np.cos(np.arange(617))
        self.assertLess(np.max(abs(lanczos(q, ac)-np.cos(q))), .003)

    def test_alternating_accents(self):
        x = np.zeros((6000, 1))
        x[::150] = 1
        x[75::150] = .05
        rate, contrast = precise(x)
        self.assertEqual(rate, 80)
        self.assertGreater(contrast, .02)
        self.assertEqual(precise(x*0)[1], 0)

    def test_replay_checks_raw(self):
        replay([dict(cues=[(88., -.1)])], [dict(cues=[[88., -.1]])])
        with self.assertRaises(ValueError):
            replay([dict(cues=[(88., -.1)])], [dict(cues=[[88., .1]])])
        replay([dict(raw='a', revised={})], [dict(raw='a')])
        with self.assertRaises(ValueError):
            replay([dict(raw='b', revised={})], [dict(raw='a')])
