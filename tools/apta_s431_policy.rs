// SPDX-License-Identifier: Apache-2.0
// Included only in the temporary host copy of spectral_grid.rs.
fn meter_votes(
    strength: &[f32],
    numerator: usize,
    ordinal: usize,
    check: &mut impl FnMut(Phase) -> Fallible<(), Error>,
) -> Fallible<usize, Error> {
    let mut votes = 0;
    for q in 0..4 {
        check(Phase::Grid)?;
        let start = q * strength.len() / 4;
        let part = &strength[start..(q + 1) * strength.len() / 4];
        let (p3, s3) = meter_phase(part, 3);
        let (p4, s4) = meter_phase(part, 4);
        if s3.max(s4) >= 0.09 && (s3 - s4).abs() >= 0.045 {
            let (n, phase) = if s3 > s4 { (3, p3) } else { (4, p4) };
            if n == numerator && (start + phase) % n == ordinal {
                votes += 1;
            }
        }
    }
    Ok(votes)
}
