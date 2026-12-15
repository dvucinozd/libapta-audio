// SPDX-License-Identifier: Apache-2.0
// Included only in the temporary host copy of spectral_grid.rs.
fn local_clock(
    bins: &mut [[f32; 3]],
    value: u32,
    check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
) -> Fallible<bool, Error> {
    let len = bins.len() as f32;
    let index = |scale: u32| {
        (f64::from(value * scale) * 4.0 * f64::from(len) / (100.0 * f64::from(BPM_PER_HOP)) + 0.5)
            as u32
    };
    let mut vote = value <= 15000;
    for channel in 0..2 {
        let mean = bins.iter().map(|b| b[channel]).sum::<f32>() / len;
        let mut energy = 0.0;
        for (i, bin) in bins.iter_mut().enumerate() {
            if i % 512 == 0 {
                check(Phase::Window)?;
            }
            let w = 0.5 - 0.5 * libm::cosf(core::f32::consts::TAU * i as f32 / len);
            bin[2] = (bin[channel] - mean) * w;
            energy += bin[2] * bin[2];
        }
        let base = power(bins, index(1), Phase::Quarter, check)?;
        let twice = power(bins, index(2), Phase::Quarter, check)?;
        vote &= energy > 0.0 && twice > base && 2.0 * twice >= 0.02 * len * energy;
        std::eprintln!("power {base} {twice} {energy}");
    }
    for bin in bins {
        bin[2] = bin[0] + bin[1];
    }
    Ok(vote)
}

fn audit_windows(
    bins: &mut [[f32; 3]],
    check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
) -> Fallible<(), Error> {
    let frames: usize = std::env::var("S418_FRAMES").unwrap().parse().unwrap();
    let value: u32 = std::env::var("S418_RATE").unwrap().parse().unwrap();
    let count = (frames / (12 * 48000)).max(1);
    let edge = |i: usize| (frames * i).div_ceil(count * 512);
    let mut hits = 0;
    for i in 0..count {
        let part = &mut bins[edge(i)..edge(i + 1)];
        let vote = local_clock(part, value, check)?;
        hits += usize::from(vote);
        std::eprintln!("window {} {vote}", part.len());
    }
    std::eprintln!("double {}", hits * 2 > count);
    Ok(())
}
