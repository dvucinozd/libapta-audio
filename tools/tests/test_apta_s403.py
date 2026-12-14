# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s403_capture import support


class Double(unittest.TestCase):
    def test_inclusive_and_empty(self):
        rows = [[], [0, 0, 0], [8000, 15840], [16160], [16161], [15839]]
        self.assertEqual(support(rows, 8000), dict(total=6, hits=2, flag=True))

    def test_distinct_centers(self):
        self.assertEqual(support([[16000, 16001], []], 8000)['hits'], 1)
        self.assertFalse(support([[0, 0, 0]], 0)['flag'])
        self.assertFalse(support([[30000]], 16000)['flag'])
        with self.assertRaises(ValueError):
            support([[16000]*4], 8000)
