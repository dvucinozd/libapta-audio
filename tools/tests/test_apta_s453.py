# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s453_peaks import grade, passes, select


class PeaksTest(unittest.TestCase):
    def test_plateau_tie_and_edges(self):
        self.assertEqual(select([2, 2, 1, 2, 1, 1, 3])['kept'], [25, 19, 22])
        self.assertEqual(select([0, -1])['kept'], [])
        with self.assertRaises(ValueError):
            select([float('nan')])

    def test_touch_and_limit(self):
        values = [0]*122
        for k, v in [(39, 5), (41, 4), (43, 3), (70, 2), (140, 1)]:
            values[k-19] = v
        item = select(values)
        self.assertEqual(item['kept'], [39, 43, 70])
        self.assertEqual(item['peaks'], [39, 41, 43, 70, 140])
        row = grade(item, [39, 90], 5625/70)
        self.assertEqual((row['rank_3'], row['double_recovered']), (1, 1))
        row = grade(item, [39, 90], 5625/140)
        self.assertEqual((row['miss'], row['any_peak']), (1, 1))

    def test_majority_and_veto(self):
        c = dict(count=50, original=4, covered=27, double_miss=37, double_recovered=19, lost=0)
        self.assertFalse(passes({'clips_3': c}))
        c['covered'] += 1
        self.assertTrue(passes({'clips_3': c}))
        self.assertFalse(passes({'clips_3': c, 'clips_4': dict(lost=1)}))
        c['double_recovered'] = 18
        self.assertFalse(passes({'clips_3': c}))
