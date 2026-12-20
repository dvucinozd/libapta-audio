# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s461_phase import decision, metrics, pairs, residual


def row(rate, phase=0):
    return dict(path=rate, local=dict(rate=rate, phase=phase, height=2, ambiguous=False))


class PhaseTest(unittest.TestCase):
    def test_accumulated_extra_quarter_cycle(self):
        # 5 BPM extra for one triangular 6 s excursion gives 0.25 cycles.
        path = [row(r) for r in (120, 120, 125, 120, 120)]
        path[-1]['local']['phase'] = .75
        r = residual(path, 7)
        self.assertAlmostEqual(r['integrated'], 0)
        self.assertAlmostEqual(r['mid'], 125)
        path[-1]['local']['phase'] = 0
        reverse = residual(path, 7)
        self.assertAlmostEqual(reverse['integrated'], 125)
        m = metrics([r, reverse])
        self.assertEqual((m['gains'], m['losses']), (1, 1))

    def test_wrap_and_adjacent(self):
        r = residual([row(120, .95), row(121, .05)], 0)
        self.assertAlmostEqual(r['integrated'], r['mid'])
        self.assertEqual(metrics([residual([row(120), row(120, .5)], 0)])['integrated']['half'], 1)

    def test_gaps_and_weak_support(self):
        path = [row(100) for _ in range(5)]
        path[2]['local']['height'] = 1
        path[-1]['local']['ambiguous'] = True
        r = pairs(path, 4)[1][0]
        self.assertTrue(r['ambiguous'])
        self.assertFalse(r['strong'])
        path[2] = dict(path=None, local=None)
        self.assertEqual(pairs(path, 4), ({'missing_inside': 1}, []))
        path[0]['local'] = None
        self.assertEqual(pairs(path, 4), ({'unsupported_endpoint': 1}, []))

    def test_veto(self):
        r = dict(supplied=dict(all_pairs=dict(gains=2, losses=1), counts=dict(tracks_net_loss=0)),
                 control=dict(all_pairs=dict(losses=0)))
        self.assertEqual(decision(r), 'investigate')
        r['control']['all_pairs']['losses'] = 1
        self.assertEqual(decision(r), 'close')
