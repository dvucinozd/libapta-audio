// SPDX-License-Identifier: Apache-2.0
//! Host harness for a bounded, integer-only tempo decision. No file or label inputs.
use std::io::{self, BufRead};

const MAX: usize = 197;
type Window = [u32; 4]; // path, then up to three peaks, BPM x100, zero if absent

fn near(x: u32, y: u32) -> bool {
    x.abs_diff(y) * 100 <= y
}

fn score(rows: &[Window], rate: u32) -> u32 {
    rows.iter()
        .map(|w| {
            4 * u32::from(near(w[0], rate))
                + w[1..]
                    .iter()
                    .position(|&p| near(p, rate))
                    .map_or(0, |i| 3 - i as u32)
        })
        .sum()
}

fn median(values: &mut [u32]) -> u32 {
    values.sort_unstable();
    (values[(values.len() - 1) / 2] + values[values.len() / 2]).div_ceil(2)
}

fn decide(rows: &[Window], frames: u32) -> Result<u32, &'static str> {
    let n = rows.len();
    if !(576000..=28800000).contains(&frames)
        || n != 1 + ((frames - 576000) / 144000) as usize
        || n > MAX
        || rows
            .iter()
            .flatten()
            .any(|&v| v != 0 && (!(4000..=30000).contains(&v) || v % 25 != 0))
    {
        return Err("invalid");
    }
    if n < 8 {
        return Err("short");
    }
    let mut scores = [0u32; 1041];
    let mut winner = 0;
    let mut best = 0;
    for &v in rows.iter().flatten().filter(|&&v| v != 0) {
        let s = &mut scores[((v - 4000) / 25) as usize];
        if *s == 0 {
            *s = score(rows, v);
        }
        if *s > best || (*s == best && v < winner) {
            winner = v;
            best = *s;
        }
    }
    if best == 0 {
        return Err("empty");
    }
    let mut buf = [0u32; MAX];
    let mut count = 0;
    for w in rows {
        if near(w[0], winner) {
            buf[count] = w[0];
            count += 1;
        }
    }
    if count == 0 {
        return Err("path");
    }
    let rate = median(&mut buf[..count]);
    if rows.iter().filter(|w| near(w[0], rate)).count() * 100 < 85 * n {
        return Err("path");
    }
    if rows.iter().filter(|w| near(w[1], rate)).count() * 100 < 65 * n {
        return Err("rank");
    }
    for q in 0..4 {
        count = 0;
        let mut total = 0;
        for (i, w) in rows.iter().enumerate() {
            if (i as u32 * 144000 + 288000) * 4 / frames != q {
                continue;
            }
            total += 1;
            if near(w[0], rate) {
                buf[count] = w[0];
                count += 1;
            }
        }
        if count == 0 || count * 10 < total * 7 {
            return Err("coverage");
        }
        if median(&mut buf[..count]).abs_diff(rate) * 200 > rate {
            return Err("drift");
        }
    }
    // Compare doubled integers to retain half-centi-BPM precision.
    for rival in [rate, 4 * rate] {
        if !(8000..=60000).contains(&rival) {
            continue;
        }
        let first = rows.iter().filter(|w| near(2 * w[1], rival)).count();
        let any = rows
            .iter()
            .filter(|w| w[1..].iter().any(|&v| near(2 * v, rival)))
            .count();
        if first * 10 >= n || any * 10 >= 6 * n {
            return Err("octave");
        }
    }
    for (i, &s) in scores.iter().enumerate() {
        let v = 4000 + 25 * i as u32;
        if v.abs_diff(winner) * 100 > 3 * winner && s * 10 >= 6 * best {
            return Err("rival");
        }
    }
    Ok(rate)
}

fn main() {
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let mut it = line.split_whitespace().map(|x| x.parse::<u32>().unwrap());
        let frames = it.next().unwrap();
        let data: Vec<_> = it.collect();
        assert_eq!(data.len() % 4, 0);
        let rows: Vec<Window> = data
            .chunks_exact(4)
            .map(|w| w.try_into().unwrap())
            .collect();
        match decide(&rows, frames) {
            Ok(bpm) => println!("accepted {bpm}"),
            Err("invalid") => panic!("invalid capture"),
            Err(reason) => println!("{reason} 0"),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const MINUTE: u32 = 2880000;
    #[test]
    fn stable_and_missing() {
        let mut w = [[12000, 12000, 0, 0]; 17];
        assert_eq!(decide(&w, MINUTE), Ok(12000));
        w[0] = [0; 4];
        assert_eq!(decide(&w, MINUTE), Err("coverage"));
        w[0] = [12000, 12000, 0, 0];
        w[5] = [0; 4];
        assert_eq!(decide(&w, MINUTE), Ok(12000));
        assert_eq!(decide(&[[0; 4]; 17], MINUTE), Err("empty"));
        assert_eq!(decide(&w[..16], MINUTE), Err("invalid"));
    }
    #[test]
    fn rivals() {
        for rival in [6000, 24000] {
            assert_eq!(
                decide(&[[12000, 12000, rival, 0]; 17], MINUTE),
                Err("octave")
            );
        }
        let mut w = [[12000, 12000, 0, 0]; 17];
        w[..3].fill([12100, 12100, 0, 0]);
        assert_eq!(decide(&w, MINUTE), Err("drift"));
        assert_eq!(decide(&[[12000, 12000, 0, 0]; 197], 28800000), Ok(12000));
    }
}
