# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import unittest

from apta_s427_capture import select
from apta_s427_score import evaluate, passed


class SecondScan(unittest.TestCase):
    def test_boundary_and_third_shadow(self):
        for second in (118800, 121200):
            result = select([12000, 6000], [80000, second, 60000])
            self.assertEqual(result['value'], 12000)
            self.assertTrue(result['third'])
        self.assertFalse(select([12000], [80000, 121201])['value'])

    def test_rival_blocks(self):
        self.assertFalse(select([12000, 6000], [60000, 120000])['value'])
        self.assertFalse(select([12000, 6000], [120000, 60000])['value'])

    def test_missing(self):
        self.assertFalse(select([], [60000, 120000])['value'])
        self.assertFalse(select([12000], [120000])['value'])

    def test_local_grade_separate_from_scan(self):
        scans = [80000, 122000]
        rates = [12100]
        row = dict(first=scans[0], scans=scans, rates=rates, **select(rates, scans))
        c = evaluate(row, [(0, 500, 4)])
        self.assertEqual(c['fixed'], 1)
        self.assertEqual(c['scan2_other'], 1)

    def test_external_fix_and_veto(self):
        groups = dict(S356=Counter(fixed=1), S386=Counter(confirmed=1))
        self.assertFalse(passed(groups))
        groups['S386']['fixed'] += 1
        self.assertTrue(passed(groups))
        for key in ('unknown', 'half', 'double', 'other'):
            self.assertFalse(passed(dict(groups, S402=Counter([key]))))
