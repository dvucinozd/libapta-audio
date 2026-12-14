# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s379_score import rate, verdict


class ReferenceTests(unittest.TestCase):
    def test_quarter_support(self):
        beats = [i/2 for i in range(240)]
        self.assertAlmostEqual(rate(beats, 120), 120)
        self.assertIsNone(rate(beats[:-48], 120))
        self.assertIsNone(rate(beats[:180]+beats[180::2], 120))

    def test_agreement(self):
        self.assertEqual(verdict([60, 60], 60, 120), 'APTA')
        self.assertEqual(verdict([120, 120], 60, 120), 'DAT')
        self.assertEqual(verdict([60, 120], 60, 120), 'neither or split')
        self.assertEqual(verdict([None, 120], 60, 120), 'unsupported')
        self.assertEqual(verdict([120, 120], 120, 120), 'both')
