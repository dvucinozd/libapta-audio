// SPDX-License-Identifier: Apache-2.0
//! Bounded full-source two-band tempo and phase analysis for WAV.
use crate::{
    analysis::{meter_phase, prior},
    steady_grid::{SteadyGrid, MAX_BEATS},
    wav::Encoding,
    Error, FeatureState, FractionalFrame, FramePeriod, FrameRange, GridSegment, MeterSegment,
};

const RATE: u32 = 12_000;
const HOP: usize = 128;
const FFT: usize = 512;
const HALF: usize = FFT / 2;
const WINDOW_START: usize = FFT;
const TWIDDLE_START: usize = WINDOW_START + FFT;
const PREVIOUS_START: usize = TWIDDLE_START + FFT;
const LAST_BASS: usize = 250 * FFT / RATE as usize;
const ANALYZED_BINS: usize = 5_000 * FFT / RATE as usize + 1;
const SCRATCH_END: usize = PREVIOUS_START + ANALYZED_BINS;
const BPM_PER_HOP: f32 = 60.0 * RATE as f32 / HOP as f32;
const MIN_LAG: u32 = (60 * RATE).div_ceil(300 * HOP as u32);
const MAX_LAG: u32 = 60 * RATE / (40 * HOP as u32);
const MAX_PHASE: usize = MAX_LAG as usize + 1;
const Q32: f64 = 4_294_967_296.0;
const REVERSED_PAIRS: [u8; HALF / 4] = {
    let mut indices = [0; HALF / 4];
    let mut i = 0;
    while i < indices.len() {
        indices[i] = (i as u8).reverse_bits() >> 1;
        i += 1;
    }
    indices
};
const ZERO_PCM: [u8; 256] = [0; 256];

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Result {
    pub tempo_millibpm: u32,
    /// Absent when tempo has support but no grid phase can be admitted.
    pub grid: Option<SteadyGrid>,
}

use core::result::Result as Fallible;

#[derive(Clone, Copy, Default)]
struct Complex {
    re: f32,
    im: f32,
}

impl Complex {
    fn mul(self, other: Self) -> Self {
        Self {
            re: self.re * other.re - self.im * other.im,
            im: self.re * other.im + self.im * other.re,
        }
    }

    fn add(self, other: Self) -> Self {
        Self {
            re: self.re + other.re,
            im: self.im + other.im,
        }
    }

    fn sub(self, other: Self) -> Self {
        Self {
            re: self.re - other.re,
            im: self.im - other.im,
        }
    }
}

/// Square root for finite, nonnegative spectral power.
pub trait MagnitudeSqrt {
    fn sqrt(value: f32) -> f32;
}

pub struct PortableSqrt;

impl MagnitudeSqrt for PortableSqrt {
    fn sqrt(value: f32) -> f32 {
        libm::sqrtf(value)
    }
}

pub struct Analysis<B, S, M = PortableSqrt> {
    bins: B,
    strengths: S,
    rate: u32,
    frames: u64,
    consumed: u64,
    input_phase: u32,
    input_sum: f32,
    input_count: u32,
    pcm_index: usize,
    quiet_samples: usize,
    pending: usize,
    written: usize,
    stage: Stage,
    means: [f32; 2],
    best: (u32, f32),
    spectral_best: (u32, f32),
    fundamental_tempo: u32,
    quarter_tempi: [f32; 4],
    magnitude: core::marker::PhantomData<M>,
}

/// Active work at a cooperative cancellation checkpoint.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Phase {
    Normalize,
    Correlation,
    Window,
    Frequency,
    Harmonic,
    Fold,
    Quarter,
    Grid,
}

#[derive(Clone, Copy)]
enum Stage {
    Feed,
    Lag(u32),
    Frequency {
        at: u32,
        last: u32,
        harmonic: bool,
    },
    Quarter {
        quarter: u8,
        at: u32,
        first: u32,
        last: u32,
    },
    Done(Result),
}

impl<B, S, M> Analysis<B, S, M>
where
    B: AsRef<[[f32; 3]]> + AsMut<[[f32; 3]]>,
    S: AsRef<[f32]> + AsMut<[f32]>,
    M: MagnitudeSqrt,
{
    pub fn required_bins(rate: u32, frames: u64) -> Fallible<usize, Error> {
        if !matches!(rate, 44_100 | 48_000) || frames == 0 || frames > u64::from(rate) * 600 {
            return Err(Error::InvalidArgument);
        }
        Ok((frames * u64::from(RATE) / u64::from(rate)) as usize / HOP + 1)
    }

    pub fn new(rate: u32, frames: u64, bins: B, mut strengths: S) -> Fallible<Self, Error> {
        if bins.as_ref().len() < Self::required_bins(rate, frames)?
            || strengths.as_ref().len() < MAX_BEATS.max(SCRATCH_END)
        {
            return Err(Error::BufferTooSmall);
        }
        // The FFT workspace shares the caller's beat-strength buffer. Strength
        // measurement starts after the last spectrum, when these tables are dead.
        let scratch = strengths.as_mut();
        scratch[..WINDOW_START].fill(0.0);
        scratch[PREVIOUS_START..SCRATCH_END].fill(0.0);
        for (i, value) in scratch[WINDOW_START..TWIDDLE_START].iter_mut().enumerate() {
            *value = 0.5 - 0.5 * libm::cosf(core::f32::consts::TAU * i as f32 / FFT as f32);
        }
        for (i, pair) in scratch[TWIDDLE_START..PREVIOUS_START]
            .chunks_exact_mut(2)
            .enumerate()
        {
            let angle = -core::f32::consts::TAU * i as f32 / FFT as f32;
            pair[0] = libm::cosf(angle);
            pair[1] = libm::sinf(angle);
        }
        Ok(Self {
            bins,
            strengths,
            rate,
            frames,
            consumed: 0,
            input_phase: 0,
            input_sum: 0.0,
            input_count: 0,
            pcm_index: 0,
            quiet_samples: FFT,
            pending: FFT / 2,
            written: 0,
            stage: Stage::Feed,
            means: [0.0; 2],
            best: (0, 0.0),
            spectral_best: (0, 0.0),
            fundamental_tempo: 0,
            quarter_tempi: [0.0; 4],
            magnitude: core::marker::PhantomData,
        })
    }

    pub fn push(&mut self, pcm: &[f32], channels: usize) -> Fallible<(), Error> {
        self.check_input(pcm.len(), channels)?;
        if pcm
            .iter()
            .any(|sample| !sample.is_finite() || sample.abs() > 1.0)
        {
            return Err(Error::InvalidArgument);
        }
        for frame in pcm.chunks_exact(channels) {
            self.sample((frame[0] + frame[channels - 1]) * 0.5);
        }
        Ok(())
    }

    /// Feed signed 16-bit frames without interleaving them into a byte buffer.
    /// Return the same sample twice for mono. The sum fits exactly in f32.
    pub fn push_s16_frames<T>(
        &mut self,
        frames: &[T],
        channels: impl Fn(&T) -> (i16, i16),
    ) -> Fallible<(), Error> {
        self.check_input(frames.len(), 1)?;
        for frame in frames {
            let (left, right) = channels(frame);
            self.sample((i32::from(left) + i32::from(right)) as f32 * (0.5 / 32768.0));
        }
        Ok(())
    }

    pub fn push_integer_pcm(
        &mut self,
        encoding: Encoding,
        pcm: &[u8],
        channels: usize,
    ) -> Fallible<(), Error> {
        match encoding {
            Encoding::S16 => self.integer::<2>(pcm, channels, 1.0 / 32768.0, |s| {
                i32::from(i16::from_le_bytes([s[0], s[1]]))
            }),
            Encoding::S24 => self.integer::<3>(pcm, channels, 1.0 / 8_388_608.0, |s| {
                i32::from_le_bytes([0, s[0], s[1], s[2]]) >> 8
            }),
            Encoding::S32 => self.integer::<4>(pcm, channels, 1.0 / 2_147_483_648.0, |s| {
                i32::from_le_bytes([s[0], s[1], s[2], s[3]])
            }),
            Encoding::F32 => Err(Error::Unsupported),
        }
    }

    fn integer<const WIDTH: usize>(
        &mut self,
        pcm: &[u8],
        channels: usize,
        scale: f32,
        decode: impl Fn(&[u8]) -> i32,
    ) -> Fallible<(), Error> {
        if pcm.len() % WIDTH != 0 {
            return Err(Error::InvalidArgument);
        }
        self.check_input(pcm.len() / WIDTH, channels)?;
        if pcm
            .chunks(ZERO_PCM.len())
            .all(|block| block == &ZERO_PCM[..block.len()])
        {
            self.silence(pcm.len() / (WIDTH * channels));
            return Ok(());
        }
        if WIDTH == 3 && channels == 2 && self.rate == 4 * RATE {
            self.push_s24_stereo_48k(pcm);
            return Ok(());
        }
        for frame in pcm.chunks_exact(WIDTH * channels) {
            let first = decode(frame);
            let last = decode(&frame[(channels - 1) * WIDTH..]);
            self.sample((first as f32 + last as f32) * (scale * 0.5));
        }
        Ok(())
    }

    fn push_s24_stereo_48k(&mut self, mut pcm: &[u8]) {
        #[inline(always)]
        fn mono(frame: &[u8]) -> f32 {
            let left = i32::from_le_bytes([0, frame[0], frame[1], frame[2]]) >> 8;
            let right = i32::from_le_bytes([0, frame[3], frame[4], frame[5]]) >> 8;
            // The sum of two S24 samples fits exactly in the f32 significand.
            (left + right) as f32 * (0.5 / 8_388_608.0)
        }

        while !pcm.is_empty() && self.input_count != 0 {
            let (frame, remaining) = pcm.split_at(6);
            self.sample(mono(frame));
            pcm = remaining;
        }
        let groups = pcm.chunks_exact(24);
        let remainder = groups.remainder();
        self.consumed += ((pcm.len() - remainder.len()) / 6) as u64;
        // The first half-window and every subsequent hop divide FFT, so
        // each batch lands in a contiguous part of the ring.
        let mut groups = groups;
        while groups.len() != 0 {
            let count = groups.len().min(self.pending);
            let end = self.pcm_index + count;
            let mut quiet = self.quiet_samples;
            for (slot, group) in self.strengths.as_mut()[self.pcm_index..end]
                .iter_mut()
                .zip(&mut groups)
            {
                let sum = ((0.0 + mono(group)) + mono(&group[6..])) + mono(&group[12..]);
                let sample = (sum + mono(&group[18..])) * 0.25;
                *slot = sample;
                quiet = if sample == 0.0 {
                    (quiet + 1).min(FFT)
                } else {
                    0
                };
            }
            self.quiet_samples = quiet;
            self.pcm_index = end & (FFT - 1);
            self.pending -= count;
            if self.pending == 0 {
                self.finish_hop();
            }
        }
        for frame in remainder.chunks_exact(6) {
            self.sample(mono(frame));
        }
    }

    fn silence(&mut self, mut frames: usize) {
        // Finish the resampler group containing earlier PCM before advancing the zero run.
        while frames != 0 && self.input_count != 0 {
            self.sample(0.0);
            frames -= 1;
        }
        if frames == 0 {
            return;
        }
        let advance = u64::from(self.input_phase) + frames as u64 * u64::from(RATE);
        let rate = u64::from(self.rate);
        self.input_phase = (advance % rate) as u32;
        // The remainder at the last output was strictly less than RATE.
        self.input_count = self.input_phase / RATE;
        self.consumed += frames as u64;
        for _ in 0..advance / rate {
            self.append(0.0);
        }
    }

    fn check_input(&self, samples: usize, channels: usize) -> Fallible<(), Error> {
        if !(1..=2).contains(&channels)
            || samples % channels != 0
            || (samples / channels) as u64 > self.frames - self.consumed
            || !matches!(self.stage, Stage::Feed)
        {
            return Err(Error::InvalidArgument);
        }
        Ok(())
    }

    fn sample(&mut self, mono: f32) {
        self.consumed += 1;
        self.input_sum += mono;
        self.input_count += 1;
        self.input_phase += RATE;
        if self.input_phase >= self.rate {
            self.input_phase -= self.rate;
            self.append(self.input_sum / self.input_count as f32);
            self.input_sum = 0.0;
            self.input_count = 0;
        }
    }

    fn append(&mut self, sample: f32) {
        self.strengths.as_mut()[self.pcm_index] = sample;
        self.pcm_index = (self.pcm_index + 1) & (FFT - 1);
        self.quiet_samples = if sample == 0.0 {
            (self.quiet_samples + 1).min(FFT)
        } else {
            0
        };
        self.pending -= 1;
        if self.pending != 0 {
            return;
        }
        self.finish_hop();
    }

    fn finish_hop(&mut self) {
        self.pending = HOP;
        if self.quiet_samples == FFT {
            // A zero window has no positive flux, including the first one after sound.
            self.strengths.as_mut()[PREVIOUS_START..SCRATCH_END].fill(0.0);
            self.bins.as_mut()[self.written] = [0.0; 3];
            self.written += 1;
        } else {
            self.write_spectrum();
        }
    }

    #[inline(never)]
    fn write_spectrum(&mut self) {
        let (tables, previous) =
            self.strengths.as_mut()[..SCRATCH_END].split_at_mut(PREVIOUS_START);
        let twiddle = |k| Complex {
            re: tables[TWIDDLE_START + 2 * k],
            im: tables[TWIDDLE_START + 2 * k + 1],
        };
        let mut spectrum = [Complex::default(); HALF];
        // A group of four adjacent bit-reversed slots uses four equally
        // spaced pairs. Fuse windowing and the two smallest butterfly stages.
        let quarter_turn = twiddle(FFT / 4);
        for (i, block) in spectrum.chunks_exact_mut(4).enumerate() {
            let even = usize::from(REVERSED_PAIRS[i]);
            let pair = |offset: usize| {
                let pos = even + offset;
                let input = (self.pcm_index + pos) & (FFT - 1);
                Complex {
                    re: tables[input] * tables[WINDOW_START + pos],
                    im: tables[input + 1] * tables[WINDOW_START + pos + 1],
                }
            };
            let a = pair(0);
            let b = pair(HALF);
            let c = pair(HALF / 2);
            let d = pair(HALF + HALF / 2);
            let ab = a.add(b);
            let cd = c.add(d);
            let diff = a.sub(b);
            let rotated = c.sub(d).mul(quarter_turn);
            block[0] = ab.add(cd);
            block[1] = diff.add(rotated);
            block[2] = ab.sub(cd);
            block[3] = diff.sub(rotated);
        }
        fft_stage::<8>(&mut spectrum, &twiddle);
        fft_stage::<16>(&mut spectrum, &twiddle);
        fft_stage::<32>(&mut spectrum, &twiddle);
        fft_stage::<64>(&mut spectrum, &twiddle);
        fft_stage::<128>(&mut spectrum, &twiddle);
        fft_stage::<256>(&mut spectrum, &twiddle);
        let mut bass = 0.0;
        let mut upper = 0.0;
        for (k, last) in previous.iter_mut().enumerate().skip(1) {
            let a = spectrum[k];
            let b = Complex {
                re: spectrum[HALF - k].re,
                im: -spectrum[HALF - k].im,
            };
            let sum = a.add(b);
            let w = twiddle(k);
            let dif = a.sub(b).mul(Complex {
                re: w.im,
                im: -w.re,
            });
            let joined = sum.add(dif);
            let value = log_one_plus(0.5 * M::sqrt(joined.re * joined.re + joined.im * joined.im));
            let change = (value - *last).max(0.0);
            *last = value;
            if k <= LAST_BASS {
                bass += change;
            } else {
                upper += change;
            }
        }
        self.bins.as_mut()[self.written] = [
            bass / LAST_BASS as f32,
            upper / (ANALYZED_BINS - 1 - LAST_BASS) as f32,
            0.0,
        ];
        self.written += 1;
    }

    pub fn step(&mut self, units: usize) -> Fallible<Option<Result>, Error> {
        self.step_checked(units, &mut |_| Ok(()))
    }

    /// The callback may yield or abort work. Discard the analysis on error,
    /// since normalization and windowing modify the input in place.
    pub fn step_checked(
        &mut self,
        units: usize,
        check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
    ) -> Fallible<Option<Result>, Error> {
        if self.consumed != self.frames || units == 0 {
            return Err(Error::InvalidState);
        }
        let mut remaining = units;
        while remaining != 0 {
            remaining -= 1;
            match self.stage {
                Stage::Done(result) => return Ok(Some(result)),
                Stage::Feed => self.finish_input(check)?,
                Stage::Lag(lag) => {
                    let count = if remaining >= 3 && lag + 3 <= MAX_LAG {
                        remaining -= 3;
                        4
                    } else {
                        1
                    };
                    self.score_lags(lag, count, check)?;
                }
                Stage::Frequency { at, last, harmonic } => {
                    let phase = if harmonic {
                        Phase::Harmonic
                    } else {
                        Phase::Frequency
                    };
                    let bins = &self.bins.as_ref()[..self.written];
                    let count = search(
                        bins,
                        at,
                        last,
                        phase,
                        &mut self.spectral_best,
                        remaining,
                        check,
                    )?;
                    remaining -= count as usize - 1;
                    if at + count <= last {
                        self.stage = Stage::Frequency {
                            at: at + count,
                            last,
                            harmonic,
                        };
                    } else {
                        self.finish_frequency(harmonic, check)?;
                    }
                }
                Stage::Quarter {
                    quarter,
                    at,
                    first,
                    last,
                } => {
                    let bins = quarter_bins(&self.bins.as_ref()[..self.written], quarter);
                    let count = search(
                        bins,
                        at,
                        last,
                        Phase::Quarter,
                        &mut self.spectral_best,
                        remaining,
                        check,
                    )?;
                    remaining -= count as usize - 1;
                    if at + count <= last {
                        self.stage = Stage::Quarter {
                            quarter,
                            at: at + count,
                            first,
                            last,
                        };
                    } else {
                        self.finish_quarter(quarter, first, last, check)?;
                    }
                }
            }
        }
        Ok(None)
    }

    fn finish_input(
        &mut self,
        check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
    ) -> Fallible<(), Error> {
        for _ in 0..HALF {
            self.append(0.0);
        }
        if self.written < 4 * MAX_PHASE {
            return Err(Error::NotAvailable);
        }
        let bins = &mut self.bins.as_mut()[..self.written];
        for (i, bin) in bins.iter().enumerate() {
            if i % 2048 == 0 {
                check(Phase::Normalize)?;
            }
            self.means[0] += bin[0];
            self.means[1] += bin[1];
        }
        self.means = self.means.map(|sum| {
            let mean = sum / self.written as f32;
            if mean > 1e-7 {
                mean.recip()
            } else {
                0.0
            }
        });
        if self.means == [0.0; 2] {
            return Err(Error::NotAvailable);
        }
        for (i, bin) in bins.iter_mut().enumerate() {
            if i % 2048 == 0 {
                check(Phase::Normalize)?;
            }
            bin[0] *= self.means[0];
            bin[1] *= self.means[1];
            bin[2] = bin[0] + bin[1];
        }
        self.stage = Stage::Lag(MIN_LAG);
        Ok(())
    }

    fn score_lags(
        &mut self,
        first: u32,
        count: u32,
        check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
    ) -> Fallible<(), Error> {
        let bins = &self.bins.as_ref()[..self.written];
        let scores = if count == 4 {
            correlations::<4>(bins, first, check)?
        } else {
            [correlations::<1>(bins, first, check)?[0], 0.0, 0.0, 0.0]
        };
        for (i, &score) in scores[..count as usize].iter().enumerate() {
            if score > self.best.1 {
                self.best = (first + i as u32, score);
            }
        }
        if first + count <= MAX_LAG {
            self.stage = Stage::Lag(first + count);
            return Ok(());
        }
        if self.best.1 < 0.14 {
            return Err(Error::NotAvailable);
        }
        let bins = &mut self.bins.as_mut()[..self.written];
        let mean = bins.iter().map(|bin| bin[2]).sum::<f32>() / self.written as f32;
        for (i, bin) in bins.iter_mut().enumerate() {
            if i % 512 == 0 {
                check(Phase::Window)?;
            }
            let window =
                0.5 - 0.5 * libm::cosf(core::f32::consts::TAU * i as f32 / self.written as f32);
            bin[2] = (bin[2] - mean) * window;
        }
        let centre = self.written as f32 * 4.0 / self.best.0 as f32;
        self.stage = Stage::Frequency {
            at: libm::ceilf(centre * 0.975).max(1.0) as u32,
            last: (centre * 1.025) as u32,
            harmonic: false,
        };
        Ok(())
    }

    #[inline(never)]
    fn finish_frequency(
        &mut self,
        harmonic: bool,
        check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
    ) -> Fallible<(), Error> {
        let (index, peak_power) = self.spectral_best;
        if index == 0 || peak_power <= 0.0 {
            return Err(Error::NotAvailable);
        }
        let harmonic_order = if harmonic { 2.0 } else { 1.0 };
        let frequency = refine_bin(
            &self.bins.as_ref()[..self.written],
            index,
            peak_power,
            if harmonic {
                Phase::Harmonic
            } else {
                Phase::Frequency
            },
            check,
        )?;
        let period = self.written as f64 * 4.0 * harmonic_order / frequency;
        let tempo = (f64::from(BPM_PER_HOP) / period * 1000.0 + 0.5) as u32;
        if !(40_000..=300_000).contains(&tempo) {
            return Err(Error::NotAvailable);
        }
        let cells = (period + 0.5) as usize;
        let profiles = fold(&self.bins.as_ref()[..self.written], period, cells, check)?;
        let phase = match select_phase(&profiles, period, cells) {
            Err(Error::NotAvailable) if !harmonic => {
                // Subdivisions can have a sharper spectral peak than the beat.
                // Recheck support at the implied period before retaining its tempo.
                let center = 8.0 * self.written as f64 / period;
                let at = libm::ceil(center * 0.995) as u32;
                let last = (center * 1.005) as u32;
                if at > last {
                    return Err(Error::NotAvailable);
                }
                self.fundamental_tempo = tempo;
                self.spectral_best = (0, 0.0);
                self.stage = Stage::Frequency {
                    at,
                    last,
                    harmonic: true,
                };
                return Ok(());
            }
            Err(Error::NotAvailable) => return self.start_quarter(0),
            other => other?,
        };
        let grid = match phase {
            Some(phase) if !harmonic => {
                Some(self.grid_for_phase(period, cells, tempo, phase, check)?)
            }
            // Only the original search can admit a grid. The retry supplies tempo.
            _ => None,
        };
        self.stage = Stage::Done(Result {
            tempo_millibpm: tempo,
            grid,
        });
        Ok(())
    }

    fn quarter(&self, quarter: u8) -> &[[f32; 3]] {
        quarter_bins(&self.bins.as_ref()[..self.written], quarter)
    }

    fn start_quarter(&mut self, quarter: u8) -> Fallible<(), Error> {
        let bins = self.quarter(quarter).len() as f64;
        let center =
            f64::from(self.fundamental_tempo) * (bins * 4.0) / (1000.0 * f64::from(BPM_PER_HOP));
        let first = libm::ceil(center * 0.99) as u32;
        let last = (center * 1.01) as u32;
        if first + 1 >= last {
            return Err(Error::NotAvailable);
        }
        self.spectral_best = (0, 0.0);
        self.stage = Stage::Quarter {
            quarter,
            at: first,
            first,
            last,
        };
        Ok(())
    }

    fn finish_quarter(
        &mut self,
        quarter: u8,
        first: u32,
        last: u32,
        check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
    ) -> Fallible<(), Error> {
        let (index, peak_power) = self.spectral_best;
        if index <= first || index >= last {
            return Err(Error::NotAvailable);
        }
        let bins = self.quarter(quarter);
        let energy = bins.iter().map(|bin| bin[2] * bin[2]).sum::<f32>();
        if energy <= 0.0 || 2.0 * peak_power < 0.02 * bins.len() as f32 * energy {
            return Err(Error::NotAvailable);
        }
        let refined = refine_bin(bins, index, peak_power, Phase::Quarter, check)?;
        let tempo = f64::from(BPM_PER_HOP) * refined / (bins.len() as f64 * 4.0);
        self.quarter_tempi[usize::from(quarter)] = tempo as f32;
        if quarter < 3 {
            return self.start_quarter(quarter + 1);
        }
        let tempo = agreed_tempo(self.quarter_tempi)?;
        // Local periodicity supports a tempo without requiring a shared grid phase.
        self.stage = Stage::Done(Result {
            tempo_millibpm: tempo,
            grid: None,
        });
        Ok(())
    }

    #[inline(never)]
    fn grid_for_phase(
        &mut self,
        period: f64,
        cells: usize,
        tempo: u32,
        phase: usize,
        check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
    ) -> Fallible<SteadyGrid, Error> {
        let frames_per_bin = f64::from(self.rate) * HOP as f64 / f64::from(RATE);
        let period_frames = period * frames_per_bin;
        let anchor = phase as f64 / cells as f64 * period_frames;
        let count = libm::ceil((self.frames as f64 - anchor) / period_frames) as usize;
        if !(12..=MAX_BEATS).contains(&count) {
            return Err(Error::NotAvailable);
        }
        let anchor_q32 = (anchor * Q32 + 0.5) as u64;
        let period_q32 = (period_frames * Q32 + 0.5) as u64;
        let range = FrameRange {
            first_frame: 0,
            end_frame: self.frames,
        };
        let grid = GridSegment {
            applicability_range: range,
            anchor_position: FractionalFrame {
                whole_frame: anchor_q32 >> 32,
                fraction_q32: anchor_q32 as u32,
            },
            anchor_ordinal: 0,
            frames_per_beat: FramePeriod {
                whole_frames: period_q32 >> 32,
                fraction_q32: period_q32 as u32,
            },
            beat_count: count as u32,
            nominal_tempo_millibpm: tempo,
            confidence: 0,
            state: FeatureState::Final,
            flags: 0,
            segment_id: 1,
            revision: 1,
        };
        let bins = &self.bins.as_ref()[..self.written];
        let strength = &mut self.strengths.as_mut()[..count];
        let radius = (0.06 * RATE as f64 / HOP as f64 + 0.5) as usize;
        for (beat, value) in strength.iter_mut().enumerate() {
            if beat % 128 == 0 {
                check(Phase::Grid)?;
            }
            let bin = ((anchor / frames_per_bin + beat as f64 * period) + 0.5) as usize;
            *value = bins[bin.saturating_sub(radius)..(bin + radius + 1).min(bins.len())]
                .iter()
                .map(|x| x[0] + x[1])
                .fold(0.0, f32::max);
        }
        let (phase3, score3) = meter_phase(strength, 3);
        let (phase4, score4) = meter_phase(strength, 4);
        let meter = if score3.max(score4) >= 0.09 && (score3 - score4).abs() >= 0.045 {
            let (numerator, ordinal) = if score3 > score4 {
                (3, phase3)
            } else {
                (4, phase4)
            };
            let beat = grid.beat_at(ordinal as u32)?.ok_or(Error::NotAvailable)?;
            Some(MeterSegment {
                first_frame: 0,
                end_frame: self.frames,
                downbeat_frame: beat.position.whole_frame,
                downbeat_ordinal: ordinal as i64,
                numerator,
                denominator: 4,
                state: FeatureState::Final,
                confidence: 0,
                segment_id: 1,
            })
        } else {
            None
        };
        Ok(SteadyGrid { grid, meter })
    }
}

fn quarter_bins(bins: &[[f32; 3]], quarter: u8) -> &[[f32; 3]] {
    let q = usize::from(quarter);
    &bins[q * bins.len() / 4..(q + 1) * bins.len() / 4]
}

// Four adjacent lags share the left energy and a sliding right window.
// Each lane retains the scalar addition order, including its own short tail.
fn correlations<const N: usize>(
    bins: &[[f32; 3]],
    first: u32,
    check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
) -> Fallible<[f32; N], Error> {
    const { assert!(N == 1 || N == 4) };
    let shifted = &bins[first as usize..];
    let common = shifted.len() - (N - 1);
    let mut left = 0.0;
    let mut dots = [0.0; N];
    let mut rights = [0.0; N];
    for (block, a) in bins[..common].chunks(2048 / N).enumerate() {
        check(Phase::Correlation)?;
        let start = block * (2048 / N);
        for (x, window) in a.iter().zip(shifted[start..].windows(N)) {
            let x = x[2];
            left += x * x;
            for k in 0..N {
                let y = window[k][2];
                dots[k] += x * y;
                rights[k] += y * y;
            }
        }
    }
    let mut scores = [0.0; N];
    for k in 0..N {
        let mut energy = left;
        for i in common..shifted.len() - k {
            let x = bins[i][2];
            let y = shifted[i + k][2];
            dots[k] += x * y;
            energy += x * x;
            rights[k] += y * y;
        }
        let bpm = BPM_PER_HOP / (first + k as u32) as f32;
        scores[k] = dots[k] / libm::sqrtf(energy * rights[k]) * prior((bpm * 1000.0) as u32);
    }
    Ok(scores)
}

fn search(
    bins: &[[f32; 3]],
    at: u32,
    last: u32,
    phase: Phase,
    best: &mut (u32, f32),
    remaining: usize,
    check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
) -> Fallible<u32, Error> {
    if remaining >= 3 && last - at >= 3 {
        for (offset, value) in powers::<4>(bins, at, phase, check)?.into_iter().enumerate() {
            if value > best.1 {
                *best = (at + offset as u32, value);
            }
        }
        Ok(4)
    } else {
        let value = power(bins, at, phase, check)?;
        if value > best.1 {
            *best = (at, value);
        }
        Ok(1)
    }
}

fn power(
    bins: &[[f32; 3]],
    k: u32,
    phase: Phase,
    check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
) -> Fallible<f32, Error> {
    Ok(powers::<1>(bins, k, phase, check)?[0])
}

// Reuse each input load across independent Goertzel recurrences. Each
// frequency retains its scalar accumulation order and the same work budget.
fn powers<const N: usize>(
    bins: &[[f32; 3]],
    first: u32,
    phase: Phase,
    check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
) -> Fallible<[f32; N], Error> {
    let coeff: [f32; N] = core::array::from_fn(|i| {
        let angle =
            core::f64::consts::TAU * f64::from(first + i as u32) / (bins.len() as f64 * 4.0);
        (2.0 * libm::cos(angle)) as f32
    });
    let mut current = [0.0; N];
    let mut last = [0.0; N];
    for chunk in bins.chunks(2048 / N) {
        check(phase)?;
        for bin in chunk {
            let mut update = |i: usize| {
                let value = bin[2] + coeff[i] * current[i] - last[i];
                last[i] = current[i];
                current[i] = value;
            };
            // Keep the four states independent even in size-optimized firmware.
            const { assert!(N == 1 || N == 4) };
            update(0);
            if N == 4 {
                update(1);
                update(2);
                update(3);
            }
        }
    }
    Ok(core::array::from_fn(|i| {
        current[i] * current[i] + last[i] * last[i] - coeff[i] * current[i] * last[i]
    }))
}

fn refine_bin(
    bins: &[[f32; 3]],
    index: u32,
    peak_power: f32,
    phase: Phase,
    check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
) -> Fallible<f64, Error> {
    let before = libm::sqrtf(power(bins, index - 1, phase, check)?.max(0.0));
    let peak = libm::sqrtf(peak_power);
    let after = libm::sqrtf(power(bins, index + 1, phase, check)?.max(0.0));
    let denom = before - 2.0 * peak + after;
    let correction = if denom < 0.0 {
        (0.5 * (before - after) / denom).clamp(-0.5, 0.5)
    } else {
        0.0
    };
    Ok(f64::from(index) + f64::from(correction))
}

fn agreed_tempo(tempi: [f32; 4]) -> Fallible<u32, Error> {
    let mean = tempi.iter().sum::<f32>() * 0.25;
    let low = tempi.into_iter().fold(f32::INFINITY, f32::min);
    let high = tempi.into_iter().fold(0.0, f32::max);
    if !(40.0..=300.0).contains(&mean) || high - low > 0.01 * mean {
        return Err(Error::NotAvailable);
    }
    Ok((mean * 1000.0 + 0.5) as u32)
}

#[inline(always)]
fn fft_stage<const WIDTH: usize>(
    spectrum: &mut [Complex; HALF],
    twiddle: &impl Fn(usize) -> Complex,
) {
    for block in spectrum.chunks_exact_mut(WIDTH) {
        let (left, right) = block.split_at_mut(WIDTH / 2);
        for (i, (left, right)) in left.iter_mut().zip(right).enumerate() {
            let a = *left;
            let b = right.mul(twiddle(i * (FFT / WIDTH)));
            *left = a.add(b);
            *right = a.sub(b);
        }
    }
}

#[inline(always)]
fn log_one_plus(x: f32) -> f32 {
    let bits = (1.0 + x).to_bits();
    let exp = (bits >> 23) as i32 - 127;
    let mantissa = f32::from_bits((127 << 23) | (bits & 0x7f_ffff));
    let t = (mantissa - 1.0) / (mantissa + 1.0);
    let square = t * t;
    exp as f32 * core::f32::consts::LN_2 + 2.0 * t * (1.0 + square * (1.0 / 3.0 + square * 0.2))
}

fn fold(
    bins: &[[f32; 3]],
    period: f64,
    cells: usize,
    check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
) -> Fallible<[[f32; MAX_PHASE]; 4], Error> {
    let mut output = [[0.0; MAX_PHASE]; 4];
    for (quarter, output) in output.iter_mut().enumerate() {
        let first = quarter * bins.len() / 4;
        let last = (quarter + 1) * bins.len() / 4;
        let mut masses = [[0.0; MAX_PHASE]; 2];
        let mut weights = [0.0; MAX_PHASE];
        for (i, bin) in bins[first..last].iter().enumerate() {
            if i % 256 == 0 {
                check(Phase::Fold)?;
            }
            let cycles = (i + first) as f64 / period;
            let phase = (cycles - cycles as u64 as f64) * cells as f64;
            let at = phase as usize;
            let fraction = (phase - at as f64) as f32;
            let a = at % cells;
            let b = (at + 1) % cells;
            weights[a] += 1.0 - fraction;
            weights[b] += fraction;
            for lane in 0..2 {
                masses[lane][a] += bin[lane] * (1.0 - fraction);
                masses[lane][b] += bin[lane] * fraction;
            }
        }
        for mut band in masses {
            for (value, weight) in band.iter_mut().zip(weights) {
                *value /= weight.max(1e-9);
            }
            let mean = band[..cells].iter().sum::<f32>() / cells as f32;
            if mean > 0.0 {
                let weights = [
                    0.004_431_86,
                    0.053_991_13,
                    0.241_971_45,
                    0.398_943_48,
                    0.241_971_45,
                    0.053_991_13,
                    0.004_431_86,
                ];
                for (i, value) in output[..cells].iter_mut().enumerate() {
                    for (j, weight) in weights.iter().enumerate() {
                        *value += band[(i + cells + j - 3) % cells] * weight / mean;
                    }
                }
            }
        }
        let mean = output[..cells].iter().sum::<f32>() / cells as f32;
        if mean > 0.0 {
            for value in &mut output[..cells] {
                *value /= mean;
            }
        }
    }
    Ok(output)
}

fn select_phase(
    quarters: &[[f32; MAX_PHASE]; 4],
    period: f64,
    cells: usize,
) -> Fallible<Option<usize>, Error> {
    let mut shared = [0.0; MAX_PHASE];
    for band in quarters {
        for (sum, value) in shared[..cells].iter_mut().zip(band) {
            *sum += value;
        }
    }
    let peak = |values: &[f32], j: usize| {
        values[j] >= values[(j + cells - 1) % cells] && values[j] > values[(j + 1) % cells]
    };
    let distance = |a: usize, b: usize| a.abs_diff(b).min(cells - a.abs_diff(b)) as f64;
    let mut choices = [None; 2];
    let mut first = None;
    for choice in &mut choices {
        let Some(point) = (0..cells)
            .filter(|&j| {
                peak(&shared, j)
                    && first.map_or(true, |first| distance(first, j) >= 0.2 * cells as f64)
            })
            .max_by(|&a, &b| shared[a].total_cmp(&shared[b]))
        else {
            break;
        };
        first = Some(point);
        let mut product = 1.0;
        for band in quarters {
            let best = band[..cells].iter().copied().fold(0.0, f32::max);
            let at = (0..cells)
                .filter(|&j| {
                    peak(band, j)
                        && distance(point, j) * period / cells as f64 * HOP as f64 / f64::from(RATE)
                            <= 0.05
                })
                .map(|j| band[j])
                .fold(0.0, f32::max);
            if at < 1.2 || at < 0.60 * best {
                product = 0.0;
                break;
            }
            product *= at / best;
        }
        if product > 0.0 {
            *choice = Some((point, product));
        }
    }
    match choices {
        [None, None] => Err(Error::NotAvailable),
        [Some((phase, _)), None] | [None, Some((phase, _))] => Ok(Some(phase)),
        [Some((a, x)), Some((b, y))] => {
            const MARGIN_FOURTH_POWER: f32 = 1.262_476_9; // 1.06^4
            if x.max(y) < x.min(y) * MARGIN_FOURTH_POWER {
                Ok(None)
            } else {
                Ok(Some(if x > y { a } else { b }))
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn adjacent_lags_preserve_scalar_order_and_tails() {
        let mut bins = [[0.0; 3]; 2307];
        for (i, bin) in bins.iter_mut().enumerate() {
            bin[2] = ((i * 127) % 491) as f32 / 491.0;
        }
        for lag in MIN_LAG..=MAX_LAG - 3 {
            let mut calls = 0;
            let scores = correlations::<4>(&bins, lag, &mut |phase| {
                assert_eq!(phase, Phase::Correlation);
                calls += 1;
                Ok(())
            })
            .unwrap();
            assert_eq!(calls, 5);
            for (k, score) in scores.into_iter().enumerate() {
                let single = correlations::<1>(&bins, lag + k as u32, &mut |_| Ok(())).unwrap();
                assert_eq!(score.to_bits(), single[0].to_bits());
            }
        }
        assert_eq!(
            correlations::<4>(&bins, MIN_LAG, &mut |_| Err(Error::Cancelled)),
            Err(Error::Cancelled)
        );
    }

    #[test]
    fn four_frequencies_match_scalar_passes_and_checkpoint_budget() {
        let bins: [[f32; 3]; 5001] = core::array::from_fn(|i| [0.0, 0.0, (i % 31) as f32]);
        let mut checks = 0;
        let batch = powers::<4>(&bins, 7, Phase::Frequency, &mut |_| {
            checks += 1;
            Ok(())
        })
        .unwrap();
        assert_eq!(checks, bins.len().div_ceil(512));
        for (i, actual) in batch.into_iter().enumerate() {
            let scalar = power(&bins, 7 + i as u32, Phase::Frequency, &mut |_| Ok(())).unwrap();
            assert_eq!(actual.to_bits(), scalar.to_bits());
        }
    }

    #[test]
    fn cancellation_interrupts_a_single_frequency_scan() {
        let bins = [[1.0; 3]; 5000];
        let mut calls = 0;
        let result = power(&bins, 17, Phase::Frequency, &mut |phase| {
            assert_eq!(phase, Phase::Frequency);
            calls += 1;
            if calls == 2 {
                Err(Error::Cancelled)
            } else {
                Ok(())
            }
        });
        assert_eq!(result, Err(Error::Cancelled));
        assert_eq!(calls, 2);
    }

    #[test]
    fn quarter_tempo_needs_local_periodicity_and_agreement() {
        const BINS: usize = 16_384;
        let run = |tone: Option<f64>| {
            let mut analyzer = Analysis::<_, _, PortableSqrt>::new(
                48_000,
                48_000,
                [[0.0; 3]; BINS],
                [0.0; MAX_BEATS],
            )
            .unwrap();
            let mut random = 1u32;
            for (index, bin) in analyzer.bins.iter_mut().enumerate() {
                random = random.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
                bin[2] = match tone {
                    Some(bpm) => {
                        let phase = (index as f64 * bpm / f64::from(BPM_PER_HOP))
                            + 0.3 * (index / (BINS / 4)) as f64;
                        libm::cos(phase * core::f64::consts::TAU) as f32
                    }
                    None => random as i32 as f32 / i32::MAX as f32,
                };
            }
            analyzer.written = BINS;
            analyzer.consumed = analyzer.frames;
            analyzer.fundamental_tempo = 120_000;
            analyzer.start_quarter(0)?;
            loop {
                if let Some(result) = analyzer.step(1)? {
                    return Ok(result);
                }
            }
        };
        let result = run(Some(120.0)).unwrap();
        assert!(result.tempo_millibpm.abs_diff(120_000) < 50);
        assert!(result.grid.is_none());
        assert_eq!(run(Some(121.24)), Err(Error::NotAvailable));
        assert_eq!(run(None), Err(Error::NotAvailable));
        assert_eq!(
            agreed_tempo([119.3, 119.5, 120.5, 120.7]),
            Err(Error::NotAvailable)
        );
    }

    #[test]
    fn packed_stereo_groups_match_samplewise_ingest_across_reads() {
        let chunks = [1, 2, 1, 3, 5, 2047, 17, 1001];
        let frame_count = chunks.iter().sum::<usize>();
        let new_analyzer = || {
            Analysis::<_, _, PortableSqrt>::new(
                48_000,
                frame_count as u64,
                [[0.0; 3]; 16],
                [0.0; MAX_BEATS],
            )
            .unwrap()
        };
        let mut fast = new_analyzer();
        let mut reference = new_analyzer();
        let mut random = 1u32;
        let mut pcm = [0; 2047 * 6];
        let mut decoded = [0.0; 2047 * 2];
        for count in chunks {
            for (packed, sample) in pcm[..count * 6].chunks_exact_mut(3).zip(&mut decoded) {
                random = random.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
                let value = (random as i32) >> 8;
                packed.copy_from_slice(&value.to_le_bytes()[..3]);
                *sample = value as f32 * (1.0 / 8_388_608.0);
            }
            fast.push_integer_pcm(Encoding::S24, &pcm[..count * 6], 2)
                .unwrap();
            reference.push(&decoded[..count * 2], 2).unwrap();
            assert_eq!(fast.consumed, reference.consumed);
            assert_eq!(fast.input_phase, reference.input_phase);
            assert_eq!(fast.input_count, reference.input_count);
            assert_eq!(fast.input_sum, reference.input_sum);
            assert_eq!(fast.pending, reference.pending);
            assert_eq!(fast.bins, reference.bins);
            assert_eq!(fast.strengths[..FFT], reference.strengths[..FFT]);
        }
    }

    #[test]
    fn typed_s16_matches_bytes_across_chunk_boundaries() {
        let pairs = [(i16::MIN, i16::MAX), (0, 0), (1, -1), (-2345, 7890)];
        for rate in [44_100, 48_000] {
            for channels in [1, 2] {
                let new = || {
                    Analysis::<_, _, PortableSqrt>::new(
                        rate,
                        4096,
                        [[0.0; 3]; 16],
                        [0.0; MAX_BEATS],
                    )
                    .unwrap()
                };
                let (mut direct, mut bytes) = (new(), new());
                for _ in 0..1024 {
                    direct
                        .push_s16_frames(&pairs, |&(l, r)| (l, if channels == 1 { l } else { r }))
                        .unwrap();
                    for (l, r) in pairs {
                        let [a, b] = l.to_le_bytes();
                        let [c, d] = r.to_le_bytes();
                        bytes
                            .push_integer_pcm(
                                Encoding::S16,
                                &[a, b, c, d][..channels * 2],
                                channels,
                            )
                            .unwrap();
                    }
                }
                assert_eq!(direct.bins, bytes.bins);
                assert_eq!(direct.strengths, bytes.strengths);
                assert_eq!(direct.input_sum, bytes.input_sum);
                assert_eq!(
                    direct.push_s16_frames(&pairs, |&pair| pair),
                    Err(Error::InvalidArgument)
                );
                assert_eq!(direct.consumed, 4096);
            }
        }
    }

    #[test]
    fn integer_silence_preserves_resampling_across_uneven_reads() {
        let chunks = [(3, true), (2, false), (1, false), (4093, false), (7, true)];
        let frames = chunks.iter().map(|(frames, _)| frames).sum::<usize>();
        for rate in [44_100, 48_000] {
            let new_analyzer = || {
                Analysis::<_, _, PortableSqrt>::new(
                    rate,
                    frames as u64,
                    [[0.0; 3]; 16],
                    [0.0; MAX_BEATS],
                )
                .unwrap()
            };
            let mut fast = new_analyzer();
            let mut reference = new_analyzer();
            let mut pcm = [0; 4093 * 3];
            for (count, impulse) in chunks {
                pcm[2] = if impulse { 0x40 } else { 0 };
                fast.push_integer_pcm(Encoding::S24, &pcm[..count * 3], 1)
                    .unwrap();
                for frame in 0..count {
                    reference.sample(if frame == 0 && impulse { 0.5 } else { 0.0 });
                }
                assert_eq!(fast.consumed, reference.consumed);
                assert_eq!(fast.input_phase, reference.input_phase);
                assert_eq!(fast.input_count, reference.input_count);
                assert_eq!(fast.input_sum, reference.input_sum);
                assert_eq!(fast.pending, reference.pending);
                assert_eq!(fast.written, reference.written);
                assert_eq!(fast.bins, reference.bins);
                assert_eq!(fast.strengths[..FFT], reference.strengths[..FFT]);
            }
        }
    }

    #[test]
    fn withholds_grid_when_both_phases_have_nearly_equal_support() {
        let mut sections = [[1.0; MAX_PHASE]; 4];
        for section in &mut sections {
            section[10] = 2.0;
            section[60] = 2.0;
        }
        assert_eq!(select_phase(&sections, 100.0, 100), Ok(None));

        for section in &mut sections {
            section[10] = 4.0;
        }
        assert_eq!(select_phase(&sections, 100.0, 100), Ok(Some(10)));

        sections[2][10] = 1.0;
        sections[3][60] = 1.0;
        assert_eq!(
            select_phase(&sections, 100.0, 100),
            Err(Error::NotAvailable)
        );
    }

    #[test]
    fn logarithm_matches_novelty_scale() {
        for i in 0..1024 {
            let value = i as f32 * 0.125;
            assert!((log_one_plus(value) - libm::log1pf(value)).abs() < 0.0002);
        }
    }
}
