# SPDX-License-Identifier: Apache-2.0
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_rekordbox_grid import AnlzError, Delivery, read_reference, score


def dat(positions):
    path = "test.wav".encode("utf-16-be")
    ppth = struct.pack(">4sIII", b"PPTH", 16, 16 + len(path), len(path)) + path
    entries = b"".join(struct.pack(">HHI", p, 12000, i * 500)
                       for i, p in enumerate(positions))
    grid = struct.pack(">4sII8xI", b"PQTZ", 24, 24 + len(entries), len(positions))
    body = ppth + grid + entries
    return struct.pack(">4sII", b"PMAI", 12, 12 + len(body)) + body


def candidate(offset=0, rotation=0):
    return Delivery(12000, 4, tuple((i * 500 + offset, (i + rotation) % 4, 12000)
                                  for i in range(32)))


class GridTests(unittest.TestCase):
    def setUp(self):
        self.ref = read_reference(dat([1, 2, 3, 4] * 9), 16000, 1000)

    def test_crop_and_tolerance(self):
        self.assertEqual(len(self.ref.beats), 32)
        self.assertTrue(score(candidate(70), self.ref)["joint"])
        self.assertFalse(score(candidate(71), self.ref)["grid_ok"])

    def test_rotation(self):
        result = score(candidate(rotation=1), self.ref)
        self.assertTrue(result["grid_ok"] and result["meter_ok"])
        self.assertFalse(result["joint"])

    def test_missing_last_quarter(self):
        result = score(Delivery(12000, 4, candidate().beats[:24]), self.ref)
        self.assertGreater(result["beat_f1"], 0.8)
        self.assertFalse(result["grid_ok"])

    def test_unknown_meter_and_short_support(self):
        unknown = read_reference(dat([1, 2, 3, 3] * 8), 16000, 1000)
        self.assertIsNone(score(candidate(), unknown)["meter_ok"])
        short = read_reference(dat([1, 2, 3, 4]), 16000, 1000)
        self.assertIsNone(score(candidate(), short)["grid_ok"])
        triple = read_reference(dat([2, 3, 1] * 8), 12000, 1000)
        self.assertEqual(triple.numerator, 3)

    def test_bpm_only_and_malformed(self):
        result = score(Delivery(12000, 0, ()), self.ref)
        self.assertTrue(result["tempo_ok"])
        self.assertFalse(result["grid_ok"])
        with self.assertRaises(AnlzError):
            read_reference(dat([1, 2, 3, 4])[:-1], 16000, 1000)
