// SPDX-License-Identifier: Apache-2.0
// Host shadow only. One complete song per process.
std::thread_local! {
    static ORIGINAL: core::cell::RefCell<std::vec::Vec<[f32; 3]>> =
        core::cell::RefCell::new(std::vec::Vec::new());
}

fn shadows(first_rate: u32) -> Fallible<(), Error> {
    ORIGINAL.with(|storage| {
        let raw = storage.borrow();
        let global = raw.iter().map(|b| b[2]).sum::<f32>() / raw.len() as f32;
        for mode in 0..4 {
            let mut rates = [0.0; 4];
            for q in 0..4 {
                let mut bins = quarter_bins(&raw, q).to_vec();
                let n = bins.len();
                let mean = if mode & 2 == 0 { global } else {
                    bins.iter().map(|b| b[2]).sum::<f32>() / n as f32
                };
                for (i, b) in bins.iter_mut().enumerate() {
                    let (j, len) = if mode & 1 == 0 {
                        (q as usize * raw.len() / 4 + i, raw.len())
                    } else { (i, n) };
                    let w = 0.5 - 0.5 * libm::cosf(core::f32::consts::TAU * j as f32 / len as f32);
                    b[2] = (b[2] - mean) * w;
                }
                let center = f64::from(first_rate) * (n as f64 * 4.0)
                    / (1000.0 * f64::from(BPM_PER_HOP));
                let first = libm::ceil(center * 0.99) as u32;
                let last = (center * 1.01) as u32;
                let mut best = (0, 0.0);
                let mut at = first;
                let mut check = |_| Ok(());
                let mut ratio = 0.0;
                if first + 1 < last {
                    while at <= last {
                        at += search(&bins, at, last, Phase::Quarter, &mut best, 4, &mut check)?;
                    }
                    let e = bins.iter().map(|b| b[2] * b[2]).sum::<f32>();
                    if e > 0.0 {
                        ratio = 2.0 * best.1 / (n as f32 * e);
                        if best.0 > first && best.0 < last && 2.0 * best.1 >= 0.02 * n as f32 * e {
                            let f = refine_bin(&bins, best.0, best.1, Phase::Quarter, &mut check)?;
                            rates[q as usize] = (f64::from(BPM_PER_HOP) * f / (n as f64 * 4.0)) as f32;
                        }
                    }
                }
                std::eprintln!("shadow {mode} {q} {ratio} {} {}", rates[q as usize], at - first);
            }
            let out = if partial_agreement(rates) { first_rate }
                else if rates.contains(&0.0) { 0 }
                else { agreed_tempo(rates).unwrap_or(0) };
            std::eprintln!("candidate {mode} {out}");
        }
        Ok(())
    })
}
