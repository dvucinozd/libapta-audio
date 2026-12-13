// SPDX-License-Identifier: Apache-2.0
//! S360 opt-in host probe. No automatic registration in the Rust library.
//! Arguments: status, frames at 48 kHz, fundamental and harmonic milli-BPM,
//! then three non-overlapping third results as grid:centi-BPM, bpm:centi-BPM
//! or missing. An existing result is opaque and must be kept by the caller.

#[derive(Debug, PartialEq)]
enum Decision {
    Keep,
    TempoOnly(u32),
}

fn agrees(tempo: u32, other: u32) -> bool {
    (40_000..=300_000).contains(&other) && other.abs_diff(tempo) * 200 <= tempo
}

fn evaluate(args: &[String]) -> Result<Decision, &'static str> {
    if args.len() != 7 {
        return Err("expected status, frames, two rates and three sections");
    }
    match args[0].as_str() {
        "published" | "unsupported" => return Ok(Decision::Keep),
        "edge" | "energy" => {}
        _ => return Err("not a recoverable status"),
    }
    let number = |s: &str| s.parse::<u32>().map_err(|_| "invalid integer");
    let frames = number(&args[1])?;
    let tempo = number(&args[2])?;
    let harmonic = number(&args[3])?;
    if !(2_880_000..=28_800_000).contains(&frames)
        || !(40_000..=300_000).contains(&tempo)
        || !agrees(tempo, harmonic)
    {
        return Ok(Decision::Keep);
    }
    let mut support = 0;
    let mut has_grid = false;
    for section in &args[4..] {
        if section == "missing" {
            continue;
        }
        let (kind, rate) = section.split_once(':').ok_or("invalid section")?;
        match kind {
            "grid" => has_grid = true,
            "bpm" => {}
            _ => return Err("invalid section type"),
        }
        let rate = number(rate)?.checked_mul(10).ok_or("rate overflow")?;
        if !agrees(tempo, rate) {
            return Ok(Decision::Keep);
        }
        support += 1;
    }
    Ok(if support >= 2 && has_grid {
        Decision::TempoOnly((tempo + 5) / 10)
    } else {
        Decision::Keep
    })
}

fn main() -> Result<(), &'static str> {
    match evaluate(&std::env::args().skip(1).collect::<Vec<_>>())? {
        Decision::Keep => println!("keep"),
        Decision::TempoOnly(value) => println!("bpm={value}"),
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn check(line: &str) -> Result<Decision, &'static str> {
        evaluate(
            &line
                .split_whitespace()
                .map(String::from)
                .collect::<Vec<_>>(),
        )
    }
    #[test]
    fn supported_and_rounded() {
        assert_eq!(
            check("energy 2880000 120005 120000 missing bpm:12000 grid:12000"),
            Ok(Decision::TempoOnly(12001))
        );
        assert_eq!(
            check("edge 28800000 120000 120600 grid:11940 grid:12060 missing"),
            Ok(Decision::TempoOnly(12000))
        );
    }
    #[test]
    fn abstain_on_conflict_or_insufficient_evidence() {
        for tail in [
            "grid:12000 missing missing",
            "bpm:12000 bpm:12000 missing",
            "grid:12000 grid:12000 bpm:12061",
            "grid:6000 grid:6000 missing",
        ] {
            assert_eq!(
                check(&format!("edge 4800000 120000 120000 {tail}")),
                Ok(Decision::Keep)
            );
        }
    }
    #[test]
    fn protect_existing_and_out_of_scope() {
        for head in [
            "published 4800000 120000 120000",
            "unsupported 4800000 120000 120000",
            "edge 2879999 120000 120000",
            "edge 28800001 120000 120000",
            "energy 4800000 120000 120601",
        ] {
            assert_eq!(
                check(&format!("{head} grid:12000 grid:12000 grid:12000")),
                Ok(Decision::Keep)
            );
        }
    }
    #[test]
    fn invalid_input_is_not_evidence() {
        assert!(check("edge 4800000 120000 120000 grid:12000 grid:12000 error").is_err());
        assert!(check("error 4800000 120000 120000 grid:12000 grid:12000 missing").is_err());
    }
}
