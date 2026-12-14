# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s405_trace import branch, votes
from apta_s405_score import changes


class Trace(unittest.TestCase):
    def test_decisions(self):
        raw = 'track=input\nresult=1 48000 12000 0 0\n'
        self.assertEqual(branch(['phase false false'], raw), 'ambiguous')
        self.assertEqual(branch(['phase true false'], raw), 'harmonic_ambiguous')
        self.assertEqual(branch(['phase true true'], raw), 'harmonic')
        self.assertEqual(branch(['quarter 0']*4+['agreed 120000'], raw), 'quarters')
        self.assertEqual(branch(['stop weak_lag'], 'abstained'), 'stop weak_lag')
        with self.assertRaises(ValueError):
            branch(['phase false true'], raw)

    def test_vote_boundaries(self):
        a = [0, 12000, 6000, 0]
        b = [0, 6000, 12000, 0]
        w = [a]*12
        self.assertEqual(votes(w, [12000, 6000])['winner'], 12000)
        self.assertEqual(votes([a,a,b]+w[3:], [12000, 6000])['failed'], ['margin'])
        self.assertEqual(votes([a]*3+[b]*9, [12000, 6000])['failed'], ['switch'])
        w[3:5] = [[0]*4]*2
        self.assertEqual(votes(w, [12000])['failed'], ['first'])
        self.assertEqual(votes(w, [])['failed'], ['no_candidates'])

    def test_rank_vs_vote(self):
        def row(windows, rates):
            return dict(windows=windows, rates=rates, n=48*48000,
                        vote=votes(windows, rates))
        a = row([[0, 12000, 0, 0]]*13, [12000])
        w = list(a['windows'])
        w[5:7] = [[0, 0, 0, 0]]*2
        change = changes(a, row(w, [12000]))
        self.assertEqual((change['rank'], change['first_failed'], change['shortfall']),
                         (1, 1, 1))
        self.assertEqual(change['delta'], {'lost_in': 2})
        self.assertEqual(change['old_candidates'], 0)
        self.assertEqual(change['old_windows'], 12000)
        self.assertEqual(changes(a, row(w, []))['rank'], 0)
