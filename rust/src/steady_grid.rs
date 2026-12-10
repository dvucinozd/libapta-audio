// SPDX-License-Identifier: Apache-2.0
//! Bounded steady-tempo WAV analysis with optional meter evidence.
use crate::{
    analysis::{correlation, meter_phase, prior, refine, BIN_FRAMES},
    wav::Encoding,
    Error, FeatureState, FractionalFrame, FramePeriod, FrameRange, GridSegment, MeterSegment,
};

const SEED_BINS: usize = 3072;
const MIN_BEATS: usize = 12;
pub const MAX_BEATS: usize = 3072;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct SteadyGrid {
    pub grid: GridSegment,
    /// Present only when an independently supported meter owns a grid beat.
    pub meter: Option<MeterSegment>,
}

pub struct Analysis<B, S> {
    bins: B,
    rate: u32,
    frames: u64,
    consumed: u64,
    count: u32,
    energy: f32,
    previous_energy: f32,
    written: usize,
    lag: u32,
    best_lag: u32,
    best_score: f32,
    best_correlation: f32,
    period: f32,
    next: f32,
    measure: usize,
    strengths: S,
    first_attack: u32,
    last_attack: u32,
    first_observed: usize,
    last_observed: usize,
    attack_floor: f32,
    missed: usize,
    gap: usize,
    longest_gap: usize,
    validation: Option<(SteadyGrid, u32, usize, usize)>,
}

impl<B: AsRef<[f32]> + AsMut<[f32]>, S: AsRef<[f32]> + AsMut<[f32]>> Analysis<B, S> {
    pub fn required_bins(rate: u32, frames: u64) -> Result<usize, Error> {
        if !matches!(rate, 44_100 | 48_000) || frames == 0 || frames > u64::from(rate) * 600 {
            return Err(Error::InvalidArgument);
        }
        Ok(frames.div_ceil(BIN_FRAMES) as usize)
    }

    pub fn new(rate: u32, frames: u64, bins: B, strengths: S) -> Result<Self, Error> {
        if bins.as_ref().len() < Self::required_bins(rate, frames)?
            || strengths.as_ref().len() < MAX_BEATS
        {
            return Err(Error::BufferTooSmall);
        }
        Ok(Self {
            bins,
            rate,
            frames,
            consumed: 0,
            count: 0,
            energy: 0.0,
            previous_energy: 0.0,
            written: 0,
            lag: (rate * 60).div_ceil(300 * BIN_FRAMES as u32),
            best_lag: 0,
            best_score: 0.0,
            best_correlation: 0.0,
            period: 0.0,
            next: 0.0,
            measure: 0,
            strengths,
            first_attack: 0,
            last_attack: 0,
            first_observed: 0,
            last_observed: 0,
            attack_floor: 0.0,
            missed: 0,
            gap: 0,
            longest_gap: 0,
            validation: None,
        })
    }

    /// Interleaved normalized PCM in source order. The caller supplies complete frames.
    pub fn push(&mut self, pcm: &[f32], channels: usize) -> Result<(), Error> {
        if !(1..=2).contains(&channels)
            || pcm.len() % channels != 0
            || (pcm.len() / channels) as u64 > self.frames - self.consumed
        {
            return Err(Error::InvalidArgument);
        }
        if pcm
            .iter()
            .any(|sample| !sample.is_finite() || sample.abs() > 1.0)
        {
            return Err(Error::InvalidArgument);
        }
        for samples in pcm.chunks_exact(channels) {
            let energy = samples.iter().map(|value| value.abs()).sum::<f32>() / channels as f32;
            self.energy += energy;
            self.count += 1;
            self.consumed += 1;
            if self.count == BIN_FRAMES as u32 || self.consumed == self.frames {
                self.finish_bin();
            }
        }
        Ok(())
    }

    /// Accumulate the mean absolute envelope directly from complete interleaved
    /// little-endian integer WAV frames. Magnitudes use the signed format's
    /// power-of-two scale, so positive full scale is one integer step below 1.
    pub fn push_integer_pcm(
        &mut self,
        encoding: Encoding,
        mut pcm: &[u8],
        channels: usize,
    ) -> Result<(), Error> {
        let (width, scale) = match encoding {
            Encoding::S16 => (2, 1.0 / 32_768.0),
            Encoding::S24 => (3, 1.0 / 8_388_608.0),
            Encoding::S32 => (4, 1.0 / 2_147_483_648.0),
            Encoding::F32 => return Err(Error::Unsupported),
        };
        if !(1..=2).contains(&channels) {
            return Err(Error::InvalidArgument);
        }
        let stride = width * channels;
        if pcm.len() % stride != 0 || (pcm.len() / stride) as u64 > self.frames - self.consumed {
            return Err(Error::InvalidArgument);
        }
        while !pcm.is_empty() {
            let frames = (pcm.len() / stride).min(BIN_FRAMES as usize - self.count as usize);
            let (block, tail) = pcm.split_at(frames * stride);
            let magnitude = match encoding {
                Encoding::S16 => u64::from(block.chunks_exact(2).fold(0u32, |sum, s| {
                    sum + u32::from(i16::from_le_bytes([s[0], s[1]]).unsigned_abs())
                })),
                Encoding::S24 => block.chunks_exact(3).fold(0u64, |sum, s| {
                    let value = i32::from_le_bytes([0, s[0], s[1], s[2]]) >> 8;
                    sum + u64::from(value.unsigned_abs())
                }),
                Encoding::S32 => block.chunks_exact(4).fold(0u64, |sum, s| {
                    sum + u64::from(i32::from_le_bytes([s[0], s[1], s[2], s[3]]).unsigned_abs())
                }),
                Encoding::F32 => unreachable!(),
            };
            self.energy += magnitude as f32 * (scale / channels as f32);
            self.count += frames as u32;
            self.consumed += frames as u64;
            if self.count == BIN_FRAMES as u32 || self.consumed == self.frames {
                self.finish_bin();
            }
            pcm = tail;
        }
        Ok(())
    }

    fn finish_bin(&mut self) {
        let mean = self.energy / self.count as f32;
        self.bins.as_mut()[self.written] = (mean - self.previous_energy).max(0.0);
        self.previous_energy = mean;
        self.written += 1;
        self.energy = 0.0;
        self.count = 0;
    }

    /// Advance the bounded post-EOF fit. Each unit searches one lag or one beat.
    pub fn step(&mut self, units: usize) -> Result<Option<SteadyGrid>, Error> {
        if self.consumed != self.frames || units == 0 {
            return Err(Error::InvalidState);
        }
        let bins = &self.bins.as_ref()[..self.written];
        let seed = &bins[..bins.len().min(SEED_BINS)];
        let last_lag = (self.rate * 60 / (40 * BIN_FRAMES as u32)).min(seed.len() as u32 / 4);
        for _ in 0..units {
            if let Some((result, checked, mut misses, mut window_misses)) = self.validation {
                let Some(beat) = result.grid.beat_at(checked)? else {
                    if misses * 4 > checked as usize {
                        return Err(Error::NotAvailable);
                    }
                    return Ok(Some(result));
                };
                let center = (beat.position.whole_frame / BIN_FRAMES) as usize;
                let radius = (self.period * 0.13) as usize;
                let supported = bins
                    [center.saturating_sub(radius)..(center + radius + 1).min(bins.len())]
                    .iter()
                    .any(|&value| value >= self.attack_floor);
                misses += usize::from(!supported);
                window_misses += usize::from(!supported);
                if checked % 16 == 15 {
                    if window_misses > 6 {
                        return Err(Error::NotAvailable);
                    }
                    window_misses = 0;
                }
                self.validation = Some((result, checked + 1, misses, window_misses));
                continue;
            }
            if self.lag <= last_lag {
                let fit = correlation(seed, self.lag);
                let tempo = self.rate * 60_000 / (self.lag * BIN_FRAMES as u32);
                let score = fit * prior(tempo);
                if score > self.best_score {
                    self.best_lag = self.lag;
                    self.best_score = score;
                    self.best_correlation = fit;
                }
                self.lag += 1;
                continue;
            }
            if self.period == 0.0 {
                if self.best_correlation < 0.14 || self.best_lag == 0 {
                    return Err(Error::NotAvailable);
                }
                let lag = self.best_lag as usize;
                self.period = lag as f32 + refine(seed, self.best_lag);
                // Fold against the refined period to avoid phase drift through the seed.
                let mut phases = [0.0f32; 283];
                for (i, &value) in seed.iter().enumerate() {
                    let phase = (i as f32 % self.period + 0.5) as usize % lag;
                    phases[phase] += value;
                }
                self.next = (0..lag)
                    .max_by(|&a, &b| phases[a].total_cmp(&phases[b]))
                    .unwrap_or(0) as f32;
                self.attack_floor = (seed.iter().copied().fold(0.0, f32::max) * 0.025).max(0.00015);
                continue;
            }
            if self.next >= bins.len() as f32 {
                self.validation = Some((self.finish()?, 0, 0, 0));
                continue;
            }
            if self.measure >= MAX_BEATS {
                return Err(Error::LimitExceeded);
            }
            let center = self.next as usize;
            let radius = (self.period * 0.15) as usize;
            let first = center.saturating_sub(radius);
            let last = (center + radius + 1).min(bins.len());
            let mut attack = (center, 0.0f32);
            for (i, &value) in bins[first..last].iter().enumerate() {
                if value > attack.1 {
                    attack = (first + i, value);
                }
            }
            if attack.1 >= self.attack_floor {
                if self.measure == self.missed {
                    self.first_attack = attack.0 as u32;
                    self.first_observed = self.measure;
                }
                self.last_attack = attack.0 as u32;
                self.last_observed = self.measure;
                self.gap = 0;
                // Keep following supported attacks while the full-source fit is gathered.
                self.next += (attack.0 as f32 - self.next) * 0.75;
            } else {
                self.missed += 1;
                self.gap += 1;
                self.longest_gap = self.longest_gap.max(self.gap);
            }
            self.strengths.as_mut()[self.measure] = if attack.1 >= self.attack_floor {
                attack.1
            } else {
                0.0
            };
            self.next += self.period;
            self.measure += 1;
        }
        Ok(None)
    }

    fn finish(&self) -> Result<SteadyGrid, Error> {
        let span = self.last_observed.saturating_sub(self.first_observed);
        if self.measure < MIN_BEATS
            || span < MIN_BEATS - 1
            || self.missed * 5 > self.measure
            || self.longest_gap > 4
        {
            return Err(Error::NotAvailable);
        }
        let interval = u64::from(self.last_attack - self.first_attack) * BIN_FRAMES;
        let period = (interval << 32) / span as u64;
        let estimate = self.period * BIN_FRAMES as f32;
        let fitted = interval as f32 / span as f32;
        if period == 0 || (fitted - estimate).abs() > estimate * 0.018 {
            return Err(Error::NotAvailable);
        }
        // The fit covers the observed interval. Extending it through the file
        // edges can add an unsupported beat when the fitted period rounds down.
        let anchor = u64::from(self.first_attack) * BIN_FRAMES;
        let count = span + 1;
        let tempo = (((u64::from(self.rate) * 60_000) << 32) + period / 2) / period;
        if !(40_000..=300_000).contains(&tempo) {
            return Err(Error::NotAvailable);
        }
        let range = FrameRange {
            first_frame: 0,
            end_frame: self.frames,
        };
        let grid = GridSegment {
            applicability_range: range,
            anchor_position: FractionalFrame {
                whole_frame: anchor,
                fraction_q32: 0,
            },
            anchor_ordinal: 0,
            frames_per_beat: FramePeriod {
                whole_frames: period >> 32,
                fraction_q32: period as u32,
            },
            beat_count: count as u32,
            nominal_tempo_millibpm: tempo as u32,
            confidence: 0,
            state: FeatureState::Final,
            flags: 0,
            segment_id: 1,
            revision: 1,
        };
        Ok(SteadyGrid {
            grid,
            meter: self.finish_meter(&grid)?,
        })
    }

    fn finish_meter(&self, grid: &GridSegment) -> Result<Option<MeterSegment>, Error> {
        let strengths = &self.strengths.as_ref()[..self.measure];
        let (phase3, score3) = meter_phase(strengths, 3);
        let (phase4, score4) = meter_phase(strengths, 4);
        if score3.max(score4) < 0.09 || (score3 - score4).abs() < 0.045 {
            return Ok(None);
        }
        let (meter, phase) = if score3 > score4 {
            (3, phase3)
        } else {
            (4, phase4)
        };
        let ordinal = (phase as i64 - self.first_observed as i64).rem_euclid(i64::from(meter));
        let Some(beat) = grid.beat_at(ordinal as u32)? else {
            return Ok(None);
        };
        Ok(Some(MeterSegment {
            first_frame: 0,
            end_frame: self.frames,
            downbeat_frame: beat.position.whole_frame,
            downbeat_ordinal: ordinal,
            numerator: meter as u16,
            denominator: 4,
            state: FeatureState::Final,
            confidence: 0,
            segment_id: 1,
        }))
    }
}

#[cfg(test)]
mod tests {
    extern crate std;
    use super::*;
    use std::vec;
    type Owned = Analysis<std::vec::Vec<f32>, std::vec::Vec<f32>>;

    fn analyze(rate: u32, seconds: u32, meter: usize, moved: bool) -> Result<SteadyGrid, Error> {
        let frames = u64::from(rate * seconds);
        let bin_count = Owned::required_bins(rate, frames)?;
        let mut analysis = Owned::new(rate, frames, vec![0.0; bin_count], vec![0.0; MAX_BEATS])?;
        assert_eq!(analysis.step(1), Err(Error::InvalidState));
        // The unaccented fixture aligns the clicks to detector bins so sampling adds no accents.
        let period = if meter == 1 {
            24_576
        } else {
            rate as usize / 2
        };
        let mut pcm = [0.0; 512];
        for offset in (0..frames as usize).step_by(pcm.len()) {
            let count = pcm.len().min(frames as usize - offset);
            for (i, sample) in pcm[..count].iter_mut().enumerate() {
                let mut at = offset + i;
                if moved && at > frames as usize / 2 {
                    at += period / 3;
                }
                *sample = if meter != 0 && at % period < 350 {
                    if at / period % meter == 0 {
                        0.85
                    } else {
                        0.31
                    }
                } else {
                    0.0
                };
            }
            analysis.push(&pcm[..count], 1)?;
        }
        loop {
            if let Some(result) = analysis.step(8)? {
                return Ok(result);
            }
        }
    }

    #[test]
    fn fits_full_source_and_owns_the_downbeat() {
        for (rate, seconds, meter) in [(44_100, 30, 3), (48_000, 600, 4)] {
            let result = analyze(rate, seconds, meter, false).unwrap();
            let actual_meter = result.meter.unwrap();
            assert_eq!(actual_meter.numerator, meter as u16);
            assert_eq!(result.grid.beat_count, seconds * 2);
            assert_eq!(
                result.grid.applicability_range.end_frame,
                u64::from(rate * seconds)
            );
            assert!(result.grid.nominal_tempo_millibpm.abs_diff(120_000) < 400);
            let witness = result
                .grid
                .beat_at(actual_meter.downbeat_ordinal as u32)
                .unwrap()
                .unwrap();
            assert_eq!(witness.position.whole_frame, actual_meter.downbeat_frame);
            assert!(witness.position.whole_frame < u64::from(rate) / 25);
        }
    }

    #[test]
    fn fits_steady_unaccented_beats_without_claiming_meter() {
        let result = analyze(48_000, 32, 1, false).unwrap();
        assert_eq!(result.grid.beat_count, 63);
        assert_eq!(result.grid.nominal_tempo_millibpm, 117_188);
        assert_eq!(result.meter, None);
    }

    #[test]
    fn refuses_silence_and_a_phase_discontinuity() {
        assert_eq!(analyze(48_000, 30, 0, false), Err(Error::NotAvailable));
        assert_eq!(analyze(48_000, 45, 4, true), Err(Error::NotAvailable));
    }

    #[test]
    fn integer_wave_preserves_envelope_across_channel_counts_and_partial_bins() {
        let frames = 531;
        for channels in [1, 2] {
            for (encoding, width) in [(Encoding::S16, 2), (Encoding::S24, 3), (Encoding::S32, 4)] {
                let new =
                    || Owned::new(48_000, frames, vec![0.0; 3], vec![0.0; MAX_BEATS]).unwrap();
                let mut reference = new();
                let mut direct = new();
                for (length, magnitude) in [(193, 1i32), (91, 2), (247, 0)] {
                    let mut normalized = vec![];
                    let mut raw = vec![];
                    for i in 0..length * channels {
                        let signed = if i % 2 == 0 {
                            -magnitude
                        } else {
                            magnitude.min(1)
                        };
                        let value = signed << (width * 8 - 2);
                        normalized.push(signed as f32 * 0.5);
                        raw.extend_from_slice(&value.to_le_bytes()[..width]);
                    }
                    reference.push(&normalized, channels).unwrap();
                    direct.push_integer_pcm(encoding, &raw, channels).unwrap();
                }
                assert_eq!(direct.consumed, frames);
                assert!(direct
                    .bins
                    .iter()
                    .zip(reference.bins)
                    .all(|(a, b)| (a - b).abs() < 1e-6));
            }
        }
    }
}
