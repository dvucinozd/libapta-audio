// SPDX-License-Identifier: Apache-2.0
// Included only in the staged host probe. Zero denotes an unsupported quarter.
fn partial_agreement(rates: [f32; 4]) -> bool {
    let (mut count, mut sum) = (0, 0.0);
    let (mut low, mut high) = (f32::INFINITY, f32::NEG_INFINITY);
    for rate in rates {
        if rate == 0.0 {
            continue;
        }
        if !rate.is_finite() || rate < 0.0 {
            return false;
        }
        count += 1;
        sum += rate;
        low = low.min(rate);
        high = high.max(rate);
    }
    if !(2..=3).contains(&count) {
        return false;
    }
    let mean = sum / count as f32;
    (40.0..=300.0).contains(&mean) && high - low <= 0.01 * mean
}

#[cfg(test)]
mod partial_tests {
    use super::*;

    #[test]
    fn requires_two_or_three() {
        assert!(!partial_agreement([0.0; 4]));
        assert!(!partial_agreement([0.0, 110.0, 0.0, 0.0]));
        assert!(partial_agreement([0.0, 110.0, 0.0, 110.2]));
        assert!(partial_agreement([110.0, 0.0, 110.1, 110.2]));
        assert!(!partial_agreement([110.0; 4]));
    }

    #[test]
    fn spread_uses_every_supported_rate() {
        assert!(partial_agreement([99.5, 0.0, 100.5, 0.0]));
        assert!(!partial_agreement([99.5, 100.0, 100.51, 0.0]));
        assert!(!partial_agreement([90.0, 90.0, f32::NAN, 0.0]));
        assert!(!partial_agreement([39.0, 39.0, 0.0, 0.0]));
        assert!(!partial_agreement([301.0, 301.0, 0.0, 0.0]));
    }
}
