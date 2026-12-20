# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s457_score import classify, compare, verdict


class RecurrenceTest(unittest.TestCase):
    def test_paired(self):
        c = compare(45, [60, 90], [[45, 60], [45, 90]])
        self.assertEqual((c['win'], c['alone']), (2, 1))
        c = compare(45, [60, 90], [[45, 60], [60]])
        self.assertEqual((c['loss'], c['tie']), (1, 1))

    def test_budget_and_controls(self):
        weights = [0]*122
        for i, k in enumerate([60, 90, 45]):
            weights[k-19] = 3-i
        v = dict(raw=dict(peaks=[45, 90, 60]), strength=dict(values=weights))
        r = dict(bpm=125, peaks=[70])
        def check(kept):
            return classify(r, v, kept, [[45], [45]])[0]
        self.assertEqual(check([70, 60, 90]), 'budget')
        self.assertEqual(check([70, 47, 90]), 'overlap')
        self.assertEqual(check([70, 45, 90]), 'extra')
        self.assertEqual(check([45, 60, 90]), 'first')

    def test_gate(self):
        g = {m: dict(budget=dict(win=1, loss=0)) for m in '34'}
        self.assertEqual(verdict(g), 'advance')
        g['3']['budget']['loss'] = 1
        self.assertEqual(verdict(g), 'close')
