# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s421_capture import check


class Stops(unittest.TestCase):
    def test_quarter(self):
        raw = 'abstained\n'
        row = dict(lines=['lag 47 0.6', 'frequency false 120000', 'frequency true 120010',
                          'quarter 0 120000', 'stop quarter_energy'],
                   candidates=[dict(tempo=120000, tempi=[120, 120, 120, 120],
                                    power=[.4, .4, .01, .4, .4])])
        self.assertEqual(check(row, raw)['failed'], 2)
        row['candidates'][0]['power'][1] = 0
        with self.assertRaises(ValueError):
            check(row, raw)

    def test_prior_and_early(self):
        row = dict(lines=['stop weak_lag'], candidates=[])
        self.assertFalse(check(row, 'abstained\n')['fallback'])
        row['lines'] = ['frequency false 120000', 'phase false false']
        raw = 'track=input\nresult=1 48000 12000 0 0\n'
        self.assertEqual(check(row, raw)['terminal'], 'ambiguous')
        row['candidates'] = [dict(tempo=120000)]
        with self.assertRaises(ValueError):
            check(row, raw)
