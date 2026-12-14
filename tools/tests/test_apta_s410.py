# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s410_score import assess, summary


class Center(unittest.TestCase):
    def test_gate_and_rank(self):
        a = dict(scans=[[47, 701, 736, 720, 120000], [94, 351, 368, 360, 59999]],
                 scores=[-.1, .1, .3], admit=True)
        self.assertTrue(assess(a, 8438, 120)['passed'])
        self.assertEqual(assess(a, 8438, 60)['hit'], 2)
        self.assertFalse(assess(a, 8438, 60)['passed'])
        self.assertNotIn('passed', assess(a, 8438, None))
        control = assess(a, 8438, 120)
        weak = assess(dict(a, admit=False), 8438, 120)
        r = summary([dict(arms=dict(native=control, center=weak))], 'center')
        self.assertEqual((r['lost'], r['weak'], r['first'], r['top3']), (1, 1, 1, 1))

    def test_no_positive_peak(self):
        r = assess(dict(scans=[], scores=[-.1], admit=False), 8438, 120)
        self.assertFalse(r['access'] or r['passed'] or r['hit'])
