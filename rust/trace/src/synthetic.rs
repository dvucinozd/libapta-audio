/// Frozen public graph fixtures and deterministic artificial densities, host experiment only.
use super::*;
use alloc::{format, string::String};
use sha2::{Digest, Sha256};
// include_bytes paths are fixed at compile time; there is no input-file CLI.
const P3: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../docs/rust/fixtures/product-compact-cs02/assets/hmm3-pointers.u32le"
));
const E3: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../docs/rust/fixtures/product-compact-cs02/assets/hmm3-previous.u16le"
));
const L3: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../docs/rust/fixtures/product-compact-cs02/assets/hmm3-logp.f64le"
));
const M3: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../docs/rust/fixtures/product-compact-cs02/assets/hmm3-state-map.u8"
));
const P4: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../docs/rust/fixtures/product-compact-cs02/assets/hmm4-pointers.u32le"
));
const E4: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../docs/rust/fixtures/product-compact-cs02/assets/hmm4-previous.u16le"
));
const L4: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../docs/rust/fixtures/product-compact-cs02/assets/hmm4-logp.f64le"
));
const M4: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../docs/rust/fixtures/product-compact-cs02/assets/hmm4-state-map.u8"
));
pub struct FrozenGraph {
    pointers: Vec<u32>,
    previous: Vec<u16>,
    logp: Vec<f64>,
    classes: Vec<u8>,
    prior: f64,
}
impl FrozenGraph {
    pub fn graph(&self) -> Graph<'_> {
        Graph {
            pointers: &self.pointers,
            previous: &self.previous,
            log_probabilities: &self.logp,
            classes: &self.classes,
            initial_log_probability: self.prior,
        }
    }
}
pub fn load(meter: u8) -> Result<FrozenGraph, Error> {
    let (p, e, l, m, prior) = match meter {
        3 => (P3, E3, L3, M3, 0xc0221356bc07601a),
        4 => (P4, E4, L4, M4, 0xc022a6a1cc9106f7),
        _ => return Err(Error::InvalidGraph),
    };
    if p.len() % 4 != 0 || e.len() % 2 != 0 || l.len() % 8 != 0 || m.len() % 3 != 0 {
        return Err(Error::InvalidGraph);
    }
    let graph = FrozenGraph {
        pointers: collect(
            p.chunks_exact(4)
                .map(|v| u32::from_le_bytes(v.try_into().expect("four bytes"))),
        )?,
        previous: collect(
            e.chunks_exact(2)
                .map(|v| u16::from_le_bytes(v.try_into().expect("two bytes"))),
        )?,
        logp: collect(
            l.chunks_exact(8)
                .map(|v| f64::from_le_bytes(v.try_into().expect("eight bytes"))),
        )?,
        classes: collect(m.chunks_exact(3).map(|v| {
            if 16 * (v[2] as u16) < v[1] as u16 {
                if v[0] == 0 {
                    2
                } else {
                    1
                }
            } else {
                0
            }
        }))?,
        prior: f64::from_bits(prior),
    };
    graph.graph().validate()?;
    Ok(graph)
}
pub fn asset_hash() -> String {
    let mut hash = Sha256::new();
    for data in [L3, P3, E3, M3, L4, P4, E4, M4] {
        hash.update(data);
    }
    format!("{:x}", hash.finalize())
}
fn collect<T>(input: impl ExactSizeIterator<Item = T>) -> Result<Vec<T>, Error> {
    let mut values = Vec::new();
    values
        .try_reserve_exact(input.len())
        .map_err(|_| Error::Allocation)?;
    values.extend(input);
    Ok(values)
}

pub fn densities(rows: usize, meter: u8) -> Result<Vec<[f64; 3]>, Error> {
    if rows > MAX_ROWS || ![3, 4].contains(&meter) {
        return Err(Error::Capacity);
    }
    // Canonical f64 logs of the existing binary32 probabilities. This keeps
    // fixtures identical across libm or host-libc versions.
    const LOG_02: f64 = f64::from_bits(0xc00f4bd2baac1bb0);
    const LOG_96: f64 = f64::from_bits(0xbfa4e69f96d80ed2);
    const LOG_01: f64 = f64::from_bits(0xc0126bb1bd355516);
    const LOG_NON_02: f64 = f64::from_bits(0xc01a7af479fcb1e7);
    const LOG_NON_98: f64 = f64::from_bits(0xc005d376402a4d63);
    collect((0..rows).map(|row| {
        if row % (25 * usize::from(meter)) == 0 {
            [LOG_NON_02, LOG_02, LOG_96]
        } else if row % 25 == 0 {
            [LOG_NON_02, LOG_96, LOG_02]
        } else {
            [LOG_NON_98, LOG_01, LOG_01]
        }
    }))
}
