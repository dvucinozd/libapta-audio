# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import apta_bpm_recovery as recovery

NONE = "track=input\nabstained\n"
TRACE = ["tempo=120000 harmonic=false", "tempo=120100 harmonic=true", "reject=730"]


class RecoveryTests(unittest.TestCase):
    def test_existing_grid_and_tempo_do_not_trigger_analysis(self):
        for row in ["beat=0 0 12000\nresult=2880000 48000 12000 4 1",
                    "result=2880000 48000 12000 0 0"]:
            output = f"track=input\n{row}\n"
            self.assertEqual(recovery.recover(output, TRACE, 2880000, None, None), output)

    def test_requires_full_evidence(self):
        for trace in [[], TRACE[1:], TRACE[:-1], TRACE + ["reject=704"]]:
            self.assertEqual(recovery.recover(NONE, trace, 2880000, None, None), NONE)

    @patch.object(recovery, "_run")
    def test_frame_bounds_and_empty_grid(self, run):
        run.return_value.stdout = "bpm=12000\n"
        ranges = []

        def analyze(a, b):
            ranges.append((a, b))
            return f"track=part\nbeat=0 0 12000\nresult={b-a} 48000 12000 4 1\n"

        output = recovery.recover(NONE, TRACE, 2880001, analyze, "probe")
        self.assertEqual(ranges, [(0, 960000), (960000, 1920000), (1920000, 2880001)])
        self.assertEqual(output, "track=input\nhash=2166136261\nresult=2880001\t48000\t12000\t0\t0\n")
        run.assert_called_once_with("probe", "energy", "2880001", "120000", "120100",
                                    "grid:12000", "grid:12000", "grid:12000")

    def test_wrong_section_length_is_an_error(self):
        with self.assertRaises(ValueError):
            recovery.recover(NONE, TRACE, 2880000,
                             lambda a, b: "track=part\nresult=5 48000 12000 0 0", None)
