# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s402_capture import quiet
from apta_s402_score import passes, slowdowns


class Transfer(unittest.TestCase):
    def test_quiet_needs_both_sides(self):
        self.assertEqual(quiet([1]*8+[.06]*4+[1]*8), [8])
        for end in (0, .5):
            self.assertFalse(quiet([1]*8+[.06]*4+[end]*8))
        self.assertFalse(quiet([1]*8+[0]*4+[1]*7))

    def test_slow_intervals(self):
        spans = [(0, 13000, 80), (13000, 60000, 100), (60000, 66000, 95),
                 (66000, 72000, 90), (72000, 74000, 96), (74000, 85999, 85)]
        self.assertEqual(slowdowns(spans), [(60000, 72000)])

    def test_gates(self):
        stable = dict(state='proposal', before='correct', after='correct',
                      quiet=True, slow=0, hits=0)
        slow = dict(stable, before='unknown', after='withheld', slow=1, hits=1)
        self.assertTrue(passes([stable, slow]))
        for change in (dict(state='absent'), dict(hits=0), dict(after='unknown')):
            self.assertFalse(passes([stable, dict(slow, **change)]))
        self.assertFalse(passes([dict(stable, after='withheld'), slow]))
