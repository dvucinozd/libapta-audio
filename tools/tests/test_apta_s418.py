# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import unittest

from apta_s418_capture import parse
from apta_s418_score import compare, passes


class Power(unittest.TestCase):
    def test_strict_both_and_floor(self):
        hit = 'power 1 12 1'
        for other in ['power 12 12 1', 'power 1 11 1', 'power 0 0 0']:
            result = parse([hit, other, 'window 1125 false', 'double false'], 576000, 9000)
            self.assertFalse(result['flag'])
        self.assertTrue(parse([hit, hit, 'window 1125 true', 'double true'], 576000, 9000)['flag'])
        self.assertFalse(parse([hit, hit, 'window 1125 false', 'double false'], 576000, 15001)['flag'])
        with self.assertRaises(ValueError):
            parse([hit, hit, 'window 1125 true', 'double false'], 576000, 9000)

    def test_gate(self):
        c = Counter(shared_double=4)
        report = {'s417_primary': c}
        self.assertTrue(passes(report))
        report['s415'] = Counter()
        compare(report['s415'], dict(value=6000, windows=[dict(vote=True)], flag=True),
                dict(paired=['original'], decision='original'), [(0, 1000, 4)])
        self.assertEqual(report['s415']['lost'], 1)
        self.assertFalse(passes(report))
