# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s409_capture import parts, path_info


class Stops(unittest.TestCase):
    def test_direct_and_retry(self):
        for prefix, retry in [([], False), (['frequency false 120000'], True)]:
            r = path_info(prefix+['stop no_peak'], 'abstained')
            self.assertEqual(r['retry'], retry)
            self.assertIsNone(r['failed'])

    def test_quarter_prefix(self):
        f = ['frequency false 120000', 'frequency true 119900']
        q = [f'quarter {i} 120' for i in range(4)]
        for i in range(4):
            r = path_info(f+q[:i]+['stop quarter_edge'], 'abstained')
            self.assertEqual(r['failed'], i+1)
        self.assertIsNone(path_info(f+q+['stop quarter_spread'], 'abstained')['failed'])
        with self.assertRaises(ValueError):
            path_info(f+q[1:]+['stop quarter_energy'], 'abstained')

    def test_ambiguity_and_energy(self):
        raw = 'track=input\nresult=1 48000 10000 0 0\n'
        r = path_info(['frequency false 100000', 'phase false false'], raw)
        self.assertFalse(r['retry'])
        self.assertEqual(parts(dict(tempi=[0, 100, 100, 0], power=[1, .1, .02, .019, 0])),
                         ['edge', 'ok', 'energy', 'edge'])
