# Depacker benchmark (Chapter 14, "Checking it ourselves")

Measures compressed size, Z80 depacker size and decompression speed (T-states
per output byte) for ZX0, ZX7, ApLib, LZ4 and Exomizer, and verifies every
decompressed file against the original.

Layout expected under `$BENCH_DIR` (default `./bench`):

- `bin/` --- `zx0` (github.com/einar-saukas/ZX0), `exomizer` (3.x, bitbucket.org/magli143/exomizer),
  `apultra` (github.com/emmanuel-marty/apultra), `rcs` (github.com/einar-saukas/RCS),
  `sjasmplus`, and an `mze` built from current MinZ main (older builds report 0 T-states).
  `lz4` and `z88dk-zx7` are taken from the system (edit `PACK` in `bench.py`).
- `src/ZX0`, `src/z80depacker` (github.com/uniabis/z80depacker) --- depacker sources.
- `dl/calg.tgz`, `dl/cant.tgz` --- Calgary and Canterbury corpora (corpus.canterbury.ac.nz).
- `dl/zxart.json` --- ZX-Art API listing (standard pictures, ordered by votes); `getscr.py` fetches the first 30.

Second corpus: `mkcorpus.py`, then `bench.py all '' full`, then `report.py`.

Introspec's corpus: unpack `compression2017.7z` (introspec.retroscene.org/hype/), copy the five
`_corpus/` subfolders to `$BENCH_DIR/icorpus/`, then
`BENCH_ORG=0x0100 BENCH_CORPUS=$BENCH_DIR/icorpus BENCH_TAG=_i bench.py all '' full` and `report_i.py`.
With `BENCH_ORG` below `$4000` the harness runs in `mze -t cpm` (all RAM), which lets files up to
about 40 KB be unpacked; larger ones are counted for size only. `bin/shrinkler` is built from
github.com/askeksa/Shrinkler.

Method: each file is cut to 24,576 bytes; the image (harness, depacker, packed
data) loads at `$4000` and unpacks to the top of memory. T-states are the emulator total
minus the 69 T of harness instructions. A second run dumps the output through
port `$23` and compares it with the original.

`results_introspec_corpus_2026-12-20.json` and `results_second_corpus_2026-12-20.json` hold the
per-file results behind the chapter's tables. Not covered: Hrum, Hrust 1, MegaLZ, Pletter 5.
The default ApLib depackers do not handle offsets above 32K; four large files fail verification
for that reason and are excluded from ApLib's timing.
- `ZX7` (path to z88dk-zx7) and `PT3_DIR` (Vortex Tracker `TestModules` directory) are read from the environment.
