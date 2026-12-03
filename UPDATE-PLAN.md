# UPDATE-PLAN — v31 (December 2026)

Inventory of statements about MinZ / mza / mze / mzd / mzx / other tools / versions / flags / benchmark numbers / techniques, with a verdict for each, then what was changed. Checked against MinZ `origin/main` be9f16e46 (2026-12-02); the mza/mzd rows were re-checked on 4728766c4 (2026-12-03, after #387) with freshly built `mz`, `mza`, `mze`, `mze80`, `mzd`, `mzx`; sjasmplus 1.21.1; z80-optimizer local checkout (tag v1.1.0); Clockwork on GitHub (last push 2026-03-02).

Legend: **T** still true (how verified) · **O** outdated → fixed (source) · **W** wrong → fixed · **U** unverifiable (kept with attribution, or removed)

## Chapters

| Ch | Statement | Verdict |
|---|---|---|
| 01--10, 12, 14--21 | No MinZ/mza/mze/mzd/mzx statements (grep). Listings outside the "advanced tricks" set not re-audited. | -- |
| 04 | SBC A,A sidebar, multiply/divide routines | see "Advanced tricks" below |
| 11 | Natural Table #5, octave 1 comment "every period divisible by 16" | **W**: 2700, 2025, 1620... are not; fixed |
| 11 | "Seven of twelve notes divide cleanly -- all the natural notes of C major" | **W**: F (1080) does not divide, D# (1200) does; fixed |
| 11 | ET period table, buzz-bass formula, period-mod-16 table | **T** (recomputed) |
| 11 | TurboSound "~36 T per register write" | **U** (plausible with OUTI; kept) |
| 13 | RMDA / CALL-chain / pRNG listings | see "Advanced tricks" |
| 17 | `RL (IX+N),R` sidebar | see "Advanced tricks" |
| 22 | "13 bytes x ~30 T per RST = ~390 T per sprite move" | **W**: the listing sends 14 bytes; the cost that matters is link time (14 B at 115,200 B/s = ~2,240 eZ80 cycles); fixed, comparison-table row fixed |
| 22 | LEA vs `PUSH IY/POP IX/LD DE/ADD IX,DE` "40+ T" | **O**: 54 T and clobbers DE; LEA 3 cycles (mze80) |
| 22 | IX/IY prefix penalty 2 cycles on eZ80 | **T** (mze80: `LD A,(IX+d)` 4 vs `LD A,(HL)` 2) |
| 22 | (missing) VDP as the bottleneck; compiling for ADL | added two sections |
| 23 | "assembler used to build the examples -- MinZ's mza" | **W**: sjasmplus builds them; with mza of 2 Dec 14 of 29 failed, after MinZ #387 (3 Dec) 2 of 29 plus rle_intro; fixed |
| 23 | MinZ "version 0.18.0" | **O**: last tag v0.25.4 (2026-10-15); text now dated to main of 2026-12-02 |
| 23 | MinZ language/toolchain description (4 tools, targets ZX/CP/M/MSX/Agon) | **O**: Nanz + C frontends, HIR→MIR2→PFCCO→PBQP→Z80, targets z80/z80n/ez80, tools mza/mze/mze80/mzd/mzx (flags checked with `--help`) |
| 23 | "~90,000 lines" | **U** (current tree is far larger incl. generated tables); removed |
| 23 | mzx headless flags (`--run`, `--load`, `--set`, `--model`, `--tap`, `--exec`, `--frames DI:HALT`, `--dump-keyframes`, `--trd`, `--type`, `--screenshot`) | **T** (`mzx --help`, screenshot run) |
| 23 | "`mzx` achieves 100% Z80 coverage" | **O**: the shared Z80 core passes 1,335/1,335 FUSE tests (`mze --help`) |
| 23 | `mzd ... --analyze` | **W**: no such flag (analysis is default); removed |
| 23 | "Ten stdlib modules and 35+ peephole patterns" | **U/O**: counts changed; made non-numeric |
| 23 | TSMC "single-byte opcode patch (7-20 T) replaces a branch (44+ T)" | **O**: production emits only spill-into-reload-immediate, non-recursive, not across calls, not in ADL (pkg/mir2/tsmc_spill.go; ADR 0038 still Proposed) |
| 23 | Parser "hand-written recursive descent" | **W**: Participle-based native Go parser (MinZ CLAUDE.md) |
| 23 | Register allocation story | **O**: added Z3/VIR retirement (ADR 0043/0047), PBQP production, retractions (report 116) |
| 23 | 23.5b table: `LD A,0:NEG→SUB A` "2 bytes"; `LD A,B:ADD A,0→LD A,B:OR A`; `SCF:RR A→SCF:RRA` | **W**: 3 bytes/11 T (rules.json); the other two are not in rules.json and are not equivalences (P/V; S/Z/P); replaced with rules.json rows |
| 23 | 602,008 rules, 83 patterns | **T** (rules.json has 602,008 entries); 83 **U** (attributed); added 739K complete len-2 (README v1.0.0) |
| 23 | 23.5c mir2gpu "1,284 LOC, 256/256 on 3 vendors", "pipeline that produced the 501 sequences", SQL-on-ZX with Z3 registers, PFCCO "post-function call continuation", `puts()`→RET, `swap()`→0 | **O/U**: GPU emit exists (`mz --emit cuda/opencl/vulkan/metal`, `--gpu-run`); provenance of Appendix K tables not confirmable; SQL demo relied on retired Z3 backend; PFCCO = per-function calling-convention optimisation; examples removed |
| 23 | 18-month timeline, AI-helped/human split | **T** (kept); added the 2026 correctness campaign and benchmark (report 141) |

## Reader corrections (3 December 2026)

Checked against the Spectrum Computing catalogue entries (fetched 3 Dec 2026), the engines' published source and documentation (ZXodus `zxodus.asm`, BIFROST* `BIFROST_H.asm`, NIRVANA `nirvana.asm` / `NIRVANAENGINE.txt`), DenisGrachev's Hype article 768 (2019), the RCS and ZX0 repositories (built from source), and the Spectrum Computing forum post p=204669.

| Where | Statement | Verdict |
|---|---|---|
| 08 | Multicolor "known since at least the early 2000s" (Black Crow #05) | **W**: in games since 1984; catalogue group 1019 lists 105 titles, 43 before 2000 |
| 08 | Multicolor impractical in games until DenisGrachev (2019) | **W**: ZXodus 2011, BIFROST* 2012, NIRVANA 2013, NIRVANA+ 2015, BIFROST*2 2016; first NIRVANA games 2014 (two by RetroSouls); more than 12 released engine games by end of 2018 |
| 08 | DenisGrachev worked out code/data fusion (LDPUSH) in 2019 | **W**: his article calls it a known method; ZXodus (2011), BIFROST* and NIRVANA source already use LD/PUSH with attribute data in the immediates |
| 08 | "Old Tower was a proof of concept. GLUF ... the production engine/framework" | **W**: two complete games (Nov 2018, Jan 2019) with their own routines; his released engine is Ringo-8 (Dec 2022) |
| 08 | GLUF "~70,000 cycles per frame" for rendering | **W**: ~70,000 is the frame; full-height multicolor ~43,000, ~27,000 left (article) |
| 08 | GLUF "developed and tested on Pentagon" | **U**: not in the source article; removed |
| 08 | GLUF 8x2, 24x16, double buffer, 51 bytes/line, 25 Hz sound | **T** (article) |
| 14 | ZX0 on screens without reordering | **O**: RCS section added, measured (13 loading screens: 110--775 B saved each; 21 generated screens: -17..+128 B) |
| 14 | "Smallest RCS decoder is 27 bytes" (correction) | **T** (assembled: 27 B; needs a 6,912-byte buffer) |
| 02 | Pixel-to-attribute 34 T | **O**: 31 T / 8 B routine (exhaustive check $4000--$57FF); 32 T special case beaten by 27 T / 7 B variants, kept as the A-preserving version |
| build | Figures missing in PDF | **W**: `make release` cleaned `build/` first; prototypes never generated; `../../illustrations/` not rewritten. Fixed in the build; PDF itself not rebuilt here (no LuaLaTeX) |

## Appendices

| App | Statement | Verdict |
|---|---|---|
| A | Timing table | see "Advanced tricks" |
| D | `make test` sample "12 passed" | **O**: 31 files; sample updated |
| D | (missing) mza compatibility, measuring with mze | added; incompatibility table from fresh `make test-mza`; refreshed 3 Dec for MinZ #387 (15/30 → 27/30; three remaining failures: `LUA`, `SAVEBIN` + dot-repeat, `ATTR_BASE` redefined with a different value) |
| E | `LEA` 4, `PEA` 7, `TST A,n` 7, `TST A,r` 4, `TSTIO` 12, `IN0/OUT0` 7, `STMIX/RSMIX` 4 cycles | **W**: 3, 6, 3, 2, 4, 4, 2 (mze80 / UM0077); fixed + `TST A,(HL)` 3 added |
| E | `MLT` 6 cycles, 2 bytes | **T** (mze80) |
| E | Suffix table: third letter "controls address width" | **W**: `.S/.L` = operation mode, `IS/IL` = immediate length; rewritten, `.S` undefined upper byte and `.SIL` MBASE store trap added (ADR 0054, UM0077) |
| E | Mode-switching CALL table | **U**: kept, with MADL caveat and UM0077 pointer |
| E | Z80 8x8 multiply listing "196-204 T, 14 bytes" | **W**: listing lost the low bit of the product (13×11 = $001E) and costs 331--339 T; fixed with final `RR C`: 339--347 T, 15 bytes, checked on 406 operand pairs |
| E | "effective throughput 5x--20x" | **U**: reworded; wait states on real board not measured |
| E | VDP UART 1,152,000 baud | **U** (kept; used for link arithmetic, stated as such) |
| F | Z80N instruction T-states | **T** vs MinZ pkg/z80n table (29 entries) and `mze --cpu z80n` (`MUL D,E` run: 34 T as expected) |
| F | "roughly 40 new instructions" | **O**: about 30 (29 table entries) |
| F | `LDDX` "decrementing (like LDD)" | **W**: HL decrements, DE increments; fixed. Added `LDWS`, `ADD rr,nn` |
| F | eZ80 `TST` 7T in comparison table | **W**: 3 cycles |
| F | (missing) tool support for Z80N | added (`mza -t next`, `mzd --z80n`, `mze --cpu z80n`, `mz -b z80n`) |
| G | Note table, formulas | not re-audited beyond ch11 recomputation |
| J | z80-optimizer rule examples (same errors as ch23), "v0.1.0" | **W/O**: fixed; v1.0.0 (March 2026) noted |
| K | branchless, mul/div, div8 v3, carry_compare | see "Advanced tricks"; line about Nanz/mir2gpu kernels softened (provenance not confirmable) |
| L, M, N, O | "z80-optimizer v1.0.0" footers | **T** (tag exists) |
| P | "O(1) lookup for 91%", five-level pipeline as MinZ's allocator, "Z3 (MinZ) 36s/645fn", "37.6M enriched", VIR corpus stats as general, SDCC 4.5.0 vs optimal table | **O/W**: withdrawn by MinZ report 116; tables do not drive production (regalloc table audit). Rewrote P.6, P.7, P.12, added P.13 (PFCCO + PBQP, report 141); research numbers attributed to z80-optimizer (README/CLAUDE.md there), not re-derived |
| -- | (missing) compiler-derived idioms, compiler fuzzing | new Appendix Q, every listing measured with mze/mze80 |

## Repository facts

| Item | Verdict |
|---|---|
| Makefile `MZA_PATH := ~/dev/minz-ts/...` | **O**: path gone; now `MZA ?= mza` |
| `make test` fails rle_intro without `build/` | **W**: test now creates `build/` |
| `test_mza_compat.sh` default mza path, temp dir | **O**: `MZA=${MZA:-mza}`, temp dir under `$TMPDIR` |
| README Clockwork "timeline editing, memory budgeting, packbench feeds its memory planner" | **W**: Clockwork (GitHub, last push 2026-03-02) is a PSG/VT2/BTP viewer with markers/export; editor/planner are roadmap items; fixed |
| `version.json` | v30 already existed upstream (tag v30, 2026-03-29); this update is **v31** |

## Advanced tricks re-verification

Full per-listing results are in the v31 CHANGELOG entry ("Advanced tricks re-verified"). Summary of what was **wrong**: mulu112 (missing final `RR C`; wrong products; 339--347 T not 196--204) in Ch.4, App. A and App. E and the signed wrappers; mulu_fast (carry of B+C ignored); `examples/multiply8.a80` (unfinished `mulu8`); divu111 timing; MIN/MAX beaten; "Z flag write-only" absolute claim; CMWC period/size; App. K: mul8 preconditions, speed-ups, ×255, carry_compare not optimal, ABS HL, NOT HL, branching ABS, K.5b conclusion (HLIX wins), K.6 cassette, sled sizes, broken mul8_library.asm; Ch.13: mask bytes, intro256 breakdown, Hole 17 listing, CALL count, $31→$F9, video size; App. N sqrt skeleton, costs, MUL expansions; App. A `LD (IX+d),n` 19 T and five smaller items. **Correct**: SBC A,A levels, div3, branchless table, reciprocal and div8 tables, Hole 11, Ch.17 sidebar, 95 of 96 timing-table entries.

## Tests

| Run | Before | After |
|---|---|---|
| `make test` (sjasmplus) | 30 passed, 1 failed (rle_intro: no build/) | 31 passed, 0 failed |
| `make test-mza` (fresh mza) | 15 passed, 15 failed | 27 passed, 3 failed (mza of MinZ main 4728766c4, 3 Dec, after #387; was 15/15 on the 2 Dec build). Remaining: rotozoomer (`LUA`), rle_intro (dot-repeat `.(n)`, `SAVEBIN`), hscroll (`ATTR_BASE` = $5980 vs the target's $5800). Documented in App. D; examples left in sjasmplus syntax |
| `test_mza_compat.sh` | 19 OK (15 files + 4 regressions), 14 FAIL, 1 SKIP | 31 OK (27 files + 4 regressions), 2 FAIL (rotozoomer, hscroll), 1 SKIP; every assembling file byte-identical to sjasmplus (rle_intro skipped because sjasmplus SAVESNAs to a relative build/ path) |
| `manage_listings.py verify` | 284 tagged: 259 ok, 18 stale, 7 missing | 304 tagged, all ok (after `extract`) |
| `build_book.py --epub` | -- | builds (v31 EPUB, 3.6 MB); PDF not built here (no LuaLaTeX installed) |
| Images in PDF/EPUB (reader corrections, 3 Dec) | release v27: 18 of 47 referenced images present | EPUB: 58 of 58 referenced images (after `make figures`); 8 mermaid diagrams still render as code where `mermaid-filter` is not installed (as here); PDF not rebuilt (no LuaLaTeX) |
| `tools/screenshots.py` with fresh mzx | -- | 22 OK, 0 failed, 7 skipped |
