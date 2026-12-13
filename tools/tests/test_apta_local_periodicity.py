# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apta_local_periodicity import Evidence, periodicity, tempo_only


class LocalTests(unittest.TestCase):
    def setUp(self):
        self.x = 1 + np.cos(np.arange(6000) * (2 * np.pi / 50))

    def test_correct_rate_without_beats(self):
        e = periodicity(self.x, 120000)
        self.assertEqual(tempo_only("energy", 2880000, 120000, 120600, e), 12000)
        self.assertEqual(e, periodicity(self.x.copy(), 120000))
        self.assertTrue(all(s.windows == 3 and s.supported == 3 for s in e))

    def test_rival_and_missing_section(self):
        for rate in (60000, 80000, 90000, 160000, 180000, 240000):
            self.assertFalse(any(s.passes for s in periodicity(self.x, rate)))
        self.x[2000:4000] = 0
        e = periodicity(self.x, 120000)
        self.assertEqual([s.passes for s in e], [True, False, True])
        self.assertIsNone(tempo_only("edge", 2880000, 120000, 120000, e))

    def test_no_override_or_incomplete_support(self):
        e = periodicity(self.x, 120000)
        for status in ("published", "error", "unsupported"):
            self.assertIsNone(tempo_only(status, 2880000, 120000, 120000, e))
        self.assertIsNone(tempo_only("edge", 2880000, 120000, 120601, e))
        self.assertIsNone(tempo_only("edge", 2880000, 120000, 120000, e[:2]))
        self.assertIsNone(tempo_only("edge", 2879999, 120000, 120000, e))

    def test_boundary_and_invalid_signal(self):
        self.assertTrue(Evidence(5, 3, 0, 0).passes)
        self.assertFalse(Evidence(1, 1, 0, 0).passes)
        self.assertFalse(any(s.passes for s in periodicity(np.ones(6000), 120000)))
        with self.assertRaises(ValueError):
            periodicity([np.nan], 120000)

    def test_wave_adapter_retains_chunk_boundary(self):
        from apta_local_periodicity_wav import onset_envelope
        pcm = np.zeros((480 * 1100, 2), dtype="<i2")
        pcm[480 * 1024] = 16000
        envelope = onset_envelope(pcm.tobytes())
        self.assertEqual(len(envelope), 1101)
        self.assertGreater(envelope[1024], 0)
        self.assertEqual(envelope[1025], 0)
        with self.assertRaises(ValueError):
            onset_envelope(b"bad")
