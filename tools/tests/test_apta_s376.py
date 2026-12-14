# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s376_score import analyze, choices, gaps


def window(path, peaks=(), weak=()):
    return dict(path=path, peaks=peaks, all_peaks=peaks or weak, db=-20)


class AttributionTests(unittest.TestCase):
    def test_nested_choices(self):
        for win, first in [(window(60), 'local'), (window(80, [120]), 'peaks'),
                           (window(80, [60]), 'octaves'), (window(None, weak=[240]), 'weak')]:
            _, flags = choices(win, 120)
            keys = ['local', 'peaks', 'octaves', 'weak']
            self.assertEqual([k for k in keys if flags[k]], keys[keys.index(first):])
        self.assertFalse(choices(window(None), 120)[1]['weak'])

    def test_gaps(self):
        quiet = dict(window(None), db=-61)
        result = gaps([quiet, window(120), window(None), quiet, window(120), quiet])
        self.assertEqual(result['quiet'], 3)
        self.assertEqual(result['edge_runs'], 2)
        self.assertEqual(result['interior_windows'], 2)

    def test_factor_switch_after_gap(self):
        windows = [window(60)]*8+[window(None)]+[window(120)]*8
        r = analyze(dict(windows=windows, median=90, reason='margin'),
                    list(range(0, 60000, 500)), 60000)
        self.assertEqual(r['group'], 'selection')
        self.assertEqual(r['counts']['restart_changes'], 1)
        self.assertTrue(r['ceilings']['local']['passed'])
        self.assertFalse(r['median']['passed'])

    def test_missing_quarter(self):
        windows = [window(None, weak=[120])]*5+[window(120)]*12
        r = analyze(dict(windows=windows, median=120, reason='coverage'),
                    list(range(0, 60000, 500)), 60000)
        self.assertFalse(r['ceilings']['perfect_supported']['passed'])
        self.assertTrue(r['ceilings']['weak']['passed'])
        self.assertTrue(r['median']['passed'])
