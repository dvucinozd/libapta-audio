# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s457_halves import peaks, recurring, split


class HalvesTest(unittest.TestCase):
    def test_partition(self):
        for n in (100, 101):
            self.assertEqual([x for start, length in split(n)
                              for x in range(start, start+length)], list(range(n)))
        self.assertEqual(split(101), [(0, 50), (50, 51)])

    def test_recurrence(self):
        self.assertTrue(recurring(45, [[44], [46]]))
        self.assertFalse(recurring(45, [[45], [47]]))
        self.assertFalse(recurring(45, [None, [45]]))
        with self.assertRaises(ValueError):
            recurring(45, [[45]])

    def test_raw_trace(self):
        lines = [f'{key} {k} {int(k == peak)}' for key, peak in [('raw', 100), ('strength', 45)]
                 for k in range(19, 141)] + ['lag 45 1']
        self.assertEqual(peaks(lines), [100])
        self.assertIsNone(peaks(['stop silence']))
        with self.assertRaises(ValueError):
            peaks(lines[1:])
