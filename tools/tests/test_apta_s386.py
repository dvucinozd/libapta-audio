# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s386_score import gate, grade, grid, reference


def chart(points, filename='a.mp3'):
    data = '[General]\nAudioFilename: a.mp3\n[TimingPoints]\n'+points+'\n[HitObjects]\n'
    return reference(data.encode('utf-8-sig'), filename, 60000)


class DanceClock(unittest.TestCase):
    def test_inherited_and_levels(self):
        status, points = chart('0,500,4,0,0,80,1,0\n250,-50,3,0,0,80,0,0')
        self.assertEqual(status, 'stable')
        self.assertEqual(len(points), 1)
        self.assertEqual([grade(b, points) for b in (0, 6000, 12120, 12121, 24000)],
                         ['absent', 'half', 'correct', 'other', 'double'])
        self.assertEqual(grade(12000, None), 'unknown')

    def test_unusable(self):
        row = '0,500,4,0,0,80,1,0'
        self.assertEqual(chart(row, 'b.mp3')[0], 'audio')
        self.assertEqual(chart(row+'\n3000,400,4,0,0,80,1,0')[0], 'variable')
        self.assertEqual(chart('15000,500,4,0,0,80,1,0')[0], 'coverage')
        self.assertEqual(chart('0,-50,4,0,0,80,0,0')[0], 'timing')
        self.assertEqual(chart('0,0,4,0,0,80,1,0')[0], 'range')

    def test_unshifted_grid(self):
        point = (-400, 500, 4)
        beats = list(range(100, 60000, 500))
        self.assertTrue(grid(beats, point, 60000)['passed'])
        self.assertFalse(grid([v+71 for v in beats], point, 60000)['passed'])
        self.assertTrue(grid(beats[10:], point, 60000)['passed'])
        self.assertFalse(grid(beats[15:], point, 60000)['passed'])

    def test_transfer(self):
        good = dict(reason='accepted', after='correct')
        self.assertTrue(gate([good]))
        self.assertFalse(gate([]))
        self.assertFalse(gate([good, dict(good, after='unknown')]))
        self.assertFalse(gate([good, dict(reason='bypass', before='correct', after='half')]))
