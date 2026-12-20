# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s454_pulse import clock, match, pulse


class PulseTest(unittest.TestCase):
    def test_timing(self):
        b = [i*24000 for i in range(60)]
        t = dict(beat_frames=b, downbeat_frames=b[::3], meter_numerator=3, meter_denominator=4)
        self.assertTrue(clock(t, 1440000)['supported'])
        t['downbeat_frames'] = b[::4]
        self.assertFalse(clock(t, 1440000)['bars'])
        t['downbeat_frames'] = b[::3]
        for i in range(45, 60):
            b[i] += 1500*(i-44)
        t['downbeat_frames'] = b[::3]
        self.assertFalse(clock(t, 1440000)['stable'])
        b[1] = b[0]
        with self.assertRaises(ValueError):
            clock(t, 1440000)

    def test_pulse(self):
        p = pulse([dict(meter=3, peaks=[135, 30], bpm=125)])
        self.assertEqual(p['winner'], {'bar': 1})
        self.assertEqual(p['any'], {'bar': 1, '3/2': 1})
        self.assertNotIn('3', p['possible'])

    def test_match(self):
        t = dict(bpm=120, source='a')
        c = [dict(bpm=tempo, source='a') for tempo in (125, 115, 160)]
        self.assertEqual(match([t]*3, [dict(t, source='b')]+c), [(t, c[0]), (t, c[1])])
