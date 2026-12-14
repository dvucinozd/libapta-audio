# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s393_score import TARGETS, evaluate, level, stability


class SpeedAudit(unittest.TestCase):
    def test_scale_and_missing(self):
        self.assertEqual(level(18180, 18000), 'full')
        self.assertEqual(level(8910, 18000), 'half')
        self.assertEqual(level(8909, 18000), 'other')
        self.assertEqual(level(0, 18000), 'missing')
        s = dict.fromkeys(TARGETS, 'half')
        self.assertEqual(stability(s), 'stable half')
        s[179] = 'missing'
        self.assertEqual(stability(s), 'incomplete')
        s[176] = 'full'
        self.assertEqual(stability(s), 'flip')
        del s[180]
        with self.assertRaises(ValueError):
            stability(s)

    def test_pcm_join_and_bypass(self):
        manifest = [dict(pcm=(i,t), name=(i,t), source=i, target=t, rate=t*100, n=10)
                    for i in range(4) for t in TARGETS]
        refs = [dict(target=t, rb=t*100, vote='chart') for t in TARGETS]*4
        capture = [dict(pcm=m['pcm'], n=10, paired=m['rate']//2, joint=0,
                        raw=f"result=1 48000 {m['rate']} 0 0") for m in reversed(manifest)]
        rows = evaluate(capture, manifest, refs)
        for r in rows:
            self.assertEqual((r['paired'], r['joint']), ('half', 'missing'))
            self.assertEqual((r['bypass387'], r['bypass390']), ('full', 'full'))
        capture[0]['pcm'] = capture[1]['pcm']
        with self.assertRaises(ValueError):
            evaluate(capture, manifest, refs)
