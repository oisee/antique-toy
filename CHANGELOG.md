# What's New

## v31 (2026-12-03)

**Re-verification against the current tools. MinZ, mza, mze, mzd and mzx built from MinZ main of 2 December 2026; every new cycle count measured with `mze` / `mze80`.**

### Corrected (outdated or wrong)

- **Chapter 23 --- MinZ case study rewritten.** The production pipeline is HIR → MIR2 → per-function calling conventions → PBQP → Z80, with Z80, Z80N and eZ80 ADL target modes. The LIR backend was retired (MinZ ADR 0044, PR #85, October 2026); the Z3-based VIR backend was removed from the compiler and kept only as an offline oracle (ADR 0043, ADR 0047); claims withdrawn by MinZ's own prior-art audit (report 116) no longer appear. TSMC described as what production actually emits (spill into the reload's immediate, non-recursive code only). Parser is Participle-based, not hand-written. `mzd --analyze` (no such flag) removed. Version reference updated (last tag v0.25.4). Iterator-chain and generator status aligned with MinZ's iteration audit, including what does not work. Benchmark: MinZ report 141 (26 frozen C leaf kernels: 0.55 of SDCC 4.6.0's T-states, 0.76 of llvm-z80 -O2, with the report's own caveats).
- **Chapter 23 --- superoptimiser sidebar.** Three of four example rules were wrong: `LD A,0 : NEG → SUB A` saves 3 bytes / 11 T (not 2 bytes); `LD A,B : ADD A,0 → LD A,B : OR A` and `SCF : RR A → SCF : RRA` are not in the published rule set and are not equivalences. Replaced with rows checked against `rules.json`. Same fix in Appendix J.
- **Chapter 23 --- GPU sidebar.** The provenance claims (mir2gpu produced Appendix K's tables; 1,284 LOC; 256/256 on three vendors; SQL-on-ZX with Z3-chosen registers; PFCCO expansion) could not be confirmed or depended on the retired backend; rewritten around what exists (`mz --emit cuda|opencl|vulkan|metal`, `--gpu-run`).
- **Appendix P --- register allocation.** "O(1) for 91% of functions" was eligibility, not a hit rate, and the tables never drove production code generation; the Z3 column ("36 s / 645 functions") and the SDCC 4.5.0 four-function table removed. Research figures attributed to z80-optimizer. New P.13: what the production allocator does, with measured results.
- **Appendix E --- eZ80.** Cycle counts corrected (LEA 3, PEA 6, TST A,n 3, TST A,r 2, TSTIO 4, IN0/OUT0 4, STMIX/RSMIX 2; previously 4/7/7/4/12/7/4). Suffix table rewritten: `.S/.L` select the operation mode, `IS/IL` the immediate length (the old table said the third letter controls address width). Added the `.S` undefined-upper-byte and `.SIL` MBASE-store traps. The Z80 8×8 multiply listing lost the last low bit of the product (13 × 11 gave $001E); fixed with a final `RR C`, now 339--347 T and 15 bytes (was quoted as 196--204 T).
- **Appendix F --- Z80N.** `LDDX` moves HL down but DE *up* (was "like LDD"); added `LDWS` and `ADD rr,nn`; instruction count about 30, not 40; eZ80 `TST` 3 cycles, not 7. New "Tool support" paragraph.
- **Chapter 22 --- Agon.** Sprite-move cost was counted on the CPU side only (~390 T); the routine sends 14 bytes, about 2,240 eZ80 cycles of link time at 1,152,000 baud. LEA comparison: 54 T on the Z80 against 3 cycles.
- **Chapter 11 --- Table #5.** Octave 1 is not "every period divisible by 16"; in octave 2 the clean notes are C D E G A B and D#, not "all natural notes" (F = 1080 is not divisible by 16).
- **Appendix D.** `make test` sample output; new section on `mza` compatibility and on measuring routines with `mze`. Refreshed against MinZ main of 3 December 2026 (pull request #387): `mza` now accepts symbolic and spaced index displacements, `LOW`/`HIGH`, unary minus on symbols, `:`-separated statements, `DISPLAY`, `ASSERT`, minimal `DEVICE`/`SAVESNA`, and assembles the undocumented index-copy forms as one instruction; 27 of 30 examples assemble byte-identically. Still refused, with a reason: `LUA` (ch07), `SAVEBIN` and dot-repeat (ch14), a predefined symbol redefined with another value (ch17 `ATTR_BASE`).
- **Chapter 23, Appendix F.** Tool lists updated: `mza` status, `mzd` prints the copy register, `mzx --model next` (headless Next subset; sprites, copper, tilemap and esxDOS traps not yet verified against the hardware documentation), and the opt-in block-profile tools (`mz --profile-map`, `mzprof`, `mz --profile-use`).
- **README.** Clockwork described as it is (PSG/VT2/BTP viewer with markers and export; editor and memory planner are roadmap items).
- **Build.** Makefile no longer points at a deleted mza path (`MZA ?= mza`); `make test` creates `build/` (rle_intro failed without it); `test_mza_compat.sh` takes `MZA` from the environment and uses `$TMPDIR`.

### Corrections from reader feedback

Einar Saukas --- author of the BIFROST* and NIRVANA engines and of ZX0 and RCS --- sent corrections; each was checked against public sources before it went in, and he is now named in the new Acknowledgements page and in a credit note at each corrected place.

- **Chapter 8 --- multicolor history rewritten.** The chapter dated multicolor to the early 2000s (Black Crow #05) and said it was impractical in games until DenisGrachev's 2019 "LDPUSH" article. In fact multicolor appears in games from 1984 (the Spectrum Computing "Multicolour" group lists 105 titles, 43 before 2000), and reusable game engines arrived in 2011--2016: ZXodus (Andrew S. Owen, 2011, 8x1, 18 columns; used by Bozxle), BIFROST* (Einar Saukas, 2012, 8x1, 18 columns), NIRVANA (2013, 8x2, 30 columns; first games 2014, two of them by DenisGrachev's RetroSouls), NIRVANA+ (2015, 32 columns), BIFROST*2 (2016, 8x1, 20 columns); Buzzsaw+ (Jason J. Railton, 2011) was an early modern game built around the effect. New history table with catalogue sources. DenisGrachev's article describes the renderers of his games Old Tower (2018) and GLUF (2019) and itself calls the LD/PUSH method a known one; the published source shows ZXodus (2011), BIFROST* and NIRVANA already generating their attribute output as LD/PUSH code with the colours in the immediates. "Old Tower was a proof of concept, GLUF the production engine/framework" was wrong: both are complete games with their own routines; his released engine is Ringo-8 (2022). GLUF's "~70,000 T per frame" was the frame budget, not the renderer's cost: a full-height multicolor area takes ~43,000 T (his figure). The claim that GLUF was developed on Pentagon (not in the source article) was removed from the contention box, which now notes NIRVANA's 48K/128K calibration. Glossary (LDPUSH, Multicolor, DenisGrachev, Old Tower, GLUF, new Einar Saukas and Andrew S. Owen entries), index, outline and the Ch.3 cross-reference follow.
- **Chapter 14 --- new section "Reorder the screen first: RCS".** RCS before ZX0 saved 110--775 bytes on each of 13 game loading screens (5,234 bytes, 16.3%, in total); on the book's own generated example screens it gains little and loses up to 18 bytes. Decoder costs assembled and timed: 27 bytes (buffered, needs a 6,912-byte buffer, 727,381 T), 38 bytes (274,586 T), 58 bytes on-screen, 112-byte integrated RCS+ZX0 (2.3--2.5 M T vs 0.3--0.7 M T for `dzx0_standard`). Appendix C points to it; glossary entry added.
- **Chapter 14 --- benchmark figures and recommendations (second round of notes, 3--4 December).** ZX0 was listed as "~52%, ~100 T/byte, ~70 bytes"; it is 592,694 bytes (48.0%), ~75 T/byte, 68 bytes --- ahead of Exomizer on the corpus. Added ZX0 Turbo (~60 T/byte, 126 bytes) and Shrinkler (44.4%, 209 bytes; ~6,200 T/byte as we measured it, reported as ~10,000); filled in Hrum (641,658 bytes, ~97 T/byte, 119 bytes) and Hrust 1 (~120 T/byte, ~250 bytes). Tradeoff diagram, recommendations, "Choosing the right compressor", "What the Numbers Mean in Practice" and the cheat sheet no longer recommend ApLib, Pletter 5 or ZX7; Shrinkler replaces Exomizer as the maximum-ratio choice and Exomizer is kept as the per-file alternative. The new figures are Einar Saukas's, citing Introspec's 2021 comparison on the CPCWiki forum; the forum post could not be retrieved, so we re-ran the benchmark ourselves (next entry). Megademica (2019) is no longer described as a ZX0 production. Appendix C and the Chapter 13 mention follow.
- **Chapter 14 --- "Checking it ourselves".** Because the new figures come from the author of ZX0, we re-ran the benchmark instead of taking them on trust. Introspec's 2017 archive (`compression2017.7z`) contains his corpus: 77 files, exactly the 1,233,995 bytes of the article. Every packer we could build was run on it, every Z80 depacker assembled from published source and timed in `mze`, every output verified. **Confirmed:** ZX0 592,694 bytes to the byte, 74.6 T/byte (reported ~75), Turbo 59.0 (~60), decompressors 68/126/187/673 bytes; ZX7 653,879 bytes and 107.5 T/byte; LZ4 722,512 bytes and 34.9 T/byte; Shrinkler 44.4% (~44.5%) with a 209-byte depacker; ZX0 ahead of Exomizer on this corpus (by 892 bytes against Exomizer 3.1.3, 47 of 77 files); RCS + ZX0 smaller than ZX0 on every real screen tried (62 of 62). **Corrected:** Shrinkler unpacks at about 6,200 T/byte with the current depacker, not ~10,000. **Qualified:** on a second corpus of our own (83 files, 967,273 bytes, two thirds text and binary) Exomizer is 1.0% ahead of ZX0, so the chapter says "depends on the file" rather than "ZX0 compresses better"; and ApLib with the apultra packer (601,117 bytes) is closer to ZX0 than the 2017 figure, though still behind on ratio, speed and size. **Not re-run:** Hrum, Hrust 1, MegaLZ, Pletter 5 (Windows-only packers). Scripts and per-file results: `tools/depack_bench/`.
- **Chapter 14 --- sections reordered** so that nothing is compared before it is explained: Memory Problem, RLE and Delta, How LZ Works, MegaLZ Revival, ZX0, The Benchmark, Pre-Compression, Practical Pipeline, Numbers in Practice, Cheat Sheet.
- **Chapter 8 --- "The View from 2012".** New subsection summarising Einar Saukas's *Jogos 80* article on multicolor (issue 9, July 2012, pp. 16--19), with permission: the Timex Extended Color comparison, the list of synchronisation difficulties, and what ZXodus and BIFROST* cost a program (about 6 and 3.5 times slower). OCR text of the article kept in `_in/articles/`.
- **Ch.14 / Appendix C: the "12-byte" RLE decompressor was 13 bytes.** Einar Saukas counted it; we assembled it and he is right. Replaced with his 12-byte routine (count N means N+1 copies, 255 ends the stream), assembled and run in the emulator against a hand-made stream. Per-pair overhead in Appendix C is now 42 T, not 46. Two leftover mentions of ZX0's decompressor as 70 bytes are now 68.
- **Chapter 2 --- pixel-to-attribute address.** Einar Saukas's routine (`OR $87 / RRA / RRA / SRL A`, 31 T, 8 bytes, as posted on the Spectrum Computing forum) replaces the 34 T, 9-byte version as the recommended one; J. Pirés's 27 T, 7-byte variants for the first and last scanline of a cell (same thread) replace the 32 T special case as the fast path, which is kept as the version that leaves A untouched. All checked over every pixel address $4000--$57FF.
- **Missing figures in the PDF/EPUB.** Releases showed only 18 of the referenced images: `make release` runs `make clean` (which deletes `build/screenshots/`) right before the book build, the browser-prototype screenshots were never generated by any script, and 12 figures referenced as `../../illustrations/...` were not rewritten for the combined file. Fixed: `build_book.py` normalises all `../../` image paths, reports missing images (`--strict-images` fails on them) and warns when mermaid diagrams will render as code; `tools/screenshots.py --prototypes` captures the prototypes with headless Chrome; new `make figures`, which `make release` now runs after `clean`.
- **Acknowledgements page** added as front matter of the English edition (previously only in the README).

### New content

- **Appendix Q: Idioms a Compiler Taught Us, and How to Test a Compiler.** Byte-wise word compares (16 T vs 30 T), reading a bound from memory without staging (34 T vs 50 T), signed range test as one unsigned compare (14 T vs 29 T; words 29 vs 62), fractions kept in bytes with `JR NC / INC` (eZ80: 12/16 vs 26 cycles), 17-bit sums via carry, pointer walks and their safety condition (496 T vs 1,058 T), free pair vs PUSH/POP, `INC rr` for small steps, store sinking (221 T vs 455 T), eZ80 `LEA` copies (3 vs 9 cycles) and `MLT` staging (8 vs 14), upper-byte liveness, no-wrap facts; then differential fuzzing of a compiler with mutation checks and poisoned registers.
- **Chapter 22: "VDP Time Is the Budget"** (link arithmetic: 2,304 bytes per 50 Hz frame; work per byte; buffered commands; fixed-size lists; primitive boundaries; prerecorded, skip-safe command streams; measuring on the VDP side) and **"Compiling for the Agon"** (ADL rules a compiler must follow; MLT recognition 22,548 → 631 cycles per vertex; natural-source vs hand-written gap table, 1.1--2.9x, measured on `mze80`).
- **Chapter 11:** "How Fine Is the Pitch Grid?" (period step in cents per register; when just intonation survives the rounding; natural tone tables), "The Envelope as a Voice" (envelope pitch resolution; sync-buzz with a measured listing, 573 T), "Drums Without a DAC", "Update Rate: 50 Hz Is Coarse for Glides" (glide step listing, 160 T), and "Allocating Voices by Measured Weight" for TurboSound / 3×AY.
- **Glossary:** VDP link budget, upper byte (ADL), sync-buzz, pointer walk, PBQP, differential fuzzing, mutation check.

### Demo teardowns: how output routines actually perform

About thirty ZX Spectrum demos and intros (1998--2025) were run in an emulator model of a Pentagon 128 (71,680 T per frame), cut into parts by which code writes to the screen, and timed. Every figure is marked measured, counted from code, or estimated; nothing was checked on real hardware. **No code from the productions is reproduced**: techniques are described in our own words and credited, and every listing is new.

- **Appendix R: How Demos Put Pixels on Screen --- A Measured Catalogue of Output Routines.** Ten families --- periodic rows by POP/PUSH (5.9--8.1 T per byte), map-byte-is-opcode strips (8.0), compiled frames (10.5--18.9), stack copies (12.3--14.9), copy-time symmetry (14.7--15.2), LDI chains (16.0--22.8), threaded tile procedures (126 T per cell), planar tile catalogues with stream players (189--260 T per cell), pair-addressed chunk output (26--28.9), attribute-only fields (29--78 T per cell), thick-stroke fills (62--84) --- each with when to use it and an original example. Eleven new programs in `appendices/examples/appr_*.a80`, each self-checking against a plain reference loop and measured by `measure.sh` (sjasmplus + `mze --cycles`). Includes a correction to our own earlier reading of one demo (a mirror copier mistaken for a chunk blitter) and three estimates of ours that the measurements overturned.
- **Chapter 8: "Hiding the Grid Instead of Breaking It".** Colour by attribute cells under black strokes wide enough to cover the cell staircase (12 px minimum, from half a cell diagonal), as in *kkolor*: the two layers, the 3D as a loop of prepared pictures, per-picture costs (171,000--376,000 T), palette rules, when to use it.
- **Chapter 13: "Four Lessons from Taking 4K Intros Apart".** One output path with effects as tables; generated tables (a polar map without square roots, a texture from the intro's own output, half a sine and an oscillator); precalculation shown as "decrunching" (12 frames of real unpacking, about 37 s of tables); per-scanline `$7FFD` switching (192 writes a frame, 66,254 of 71,680 T) and its limits.
- **Chapter 9: "Eager by the Numbers".** The ring of eight ready attribute frames, interrupt and copy cost (11,274 T, 14.7 T per byte), generation cost per effect (29,500--38,100 T), symmetry at copy time, stripes through a cell-code map, the unrolled zoomer; the author's published budgets confirmed. **Chapter 10:** *Down* measured (four phases from two bitmaps and an attribute inversion; 64,000 of 215,000 T per picture). **Chapter 12:** a drum interrupt measured at about 141,000 T (1.97 frames).
- **Chapter 20:** two emulator notes --- the INT line as a 32 T window plus the one-instruction `EI` delay, exposed by a 1K intro; loading TR-DOS releases by emulating the `$3D13` call contract instead of running the ROM.
- **Acknowledgements:** new section "Works we learned from". **Glossary:** threaded tile procedure, opcode strip, planar tile catalogue, stream player, pair-addressed chunk output, compiled frame, attribute frame ring, cell-code map, colour by cells, per-scanline screen switching, INT window; seven productions added.
- **Build:** `make test-appr` runs `appendices/examples/measure.sh`. It needs an `mze` built from MinZ of December 2026 (set `MZE=`); the March 2026 binary reports 0 T for these programs.

### Advanced tricks re-verified (sjasmplus + `mze --cycles`; 8-bit routines over all 256 inputs, two-input routines over all 65,536 pairs)

Wrong and fixed:
- **mulu112 (Ch.4, App. A, App. E):** the last product bit never reached C (wrong for 64,256 of 65,536 pairs); added `RR C`; 339--347 T, not 196--204 (Dark's original figure is still quoted as his). Signed wrappers had the same bug: now 435--474 / 451--490 T. Cube and fixed-point budgets recomputed (~340 T per multiply; 56,160 T per cube). `examples/multiply8.a80` had an unfinished, wrong `mulu8`; replaced with an MSB-first shift-and-add.
- **mulu_fast (square table):** ignored the carry of B+C (wrong for all 32,640 pairs with B+C ≥ 256); rewritten with a 1 KB table, exact, 128--134 T. The quarter-square method is exact (the "0.25 rounding error" text was wrong).
- **divu111:** correct, but 368--392 T, not 236--244.
- **MIN/MAX (Sidebar 4.5b):** beaten: MIN 5 instructions / 20 T, MAX 6 / 24 T.
- **"Z flag is write-only" (Ch.4, App. K, App. O.12):** false as an absolute claim: `PUSH AF : POP BC : LD A,C : RLCA : RLCA` gives CY = Z in 33 T without branching; the claim now holds only for the register-only search pools.
- **CMWC pRNG:** period ≈ 2^67 (253·2^59), not (253^8−1)/254; 35 + 8 bytes, 183 T. Ion 14 bytes; XORshift 21 bytes, 92 T; triangular random is exact (A+B)/2.
- **App. K:** mul8 sequences are correct only with CY = 0 and B = 0 on entry (168/254 wrong with CY = 1), now stated; speed-ups recomputed against the corrected 339 T loop (average 9.6×); ×255 16-bit 34 T; carry\_compare correct but not optimal (`CP K : SBC A,A : INC A`, 15 T), novelty claims softened; ABS HL was wrong for 32,640 values (new 13-instruction, 52 T sequence); NOT HL did not compute NOT (replaced); branching ABS 14/22 T; MIN/MAX HL,DE 41--42 T; K.5b: HLH'L' measures 34/34/24 T, so **HLIX** wins (19% faster, not HLH'L' 30%); SHA-256 has eight working variables; K.6 packed cassette had 6 of 7 entries wrong (replaced with a correct ×96/48/24/12/6/3 chain); sled sizes 8 / 15 bytes; `mul8_library.asm` in z80-optimizer gives wrong products from 250 of 254 entry points (warning added).
- **Ch.13:** branching mask 7 bytes (six saved); intro256 breakdown 108 bytes (76 + 32); Hole 17 generator listing overwrote the CALL opcode (`INC HL` added); at most 14,080 CALLs fit in $5B00--$FFFF (not ~60,000); JR addr−1 trick: `LD SP,HL` is $F9, not $31; slow video codec 7.2 KB for 3 minutes, not 8.8 KB.
- **App. N:** the sqrt generator listing is a skeleton, not a sqrt (marked); generator 18 bytes / 18,963 T; MUL3/5/7 expansions use C instead of clobbering B.
- **App. A:** 96 timing-table entries measured; `LD (IX+d),n` is 19 T, not 23; SCF flags, OUTD note fixed; LDIR 32 bytes 667 T; down_hl 26/46/65 T; split-counter loop 1,959 vs 5,825 T; pixel_addr does not return a bit mask; `LD L,5 / LD A,(HL)` 14 T.

Correct as printed: SBC A,A mask / conditional zero / CMOV / ABS (8/24/24 T), div3 = A×171>>9, branchless table entries, reciprocal division table, div8 table entries (with B = 0), Z80N fix-unsigned listing, Hole 11, CALL/PUSH fill rates, Ch.17 `RL (IX+d),r` sidebar (DD CB d 1x, 23 T, all sequence timings). Not re-derived (need GPU search or data not in the repository): div8 v3 averages, image-search results, App. N accuracy tables, Dark's DIVU222/MULU224/log-division figures, the 50 fps 4608pix claim.

### Tests

`make test` (sjasmplus 1.21.1): 30/31 → 31/31. `make test-mza` (mza from MinZ main, 2026-12-03, after #387): 15/30 → 27/30; the three remaining failures are `LUA`, `SAVEBIN` with dot-repeat, and a predefined symbol redefined with a different value (table in Appendix D). `test_mza_compat.sh`: 19 OK/14 FAIL/1 SKIP → 31 OK/2 FAIL/1 SKIP; every example mza assembles is byte-identical to sjasmplus. Listings: 304/304 in sync. Screenshots regenerated with the current `mzx`: 22 OK, 7 skipped. EPUB builds.

### Stale translations

ES, RU and UK translations of every file changed above (including Chapters 9, 10, 12 and 20 and the glossary, changed by the demo-teardown additions) are now stale; Appendix R has no translations; see `_stale_v31` in `translations/manifest.json`. Not retranslated.

### Sources

MinZ repository (github.com/oisee/minz): ADR 0038, 0043, 0044, 0047, 0048--0050, 0054, 0056; `docs/Nanz_Iteration_Audit.md`; `scripts/README.md`; reports 116 and 139--141; PRs #85, #206--#220, #241--#244, #299--#387. z80-optimizer `rules.json` and README. Clockwork README on GitHub.

### Book stats

23 chapters + 18 appendices (A--R). English edition.

---

## v30 (2026-03-29)

Appendix K: div8 v3, carry\_compare and new idioms, K.5b multi-accumulator arithmetic, K.7 three-level validation. Chapter 13: pRNG image search and pRNG video codec sections. (Summary reconstructed from the commit log; v30 had no changelog entry.)

---

## v29 (2026-03-28)

**RMDA techniques + register allocation + branchless library. Material from z80-optimizer, minz-vir, and .ded^RMDA.**

### New content

**Chapter 4 — Sidebar 4.5b: The SBC A,A Trick.** Five levels of branchless computation: mask → conditional zero → CMOV → ABS → MIN/MAX → div3. Z flag write-only proof. "Makes the impossible merely expensive."

**Chapter 13 — Section 13.3b: The CALL-Chain.** Full analysis of Hole 17 enigma (.ded^RMDA, 256b, Lovebyte 2021). CALL-as-pixels technique, pRNG (Patrik Rak CMWC ×253), JR addr-1 free-opcode trick, EXX dual-bank, self-closing graph. Hole 11 (8-byte intro): INC↔DEC self-modifying semaphore.

**Chapter 17 — Sidebar: RL (IX+N),R.** Undocumented DDCB dual-store opcodes for scroll+copy in one instruction. RMDA's 4608pix technique: 50fps pixel scrolling on ZX48K. Three-destination variant with PUSH HL + LD (nnnn),HL for reflection/parallax/water.

**Appendix K — Branchless updates.** MIN/MAX (8i, 32T), CMOV (6i, 24T), div3 EXACT. Reciprocal division table (/3, /5, /7, /10). "Branch usually wins on Z80" caveat. Bool convention (CY + 0xFF/0x00).

**Appendix N — Focused search breakthrough.** gray_decode now EXACT (13 ops, Vulkan RX 580, <1s). Key insight: smaller op pools → deeper search → better results.

**Appendix O — Section O.12: Z Flag Is Write-Only.** Exhaustive GPU proof that no branchless Z→CY conversion exists on Z80.

**Appendix P: Register Allocation as a Solved Game** (NEW). 83.6M shapes enumerated, 37.6M enriched with 15 metrics. O(1) lookup for 91% of functions. Five-level pipeline: cut vertex → enriched table → EXX → GPU partition → Z3. Phase transition at 6-7 variables. Hidden infeasibility (43% shapes lack accumulator). Smart CALL save (17T vs 34T). VIR corpus validation (820 functions, move=34%). Real-world analysis: The Hobbit, ZX demos.

### Credits

- .ded^RMDA (Maxim Muchkaev, Samara) — CALL-chain, RL (IX+N),R, Hole series
- Patrik Rak (Raxsoft) — CMWC pRNG
- z80-optimizer — branchless library, flag proofs, register allocation tables, div3 EXACT
- minz-vir — mir2gpu verification (Vulkan 20/20)

### Book stats

23 chapters + 16 appendices (A-P). English edition.

---

## v20 (2026-02-28)

**Russian translation updated to v20 + community feedback fixes.**

### Community feedback (Aki, Rombor via SinDiKat Slack)

**Ch11 (Sound Architecture):** AY history corrected -- Investronica first integrated the AY into the Spanish Spectrum 128K, Sinclair adopted it, Amstrad inherited it for +2/+3. Chip variant clarified: the Spectrum 128K uses the AY-3-8912 (fewer I/O ports), not the 8910. "Without a dedicated sound CPU" reworded to "without dedicating the CPU to sound generation."

**Ch12 (Music & Sync):** "synthesiser" corrected to "PSG (Programmable Sound Generator)" for consistency with Ch11.

**Ch02 illustration:** Pixel row 109 → 107 in `ch02_screen_layout.png` (reported by Rombor). Address bits were correct, only the final row number was wrong: 64 + 5×8 + 3 = 107.

Full feedback log: `_in/tasks/feedback-2026-02-28.md`

### Translation Memory tool + Russian edition

Built `translations/tm.py` -- a paragraph-level Translation Memory system that aligns v0.6 EN with existing translations, diffs current EN at block level, and exports only the delta for LLM translation. The tool found that **87% of blocks were unchanged** since v0.6, so only 13% needed retranslation (~89% cost savings).

**How it worked:**
1. `tm.py build` segmented all 28 items at git tag v0.6, aligned EN blocks with RU/ES/UK translations positionally, stored in `tm.json` (3,976 segments)
2. `tm.py diff ru` classified each block as EQUAL (87%), MODIFIED (4%), or NEW (9%)
3. `tm.py export ru <chapter>` generated structured translation jobs containing only delta blocks, with previous RU as reference for MODIFIED blocks
4. Parallel Claude agents translated all delta blocks (~482 across 26 stale chapters + glossary + appendices)
5. `tm.py apply ru <chapter> <file>` reassembled complete RU chapters from TM (unchanged blocks) + agent output (new/modified blocks)
6. 6 new appendices (D-J) translated from scratch in parallel

**Result:** All 28 existing RU items updated from v0.6 to v20. 6 new appendices added. 34/34 OK, 0 stale, 0 missing.

**New files:**
- `translations/tm.py` -- Translation Memory tool (build/diff/export/apply/stats)
- `translations/tm.json` -- TM database (~3.5 MB, 3,976 segments)
- `translations/README-tm.md` -- TM tool documentation

## v19 (2026-02-28)

**z80-optimizer coverage + mermaid rendering fix.**

**Chapter 23 (AI-Assisted): Superoptimiser sidebar** — new section 23.5b covering z80-optimizer (oisee, 2025):
- Brute-force Z80 superoptimisation: 602,008 provably correct rules from exhaustive length-2 enumeration
- Explains methodology (full state equivalence, 406 opcodes × 406 opcodes, 34.7B comparisons)
- Bridges peephole optimisation (MinZ, 23.5) with the "Z80 they still don't know" discussion (23.6)
- Positions exhaustive search as "the other AI" alongside neural-network-based code generation

**Appendix J (Modern Tools): z80-optimizer entry** in J.5 (PC Demoscene Toolchain):
- Tool listing with usage context, example rules, and cross-reference to Ch.23

**Build fix:** Mermaid fenced code blocks now render correctly in PDF/EPUB. `build_book.py` converts `` ```mermaid id:xxx `` to `` ```{.mermaid} `` for pandoc compatibility.

## v18 (2026-02-27)

**Ped7g feedback patches + scene identity fixes.**

**Chapter 4 (Maths): Signed multiply section** — fills a gap identified by Ped7g where Ch05 calls `mul_signed` 8 times but it was never implemented:
- Two's complement primer (bit 7 = sign, $FF = -1, NEG for abs)
- Sign extension idiom: `rla / sbc a,a` (2 bytes, 8T, branchless)
- `mul_signed` (B,C signed → HL, ~240-260T) and `mul_signed_c` wrapper (A,C → HL) matching Ch05 calling conventions
- Cost comparison table: unsigned vs signed vs square-table

**Chapter 14 (Compression): Ped7g's self-modifying RLE sidebar** — complete 120-byte working mini-intro contributed with permission:
- 9-byte core depacker using SP as data pointer and `db $18,0` → `jr` self-modifying exit trick
- Byte count analysis, interrupt safety note, advanced variants (`jp $C3C3` trick)

**Appendix F: Z80N T-state audit** — nearly all values were wrong (halved). Corrected against wiki.specnext.dev:
- PIXELDN/PIXELAD/SETAE: 4→8T; LDIX/LDDX: 5→16T; LDIRX/LDDRX/LDPIRX: 5→21/16T
- MIRROR/SWAPNIB: 4→8T; TEST: 7→11T; barrel shifts: 4→8T
- PUSH nn: 11→23T; ADD HL/DE/BC,A: 4→8T; NEXTREG: 12→20T / 8→17T; OUTINB: 5→16T
- MUL D,E (8T) was the only correct one

**Scene identity corrections** across glossary, 5 chapters, and all 3 translations:
- sq ≠ psndcj: sq = Screamer (Skrju), psndcj = cyberjack (TBK/Triebkraft + 4D)
- "4th Dimension" → "4D+TBK (Triebkraft)" throughout
- Added Ped7g and Screamer (sq) to glossary Key People tables

## v17 (2026-02-27)

**Appendix J (modern tools), Ch.20 refactor, Ped7g feedback fixes.**

- New Appendix J: Modern Development Tools
- Ch.20 refactored with Unity/Unreal as data generators, Farbrausch sidebar
- Ped7g feedback: shadow register warning fix, pixel_addr fix, Quick Cost table fix, --syntax=abf, VSCode regex, RLE byte count correction

## v16 (2026-02-26)

**Pre-compression data preparation + packer benchmark tool.**

**Chapter 14 (Compression) expanded** with new section "Pre-Compression Data Preparation":
- Shannon entropy as theoretical floor for compression — with Python code to compute it
- Second derivative encoding: sine vs quadratic decay insight (visually identical curves, but quadratic has constant 2nd derivative → compresses to near-zero)
- Transposition for tabular data: column-major reordering of interleaved XYZ vertex tables, AY register dumps, animation keyframes — with concrete entropy measurements (7.52 → 2.58 bits/byte)
- Mask/pixel plane separation for sprites (10–20% ratio improvement)
- Practical transforms table for 8 common demo data types
- Key insight: transpose + delta + fast packer often beats raw + slow packer (better ratio AND faster decompression)
- Two new exercises: transpose-and-measure, quadratic substitution

**New tool: `tools/packbench.py`** — packer benchmark and streaming decompression estimator:
- `bench` mode: run real packer binaries on data files, measure compressed sizes (falls back to Introspec's benchmark ratios when binaries unavailable)
- `budget` mode: 128K memory map from TOML config — reserved areas, per-effect compressed storage, bank utilization
- `timeline` mode: streaming decompression scheduler — models overlap/pause/streaming phases for seamless demo effect transitions; `--what-if` compares all 9 packers per effect
- `analyze` mode: pre-compression data analysis — entropy comparison across transforms (raw/delta/delta²/XOR), stride-based transposition testing, curve fitting (linear/quadratic R²), periodicity detection, actionable suggestions
- All modes support `--json` for Clockwork integration
- 9 packer profiles from Introspec's benchmark + Ped7g's upkr feedback
- 4 platform presets (spectrum48, spectrum128, pentagon128, next)

**New config: `demo/packbench.toml`** — Antique Toy demo memory budget and timeline preset (5 effects: torus, plasma, dotscroll, rotozoomer, credits).

**New Makefile targets:** `packbench`, `packbench-budget`, `packbench-timeline`, `packbench-analyze`.

## v12 (2026-02-24)

**Comprehensive review pass.** Full technical audit of all 23 chapters with systematic fixes:

**12 HIGH severity fixes:**
- Ch.02: RET cc T-state values corrected (5/11T → 11/5T taken/not-taken) across 6 comments + timing table
- Ch.04: Patrik Rak and Raxoft identified as same person throughout
- Ch.07: `SET n,(DE)` / `RES n,(DE)` rewritten — instructions don't exist on Z80, replaced with (HL) approach
- Ch.10: False claim that `LD (addr),SP` doesn't exist removed (ED 73, 20T)
- Ch.11: AY mixer value corrected ($28 → $18 for noise C)
- Ch.15: Contended memory table corrected — only $4000-$7FFF contended on 48K, not all RAM
- Ch.16: XOR sprite inner loop timing corrected (98T → 134T), JR NZ annotations fixed throughout
- Ch.18: `spawn_bullet` bug fixed — D register zeroed before `ADD IX,DE`
- Ch.19: AABB worst-case recounted (156T → ~270T), `tile_at` recounted (40T → ~182T)
- Ch.23: DOWN_HL argument rewritten — was claiming correct code was buggy

**19 MEDIUM severity fixes:** LDIR formula standardised to (N-1)×21+16, PUSH operation order corrected, byte counts fixed, Agon 60Hz corrected, IM2 IY save added, invalid `ld hl,a` replaced, and more.

**AI smell cleanup:** Removed chain-of-thought leaks ("Wait -- that is wrong"), cut philosophical padding sections, eliminated word-level tics (remarkably, deceptively simple, paradigm shift, borders on magic, etc.), trimmed defensive balancing and motivational pep talks across 9 chapters.

**Two new tools:**
- `tools/autotag.py` — semi-automatic code block classifier and tagger (--preview, --apply, --stats)
- `tools/audit_tstates.py` — T-state audit comparing inline annotations with computed values (--scan-chapters, --asm-check)

**Code block pipeline:**
- 79 bare code blocks classified and tagged with language (z80/mermaid/text)
- 279 code blocks tagged with `id:chNN_slug` identifiers
- 271 .z80 + 8 .mmd canonical listings extracted to `listings/`
- Final audit: 0 WRONG, 0 PARTIAL T-state annotations
- All 29 assembly units compile with sjasmplus

## v11 (2026-02-24)

- Art-top/Gogin attribution fix across affected chapters.
- MCC sidebar content added.
- ZXDN research integrated.

## v10 (2026-02-24)

- External listings system (`tools/manage_listings.py`): extract, inject, verify, stats commands.
- Unified versioning via `version.json` + `build_book.py`.
- UNDER CONSTRUCTION banner for work-in-progress chapters.

## v0.8 (2026-02-24)

**Chapters expanded.** Three thin chapters significantly deepened:

- **Chapter 7 (Rotozoomer):** Three rotozoomer variants compared -- monochrome bitmap (full pixel), chunky (2x2/4x4), and attribute-based (32x24 colour grid). New sections on fixed-point stepping mechanics, self-modifying code at the byte level, texture design, and boundary handling. Credits corrected: GOA4K and Refresh are by Exploder^XTM.
- **Chapter 10 (Dotfield Scroller):** POP-trick deep dive with interrupt risks and SP-save patterns. Lissajous, helix, and multi-wave trajectory formulas. 4-phase colour cycling code with attribute byte manipulation. Demoscene lineage from Born Dead to Introspec's Eager.
- **Chapter 13 (Size-Coding):** Now covers the full range from 256 bytes to 4K intros. New size-coder's toolkit (register assumptions, DJNZ tricks, RST as 1-byte CALL, overlapping instructions). 4K intro section with GOA4K (Exploder^XTM), inal and Megademica (SerzhSoft). AY bytebeat and procedural graphics compo sections added.

**Five new appendices** (all 9 now complete, A--I):

- **E: eZ80 Quick Reference** -- ADL mode, MLT/LEA/PEA/TST, Agon Light 2 specifics.
- **F: Z80 Variants** -- Z80N (Next) instructions organised by the pain they solve, R800 (MSX turboR) pipeline and MULUB/MULUW, Soviet clones, comparison table.
- **H: Storage APIs** -- TR-DOS (Beta Disk 128) and esxDOS (DivMMC) with complete port maps, ROM API, and working code examples.
- **I: Bytebeat & AY-Beat** -- Classic PCM bytebeat adapted for the AY-3-8910. Formula cookbook (12 tone + 4 volume formulas), envelope drone, music theory for algorithms (scale tables, arpeggios, ornaments, chord progressions, L-system grammars, PRNG with curated seeds).

**New assembly example:** `aybeat.a80` -- 320-byte AY-beat engine demonstrating pentatonic scales, I-IV-V-I chord progression, arpeggio, step ornaments, envelope drone, and noise percussion. 19 bytes of musical data, three channels of generative sound.

**9 new diagrams** added across chapters 3, 8, 9, 14, 19, 20, 21, 22, 23. All 23 figures tagged with `<!-- figure: chNN_name -->` for greppability and translation tracking.

29 compilable examples, all passing. ~180K words (English).

## v0.7 (2026-02-24)

- Appendix D: Development environment setup (sjasmplus, VS Code, DeZog, emulators).
- Three new chapter examples: ch21 game skeleton (128K, 438 lines), ch22 Agon entity system (240 lines), ch23 AI-assisted diagonal fill (149 lines).
- README rewritten with honest platform positioning ("this book lives on the ZX Spectrum"), per-chapter platform tags, TL;DR with direct download link.
- 28 compilable examples, all passing.

## v0.6 (2026-02-23)

- All 23 chapters drafted. All 4 language editions (EN, ES, RU, UK) built and released.
- Translation manifest system for staleness tracking.
- ~128K words (English), ~575K words total across all languages.
