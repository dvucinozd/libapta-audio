# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import unittest

from apta_s425_select import choose
from apta_s425_score import assess, passed


class Selection(unittest.TestCase):
    def test_lower_rank_and_boundary(self):
        self.assertEqual(choose([[6000, 12120, 6000, 0]]*8, [6000, 12000]), 12000)

    def test_one_offset_tied(self):
        windows = [[12000, 12000, 0, 0]]*7+[[12000, 0, 0, 0]]
        self.assertEqual(choose(windows, [12000]), 0)

    def test_empty_offset(self):
        self.assertEqual(choose([[0, 12000, 0, 0]]*3, [12000]), 0)

    def test_access_without_selection(self):
        c = assess(dict(first=60000, rates=[6000, 12000], choice=0), [(0, 500, 4)])
        self.assertEqual(c['access_2'], 1)
        self.assertEqual(c['available_unused'], 1)
        self.assertFalse(c['fixed'])

    def test_harm_and_veto(self):
        c = assess(dict(first=120000, rates=[6000], choice=6000), [(0, 500, 4)])
        self.assertEqual(c['harmed'], 1)
        groups = dict(S356=Counter(fixed=1), S386=Counter(fixed=1))
        self.assertTrue(passed(groups))
        groups['S386'].update(c)
        self.assertFalse(passed(groups))
