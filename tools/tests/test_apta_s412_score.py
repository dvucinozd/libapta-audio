# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s379_score import rate
from apta_s412_score import support


class Support(unittest.TestCase):
    def test_octaves_and_controls(self):
        self.assertEqual(support([120, 120], 60, 120), 'chart')
        self.assertEqual(support([60, 60], 60, 120), 'proposal')
        self.assertEqual(support([120, 60], 60, 120), 'no consensus')
        self.assertEqual(support([120, 120], 120, 120), 'both')
        self.assertEqual(support([120, None], 120, 120), 'unsupported')

    def test_unknown_stays_ungraded(self):
        self.assertEqual(support([100, 101], 100, None), 'proposal')
        self.assertEqual(support([100, 101.1], 100, None), 'no consensus')
        self.assertEqual(support([None, 100], 100, None), 'unsupported')

    def test_event_coverage(self):
        events = [i/2 for i in range(120)]
        self.assertAlmostEqual(rate(events, 60), 120)
        self.assertIsNone(rate(events[:-30], 60))
