# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s407_capture import select
from apta_s407_score import passes


class Power(unittest.TestCase):
    def test_strict_winner(self):
        a = dict(power=[.1]*5, stable=True, tempo=90000)
        b = dict(power=[.2]*5, stable=True, tempo=180000)
        self.assertEqual(select([a, b])['shadow'], 2)
        self.assertEqual(select([b, a])['shadow'], 0)
        for override in (dict(stable=False), dict(power=[.2]*4+[.1]),
                         dict(power=[.2]*4+[.01]), dict(tempo=300001)):
            self.assertFalse(select([a, dict(b, **override)])['shadow'])
        with self.assertRaises(ValueError):
            select([dict(a, power=[float('nan')]*5)])

    def test_gate(self):
        r = dict(dual=True, change=2, corrected=True, label='disputed', kind='tempo')
        self.assertTrue(passes([r]))
        self.assertFalse(passes([dict(r, dual=False)]))
        for override in (dict(label='unknown'), dict(kind='grid'), dict(corrected=False),
                         dict(label='correct')):
            self.assertFalse(passes([r, dict(r, **override)]))
