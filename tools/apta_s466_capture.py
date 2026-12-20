# SPDX-License-Identifier: Apache-2.0
"""Build a temporary phase-only variant and capture predictions without labels."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import wave

from apta_s341 import require, sha, verify
from apta_s446_capture import sources
from apta_s465 import PIN, audio

MAIN = """
use libapta::{spectral_grid::Analysis, steady_grid::MAX_BEATS, wav::Encoding, Error};
fn main() {
    let rate = std::env::args().nth(1).unwrap().parse().unwrap();
    let pcm = std::fs::read("pcm").unwrap();
    let n = (pcm.len()/4) as u64;
    type A = Analysis<Vec<[f32;3]>,Vec<f32>>;
    let mut a = A::new(rate,n,vec![[0.;3];A::required_bins(rate,n).unwrap()],
                       vec![0.;MAX_BEATS]).unwrap();
    for b in pcm.chunks(8192) { a.push_integer_pcm(Encoding::S16,b,2).unwrap(); }
    loop {
        match a.step(8) {
            Ok(None) => continue,
            Err(Error::NotAvailable) => println!("0"),
            Ok(Some(r)) => {
                print!("{}", (r.tempo_millibpm+5)/10);
                if let Some(g) = r.grid {
                    for i in 0..g.grid.beat_count {
                        let p = g.grid.beat_at(i).unwrap().unwrap().position;
                        print!(" {}",p.rounded_milliseconds(rate).unwrap());
                    }
                }
                println!();
            }
            Err(e) => panic!("{:?}", e),
        }
        break;
    }
}
"""


def edit(src):
    start = src.index("fn select_phase(")
    original = src[start:src.index("#[cfg(test)]", start)]
    retry = original.replace("fn select_phase(", "fn retry_phase(")
    retry = retry.replace("Fallible<Option<usize>", "Fallible<Option<f64>")
    i = retry.index("distance(point, j)")
    j = retry.index("<= 0.05", i) + len("<= 0.05")
    retry = retry[:i] + """nearby(vertex(&shared, point, cells),
                            vertex(band, j, cells), period, cells)""" + retry[j:]
    retry = retry.replace("Some((point, product))", "Some((vertex(&shared, point, cells), product))")
    helper = Path(__file__).with_name("apta_s466.rs").read_text()
    for old, new in [
        ("let phase = match select_phase(&profiles, period, cells) {", """
        let decision = select_phase(&profiles, period, cells).map(|p| p.map(|x| x as f64));
        let decision = match decision {
            Err(Error::NotAvailable) if !harmonic => match retry_phase(&profiles, period, cells) {
                recovered @ Ok(Some(_)) => recovered,
                _ => decision,
            },
            _ => decision,
        };
        let phase = match decision {
        """),
        ("phase: usize,", "phase: f64,"),
        ("phase as f64 / cells", "phase / cells"),
    ]:
        require(src.count(old) == 1, old)
        src = src.replace(old, new)
    return src + helper + retry


def build(root):
    with sp.Popen(["git", "archive", PIN, "Cargo.toml", "Cargo.lock", "rust",
                   "tests/fixtures/dj-sections-v1-combined.apta.hex"],
                  stdout=sp.PIPE) as archive:
        sp.run(["tar", "xf", "-"], cwd=root, stdin=archive.stdout, check=True)
        require(archive.wait() == 0, "archive")
    src = root / "rust/src/spectral_grid.rs"
    main = root / "rust/examples/rate.rs"
    main.parent.mkdir(exist_ok=True)
    main.write_text(MAIN)
    for mode in ("original", "candidate"):
        args = ["--offline", "--locked", "--release", "-p", "libapta"]
        if mode == "candidate":
            src.write_text(edit(src.read_text()))
            sp.run(["cargo", "test", *args, "--lib", "s466_boundary"], cwd=root, check=True)
        sp.run(["cargo", "build", *args, "--example", "rate"], cwd=root, check=True)
        (root / "target/release/examples/rate").rename(root / mode)


def pair(root, pcm, rate):
    (root / "pcm").write_bytes(pcm)
    return [list(map(int, sp.check_output([root / mode, str(rate)], cwd=root).split()))
            for mode in ("original", "candidate")]


def rates(root, folder):
    rows = []
    for num in (range(1, 5) if folder else [0]):
        if num:
            file = folder / f"APTA-S365-{num:02}.mp3"
            manifest = json.loads((folder.parent / "manifest.json").read_text())
            require(sha(file.read_bytes()) == manifest[file.name], "input")
            source = ["-i", file]
        else:
            source = ["-f", "lavfi", "-i", r"aevalsrc=if(lt(mod(t+0.25\,0.5)\,0.035)\,0.85*sin(2*PI*120*t)\,0):s=48000:d=60"]
        direct = {r: audio(r, source) for r in (44100, 48000)}
        for r, other in [(44100, 48000), (48000, 44100)]:
            (root / "other").write_bytes(direct[other])
            converted = audio(r, ["-f", "s16le", "-ar", str(other), "-ac", "2",
                                  "-i", root / "other"])
            for pcm in (direct[r], converted):
                a, b = pair(root, pcm, r)
                if not num:
                    require(a == b and a[0] == 12000 and len(a) == 121, "synthetic")
                rows.append([num, r, a, b])
    return rows


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        build(root)
        rates(root, None)
        if len(sys.argv) > 1:
            base, folder, imports, output = map(Path, sys.argv[1:])
            verify(base)
            result = dict(rates=rates(root, imports), controls=[])
            wav = root / "input.wav"
            for group, key, _ in sources(base, folder, wav):
                with wave.open(str(wav)) as f:
                    data = f.readframes(f.getnframes())
                require(sha(data) == key, "PCM")
                result["controls"].append([group, key, *pair(root, data, 48000)])
                print(len(result["controls"]), flush=True)
            with output.open("x") as f:
                json.dump(result, f)
