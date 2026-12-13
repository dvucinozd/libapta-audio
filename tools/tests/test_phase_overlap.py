# SPDX-License-Identifier: Apache-2.0
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_phase_overlap import Delivery, check_overlap, windows


def grid(start, end, shift=0, bpm=12000):
    beats = tuple((ms - start, i % 4, bpm)
                  for i, ms in enumerate(range(shift, end, 500)) if ms >= start)
    return Delivery(bpm, 4, beats)


class OverlapTests(unittest.TestCase):
    def setUp(self):
        self.parent = grid(0, 31000)

    def test_alignment_and_odd_frame_count(self):
        self.assertEqual(windows(11), [(0, 5), (2, 8), (5, 11)])
        result, pairs = check_overlap(self.parent, 31000, 1000, grid)
        self.assertIs(result, self.parent)
        self.assertEqual([p["between_ms"] for p in pairs], [0, 0])

    def test_double_witness_across_phase_wrap(self):
        result, pairs = check_overlap(
            self.parent, 31000, 1000, lambda a, b: grid(a, b, 240 if a else 260))
        self.assertEqual(pairs[0]["between_ms"], 20)
        self.assertEqual(result, Delivery(12000, 0, ()))

    def test_boundaries_and_disagreement(self):
        for shifts in [(70, 70, 70), (100, 136, 100), (0, 200, 0)]:
            it = iter(shifts)
            result, _ = check_overlap(
                self.parent, 31000, 1000, lambda a, b: grid(a, b, next(it)))
            self.assertIs(result, self.parent)

    def test_unknown_and_rate_mismatch(self):
        for item, status in [(Delivery(0, 0, ()), "missing"),
                             (grid(0, 16000, 100, 12121), "rate")]:
            result, pairs = check_overlap(self.parent, 31000, 1000, lambda a, b: item)
            self.assertIs(result, self.parent)
            self.assertTrue(all(p["status"] == status for p in pairs))
        tempo = Delivery(12000, 0, ())
        self.assertEqual(check_overlap(tempo, 31000, 1000, None), (tempo, []))

    def test_no_short_or_failed_inference(self):
        result, pairs = check_overlap(self.parent, 8000, 1000, grid)
        self.assertIs(result, self.parent)
        self.assertTrue(all(p["status"] == "short" for p in pairs))
        with self.assertRaises(RuntimeError):
            check_overlap(self.parent, 31000, 1000, lambda a, b: self.fail_probe())

    def fail_probe(self):
        raise RuntimeError("analyzer error")
