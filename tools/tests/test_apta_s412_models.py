# SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from apta_s412_models import addition, checked, sha


class Selection(unittest.TestCase):
    def test_prefix_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            a = path/'0.npy'
            np.save(a, np.ones((10, 2)))
            row = dict(activation=sha(a.read_bytes()), pcm='X', beat_this=[[1, 2], []])
            (path/'0.json').write_text(json.dumps(row))
            self.assertEqual(checked(path, 0, 'X')[1], row['activation'])
            with self.assertRaises(ValueError):
                checked(path, 0, 'Y')
            np.save(a, np.zeros((10, 2)))
            with self.assertRaises(ValueError):
                checked(path, 0, 'X')

    def test_only_new_deliveries(self):
        no = dict(pcm='x', raw='track=input\nabstained\n')
        yes = dict(pcm='x', raw='track=input\nresult=1 48000 12000 0 0\n')
        self.assertTrue(addition(no, yes))
        self.assertFalse(addition(no, no))
        self.assertFalse(addition(yes, yes))
        with self.assertRaises(ValueError):
            addition(no, dict(yes, pcm='y'))
