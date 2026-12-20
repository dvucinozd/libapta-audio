"""Private S465 host replay. Run from repository root in WSL."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

PIN = "14c2acf137a8c709ce04889b00d5b105d0230afa"
MAIN = """
use libapta::{spectral_grid::Analysis, steady_grid::MAX_BEATS, wav::Encoding};
fn main() {
    let rate = std::env::args().nth(1).unwrap().parse().unwrap();
    let pcm = std::fs::read("pcm").unwrap();
    let n = (pcm.len()/4) as u64;
    type A = Analysis<Vec<[f32;3]>,Vec<f32>>;
    let mut a = A::new(rate,n,vec![[0.;3];A::required_bins(rate,n).unwrap()],
                       vec![0.;MAX_BEATS]).unwrap();
    for b in pcm.chunks(8192) { a.push_integer_pcm(Encoding::S16,b,2).unwrap(); }
    loop {
        if let Some(r) = a.step(8).unwrap() {
            println!("result {} {}",r.tempo_millibpm,r.grid.map_or(0,|x|x.grid.beat_count));
            break;
        }
    }
}
"""


def inject(src):
    for key, prefix in [
        ("use crate::{", "extern crate std;"),
        ("let profiles = fold(", """
        std::println!("search {:?} {} {} {} {}",self.best,index,period,tempo,harmonic);
        if !harmonic {
            if let Some(value) = std::env::args().nth(2) {
                let p: f64 = value.parse().unwrap();
                let c = (p+0.5) as usize;
                std::println!("cross");
                let alt = fold(&self.bins.as_ref()[..self.written],p,c,&mut |_| Ok(()))?;
                std::println!("donor {:?}",select_phase(&alt,p,c));
            }
        }
        std::println!("own");
        """),
        ("if at < 1.2 ||", 'std::println!("support {} {} {}",point,at,best);'),
        ("match choices {", 'std::println!("choices {:?}",choices);'),
    ]:
        assert src.count(key) == 1, key
        src = src.replace(key, prefix + "\n" + key)
    return src


def build(root, trace):
    repo = root / ("trace" if trace else "base")
    repo.mkdir()
    with sp.Popen(["git", "archive", PIN, "Cargo.toml", "Cargo.lock", "rust"],
                  stdout=sp.PIPE) as archive:
        sp.run(["tar", "xf", "-"], cwd=repo, stdin=archive.stdout, check=True)
        assert archive.wait() == 0
    src = repo / "rust/src/spectral_grid.rs"
    if trace:
        src.write_text(inject(src.read_text()))
    main = repo / "rust/examples/rate.rs"
    main.parent.mkdir(exist_ok=True)
    main.write_text(MAIN)
    target = repo / "target"
    sp.run(["cargo", "build", "--release", "--offline", "--locked", "--quiet",
            "--target-dir", target, "-p", "libapta", "--example", "rate"],
           cwd=repo, check=True)
    return target / "release/examples/rate"


def audio(rate, source):
    return sp.check_output(["ffmpeg", "-nostdin", "-v", "error", "-threads", "1",
                            *source, "-map", "0:a:0", "-ar", str(rate), "-ac", "2",
                            "-f", "s16le", "-"])


def run(root, folder):
    base, trace = (build(root, t) for t in (False, True))
    rates = [44100, 48000]
    for num in (range(1, 5) if folder else [0]):
        if folder:
            f = folder / f"APTA-S365-{num:02}.mp3"
            manifest = json.loads((folder.parent / "manifest.json").read_text())
            assert hashlib.sha256(f.read_bytes()).hexdigest() == manifest[f.name]
            source = ["-i", f]
        else:
            source = ["-f", "lavfi", "-i", r"aevalsrc=if(lt(mod(t+0.25\,0.5)\,0.035)\,0.85*sin(2*PI*120*t)\,0):s=48000:d=60"]
        direct = {r: audio(r, source) for r in rates}
        periods = {}
        for rate in rates:
            (root / "pcm").write_bytes(direct[rate])
            lines = sp.check_output([trace, str(rate)], cwd=root, text=True)
            periods[rate] = lines.splitlines()[0].split()[-3]
        for rate, other in zip(rates, reversed(rates)):
            (root / "other").write_bytes(direct[other])
            converted = audio(rate, ["-f", "s16le", "-ar", str(other), "-ac", "2",
                                     "-i", root / "other"])
            for name, pcm in [("direct", direct[rate]), ("converted", converted)]:
                (root / "pcm").write_bytes(pcm)
                expected = sp.check_output([base, str(rate)], cwd=root, text=True)
                lines = sp.check_output([trace, str(rate), periods[other]], cwd=root, text=True)
                assert lines.splitlines()[-1] == expected.strip()
                bpm, count = map(int, expected.split()[1:])
                if not num:
                    assert abs(bpm - 120000) < 100 and count == 120
                if num == 4:
                    assert ((bpm + 5)//10, count) == ((10284, 0) if rate == 44100 else (10289, 422))
                print("case", num, rate, name, hashlib.sha256(pcm).hexdigest())
                print(lines, end="")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        run(Path(work), Path(sys.argv[1]) if len(sys.argv) > 1 else None)
