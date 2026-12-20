# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s452_capture import maxima


class PriorTest(unittest.TestCase):
    def test_paired(self):
        lines = [f'{name} {k} {int(k in peaks)}'
                 for name, peaks in [('raw', (100, 101)), ('strength', (45,))]
                 for k in range(19, 141)] + ['lag 45 1']
        self.assertEqual(maxima(lines), [45, 100])
        self.assertEqual(maxima(['stop silence']), [0, 0])
        for bad in (lines[1:], lines[:-1]+['lag 46 1'], ['raw 19 nan']+lines[1:]):
            with self.assertRaises(ValueError):
                maxima(bad)

    def test_windows(self):
        from apta_s452_score import paired, verdict
        gain = paired([90, 45], 125)
        loss = paired([45, 90], 125)
        self.assertEqual(gain['gain'], 1)
        self.assertEqual(loss['loss'], 1)
        self.assertEqual(paired([45, 46], 125)['kept'], 1)
        self.assertEqual(paired([0, 0], 125)['miss'], 1)
        self.assertEqual(verdict({'clips_3': gain}), 'advance')
        self.assertEqual(verdict({'clips_3': gain, 'dj': loss}), 'reject')
        self.assertEqual(verdict({'clips_3': paired([45, 45], 125)}), 'reject')
        for bad in ([1, 45], [45], [45, 141]):
            with self.assertRaises(ValueError):
                paired(bad, 125)
