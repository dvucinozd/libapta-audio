# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s459_binding import thirds
from apta_s459_supplied import summary


class SuppliedTest(unittest.TestCase):
    def test_offsets(self):
        ticks = np.arange(100, 8900, 50)
        x = np.zeros(9000)
        x[ticks] = 1
        self.assertEqual(len(list(thirds(x, (ticks+2)/100, 90))), 3)

    def test_ungraded(self):
        c = dict(source='x', pcm='y', frames=100, delta=-5.01, timing='weak')
        row = dict(c, raw='abstained')
        r = summary([c], [row])
        self.assertEqual(r['counts']['duration_ok'], 0)
        self.assertEqual(r['graded'], 0)
        with self.assertRaises(ValueError):
            summary([c], [dict(row, pcm='other')])
