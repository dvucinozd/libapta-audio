# SPDX-License-Identifier: Apache-2.0
"""Timing evidence from changes between repetitions, without BPM predictions."""
import numpy as np


def smooth(x):
    return np.convolve(x, [.25, .5, .25], mode='same')


def quarter(audio, midi):
    if len(midi) <= 200 or np.count_nonzero(midi) < 8:
        return dict(failures=['sparse'])
    x, y = smooth(audio), smooth(midi)
    centered = y-y.mean()
    ac = np.correlate(centered, centered, 'full')[len(y)-1:]
    delay = 8+int(np.argmax(ac[8:101]))
    dx, dy = x[delay:]-x[:-delay], y[delay:]-y[:-delay]
    count = int(np.count_nonzero((midi[delay:] > 0) & (dy >= .2*y.max())))
    row = dict(delay=delay, count=count, failures=[])
    if count < 8:
        row['failures'].append('few changes')
    dx -= dx.mean()
    dy -= dy.mean()
    nx, ny = np.linalg.norm(dx), np.linalg.norm(dy)
    if (not nx or not ny or nx < .1*np.linalg.norm(x-x.mean()) or
            ny < .1*np.linalg.norm(centered)):
        row['failures'].append('repetition')
        return row
    corr = np.correlate(np.pad(dx, 100), dy, 'valid')/(nx*ny)
    best = int(corr.argmax())
    lag = (best-100)*10
    peak = float(corr[best])
    margin = peak-float(corr[np.abs(np.arange(len(corr))-best) > 3].max())
    row.update(lag=lag, peak=peak, margin=margin)
    if peak < .10:
        row['failures'].append('weak')
    if margin < .02:
        row['failures'].append('rival')
    if abs(lag) > 70:
        row['failures'].append('lag')
    return row


def align(audio, midi):
    x, y = np.asarray(audio, dtype=float), np.asarray(midi, dtype=float)
    if (x.ndim != 1 or x.shape != y.shape or not len(x) or
            not np.isfinite(x).all() or not np.isfinite(y).all() or
            np.any(x < 0) or np.any(y < 0)):
        raise ValueError('bad envelopes')
    ends = np.rint(np.linspace(0, len(x), 5)).astype(int)
    parts = [quarter(x[a:b], y[a:b]) for a, b in zip(ends[:-1], ends[1:])]
    failures = {f for q in parts for f in q['failures']}
    lags = [q['lag'] for q in parts if 'lag' in q]
    if lags and max(lags)-min(lags) > 40:
        failures.add('spread')
    return dict(quarters=parts, failures=sorted(failures))
