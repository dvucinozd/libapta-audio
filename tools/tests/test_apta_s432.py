# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s432_beats import check


class BeatOnly(unittest.TestCase):
    def test_removes_only_bar_information(self):
        for meter in (3, 4):
            before = f'beat=25 0 12000\nbeat=525 1 12000\nresult=48000 48000 12000 {meter} 2'
            after = 'beat=25 65535 12000\nbeat=525 65535 12000\nresult=48000 48000 12000 0 2'
            self.assertEqual(check(before, after)['bars_removed'], 1)
            for error in (before, after.replace('525', '526'), after.replace('12000', '12001'),
                          after.replace('65535', '0'), after.replace('0 2', '4 2')):
                with self.assertRaises(ValueError):
                    check(before, error)

    def test_already_unmetered_is_exact(self):
        for raw in ('abstained', 'result=48000 48000 12000 0 0',
                    'beat=25 65535 12000\nresult=48000 48000 12000 0 1'):
            self.assertEqual(check(raw, raw)['meters_removed'], 0)
            with self.assertRaises(ValueError):
                check(raw, raw+'\n')
