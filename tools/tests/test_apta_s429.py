# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_phase_overlap import Delivery
from apta_s429_score import assess, phase, project, summarize


class DjAudit(unittest.TestCase):
    def setUp(self):
        self.ref = project(48000*20, 96000, 24000, 4)

    def test_project_backward_and_exclude_end(self):
        self.assertEqual(self.ref.beats, tuple(range(0, 20000, 500)))
        self.assertEqual(self.ref.bars, tuple(range(0, 20000, 2000)))

    def test_offset_bar(self):
        d = Delivery(12000, 4, tuple((t, (i+1)%4, 12000) for i, t in enumerate(self.ref.beats)))
        r = assess(d, self.ref, 96000, 24000)
        self.assertTrue(r['passed'] and r['anchor'] and r['numerator'])
        self.assertFalse(r['anchor_bar'] or r['joint'])

    def test_drift(self):
        d = Delivery(12000, 0, tuple((t+4*i, 65535, 12000) for i, t in enumerate(self.ref.beats)))
        r = assess(d, self.ref)
        self.assertTrue(r['drift'])
        self.assertFalse(r['slip'] or r['passed'])

    def test_skipped_beat(self):
        q, slipped = phase(self.ref.beats[:5]+self.ref.beats[6:], self.ref)
        self.assertTrue(slipped)
        self.assertEqual(q, [0]*4)

    def test_abstention(self):
        rows = [assess(Delivery(v, 0, ()), self.ref) for v in (0, 12000)]
        report = summarize(rows)
        self.assertEqual(report['counts']['song'], 2)
        self.assertEqual(report['measures']['error'][0], 1)
        self.assertNotIn('change', report['measures'])
