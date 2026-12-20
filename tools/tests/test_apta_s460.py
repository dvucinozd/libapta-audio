# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s460_local import distance, fold, stats, supported


class LocalSupportTest(unittest.TestCase):
    def test_fold(self):
        bins = np.zeros((1125, 2))
        bins[4::45] = 1
        p = fold(bins, 0, 125)
        self.assertTrue(supported(p))
        self.assertFalse(p['ambiguous'])
        self.assertAlmostEqual(p['phase'], 4/45)
        q = fold(bins[281:], 281, 125)
        self.assertAlmostEqual(distance(p, q, 7.5), 0)
        self.assertFalse(supported(fold(np.ones_like(bins), 0, 125)))
        self.assertIsNone(fold(bins*0, 0, 125))

    def test_midpoint(self):
        a = dict(rate=120, phase=.95)
        b = dict(rate=121, phase=.05)
        self.assertAlmostEqual(distance(a, b, 6), 0)
        self.assertGreater(distance(a, b, 18), 50)

    def test_support(self):
        rows = [dict(path=None, local=None, **{'global': None}) for _ in range(5)]
        p = dict(rate=120, phase=.5, height=2, ambiguous=False)
        rows[0]['global'] = rows[4]['global'] = p
        c = stats(rows)
        self.assertEqual((c['missing'], c['global_3s_pairs'], c['global_12s_within50']), (5, 0, 1))
