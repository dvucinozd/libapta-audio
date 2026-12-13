# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s364_clock import beats, lag, phase
from apta_s364_transfer import skip


class ClockTests(unittest.TestCase):
    def test_exact_onsets(self):
        for rate in (44100, 48000):
            expected = 200 + np.arange(192)*500
            np.testing.assert_array_equal(beats(rate)*1000, expected*rate)

    def test_decoder_sign(self):
        x = np.random.default_rng(364).normal(size=144000)
        for delay in (-1105, 0, 1105, 1203):
            self.assertEqual(lag(x, np.roll(x, delay)), delay)

    def test_missing_and_trim(self):
        self.assertIsNone(phase([]))
        self.assertEqual(phase([224, 724, 1224], 25), -1)
        self.assertEqual(phase([192, 692]), -8)

    @patch('apta_s364_transfer.subprocess.check_output')
    def test_packets(self, probe):
        probe.return_value = b'{"packets":[{}],"streams":[{"sample_rate":"44100"}]}'
        self.assertEqual(skip('x'), (0, 44100))
        probe.return_value = (b'{"packets":[{"side_data_list":[{"skip_samples":1105}]}],'
                              b'"streams":[{"sample_rate":"48000"}]}')
        self.assertEqual(skip('x'), (1105, 48000))
