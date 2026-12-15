# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s414_phase import inspect
from apta_s414_score import match


class LocalClocks(unittest.TestCase):
    def test_equal_controls(self):
        ticks = list(range(34))
        rows = inspect(ticks, ticks)
        self.assertEqual([w['index'] for w in rows], [0, 16])
        self.assertEqual(match(rows[0]), 'left+right')
        self.assertEqual(match(inspect(ticks, [v+.5 for v in ticks])[0]), 'neither')

    def test_levels(self):
        beats = list(range(8))+list(range(8, 25, 2))
        w, = inspect(beats, list(range(25)))
        self.assertEqual((match(w), w['right']), ('left', 'faster aligned'))
        w, = inspect(beats, list(range(0, 25, 2)))
        self.assertEqual((w['left'], match(w)), ('slower aligned', 'right'))
        w, = inspect(beats, beats)
        self.assertEqual(match(w), 'period')
        w, = inspect(beats, [])
        self.assertEqual(match(w), 'unsupported')

    def test_phase_slip(self):
        ticks = list(range(17))
        shifted = ticks[:9]+[8+1.05*i for i in range(1, 9)]
        self.assertEqual(match(inspect(ticks, shifted)[0]), 'phase')

    def test_control_exclusion(self):
        beats = list(range(20))+list(range(20, 61, 2))
        rows = inspect(beats, beats)
        self.assertEqual([(w['kind'], w['index']) for w in rows], [('switch', 12)])
