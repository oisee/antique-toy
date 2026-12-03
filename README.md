# Coding the Impossible

**Z80 Demoscene Techniques for Modern Makers**

> **!!! UNDER CONSTRUCTION !!!**
>
> This book is a work in progress. Content is incomplete, may contain errors,
> and is subject to change without notice.
>
> **How this book is written:**
> 1. With assistance from LLM (Claude Opus 4.6) based on open publications and data
> 2. By Alice directly — where personal expertise is "good enough" or no available sources or in new areas
> 3. Corrections and contributions on topic are welcome — PRs open

**TL;DR:** 23 chapters + 17 appendices, ~200K words, 29 compilable examples, 4 languages. You know Z80 -- this book shows you *why* the tricks work, not *what* the registers are. [Download PDF](https://github.com/oisee/antique-toy/releases/latest)

This book lives on the **ZX Spectrum**. Most techniques -- DOWN_HL, attribute tricks, ULA timing, 128K bank juggling -- only make sense on this machine. That's where the demoscene is, and that's where the hard problems are.

The foundation (T-state budgets, fixed-point maths, compression, algorithms) is pure Z80 and works on any platform. One chapter takes the whole game to **eZ80/Agon Light 2** (~$50 on Olimex) to show how the same instruction set drives a completely different machine.

Not a beginner tutorial, not a reference manual. A cookbook for those who already know Z80 and want to understand *why* the tricks work.

## How to read this book

Chapter 1 (T-state budgets) is the foundation -- read it first. Everything after that can be read in any order, like a recipe book. Linear "here are registers, here are instructions" exposition is the "car manual from the glovebox" experience. If you already know Z80, you don't need that.

## Download

**[Latest release](https://github.com/oisee/antique-toy/releases/latest)** -- PDF (A4, A5) and EPUB in four languages:

| Language | Version | PDF | Words |
|----------|---------|-----|-------|
| English | **v31** | [Latest release](https://github.com/oisee/antique-toy/releases/latest) | ~200K |
| Russian | v20 | [book-a4-v20_RU.pdf](https://github.com/oisee/antique-toy/releases/download/v20/book-a4-v20_RU.pdf) | ~140K |
| Spanish | v0.6 | [book-a4_ES-v0.6.pdf](https://github.com/oisee/antique-toy/releases/download/v0.6/book-a4_ES-v0.6.pdf) | ~165K |
| Ukrainian | v0.6 | [book-a4_UK-v0.6.pdf](https://github.com/oisee/antique-toy/releases/download/v0.6/book-a4_UK-v0.6.pdf) | ~142K |

English is the primary edition and always ahead. Translations catch up periodically using the Translation Memory tool (`translations/tm.py`) which reuses unchanged blocks and only retranslates the delta -- see `translations/README-tm.md`.

## Contents

23 chapters + 17 appendices (A--Q), ~200K words (English), 29 compilable assembly examples.

Platform tags: **Z80** = pure Z80, any platform. **ZX** = ZX Spectrum specific. **eZ80** = Agon Light 2.

| # | Chapter | Platform |
|---|---------|----------|
| 1 | Thinking in Cycles (T-state budgets) | **Z80** |
| 2 | The Screen as a Puzzle (ULA layout, attributes) | ZX |
| 3 | Demoscene Toolbox (PUSH fill, LDI chains, SMC) | **Z80** / ZX |
| 4 | The Maths You Actually Need (multiply, PRNG, fixed-point) | **Z80** |
| 5 | 3D on 3.5 MHz (wireframe, rotation matrices) | **Z80** |
| 6 | The Sphere (texture mapping, skip tables) | **Z80** / ZX |
| 7 | Rotozoomer (chunky pixels, SMC inner loop) | ZX |
| 8 | Multicolor (beam racing, per-scanline colour) | ZX |
| 9 | Attribute Tunnels and Chaos Zoomers | ZX |
| 10 | Dotfield Scroller and 4-Phase Colour | ZX |
| 11 | Sound Architecture (AY, TurboSound, Triple AY) | ZX |
| 12 | Digital Drums and Music Sync | ZX |
| 13 | The Craft of Size-Coding | **Z80** / ZX |
| 14 | Compression (ZX0, Exomizer, LZ4, pre-compression transforms, decision tree) | **Z80** |
| 15 | Anatomy of Two Machines (128K banking, ports) | ZX |
| 16 | Fast Sprites (OR/AND, compiled, masking) | ZX |
| 17 | Scrolling (pixel, tile, hardware tricks) | ZX |
| 18 | Game Loop and Entity System | **Z80** / ZX |
| 19 | Collisions, Physics, and Enemy AI | **Z80** |
| 20 | Demo Workflow (idea to compo release) | ZX |
| 21 | Full Game -- ZX Spectrum 128K | ZX |
| 22 | Porting to Agon Light 2 (ADL mode, VDP, MOS) | **eZ80** |
| 23 | AI-Assisted Z80 Development | **Z80** |

### Appendices

| Appendix | Status | Content |
|----------|--------|---------|
| A: Z80 Instruction Reference | Done | Timing tables, fast instructions, undocumented ops, flag cheat sheet |
| B: Sine Table Generation | Done | 7 approaches compared (full table to Bhaskara I), decision tree |
| C: Compression Quick Reference | Done | 14 compressors compared, decision tree, decompressor code |
| D: Development Environment | Done | sjasmplus, VS Code, DeZog, ZEsarUX/Fuse setup, mza compatibility, measuring with mze |
| E: eZ80 Reference | Done | ADL mode, MLT/LEA/PEA/TST, Agon Light 2 specifics, porting checklist |
| F: Z80 Variants | Done | Z80N (Next), R800 (MSX turboR), eZ80 summary, Soviet clones, comparison table |
| G: AY-3-8910 Register Reference | Done | Full register map, note table, TurboSound, envelope shapes |
| H: Storage APIs | Done | TR-DOS (Beta Disk 128) and esxDOS (DivMMC) — ports, ROM API, code examples |
| I: Bytebeat & AY-Beat | Done | Classic bytebeat, AY-beat engine, formula cookbook, music theory (scales, arpeggios, L-grammars), procedural sound |
| J: Modern Tools | Done | ZX Spectrum Next IDE/SDK, DeZog, ZEsarUX, CSpect, ZX-Paintbrush, Multipaint, tools for modern retro dev |
| K: GPU Superoptimization | Done | 501 provably optimal Z80 sequences (254 mul + 247 div), branchless idioms, packed library |
| L: Z80-Optimal Floating Point | Done | Byte-aligned exponent FP family (fp8/fp16/fp24), INC H = ×2 |
| M: BCD Arithmetic | Done | GPU-proven BCD operations, DAA H-flag model, score counter |
| N: LUT Generators | Done | 12-byte programs replacing 256-byte tables, gray_decode EXACT, focused search |
| O: Meta-Analysis | Done | 21-instruction thesis, disjoint worlds, rotation dominance, Z flag write-only proof |
| P: Register Allocation | Revised v31 | 83.6M-shape feasibility tables (z80-optimizer research), phase transition, what the production MinZ allocator actually does |
| Q: Compiler Idioms & Compiler Fuzzing | New v31 | Byte-wise compares, range tests, byte fractions, pointer walks, store sinking, eZ80 LEA/MLT/upper bytes, differential fuzzing with mutation checks |
| R: Output Routines, Measured | New v31 | Ten families of screen output found in about thirty demos (POP/PUSH rows, stack copies, LDI chains, compiled frames, threaded tiles, opcode strips, planar catalogues, pair-addressed chunks, attribute fields, stroke fills), T per screen byte, eleven original measured examples |

## Building the book

Requires [Pandoc](https://pandoc.org/) and LuaLaTeX (TeX Live).

```sh
python3 build_book.py --pdf            # A4 PDF (English)
python3 build_book.py --all            # PDF A4 + A5 + EPUB
python3 build_book.py --lang es --all  # Spanish edition
python3 build_book.py --lang ru --all  # Russian edition
python3 build_book.py --lang uk --all  # Ukrainian edition
```

Or via Makefile shortcuts:

```sh
make book       # English, all formats
make book-a4    # English A4 PDF only
```

## Building the code examples

Requires [sjasmplus](https://github.com/z00m128/sjasmplus) (pinned as submodule in `tools/sjasmplus/`).

```sh
git clone --recursive https://github.com/oisee/antique-toy.git
cd antique-toy
make            # compile all 28 examples
make test       # assemble all, report pass/fail
make demo       # build the "Antique Toy" demo
```

### Examples by chapter

| Ch | Example | Technique |
|----|---------|-----------|
| 01 | `timing_harness.a80` | Border-colour cycle counting |
| 02 | `fill_screen.a80`, `pixel_demo.a80` | Screen memory, pixel plotting |
| 03 | `push_fill.a80` | PUSH-based fast screen fill |
| 04 | `multiply8.a80`, `prng.a80` | Shift-and-add multiply, PRNG |
| 05 | `wireframe_cube.a80` | 3D wireframe with rotation |
| 06 | `sphere.a80` | Sphere rendering with skip tables |
| 07 | `rotozoomer.a80` | Texture rotation with SMC patching |
| 08 | `multicolor.a80`, `multicolor_dualscreen.a80` | Beam-racing per-scanline colour |
| 09 | `plasma.a80` | Attribute-based plasma effect |
| 10 | `dotscroll.a80` | POP-trick bouncing dotfield |
| 11 | `ay_test.a80` | AY-3-8910 tone generation |
| 12 | `music_sync.a80` | Timeline sync + digital drums |
| 13 | `intro256.a80`, `aybeat.a80` | 256-byte intro skeleton, AY-beat generative music |
| 14 | `decompress.a80` | LZ77 decompressor |
| 15 | `bank_inspect.a80` | 128K memory bank inspector |
| 16 | `sprite_demo.a80` | Sprite rendering methods |
| 17 | `hscroll.a80` | Horizontal pixel scroller |
| 18 | `game_skeleton.a80` | Game loop + entity system |
| 19 | `aabb_test.a80` | AABB collision detection |
| 20 | `demo_framework.a80` | Scene table demo engine |
| 21 | `game_skeleton.a80` | 128K game: state machine, bank switching, entity loop |
| 22 | `agon_entity.a80` | Agon Light 2 porting patterns |
| 23 | `diagonal_fill.a80` | AI-assisted: naive vs optimised fill |

## Contributing

The book is about Z80 as a processor, not just ZX Spectrum as a platform. If you have materials on other Z80 machines -- Amstrad CPC, MSX, ZX Next, Robotron KC85, or anything else with a Z80 inside -- PRs are welcome. Clone the repo, add your chapter or appendix, rebuild the book.

Translations are managed via two tools:
- `translations/manifest.py` -- SHA256-based file-level staleness tracking
- `translations/tm.py` -- paragraph-level Translation Memory for incremental retranslation (87% reuse rate, ~89% cost savings vs full retranslation)

See `translations/README-tm.md` for the TM workflow.

## Companion projects

### Antique Toy (demo)

An AI-assisted multi-effect ZX Spectrum demo in `demo/src/`. Currently includes a wireframe torus with real-time rotation. More effects planned (plasma, backface culling).

### Clockwork (demo toolchain)

[Clockwork](https://github.com/oisee/clockwork) is a browser-based sync editor for ZX Spectrum demo production. As of its last update (March 2026) it loads PSG files and imports Vortex Tracker 2 and Bitphase modules, plays AY music, shows a per-frame register view and pattern grid, and exports markers as JSON or as an assembler `dw` frame table. Its roadmap lists a sync-track editor, music-aware triggers, full Z80 export and live preview as later phases; they are not implemented yet. `tools/packbench.py --json` produces data meant for a future Clockwork memory planner, which does not exist yet either.

### MinZ toolchain

[MinZ](https://github.com/oisee/minz) supplies the secondary assembler (`mza`), the headless emulators used for the v31 cycle measurements (`mze`, `mze80`), the disassembler (`mzd`) and the screenshot emulator (`mzx`). Chapter 23 is its case study; Appendix Q collects the techniques its compiler work produced.

### Tools

The `tools/` directory contains Python utilities developed alongside the book:

| Tool | Purpose |
|------|---------|
| `packbench.py` | Packer benchmark, memory budget, streaming decompression estimator, pre-compression data analysis |
| `screenshots.py` | Automated screenshot generation for book illustrations (headless `mzx`; `--prototypes` captures the browser prototypes with headless Chrome). Run `make figures` before building the PDF/EPUB |
| `manage_listings.py` | Code listing extraction, injection, and verification across chapters |
| `audit_tstates.py` | T-state annotation auditor — compares inline comments with computed cycle counts |
| `autotag.py` | Semi-automatic code block classifier and tagger |
| `translations/tm.py` | Translation Memory: paragraph-level diff, delta export, merge for incremental retranslation |

## Changelog

| Version | Date | Highlights |
|---------|------|------------|
| **v31** | 2026-12-03 | Re-verification against MinZ/mza/mze of Dec 2026: Ch.23 MinZ case study rewritten (LIR retired, VIR oracle-only, retracted claims removed), Appendix P production allocator, new Appendix Q (compiler-derived idioms + compiler fuzzing), Ch.22 VDP budget and ADL compilation, Ch.11 AY pitch grid / sync-buzz / glides / voice allocation, eZ80 and Z80N timing fixes, wrong listings fixed; reader corrections: Ch.8 multicolor history (engines since 2011), RCS before ZX0 (Ch.14), faster pixel-to-attribute routine (Ch.2), missing PDF/EPUB figures fixed in the build; demo teardowns: new Appendix R (measured catalogue of output routines), colour by cells (Ch.8), 4K lessons (Ch.13), Eager/Down measured (Ch.9, 10, 12), emulator notes (Ch.20) |
| v30 | 2026-03-29 | Appendix K div8 v3, multi-accumulator, three-level validation; Ch.13 pRNG image/video sections |
| v29 | 2026-03-28 | RMDA techniques, branchless library, Appendix P (register allocation) |
| v20 | 2026-02-28 | Russian translation updated to v20 via Translation Memory tool (87% block reuse, 6 new appendices) |
| v19 | 2026-02-28 | z80-optimizer sidebar (Ch.23), Appendix J entry, mermaid fix |
| v18 | 2026-02-27 | Ped7g feedback: signed multiply (Ch.4), RLE sidebar (Ch.14), Z80N T-state audit, scene identity fixes |
| v17 | 2026-02-26 | Appendix J (modern tools), Ch.20 refactor (Unity/Unreal as data generators, Farbrausch sidebar), Ped7g feedback fixes |
| v16 | 2026-02-26 | `packbench` tool, pre-compression data analysis, sync workflow |
| v15 | 2026-02-25 | Screenshot manifest, EPUB TeX math fix |
| v14 | 2026-02-25 | Code fence rendering fix, 28 illustrations, 10 JS prototypes |
| v13 | 2026-02-24 | MinZ toolchain showcase, automated screenshot pipeline |
| v12 | 2026-02-24 | Review fixes (12 HIGH, 19 MEDIUM), code block pipeline, mermaid LaTeX fix |
| v11 | 2026-02-24 | Attribution fixes, MCC sidebar, ZXDN research |
| v10 | 2026-02-24 | First numbered release, 29 examples compile |
| v0.8 | 2026-02-24 | 9 appendices, AY-Beat engine, ~180K words |
| v0.6 | 2026-02-23 | First translations (ES/RU/UK) |

## Acknowledgements

**Technical reviewers and contributors:**
- **Ped7g** (Peter Helcmanovsky) -- sjasmplus maintainer. Signed multiply gap (Ch.4), fix-unsigned technique and Z80N implementation (Ch.4), self-modifying RLE depacker (Ch.14), Z80N T-state audit, shadow register warnings, extensive code review.
- **Introspec** -- Illusion reverse-engineering (Hype, 2017), compression articles, Eager source discussion. Core narrative source.
- **Einar Saukas** -- author of the BIFROST* and NIRVANA multicolor engines and of ZX0 and RCS. Corrected the multicolor history and attribution (Ch.8), suggested RCS before ZX0 for screens (Ch.14), supplied the faster pixel-to-attribute routine (Ch.2), reported figures missing from the PDF.
- **Rombor** -- pixel row bug in Ch.2 screen layout illustration (first external bug report).
- **Aki** -- relayed SinDiKat Slack feedback: AY chip history corrections (Investronica/8912), PSG terminology.
- **mborik** -- AY playback frequency clarification, constant-T VGM player concept.
- **Sergio Morales** -- pixel_addr RRA/RLA bug in Ch.2 (character row calculation).
- **n1k-o** -- GABBA/Unspoken sync workflow details, demoplan spreadsheet for Ch.12 illustration.

## License

[CC BY-NC 4.0](LICENSE.md) -- free for non-commercial use, attribution required.

(c) 2025-2026 Alice Vinogradova
