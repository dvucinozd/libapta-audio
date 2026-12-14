# SPDX-License-Identifier: Apache-2.0
import unittest

import mido

from apta_s382_score import clock, gate, grade


class Transfer(unittest.TestCase):
    def test_explicit_clock(self):
        song = mido.MidiFile(ticks_per_beat=480)
        events = song.add_track()
        events.append(mido.MetaMessage('end_of_track', time=120*480))
        n = 60*48000
        self.assertIsNone(clock(song, n))
        events.insert(0, mido.MetaMessage('set_tempo', tempo=500000))
        del song.merged_track
        self.assertEqual(clock(song, n), 500000)
        self.assertIsNone(clock(song, n+5*48000+1))
        events[0].time = 1
        del song.merged_track
        self.assertIsNone(clock(song, n))
        events[0].time = 0
        events.insert(1, mido.MetaMessage('set_tempo', tempo=490000, time=10))
        del song.merged_track
        self.assertIsNone(clock(song, n))

    def test_levels(self):
        self.assertEqual([grade(b, 500000) for b in (0, 6000, 12120, 12121, 24000)],
                         ['absent', 'half', 'correct', 'other', 'double'])
        self.assertEqual(grade(12000, None), 'unknown')

    def test_veto(self):
        row = dict(reason='accepted', after='correct')
        self.assertFalse(gate([]))
        self.assertTrue(gate([row]))
        for result in ('half', 'double', 'unknown', 'other'):
            self.assertFalse(gate([row, dict(row, after=result)]))
        self.assertFalse(gate([row, dict(reason='bypass', before='correct', after='absent')]))
