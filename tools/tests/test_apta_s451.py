# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_rekordbox_grid import Delivery
from apta_s451_score import lag_diagnostic, level, stage


class StageTest(unittest.TestCase):
    def test_rates(self):
        for bpm, result in [(0, 'missing'), (60, 'half'), (240, 'double'), (40, 'third'),
                            (80, '2/3'), (180, '3/2'), (90, '3/4'), (160, '4/3'),
                            (121, 'match'), (122, 'other')]:
            self.assertEqual(level(bpm, 120), result)

    def test_rank_is_not_a_decision(self):
        self.assertEqual(lag_diagnostic([(47, .2), (94, .4)], 120), ('half', 'outside', '2'))
        self.assertEqual(lag_diagnostic([(47, .14), (94, .14)], 120), ('match', 'inside', '1'))
        self.assertEqual(lag_diagnostic([(47, .13)], 120)[2], 'weak')
        self.assertEqual(lag_diagnostic([(94, .4)], 120)[2], 'no_bin')

    def test_stage_precedence(self):
        grid = ((0, 0, 12000),)
        for bpm, beats, meter, complete, passed, joint, expected in [
            (0, (), 0, True, False, False, 'no_bpm'),
            (6000, grid, 4, True, False, False, 'wrong_rate'),
            (12000, (), 0, True, False, False, 'bpm_only'),
            (12000, grid, 4, False, False, False, 'ungraded_grid'),
            (12000, grid, 4, True, False, False, 'failed_grid'),
            (12000, grid, 0, True, True, False, 'no_meter'),
            (12000, grid, 4, True, True, False, 'wrong_meter'),
            (12000, grid, 3, True, True, False, 'wrong_bar'),
            (12000, grid, 3, True, True, True, 'joint'),
        ]:
            d = Delivery(bpm, meter, beats)
            self.assertEqual(stage(d, 120, complete, passed, 3, joint), expected)
