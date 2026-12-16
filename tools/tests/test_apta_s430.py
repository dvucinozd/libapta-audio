# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s429_score import project
from apta_s430_score import rotation, summarize


class Rotation(unittest.TestCase):
    def setUp(self):
        self.ref = project(48000*40, 0, 24000, 4)
        self.options = [self.ref.beats[j::4] for j in range(4)]

    def test_all_offsets(self):
        for j in range(4):
            r = rotation(self.options[-j:]+self.options[:-j], self.ref)
            self.assertTrue(r['stable'])
            self.assertEqual(r['winners'], [j]*5)

    def test_tied(self):
        r = rotation([self.options[0]]*4, self.ref)
        self.assertFalse(r['stable'])
        self.assertIsNone(r['winners'][0])

    def test_lost_quarter(self):
        self.options[0] = self.options[0][5:]
        r = rotation(self.options, self.ref)
        self.assertGreater(r['scores'][0][0], .8)
        self.assertFalse(r['stable'])

    def test_rotation_breaks_control(self):
        r = rotation(self.options, self.ref)
        c = summarize([dict(r, control=True)])['groups']['control']
        self.assertEqual(c['passing_rotation_0'], 1)
        self.assertFalse(c['passing_rotation_1'])
