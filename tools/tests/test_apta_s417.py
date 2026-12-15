# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import unittest

from apta_s417_capture import separate
from apta_s417_screen import eligible


class Screen(unittest.TestCase):
    def test_require_both(self):
        for key in ('correct', 'half'):
            self.assertFalse(eligible(Counter({key: 5, 'unknown': 1})))
        self.assertTrue(eligible(Counter(correct=1, half=1)))

    def test_overlap(self):
        a = dict(pcm='a', source='b')
        b = dict(pcm='c', source='d')
        separate([a], [b])
        for field in a:
            with self.assertRaises(ValueError):
                separate([a], [dict(b, **{field: a[field]})])
        with self.assertRaises(ValueError):
            separate([a, a], [])
