# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s412_models import addition


class Selection(unittest.TestCase):
    def test_only_new_deliveries(self):
        no = dict(pcm='x', raw='track=input\nabstained\n')
        yes = dict(pcm='x', raw='track=input\nresult=1 48000 12000 0 0\n')
        self.assertTrue(addition(no, yes))
        self.assertFalse(addition(no, no))
        self.assertFalse(addition(yes, yes))
        with self.assertRaises(ValueError):
            addition(no, dict(yes, pcm='y'))
