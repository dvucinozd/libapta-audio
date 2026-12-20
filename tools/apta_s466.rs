// SPDX-License-Identifier: Apache-2.0
// Included only in the temporary S466 replay of the frozen spectral grid.
fn vertex(values: &[f32], j: usize, n: usize) -> f64 {
    let a = f64::from(values[(j + n - 1) % n]);
    let b = f64::from(values[j]);
    let c = f64::from(values[(j + 1) % n]);
    let curve = a - 2.0 * b + c;
    let delta = if curve < 0.0 && b > a && b > c {
        (0.5 * (a - c) / curve).clamp(-0.5, 0.5)
    } else {
        0.0
    };
    (j as f64 + delta + n as f64) % n as f64
}

fn nearby(a: f64, b: f64, period: f64, n: usize) -> bool {
    let d = (a - b).abs();
    d.min(n as f64 - d) * period / n as f64 * HOP as f64 / f64::from(RATE) <= 0.05
}

#[cfg(test)]
#[test]
fn s466_boundary() {
    assert_eq!(vertex(&[1., 3., 1.], 1, 3), 1.);
    assert_eq!(vertex(&[3., 1., 2.], 0, 3), 3. - 1. / 6.);
    assert_eq!(vertex(&[2., 3., 3.], 2, 3), 2.);
    assert!((vertex(&[1., 3., 2.], 1, 3) - (1. + 1. / 6.)).abs() < 1e-12);
    assert!(nearby(54.9, 0.1, 55., 55));
    assert!(nearby(0., 4.6875, 55., 55));
    assert!(!nearby(0., 4.688, 55., 55));
}
