# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import unittest

from apta_s422_score import accepts, validate, verdict


class Partial(unittest.TestCase):
    def test_decision(self):
        self.assertTrue(accepts([99.5, 0, 100.5, 0]))
        self.assertTrue(accepts([100, 0, 100, 100]))
        for vals in ([100, 100, 102, 0], [100]*4, [0]*4, [110, 0, 0, 0]):
            self.assertFalse(accepts(vals))

    def test_replay(self):
        no = 'track=input\nabstained\n'
        row = dict(state='added', raw='track=input\nresult=1 48000 12000 0 0\n',
                   lines=['frequency false 120000', 'frequency true 119900',
                          'skip 0 quarter_edge', 'quarter 1 119.9', 'quarter 2 120.2',
                          'skip 3 quarter_energy', 'partial 120000', 'agreed 120000'])
        self.assertEqual(validate(row, no), ('added', 2))
        with self.assertRaises(ValueError):
            validate(row, row['raw'])
        row['lines'][4] = 'quarter 2 123'
        with self.assertRaises(ValueError):
            validate(row, no)

    def test_gate(self):
        self.assertFalse(verdict(Counter()))
        self.assertTrue(verdict(Counter(added=2, correct=2)))
        self.assertFalse(verdict(Counter(added=2, correct=1, unknown=1)))
