# SPDX-License-Identifier: Apache-2.0
import tempfile
import unittest
from pathlib import Path
import wave

from apta_s341 import sha
from apta_s389_reference import agreement, verify_pcm


class IndependentReference(unittest.TestCase):
    def test_vote(self):
        self.assertEqual(agreement(8700, 8700, 17400), 'chart')
        self.assertEqual(agreement(8700, 17400, 8700), 'candidate')
        self.assertEqual(agreement(12120, 12000, 12000), 'both')
        self.assertEqual(agreement(12121, 12000, 12000), 'neither')

    def test_audio_identity(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)/'test.wav'
            pcm = bytes(480*4)
            with wave.open(str(path), 'wb') as out:
                out.setparams((2, 2, 48000, 480, 'NONE', ''))
                out.writeframes(pcm)
            record = dict(n=480, pcm=sha(pcm))
            verify_pcm(path, record)
            for change in (dict(n=481), dict(pcm=sha(pcm+b'x'))):
                with self.assertRaises(ValueError):
                    verify_pcm(path, dict(record, **change))
