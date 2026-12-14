# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s396_score import classify, region


def points(rate):
    return [(0, 60000/rate, 4)]


class BandAudit(unittest.TestCase):
    def test_strata(self):
        for rate in (80, 90, 95, 160, 174, 190):
            self.assertEqual(region(points(rate)), 'inside')
        for rate in (79.5, 95.1, 159, 191):
            self.assertEqual(region(points(rate)), 'edge')
        for rate in (70, 96, 128, 158, 192, 220):
            self.assertEqual(region(points(rate)), 'outside')
        self.assertEqual(region(None), 'unknown')

    def test_reference_does_not_suppress_raw_proposal(self):
        p = dict(parts=[(95, .1)]*4, paired=19000, joint=0)
        row = classify(p, 'correct', points(130))
        self.assertEqual(row, dict(region='outside', before='correct', hit='miss',
                                   paired='other', joint='absent'))
        self.assertEqual(classify(p, 'absent', points(191))['paired'], 'correct')
        self.assertEqual(classify(p, 'absent', None)['paired'], 'unknown')
        self.assertEqual(classify(p, 'absent', None)['joint'], 'absent')
