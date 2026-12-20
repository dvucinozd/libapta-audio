# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s452_capture import maxima


class PriorTest(unittest.TestCase):
    def test_paired(self):
        lines = [f'{name} {k} {int(k in peaks)}'
                 for name, peaks in [('raw', (100, 101)), ('strength', (45,))]
                 for k in range(19, 141)] + ['lag 45 1']
        self.assertEqual(maxima(lines), [45, 100])
        self.assertEqual(maxima(['stop silence']), [0, 0])
        for bad in (lines[1:], lines[:-1]+['lag 46 1'], ['raw 19 nan']+lines[1:]):
            with self.assertRaises(Exception):
                maxima(bad)
