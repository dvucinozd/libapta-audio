# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_rekordbox_grid import Delivery
from apta_s446_score import decisions, output, tally


class DeliveryAudit(unittest.TestCase):
    def test_inventory(self):
        empty = Delivery(0, 0, ())
        beats = ((12, 65535, 12000),)
        self.assertEqual(output(empty, 0), 'none')
        self.assertEqual(output(empty, 466), 'wave_only')
        self.assertEqual(output(Delivery(12000, 0, ()), 466), 'tempo_only')
        self.assertEqual(output(Delivery(12000, 0, beats), 466), 'grid_only')
        self.assertEqual(output(Delivery(12000, 4, ((12, 0, 12000),)), 466), 'numbered')
        for d in (Delivery(0, 0, beats), Delivery(12000, 3, ())):
            with self.assertRaises(ValueError):
                output(d, 466)
        with self.assertRaises(ValueError):
            output(empty, 465)

    def test_missing_is_not_wrong_or_suppressed(self):
        missing = decisions(dict(bpm=False, match=False, meter=False))
        withheld = decisions(dict(bpm=True, match=True, passed=True, meter=False))
        correct = dict(withheld, meter=True, downbeat=True, joint=True)
        wrong = dict(correct, downbeat=False, joint=False)
        score = tally([(missing, missing), (correct, withheld), (wrong, withheld)])
        self.assertEqual(score['bpm']['missing'], 1)
        self.assertEqual(score['meter']['withheld_correct'], 2)
        self.assertEqual(score['joint'], dict(correct=0, wrong=0, missing=1, withheld_correct=1,
                                              withheld_wrong=1, emitted=0, eligible=3))
        with self.assertRaises(ValueError):
            tally([(correct, wrong)])

    def test_downbeat_and_joint_are_distinct(self):
        result = decisions(dict(bpm=True, match=False, meter=True, numerator=True,
                                bar=.8, passed=False, joint=False))
        self.assertTrue(result['downbeat'])
        self.assertFalse(result['joint'])
        self.assertFalse(result['bpm'])
