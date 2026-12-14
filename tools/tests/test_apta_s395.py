# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s395_coverage import audit


def case(rates, contrast, paired=0, joint=0, bpm=180):
    parts = [(r, contrast) for r in rates]
    return audit(dict(parts=parts, paired=paired, joint=joint),
                 [(0, 60000/bpm, 4)] if bpm else None)


class CandidateCoverage(unittest.TestCase):
    def test_vote_and_veto(self):
        r = case([90]*4, -.1, 9000, 9000)
        self.assertEqual((r['hit'], r['paired']), ('fast', 'half'))
        r = case([90]*4, .1, 18000, 0)
        self.assertEqual((r['paired'], r['joint']), ('correct', 'veto'))
        self.assertEqual(case([90]*4, .1, 18000, bpm=90)['paired'], 'double')
        self.assertEqual(case([90]*4, 0)['paired'], 'contrast_split')

    def test_median_and_reference(self):
        r = case([85, 85, 95, 95], .1)
        self.assertEqual((r['hit'], r['quarters'], r['paired']), ('fast', 0, 'rate_split'))
        r = case([85, 85, 85, 90], .1, 17000)
        self.assertEqual((r['hit'], r['quarters'], r['paired']), ('miss', 1, 'no_base'))
        self.assertEqual(case([90]*4, 0, bpm=None)['hit'], 'unknown')
        with self.assertRaises(ValueError):
            case([90]*4, .1, 9000)

    def test_tolerance(self):
        self.assertEqual(case([90.9]*4, 0)['hit'], 'fast')
        self.assertEqual(case([91]*4, 0)['hit'], 'miss')
