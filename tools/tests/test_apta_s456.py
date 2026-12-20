# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s456_rank import decision, grade, rank, reason


class RankedPeaksTest(unittest.TestCase):
    def test_priority_ties_separation_and_budget(self):
        weights = [0]*122
        for k, v in [(41, 5), (70, 4), (45, 4), (100, 3)]:
            weights[k-19] = v
        self.assertEqual(rank(39, [100, 70, 45, 41], weights), [39, 45, 70])
        self.assertEqual(rank(39, [41, 39], weights), [39])
        self.assertEqual(reason([41], [39]), 'overlap')
        self.assertEqual(reason([100], [39, 45, 70]), 'budget')
        self.assertEqual(reason([], [39]), 'absent')

    def test_pairs(self):
        gain = grade(125, [80], [80], [45], [80, 45])
        self.assertEqual((gain['rank_2'], gain['raw_recovered'], gain['gain']), (1, 1, 1))
        loss = grade(125, [80, 45], [80, 45], [80], [80])
        self.assertEqual(loss['loss_absent'], 1)
        with self.assertRaises(ValueError):
            grade(125, [80], [80], [45], [45])

    def test_gate(self):
        c = dict(raw_recovered=6, loss=0)
        self.assertEqual(decision({'3': c}), 'reject')
        c['raw_recovered'] = 7
        self.assertEqual(decision({'3': c}), 'advance')
        self.assertEqual(decision({'3': c, '4': dict(loss=1)}), 'reject')
