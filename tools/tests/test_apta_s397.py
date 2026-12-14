# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s397_score import label


class ModalBandGrades(unittest.TestCase):
    def test_modal_limits(self):
        for value, expected in [(0, 'absent'), (10100, 'correct'), (10101, 'other'),
                                (5050, 'half'), (5051, 'other'), (19800, 'double'),
                                (19799, 'other')]:
            self.assertEqual(label(value, 10000, [1], 1000), expected)
        self.assertEqual(label(10000, 10000, None, 1000), 'unknown')
