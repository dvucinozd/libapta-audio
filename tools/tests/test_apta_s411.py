# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s411_capture import route
from apta_s411_score import classify, passes


ABSENT = 'track=input\nabstained\n'
BPM = 'track=input\nresult=1 48000 12000 0 0\n'
GRID = 'track=input\nbeat=0 0 12000\nresult=1 48000 12000 4 1\n'


class Fallback(unittest.TestCase):
    def test_existing_bytes_never_retry(self):
        for raw in (BPM, GRID):
            self.assertEqual(route(raw, self.fail), dict(raw=raw, path='prior'))

    def test_retry_output(self):
        self.assertEqual(route(ABSENT, lambda: (BPM, ['phase false true']))['path'],
                         'resolved')
        self.assertEqual(route(ABSENT, lambda: (ABSENT, ['stop weak_lag']))['raw'], ABSENT)
        with self.assertRaises(ValueError):
            route(ABSENT, lambda: (GRID, ['phase false true']))

    def test_gate(self):
        self.assertEqual(classify(12120, 120), 'correct')
        self.assertEqual(classify(12121, 120), 'other')
        self.assertEqual(classify(6000, 120), 'half')
        self.assertEqual(classify(12000, None), 'unknown')
        base = [dict(outcome='prior'), dict(outcome='absent')]
        self.assertFalse(passes(base))
        base.append(dict(outcome='correct'))
        self.assertTrue(passes(base))
        for label in ('half', 'double', 'other', 'unknown'):
            self.assertFalse(passes(base+[dict(outcome=label)]))
