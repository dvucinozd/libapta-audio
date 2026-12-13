# SPDX-License-Identifier: Apache-2.0
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from apta_rekordbox_grid import Delivery, Reference
from apta_s341_audit import check_pair, delivery, diagnose, flux, tag
from apta_s341_report import translation
from apta_s341_origin import alignment


def container(kind, header, payload):
    chunk = struct.pack('>4sII', kind, 12+len(header), 12+len(header)+len(payload))
    data = chunk + header + payload
    return struct.pack('>4sII', b'PMAI', 12, 12+len(data)) + data


class AuditTests(unittest.TestCase):
    def setUp(self):
        times = tuple(range(0, 16000, 500))
        self.ref = Reference(16000, 12000, times, times[::4], 4, True)
        body = b''.join(struct.pack('>HHI', i%4+1, 12000, t) for i, t in enumerate(times))
        n = struct.pack('>I', len(times))
        self.dat = container(b'PQTZ', bytes(8)+n, body)
        self.ext = container(b'PQT2', bytes(12)+body[:8]+body[-8:]+n+bytes(12), bytes(64))

    def test_pair(self):
        self.assertEqual(check_pair(self.dat, self.ext), 0)
        for offset in (24, 39, 43):
            broken = bytearray(self.ext)
            broken[12+offset] ^= 1
            with self.assertRaises(ValueError):
                check_pair(self.dat, broken)

    def test_bad_chunk(self):
        with self.assertRaises(ValueError):
            tag(self.dat[:-1], b'PQTZ')
        with self.assertRaises(ValueError):
            tag(self.dat, b'PQT2')

    def test_unavailable_and_count(self):
        self.assertFalse(delivery('track=x\nabstained\n').beats)
        self.assertEqual(delivery('result=100 48000 12000 0 0').bpm_x100, 12000)
        with self.assertRaises(ValueError):
            delivery('result=100 48000 12000 4 1')

    def test_rotation_and_offset(self):
        for rotation in range(4):
            beats = tuple((t+110, (i+rotation)%4, 12000)
                          for i, t in enumerate(self.ref.beats))
            d = Delivery(12000, 4, beats)
            self.assertEqual(translation(d, self.ref), (110, 0, True))
            aligned = Delivery(12000, 4, tuple((t-110, p, b) for t, p, b in beats))
            z = diagnose(aligned, self.ref, np.ones((1600, 2)))
            self.assertEqual(z['rotation'], rotation)
            self.assertEqual(z['rotated_f1'], 1.0)

    def test_drift(self):
        d = Delivery(12000, 0, tuple((t+10*i, 65535, 12000)
                                     for i, t in enumerate(self.ref.beats)))
        self.assertFalse(translation(d, self.ref)[2])

    def test_flux_crosses_chunk(self):
        x = np.zeros((480*520, 2), dtype='<i2')
        x[480*514] = 100
        sig = flux(x.tobytes())
        self.assertEqual(sig.shape, (517, 2))
        self.assertGreater(sig[511:514].max(), 0)
        self.assertEqual(sig[:510].max(), 0)

    def test_waveform_clock_sign(self):
        x = np.random.default_rng(341).normal(size=1024)
        for lag in (-4, 0, 8):
            self.assertEqual(alignment(x, np.roll(x, lag))[:2], (lag, 1.0))
        with self.assertRaises(ValueError):
            alignment(x, np.zeros_like(x))
