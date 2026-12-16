# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import unittest

from apta_s431_score import passed, validate

BASE = 'beat=50 0 12000\nresult=48000 48000 12000 3 1'
BARE = 'beat=50 65535 12000\nresult=48000 48000 12000 0 1'


class Policy(unittest.TestCase):
    def test_vote_boundary(self):
        validate(BASE, BASE, 3)
        validate(BASE, BARE, 2)
        with self.assertRaises(ValueError):
            validate(BASE, BASE, 2)
        with self.assertRaises(ValueError):
            validate(BASE, BARE, 3)

    def test_beat_parity(self):
        for changed in ('51 65535 12000', '50 0 12000', '50 65535 12001'):
            with self.assertRaises(ValueError):
                validate(BASE, BARE.replace('50 65535 12000', changed), 1)

    def test_protect_controls(self):
        g = dict(dj=Counter(dispute_removed=1), dat=Counter(dispute_removed=1))
        self.assertTrue(passed(g))
        self.assertFalse(passed(dict(g, dat=Counter())))
        self.assertFalse(passed(dict(g, clips=Counter(joint_removed=1))))
        self.assertFalse(passed(dict(g, bench=Counter(synthetic_removed=1))))
