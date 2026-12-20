# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s458_inventory import chart, match


class ChartTest(unittest.TestCase):
    def test_inherited(self):
        text = ('[General]\nAudioFilename: x.mp3\n[Metadata]\nArtist:A\n'
                '[TimingPoints]\n0,500,3,2,1,100,1,0\n250,-50,4,0,0,20,0,0')
        self.assertEqual(chart(text), ('a', 'x.mp3', [(0, 500, 3)]))

    def test_matching(self):
        t = dict(stage=1, artist='a', bpm=100, n=100, m=3)
        c = dict(t, artist='b', bpm=105, m=4)
        self.assertEqual(match([t, dict(c, bpm=106), dict(c, stage=2),
                                dict(c, artist='a', bpm=100), dict(c, n=99), c]), [t, c])
