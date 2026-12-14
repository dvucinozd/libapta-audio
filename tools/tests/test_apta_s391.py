# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s391_reference import choose


class TransferReference(unittest.TestCase):
    def test_includes_veto_but_excludes_existing_and_unmatched(self):
        records = [dict(pcm=str(i)) for i in reversed(range(6))]
        row = dict(matched=True, before='absent', paired='half', joint='half')
        scores = [row]*3 + [dict(row, joint='absent'), dict(row, before='half'),
                            dict(row, matched=False)]
        cohort = choose(records, scores)
        self.assertEqual(set(cohort), set(range(4)))
        self.assertEqual(cohort[3], ('APTA-S391-01.wav', records[3], 'absent'))
        with self.assertRaises(ValueError):
            choose(records, [row]*6)
