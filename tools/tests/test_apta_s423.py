# SPDX-License-Identifier: Apache-2.0
import io
import unittest
import wave

from apta_s423_capture import identity, sha
from apta_s423_score import evaluate, verdict


class FullSource(unittest.TestCase):
    def test_clock(self):
        self.assertTrue(evaluate(12000, 24000)['correct'])
        self.assertFalse(evaluate(6000, 24000)['correct'])
        with self.assertRaises(ValueError):
            evaluate(12000, 0)

    def test_no_gain_or_duplicate(self):
        new = dict(state='added', duplicate=False, correct=True)
        self.assertEqual(verdict([dict(state='prior')]), 'inconclusive')
        self.assertEqual(verdict([dict(new, duplicate=True)]), 'inconclusive')
        self.assertEqual(verdict([new]), 'pass')
        self.assertEqual(verdict([new, dict(new, correct=False)]), 'reject')

    def test_require_complete(self):
        dst = io.BytesIO()
        data = bytes(400)
        with wave.open(dst, 'wb') as f:
            f.setparams((2, 2, 48000, 100, 'NONE', ''))
            f.writeframes(data)
        wav = dst.getvalue()
        meta = dict(sha256=sha(wav), source_total_frames=100)
        self.assertEqual(identity(wav, meta), sha(data))
        with self.assertRaises(ValueError):
            identity(wav, dict(meta, source_total_frames=101))
        with self.assertRaises(ValueError):
            identity(wav[:-1], meta)
