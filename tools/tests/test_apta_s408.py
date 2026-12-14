# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s408_capture import decide, ratio
from apta_s408_score import screen


class Ratios(unittest.TestCase):
    def test_inclusive_units(self):
        for v in (148500, 151500):
            self.assertEqual(ratio(10000, v), '3/2')
        self.assertEqual(ratio(10000, 151501), 'other')
        self.assertEqual(ratio(8000, 158400), '2/1')

    def test_competing_only(self):
        raw = 'track=input\nresult=1 48000 10000 0 0\n'
        a = dict(power=[.3], tempo=100000)
        b = dict(power=[.5], tempo=150000)
        self.assertEqual(decide(raw, [a, b])['ratio'], '3/2')
        self.assertEqual(decide(raw, [b, a])['ratio'], 'first')
        self.assertEqual(decide(raw, [a, b, b])['ratio'], 'tie')

    def test_replication(self):
        a = dict(kind='tempo', status='stable', ratio='3/2', native='other',
                 alternative='correct', slow=True)
        b = dict(a, ratio='2/1', native='correct', alternative='double')
        self.assertEqual(screen([a, b]*4)['verdict'], 'replicated')
        self.assertEqual(screen([a, b]*3)['verdict'], 'insufficient')
        self.assertEqual(screen([dict(a, alternative='other')])['verdict'], 'reject')
        self.assertFalse(screen([a, dict(b, slow=False)]*5)['enough'])
        for change in (dict(kind='grid'), dict(status='variable')):
            self.assertEqual(screen([dict(a, **change), b]*5)['verdict'], 'insufficient')
