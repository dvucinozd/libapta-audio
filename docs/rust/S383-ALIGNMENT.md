# S383 MIDI alignment diagnostic

Parent 0481a46. The [S382 transfer](S382-TRANSFER.md) remains failed.
This is a post-score diagnostic on exposed data. It evaluates reference
support for the original decisions. It cannot grant independent transfer,
P4 qualification or permission to replace S341.

## Protocol

Re-render all 107 eligible arrangements from the original archive with
the same FluidSynth binary, settings and TimGM6mb bank. Verify the source
hash, stereo PCM16 geometry, exact 48 kHz frame count and PCM hash for
each. Extract the S369 positive log RMS difference at 10 ms after stereo
averaging. Keep all frames and preserve raw S382 captures and scores.

Use explicit constant positive MIDI tempo from tick zero, format 0 or 1,
positive PPQ, at least 16 quarter notes and a WAV covering the MIDI end
within 70 ms or longer. Divide the MIDI timeline into four equal parts.
Within each part compare binary note-on activity (positive velocity,
simultaneous events counted once) with audio onsets. Require at least
eight occupied 10 ms bins and a normalized S369 cross-correlation peak
of at least 0.10 within 70 ms of zero in a search over ±1 s. The four
peak lags must span at most 40 ms. No event shifting or clock fitting.
The release tail after MIDI end cannot contribute evidence.

Reapply S382 grading to supported cases at 1% relative tolerance for
the quarter note, half and double rates. All six S381 proposals must be
supported and correct for a positive diagnostic. The score clock is the
notated quarter note. Alignment does not prove that listeners perceive
that level as the beat.

## Reproduction

Use an empty private directory with the S382 environment. Set tools to
the checkout tools directory and folder to the original S382 directory.
One worker, 3 GiB VM, 90 seconds per render and 1800 seconds per stage.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s383_render.py" "$folder" render.json > log
timeout 1800 python "$tools/apta_s383_score.py" "$folder" render.json "$(tail -1 log)" scores.json
```

## Results

Negative diagnostic. All 107 renders matched exactly. Reference support
changed from 19 to 32. Six retained support, 26 gained it, 13 lost it
and 62 were unsupported in both checks. The two sets of grades therefore
cannot be compared as a change in detector accuracy.

| Group | Supported | Correct | Half | Double | Other error | Unknown |
|---|---:|---:|---:|---:|---:|---:|
| Unchanged S341 deliveries | 25 | 20 | 1 | 1 | 3 | 46 |
| Plain median on 36 missing | 7 | 4 | 1 | 0 | 2 | 29 |
| Six S381 additions | 0 | 0 | 0 | 0 | 0 | 6 |

Three clocks were ineligible. Overlapping failure counts across the
remaining rows were 71 excessive lag spreads, 70 distant peaks and
six weak peaks. All six proposals failed both lag tests. S381 withheld
all seven supported missing cases.

## Exploratory peak audit

Run after scoring with the private hashes below.

```sh
python "$tools/apta_s383_alias.py" "$folder" render.json scores.json
```

Of 24 quarters across the six proposals, nine peaked at zero and 15
outside ±70 ms. All 15 distant lags were within 10 ms of an integer
multiple of a notated sixteenth note. Zero-lag correlation divided by
the winning correlation in these quarters ranged from 0.744 to 0.995
with median 0.963. Repeated patterns can produce strong distant peaks.
This does not prove that the correct lag is zero or validate any BPM.
Keep all six unknown. Before further transfer, test a timing reference
using identifiable non-repeating attacks against known synthetic shifts,
drift and periodic decoys. Avoid using the proposed BPM to select lags.

123 tests passed. Repeated grading was byte-identical. Rendering took
326.61 s (253476 KiB peak RSS), grading 11.01 s (173164 KiB).

| Private artifact | SHA-256 |
|---|---|
| Protocol | a78bcd624321b4ad448fea36099568742de43b3fcf093801f64d9d450f7adda5 |
| Envelopes | 52b90e376b061b452a01cdc00bfd37c47b7193c700df6d0fb9aa9e9a2a45c718 |
| Scores | 0ae77e1555a409a7fc07147895808d6c2a7b00c17fa5d41ba5d7dfb5ac07f867 |
