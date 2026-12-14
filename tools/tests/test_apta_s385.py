# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s385_score import gate, grade, reference
from apta_s385_ceiling import possible


def notes(indices):
    return ('start_time,start_beat\n'+''.join(
        f'{i*22050},{i}\n' for i in indices)).encode()


class QuarterNotes(unittest.TestCase):
    def test_gaps_and_chords(self):
        data = notes([i for i in range(120) if i % 4 != 2 for _ in range(2)])
        status, ref = reference(data, 60000)
        self.assertEqual(status, 'supported')
        self.assertAlmostEqual(ref[0], 120)
        self.assertEqual([grade(b, ref) for b in (0, 6000, 12000, 24000, 9100)],
                         ['absent', 'half', 'correct', 'double', 'other'])

    def test_support(self):
        self.assertEqual(reference(notes(range(10)), 60000)[0], 'few')
        self.assertEqual(reference(notes(range(60)), 60000)[0], 'span')
        self.assertEqual(reference(notes(range(0, 120, 6)), 60000)[0], 'windows')
        self.assertEqual(reference(notes(range(122)), 60000)[0], 'order')
        self.assertEqual(grade(12000, None), 'unknown')

    def test_local_veto(self):
        windows = [(q, 120 if q else 110) for q in range(4) for _ in range(10)]
        windows[:6] = [(0, 120)]*6
        self.assertEqual(grade(12000, (120, windows)), 'local')

    def test_gate(self):
        good = dict(reason='accepted', after='correct')
        self.assertFalse(gate([]))
        self.assertTrue(gate([good]))
        self.assertFalse(gate([good, dict(good, after='unknown')]))
        self.assertFalse(gate([good, dict(reason='bypass', before='correct', after='other')]))

    def test_ceiling(self):
        self.assertTrue(possible((120, [(q, 123) for q in range(4)])))
        self.assertFalse(possible((120, [(q, 130 if q else 110) for q in range(4)])))
