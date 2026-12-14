# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s400_changes import check, inspect
from apta_s400_score import chart, extent


class ChangeAudit(unittest.TestCase):
    def test_runs_and_support(self):
        off = [9000, 9090, 0, 0]
        self.assertTrue(inspect([off, off], 12000)['veto'])
        for gap in ([0]*4, [9000, 9091, 0, 0], [9000, 9000, 11880, 0]):
            self.assertFalse(inspect([off, gap, off], 12000)['veto'])
        p = dict(pcm='x', windows=[off, off], rates=[12000])
        self.assertEqual(check(p, dict(bpm=12000))['bpm'], 0)
        self.assertEqual(check(p, dict(bpm=0))['bpm'], 0)
        self.assertEqual(check(p, dict(raw='a')), dict(raw='a'))

    def test_clipping_and_inherited_changes(self):
        data = (b'[General]\nAudioFilename: test.mp3\n[TimingPoints]\n'
                b'-200,500,4,0,0,0,1,0\n3000,-50,4,0,0,0,0,0\n'
                b'6000,400,4,0,0,0,1,0\n10000,300,4,0,0,0,1,0\n'
                b'18000,500,4,0,0,0,1,0\n40000,400,4,0,0,0,1,0')
        status, spans = chart(data, 'test.mp3', 30000)
        self.assertEqual(status, 'variable')
        w = [[15000, 15000, 0, 0]]*7
        r = extent(spans, w, inspect(w, 12000))
        self.assertEqual((r['covered'], r['off'], r['longest']), (30000, 12000, 12000))
        self.assertEqual(len(r['centers']), 4)
        self.assertEqual(sum(c['complete'] for c in r['centers']), 1)
        self.assertIsNone(extent(spans, w, inspect(w, 0)))
