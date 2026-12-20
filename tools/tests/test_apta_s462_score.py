# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s462_score import aggregate, classify, compare, verdict


def excursion(phase):
    rows = [dict(path=r, local=dict(rate=r, height=2, ambiguous=False, phase=0))
            for r in (120, 120, 125, 120, 120)]
    rows[-1]['local']['phase'] = phase
    return rows


class ReplayTest(unittest.TestCase):
    def test_strata(self):
        rows = excursion(.75)
        rows[1]['local']['height'] = 1
        rows[-1]['local']['ambiguous'] = True
        result = aggregate([compare(rows), compare(excursion(0))])
        self.assertEqual(result['counts']['better'], 1)
        self.assertEqual(result['counts']['worse'], 1)
        self.assertEqual(result['weak_interior']['gains'], 1)
        self.assertEqual(result['strong']['losses'], 1)
        self.assertEqual(result['clear']['losses'], 1)
        self.assertEqual(result['ambiguous']['gains'], 1)

    def test_missing_and_abstained(self):
        result = aggregate([compare([dict(path=None, local=None)]*6)])
        self.assertEqual(result['counts']['unavailable'], 1)
        self.assertEqual(result['counts']['unsupported_endpoint'], 2)
        self.assertIsNone(result['overall']['mid']['median_ms'])
        self.assertEqual(classify(dict(grid=False, bpm=False)), 'abstained')
        self.assertEqual(classify(dict(grid=False, bpm=True)), 'bpm_only')

    def test_pair_and_track_veto(self):
        win, loss = compare(excursion(.75)), compare(excursion(0))
        up, mixed = aggregate([win]), aggregate([win, win, loss])
        self.assertEqual(verdict(up, up), 'investigate')
        self.assertEqual(verdict(up, mixed), 'close')
        self.assertEqual(verdict(mixed, up), 'close')
