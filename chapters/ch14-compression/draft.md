# Chapter 14: Compression --- More Data in Less Space

The ZX Spectrum 128K has 128 kilobytes of RAM. That sounds generous until you start subtracting: the screen takes 6,912 bytes (6,144 pixels + 768 attributes), the system variables claim their share, the AY music player and its pattern data want a bank or two, your code occupies another few thousand bytes, and the stack needs room to breathe. By the time you sit down to store the actual content of your demo --- the graphics, the animation frames, the precalculated lookup tables --- you are fighting for every byte.

A single full-screen image on the Spectrum is 6,912 bytes. A 4K intro can fit roughly 0.6 of one. A 48K demo could theoretically hold seven screens with nothing else. But demos are not slideshows. They have music. They have code. They have effects that demand tables of precalculated data. The question is not whether to compress --- it is which compressor to use, and when.

This chapter is built around a benchmark. In 2017, Introspec (spke, Life on Mars) published "Data Compression for Modern Z80 Coding" on Hype --- a meticulous comparison of ten compression tools tested against a carefully designed corpus. That article, with its 22,000 views and hundreds of comments, became the reference that ZX coders consult when choosing a compressor. We will walk through his results, understand the tradeoffs, and learn to pick the right tool for each job.

---

## The Memory Problem

Let us be concrete about the constraints. Consider Break Space by Thesuper (Chaos Constructions 2016, 2nd place) --- a demo with 19 scenes running on a ZX Spectrum 128K. One of those scenes, the Magen Fractal by psndcj, displays 122 frames of animation. Each frame is a full 6,912-byte screen. Uncompressed, that is 843,264 bytes --- over six times the machine's total RAM.

psndcj compressed all 122 frames into 10,512 bytes. That is 1.25% of the original size. The entire animation, every frame of it, fits in less space than two uncompressed screens.

Another scene in Break Space, the Mondrian animation, packs 256 hand-drawn frames --- every square cut separately, individually compressed --- into 3 kilobytes.

These are not theoretical exercises. They are production techniques from a demo that competed at one of the scene's most prestigious parties. Compression is not an optimisation you apply at the end. It is a fundamental architectural decision that determines what your demo can contain.

### Compression as bandwidth amplifier

Introspec articulated the insight that elevates compression from a storage trick to a performance technique: **compression acts as a method to increase effective memory bandwidth**.

Suppose an effect needs 2 KB of data per frame. Store it compressed to 800 bytes and decompress with LZ4 at 34 T-states per output byte. The decompression costs 69,632 T-states --- almost exactly one frame. But you can overlap it with border time, double-buffer a frame ahead, and interleave with effect rendering. The result: more data flowing through the system than the bus could deliver from uncompressed storage. The decompressor is a data amplifier.

---

## RLE and Delta Coding

Start with the two simplest ideas. Neither needs a general-purpose packer, and each handles one kind of data very well.

### RLE: Run-Length Encoding

The simplest scheme: replace a run of identical bytes with a count and a value. The decompressor is trivial:

```z80 id:ch14_rle_run_length_encoding
; Minimal RLE decompressor — HL = source, DE = destination
rle_decompress:
        ld      b, (hl)         ; read count
        inc     hl
        inc     b
        ret     z               ; count = 255 means end
        ld      a, (hl)         ; read value
        inc     hl
.fill:  ld      (de), a
        inc     de
        djnz    .fill           ; repeat count+1 times
        jr      rle_decompress
```

Only 12 bytes of decompressor code. The format is biased by one: a count byte of N means N+1 copies, so a pair covers runs of 1 to 255 bytes, and a count of 255 ends the stream. That bias is what makes 12 bytes possible. Loading the count straight into B and testing it with `inc b` replaces three instructions (`or a`, `ret z`, `ld b,a`) with two --- the more obvious version, with a zero count as the end marker, is 13 bytes. (Einar Saukas spotted that an earlier edition of this chapter printed the 13-byte routine under the 12-byte caption, and supplied this one.)

RLE compresses beautifully when data contains long runs --- blank screens, solid-colour backgrounds, attribute fills. It compresses terribly on complex pixel art. The advantage over LZ: for size-coded intros where even ZX0's 68 bytes feel expensive, a 12-byte RLE scheme frees precious space.

RLE also benefits from **data transposition**: if your data is a 2D block (e.g., 32×24 attributes) where columns are more uniform than rows, transposing to column-major order creates longer runs. The cost is an un-transpose pass after decompression (~13 T-states/byte). Whether the total (12-byte decompressor + un-transpose code + compressed data) beats ZX0 (68-byte decompressor + compressed data) depends on your data --- measure both.

> **Sidebar: Ped7g's Self-Modifying RLE --- 9 Bytes That Rewrite Themselves**
>
> For 256-byte intros, even 12 bytes feels expensive. Ped7g (Peter Helcmanovsky, sjasmplus maintainer) contributed a self-modifying RLE depacker that compresses the decoder itself to **9 bytes of core code** --- and the exit mechanism is built into the data stream.
>
> The trick: the RLE data lives in memory *before* the depacker code. The data stream ends with the bytes `$18, $00`, which the depacker writes into the target buffer at a calculated position so that the bytes overwrite the `ld (hl),c` instruction. The byte sequence `$18, $23` assembles to `jr +$23`, which jumps forward past the depacker into the intro's main code. The data literally rewrites the code to terminate itself.
>
> Here is the complete working mini-intro --- a 120-byte binary that fills the screen with coloured stripes using only the self-modifying RLE:
>
> ```z80 id:ch14_ped7g_rle_mini_intro
> ; Ped7g's self-modifying RLE mini-intro
> ; Assemble with sjasmplus: sjasmplus rle_intro.a80
> ;
> ; The RLE data is a stream of (value, count) pairs read via POP BC.
> ; SP walks through the data as a read pointer.
> ; The db $18,$00 at the end of the data stream overwrites ld (hl),c
> ; to become jr +$23, exiting the depack loop into intro_start.
> ;
> ; Contributed by Ped7g (Peter Helcmanovsky) — sjasmplus maintainer
> ; and ZX Spectrum Next contributor. Used with permission.
>
>     DEVICE ZXSPECTRUM48, $8000
>
> target  EQU $4000
>     ORG $5B00              ; loading address → print buffer
>
> intro_data:
>     dw  target             ; initial HL value (POP HL)
> ; RLE pairs: value, count (count=0 means 256 iterations)
>     .(4*3) db $AA, 0, $00, 0    ; alternating stripe pattern
>     db  $43, 32*2, $44, 32*4, $45, 32*3, $46, 32*2, $47, 32*2
>     db  $46, 32*2, $45, 32*3, $44, 32*4, $43, 32*2
>     db  $18, $00           ; data that will overwrite ld (hl),c
>                            ; creating jr rle_loop_inner+$25
> rle_start:
>     ei                     ; simulate post-LOAD BASIC environment
>     ld  sp, intro_data
>     pop hl                 ; HL = target address
> rle_loop_outer:
>     pop bc                 ; C = value, B = repeat count
> rle_loop_inner:
>     ld  (hl), c            ; ← THIS instruction gets overwritten
>     inc hl                 ;   by the $18,$00 data to become
>     djnz rle_loop_inner    ;   jr +$23, jumping to intro_start
>     jr  rle_loop_outer
> ; 31 bytes of space — fill with helper code
>     ds  $1F
> intro_start:
>     assert $ == rle_loop_inner + 2 + $23
>     inc a
>     and 7
>     out (254), a           ; cycle border colours
>     jr  intro_start
>
>     SAVESNA "rle_intro.sna", rle_start
>     SAVEBIN "rle_intro.bin", intro_data, $ - intro_data
> ```
>
> ![Ped7g's 120-byte self-modifying RLE intro running on ZX Spectrum --- coloured attribute stripes unpacked by a 9-byte depack loop, rainbow border from the cycling OUT (254),A](../../build/screenshots/ch14_rle_intro.png)
>
> **Byte count analysis.** The depack loop is 9 bytes: `pop bc` (1) + `ld (hl),c` (1) + `inc hl` (1) + `djnz` (2) + `jr` (2) + `pop hl` (1) + `ld sp,nn` (3) = 9 core + 6 setup = **15 bytes total** for a self-contained RLE decoder with built-in exit. Compare to the 12-byte minimal RLE from the previous section, which still needs external setup and a termination check.
>
> **Interrupt safety.** SP is used as a data pointer, so interrupts will corrupt the stack. The `ei` at the start is intentional --- in a 256-byte intro loaded from BASIC, interrupts are already enabled. The occasional interrupt writes to already-consumed data behind the SP pointer, so the depack completes correctly. For the intro code itself, SP has moved past the data and the stack works normally. But do not combine this technique with IM2 or interrupt-driven music.
>
> **Advanced variants.** Ped7g notes several alternative exit strategies: (1) if the target area extends behind the depack code, the RLE data can overwrite the `jr rle_loop_outer` offset to jump further; (2) the `jp $C3C3` trick --- place `$C3` values in the data with exact counts so that DJNZ terminates when `jp $C3C3` assembles in memory, and align the intro so address $C3C3 is the continuation code. As Ped7g says: "you can invent many such things --- it always depends on the specific situation."
>
> **Credit:** Contributed by Ped7g (Peter Helcmanovsky) --- sjasmplus maintainer and ZX Spectrum Next contributor. Used with permission.

### Delta coding: store what changed

Delta coding stores differences between consecutive values rather than absolute values. Two animation frames that are 90% identical? Store only the changed bytes --- a list of (position, new_value) pairs. If only 691 bytes differ out of 6,912, the delta is 2,073 bytes (3 bytes per change) instead of a full frame. Apply an LZ packer (the next section) on top of the delta stream and it compresses further --- the difference stream has more zeros and repeated small values than raw frame data.

The Break Space Magen Fractal exploits this: 122 frames at 6,912 bytes each, compressed to 10,512 bytes total, because each frame differs from the previous by a small amount. Delta + LZ is the standard pipeline for multi-frame animations, scrolling tilemaps, and sprite animations where the figure changes pose but the background stays fixed.

---

## How LZ Compression Works

Every general-purpose compressor in this chapter belongs to the Lempel-Ziv family. Understanding the core idea helps you predict which data compresses well and which does not.

LZ compression replaces repeated byte sequences with back-references. A match says: "copy N bytes from position P bytes back in the already-decoded stream." The compressed stream alternates between **literals** (raw bytes with no useful match) and **matches** (offset + length pairs that reference earlier output).

![LZ compression: a byte stream with literals and back-references. Repeated sequences are replaced by (offset, length) tokens, reducing the stream from 16 bytes to 10 tokens.](../../illustrations/output/ch14_lz_algorithm.png)

The differences between compressors come down to encoding: how many bits for the offset, how many for the length, how to signal literal vs match. Exomizer uses sophisticated variable-length bit-level codes that compress tightly but require careful bit-extraction to decode --- hence the ~250 T-states per byte. LZ4 uses byte-aligned tokens that the Z80 processes with simple shifts and masks --- hence ~34 T-states per byte at the cost of 10 percentage points of ratio. ZX0 uses single-bit flags (0 = literal, 1 = match) with Elias interlaced codes for lengths, hitting a sweet spot between size and speed.

ZX Spectrum data compresses well because it has structure: large areas of identical bytes (black backgrounds, blank attributes), repeated patterns (tiles, fonts, UI), and correlated pixel data at regular offsets. Music compresses well too --- PT3 patterns are full of repeated note sequences and empty rows. What compresses poorly: random data, already-compressed data, and very short files where encoding overhead exceeds savings.

---

## The MegaLZ Revival

One LZ packer shows especially clearly what is format and what is implementation. MegaLZ (LVD, 2005) was the first Spectrum compressor to use an optimal parser, with Elias gamma codes and a slightly larger window than its contemporary Pletter 5. In his 2017 benchmark (below), Introspec declared it "morally obsolete." Two years later, he resurrected it himself.

The insight: the compression *format* and the *decompressor implementation* are separable problems. MegaLZ's format was good. What was bad was the Z80 decompressor. Introspec wrote two new ones:

- **Compact:** 92 bytes, ~98 T-states per byte
- **Fast:** 234 bytes, ~63 T-states per byte --- faster than three consecutive LDIRs

With these decompressors, MegaLZ "handily beats Pletter 5 and ZX7" on the combined ratio-plus-speed metric. The lesson: do not assume a compressor is dead. The format is the hard part. The decompressor is Z80 code, and Z80 code can always be rewritten.

The revival lasted two years. The next section is about the packer that overtook it on ratio, speed and decompressor size at once --- and whose author applied the same lesson, shipping one format with four decompressors.

---

## ZX0 --- The Size Coder's Choice

ZX0, created by Einar Saukas, is the spiritual successor to ZX7 and has become the default compressor for modern ZX Spectrum development. It deserves special attention.

### Why ZX0 exists

ZX7 was already remarkable: a 69-byte decompressor that achieved respectable compression ratios. But Saukas saw room for improvement. ZX0 uses an optimal parsing algorithm --- it does not just find good matches, it finds the *best possible sequence* of matches and literals for the entire file. The result is compression ratios close to much larger compressors, with a standard decompressor of 68 bytes. It was released in 2021.

### The decompressor

The Z80 decompressor for ZX0 is hand-optimised assembly, designed specifically for the Z80's instruction set. It exploits the Z80's flag register, its block transfer instructions, and the exact timing of conditional jumps to squeeze maximum functionality into minimum bytes. Here is the kind of code we are talking about:

```z80 id:ch14_the_decompressor
; ZX0 decompressor — standard version
; HL = source (compressed data)
; DE = destination (output buffer)
; Uses: AF, BC, DE, HL
dzx0_standard:
        ld      bc, $ffff       ; initial offset = -1
        push    bc
        inc     bc              ; BC = 0 (literal length counter)
        ld      a, $80          ; bit buffer: only flag bit set
dzx0s_literals:
        call    dzx0s_elias     ; read literal length
        ldir                    ; copy literals
        add     a, a            ; read flag bit
        jr      c, dzx0s_new_offset
        call    dzx0s_elias     ; read match length
        ex      (sp), hl        ; retrieve offset from stack
        push    hl              ; put it back
        add     hl, de          ; calculate match address
        ldir                    ; copy match
        add     a, a            ; read flag bit
        jr      nc, dzx0s_literals
dzx0s_new_offset:
        ; ... offset decoding continues ...
```

Every instruction pulls double duty. The accumulator serves as both a bit buffer and a working register. The stack holds the last-used offset for repeated matches. The LDIR instruction handles both literal copying and match copying, keeping the code small.

At 68 bytes, the entire decompressor fits in less space than a single ZX Spectrum character row. For a 256-byte intro, that leaves 188 bytes for everything else --- the effect, the animation, the music. For a 4K intro, 68 bytes is negligible overhead. This is why ZX0 has become ubiquitous.

The same compressed file can be unpacked by any of four decompressors from the ZX0 repository, which trade size for speed by unrolling loops:

| Decompressor | Size | Speed relative to Standard |
|--------------|-----:|----------------------------|
| Standard | 68 bytes | --- |
| Turbo | 126 bytes | about 21% faster |
| Fast | 187 bytes | about 25% faster |
| Mega | 673 bytes | about 28% faster |

You choose the decompressor at link time, not at compression time: pack once, and decide later whether 58 bytes are worth a fifth off the unpacking time.

### When to use ZX0

- **256-byte to 1K intros:** The tiny decompressor is essential. Every byte saved on the decompressor is a byte available for content.
- **4K intros:** ZX0 can decompress 4,096 bytes into 15--30 KB of code and data. Packing the whole intro behind a tiny depacker is the strategy that let SerzhSoft's Megademica (1st place, Revision 2019 --- two years before ZX0) fit what reviewers called "a full new-school demo" into 4K.
- **General demo and game development:** When you need a solid all-around compressor with a small footprint. ZX0 is not the fastest decompressor, but at about 75 T-states per byte (about 60 with Turbo) it is fast enough for anything short of per-frame streaming, and its ratio matches tools with much larger and slower decompressors.
- **RED REDUX** (2025) used the newer ZX2 variant (also by Saukas) to achieve the remarkable feat of including Protracker music in a 256-byte intro.

ZX0 is not the right choice for real-time streaming (use LZ4) or for maximum compression at any cost (Shrinkler, if you can wait for it). But for the vast majority of ZX Spectrum projects, it is the correct default.

---

## The Benchmark

We have met RLE, the LZ idea, and two packers. Now the numbers. Introspec did not simply run each compressor on a few files and eyeball the results. He designed a corpus and measured systematically.

### The corpus

The test data totalled 1,233,995 bytes across five categories:

- **Calgary corpus** --- the standard academic compression benchmark (text, binary, mixed)
- **Canterbury corpus** --- a more modern academic standard
- **30 ZX Spectrum graphics** --- loading screens, multicolour images, game screens
- **24 music files** --- PT3 patterns, AY register dumps, sample data
- **Miscellaneous ZX data** --- tilemaps, lookup tables, mixed demo data

This mix matters. A compressor that excels on English text may struggle with ZX graphics, where long runs of zeros in the pixel area alternate with near-random attribute data. Testing on real Spectrum data --- the data you will actually compress --- is essential.

### The results

Measured on total compressed size (lower is better), decompression speed in T-states per output byte (lower is faster), and decompressor code size in bytes (smaller is better for size-coded productions). The 2017 article is the base; the table adds what came after it --- ZX0 (2021) with two of its decompressors, and Shrinkler --- sorted by ratio.

| Tool | Compressed (bytes) | Ratio | Speed (T/byte) | Decompressor Size | Notes |
|------|-------------------|-------|-----------------|-------------------|-------|
| **Shrinkler** | 548,324 | 44.4% | ~6,200 | 209 bytes | Best ratio, by far the slowest (our measurement; reported as ~44.5%, ~10,000 T/byte) |
| **ZX0** | 592,694 | 48.0% | ~75 | **68 bytes** | Standard decompressor |
| **ZX0 Turbo** | 592,694 | 48.0% | ~60 | 126 bytes | Same compressed data, unrolled decompressor |
| **Exomizer** | 596,161 | 48.3% | ~250 | ~170 bytes | Wins on some files, loses on others |
| ApLib | 606,833 | 49.2% | ~105 | 199 bytes | |
| Hrust 1 | 613,602 | 49.7% | ~120 | ~250 bytes | Relocatable stack depacker |
| PuCrunch | 616,855 | 50.0% | --- | --- | Complex LZ alternative |
| Pletter 5 | 635,797 | 51.5% | ~69 | ~120 bytes | |
| MegaLZ | 636,910 | 51.6% | ~130 | ~110 bytes | 2019 decompressors: 92 bytes at ~98 T, 234 bytes at ~63 T |
| Hrum | 641,658 | 52.0% | ~97 | 119 bytes | |
| ZX7 | 653,879 | 53.0% | ~107 | 69 bytes | Predecessor of ZX0 |
| **LZ4** | 722,522 | 58.6% | **~34** | ~100 bytes | Fastest decompression |

> **Where the numbers come from.** The compressed sizes for the 2017 tools are from Introspec's article. The ZX0 and ZX0 Turbo rows, the exact Hrum size, and the speed and decompressor size of Hrum and Hrust 1 were supplied by Einar Saukas (December 2026), who cites the comparison Introspec posted on the CPCWiki forum when ZX0 was released. Einar Saukas is the author of ZX0, so we did not take the new rows on trust: the next section re-runs the benchmark. Earlier versions of this chapter gave ZX0 as "~52%, ~100 T/byte", which was wrong by any measure.

In 2017 only Exomizer broke the 600,000-byte barrier, and it paid for that with roughly 250 T-states per output byte. ZX0 packs the same corpus slightly smaller and unpacks it more than three times faster, with a decompressor less than half the size.

### Checking it ourselves

Introspec published his test files with the 2017 article (`compression2017.7z`), and the 77 files in its corpus folders add up to exactly the 1,233,995 bytes he reports. We packed all of them with current builds of every packer we could compile, assembled each Z80 depacker from its published source with sjasmplus, ran it in `mze` on every file that fits in a 64K machine together with its packed form (69 of the 77; the eight largest are counted for size only), counted T-states from the CALL to the RET, and compared every output with the original byte for byte.

| Format (packer) | Packed (bytes) | Ratio | Z80 depacker | Bytes | T/byte |
|-----------------|---------------:|------:|--------------|------:|-------:|
| Shrinkler (`-d -9`) | 548,324 | 44.4% | Madram/OVL "recall" | 209 + 2.5 KB tables | 6,228 |
| ZX0 (2.2) | 592,694 | 48.0% | Standard | 68 | 74.6 |
| | | | Turbo | 126 | 59.0 |
| | | | Fast | 187 | 56.0 |
| | | | Mega | 673 | 53.6 |
| Exomizer (3.1.3, `raw -P0`) | 593,586 | 48.1% | `deexo`, Metalbrain et al. | 169 + 156-byte table | 273 |
| ApLib (apultra 1.4.8) | 601,117 | 48.7% | spke, size-optimised | 139 | 126 |
| | | | spke, speed-optimised | 235 | 81 |
| | | | Metalbrain | 156 | 161 |
| ZX7 | 653,879 | 53.0% | Standard | 69 | 107.5 |
| | | | Turbo | 88 | 81.3 |
| LZ4 (1.9.4, `-16`) | 722,512 | 58.6% | spke | 103 | 34.9 |

What the re-run shows:

- **The ZX0 row is exact.** 592,694 bytes, to the byte; 74.6 T/byte against the reported ~75; Turbo 59.0 against ~60; decompressors of 68 and 126 bytes. ZX7 and LZ4 also land on the 2017 figures (653,879 bytes exactly, 107.5 T/byte; 722,512 bytes against 722,522, 34.9 T/byte).
- **ZX0 is ahead of Exomizer on this corpus, narrowly.** Today's Exomizer is better than the 2017 one (593,586 bytes against 596,161) and ZX0 still beats it by 892 bytes, winning on 47 of the 77 files. Exomizer wins on most of the text and binary files (11 of 13), ZX0 on most of the Spectrum files (45 of 64). Exomizer unpacked 3.7 times slower.
- **ApLib has improved too, and is still behind.** apultra packs the corpus 5,716 bytes smaller than the 2017 ApLib packer, to 48.7%. ZX0 is smaller on all 30 graphics files and 22 of the 24 music files, and its depackers are smaller and faster at each size point (68 bytes at 75 T against 139 at 126; 126 at 59 against 235 at 81).
- **Shrinkler's ratio is as reported, its speed is better than reported.** 44.4% (44.2% with its `-b` option and a 202-byte depacker), smaller than ZX0 on every one of the 77 files. The current 209-byte depacker needed about 6,200 T-states per byte, not ~10,000 --- still 83 times slower than standard ZX0, and it needs about 2.5 KB of work area for its probability tables.
- **Not re-run:** Hrum, Hrust 1, MegaLZ and Pletter 5. Their packers are in the 2017 archive only as Windows programs; those rows of the table above remain as published and as reported.

To see how much depends on the choice of files, we repeated the test on a second corpus of our own: 83 files, 967,273 bytes --- the 18 Calgary and 11 Canterbury files cut to their first 24,576 bytes, the 30 top-voted standard pictures on ZX-Art, and 24 Pro Tracker 3 modules from the Vortex Tracker test set.

| | Calgary | Canterbury | ZX-Art screens | PT3 music | All | T/byte |
|---|---:|---:|---:|---:|---:|---:|
| Exomizer | 37.6% | 33.2% | 78.3% | 33.9% | 44.9% | 295 |
| ZX0 | 38.5% | 34.4% | 78.3% | 32.7% | 45.3% | 81 (Turbo 64) |
| ApLib | 37.9% | 33.8% | 80.4% | 33.1% | 45.5% | 131 / 85 |
| ZX7 | 44.0% | 39.2% | 81.2% | 37.2% | 50.0% | 118 |
| LZ4 | 48.2% | 44.1% | 89.2% | 44.9% | 55.6% | 37 |

Here Exomizer comes out 1.0% ahead of ZX0 in total: this corpus is 65% text and binary data, where Exomizer won 23 of 29 files, while ZX0 won all 24 music modules and the two split the screens 15 to 15. So "ZX0 compresses better than Exomizer" is true of Introspec's Spectrum-heavy corpus and not of every corpus; "sometimes better, sometimes worse, depending on the file" is the accurate statement, and the two are never more than about a percentage point apart. Everything else --- the ordering of the other packers, the speed ratios, the decompressor sizes --- is the same on both corpora. The speeds are a little lower here (ZX0 Standard 81 T/byte) because the data is different; per file, ZX0 Standard ranged from 21 T/byte on almost incompressible data to 115.

### The tradeoff triangle

Every compressor makes a tradeoff between three qualities:

1. **Compression ratio** --- how small the compressed data gets
2. **Decompression speed** --- how many T-states per output byte
3. **Decompressor code size** --- how many bytes the decompression routine occupies

You cannot have all three. Shrinkler wins on ratio but needs about six thousand T-states for every byte it produces. LZ4 is the fastest to decompress but gives up 10 percentage points of compression ratio. ZX0 has the smallest decompressor and sits close to the best ratio, but it is neither the tightest nor the fastest.

Introspec's genius was to map these tradeoffs on a Pareto frontier --- a curve where no tool can improve on one dimension without losing on another. If a compressor is dominated on all three axes by another tool, it is obsolete. If it sits on the frontier, it is the right choice for some use case.

<!-- figure: ch14_compression_tradeoff -->
```mermaid id:ch14_the_tradeoff_triangle
graph LR
    SRC["Source Data<br>(raw bytes)"] --> SHR["Shrinkler<br>44.4% ratio<br>~6,200 T/byte<br>209B decompressor"]
    SRC --> ZX0["ZX0<br>48.0% ratio<br>~75 T/byte<br>68B decompressor"]
    SRC --> ZXT["ZX0 Turbo<br>48.0% ratio<br>~60 T/byte<br>126B decompressor"]
    SRC --> LZ4["LZ4<br>58.6% ratio<br>~34 T/byte<br>~100B decompressor"]

    SHR --> T1["Best ratio<br>Slowest decompression"]
    ZX0 --> T3["Smallest decompressor<br>Good all-around"]
    ZXT --> T4["Same ratio<br>Larger but faster decompressor"]
    LZ4 --> T2["Worst ratio<br>Fastest decompression"]

    style SHR fill:#fdd,stroke:#333
    style LZ4 fill:#ddf,stroke:#333
    style ZX0 fill:#dfd,stroke:#333
    style ZXT fill:#dfd,stroke:#333
    style T1 fill:#fdd,stroke:#933
    style T2 fill:#ddf,stroke:#339
    style T3 fill:#dfd,stroke:#393
    style T4 fill:#dfd,stroke:#393
```

> **The tradeoff:** Smaller compressed size = slower decompression. No compressor wins on all three axes (ratio, speed, decompressor size). Choose based on your use case: Shrinkler when only size matters, LZ4 for real-time streaming, ZX0 for nearly everything in between.

### What the frontier looks like now

In 2017 the frontier had a tool for each niche: Exomizer for maximum ratio, ApLib for balance, Pletter 5 for fast unpacking, ZX7 for the smallest decompressor, LZ4 for streaming. Read the table again with ZX0 in it:

- **ApLib, Hrust 1, Hrum, ZX7 and MegaLZ** are each behind ZX0 on all three axes at once in this table --- worse ratio, slower, larger decompressor. Our re-run confirms it for ZX7 and for ApLib (the latter by a smaller margin on ratio once it has a modern packer); the other three we could not re-run. (MegaLZ's 2019 decompressors are 92 bytes at ~98 T and 234 bytes at ~63 T; ZX0 offers 68 bytes at ~75 T and 126 bytes at ~60 T, with a ratio 3.6 points better.)
- **Pletter 5** is the near miss: about 6 T/byte faster than standard ZX0, but 3.5 points worse on ratio, and ZX0 Turbo is faster again for six more bytes of decompressor.
- **Exomizer** stays relevant. Its ratio is within half a percentage point of ZX0's on either corpus --- just behind on Introspec's, ahead on ours --- and on text and binary data it usually wins. The price is unpacking more than three times slower.
- **LZ4** keeps the fast end to itself.
- **Shrinkler** extends the frontier at the other end: a ratio nothing else here approaches, at a speed nearly two orders of magnitude below ZX0's.

This is also how Einar Saukas summarised Introspec's updated comparison to us: since ZX0, the older general-purpose packers are obsolete for new work, with Exomizer the exception. We could not read that post ourselves, but what we measured agrees with it. So the practical recommendations are short:

- **The default:** ZX0. Loading screens, level data, code, tables --- anything unpacked at load time or between scenes.
- **Same data, less time:** ZX0 Turbo. 58 more bytes of decompressor, 21% faster.
- **Fastest decompression (~34 T/byte):** LZ4. The only choice for real-time streaming --- decompressing data as you play it back. At 34 T-states per output byte, LZ4 can decompress over 2,000 bytes per frame. That is a 2 KB/frame data pipe.
- **Maximum compression, time irrelevant:** Shrinkler. At ~6,200 T/byte a kilobyte takes just under two seconds at 3.5 MHz and a full screen about twelve, and the depacker wants 2.5 KB of scratch memory. That is acceptable once, behind a title, and nowhere else.
- **A middle step:** pack with Exomizer as well as ZX0 and keep whichever is smaller, file by file, if ~270--300 T/byte is acceptable where it is unpacked. On code and text it is usually Exomizer; on Spectrum graphics and music it is usually ZX0.

There is still no universally "best" compressor --- only fewer of them worth considering than there used to be.

---

## Pre-Compression Data Preparation

Delta coding is not the only trick. The compressor only sees the byte stream you feed it. If you restructure the data before compression, the same LZ algorithm can achieve dramatically different ratios. This is the art of pre-compression preparation --- and it is often more valuable than switching packers.

### Entropy: the theoretical floor

Shannon entropy measures the minimum bits per byte needed to represent your data, assuming an ideal encoder. A completely random byte stream has entropy 8.0 bits/byte --- incompressible. A file of identical bytes has entropy 0.0. Real Spectrum data falls somewhere between. A raw sine table might have entropy 6.75 bits/byte. Apply delta encoding, and it drops to 2.85. Apply the second derivative, and it falls to 1.49 --- an 78% reduction. That is the theoretical room the compressor has to work with.

You do not need to compute entropy by hand. The formula is simple enough for a Python script:

```python
import math
from collections import Counter

def entropy(data: bytes) -> float:
    """Shannon entropy in bits per byte. Lower = more compressible."""
    counts = Counter(data)
    n = len(data)
    return -sum(c/n * math.log2(c/n) for c in counts.values())
```

Run this on your raw data, then on delta-encoded data, then on transposed data. The transform that gives the lowest entropy will compress best, regardless of which packer you use.

### The second derivative: sinusoidal and quadratic data

Delta encoding stores first differences: `d[i] = data[i] - data[i-1]`. For a linear ramp (0, 3, 6, 9...), the delta stream is constant (3, 3, 3...) --- perfect for compression. But sine waves and smooth curves produce a delta stream that itself varies smoothly. The second derivative (delta of delta) catches this:

| Data type | Raw entropy | 1st derivative | 2nd derivative |
|---|---|---|---|
| Sine table (256B) | 6.75 | 2.85 | **1.49** |
| Linear ramp | 7.00 | 0.00 | 0.00 |
| Quadratic curve | 6.80 | 3.20 | **0.00** |
| Random bytes | 8.00 | 8.00 | 8.00 |

The second derivative of a quadratic function is a constant. This is not abstract calculus --- it is the difference between 6.80 and 0.00 bits per byte. A 256-byte quadratic lookup table, second-derivative encoded, compresses to almost nothing.

Here is the creative insight: sinusoidal decay and quadratic decay are often visually indistinguishable in a demo effect. If you are animating a particle that slows down, the audience cannot tell whether you used `sin(t)` or `at² + bt + c`. But the compressor can: the quadratic version has a perfectly linear first derivative and a constant second derivative. If your animation can tolerate a quadratic approximation, you save bytes not by switching compressors, but by switching curves.

### Transposition: column-major for tabular data

Demoscene data is often tabular --- 3D vertex tables (X, Y, Z per vertex), animation keyframes (angle, radius, speed per frame), colour palettes (R, G, B per entry). When stored row-major (X₀ Y₀ Z₀ X₁ Y₁ Z₁...), consecutive bytes are from different columns with different statistical properties. Delta encoding makes this *worse*:

```
Row-major:  128 64 200 129 63 201 130 62 202 ...
Delta:        64 136  57 190 138  57 190 138 ...  (wild jumps between columns)
```

Transpose to column-major (X₀ X₁ X₂... Y₀ Y₁ Y₂... Z₀ Z₁ Z₂...) and now consecutive bytes are from the same column. Delta encoding now sees smooth progressions:

```
Column-major: 128 129 130 131 ... 64 63 62 61 ... 200 201 202 203 ...
Delta:          1   1   1   1 ...  -1  -1  -1 ...    1   1   1   1 ...  (trivial)
```

The numbers are striking. A 768-byte vertex table (256 vertices × 3 columns):

| Layout | Entropy (raw) | Entropy (delta) |
|---|---|---|
| Row-major (X,Y,Z interleaved) | 7.52 | 7.66 (worse!) |
| Column-major, stride 3 | 7.52 | **2.58** |

Delta encoding on row-major data *increased* entropy. The same delta on transposed data reduced it by 65%. The compressor does not know your data is tabular --- you have to tell it, by reordering.

The rule: if your data has columns with different patterns, **always transpose before compressing**. The stride (number of columns) does not need to be guessed --- try a few divisors of the data length and pick whichever gives the lowest delta entropy.

On the Spectrum, the decompressor just writes bytes sequentially. The transposition happens in your build tools, not at runtime. Zero runtime cost.

### Interleaving planes: masks and pixels

Sprites with masks are a special case of transposition. Stored as mask-pixel-mask-pixel per row, consecutive bytes alternate between two completely different distributions (masks are mostly $FF or $00; pixels have diverse values). Separate all mask bytes from all pixel bytes:

```
Before: FF 3C FF 18 FF 00 ...  (mask, pixel, mask, pixel)
After:  FF FF FF ... 3C 18 00 ...  (all masks, then all pixels)
```

The mask block compresses to nearly nothing (long runs of $FF). The pixel block compresses normally. Combined ratio improves 10--20% over interleaved storage, depending on sprite complexity.

### Pattern detection: when not to compress

Sometimes data has structure that a generator can reproduce more cheaply than a decompressor. If your data is periodic with period *P*, storing one period plus a tiny replay loop takes *P* + ~10 bytes. If *P* is small relative to the total data, this beats any compressor.

Sine tables are the canonical case. A 256-byte sine table compresses to ~140 bytes with ZX0. But a Spectrum-friendly sine generator (using the ROM calculator or a CORDIC kernel) produces the same 256 bytes from under 30 bytes of code. For demo-quality accuracy, even a simple quadratic approximation per quarter-wave suffices.

The decision tree: (1) Can you generate it from a formula in fewer bytes than compressed size? Generate. (2) Is the data periodic? Store one period + loop. (3) Is the data tabular? Transpose + delta + LZ. (4) Is the data sequential frames? Delta + LZ. (5) None of the above? Just compress it.

### Practical transforms for common demo data

| Data type | Best pre-transform | Why |
|---|---|---|
| Sine/cosine tables | 2nd derivative, or generate at runtime | Smooth acceleration → constant 2nd deriv |
| 3D vertex tables | Transpose (stride = fields per vertex) + delta | Separates axes; smooth trajectories per axis |
| Precalculated animation | Delta between frames + LZ | High inter-frame redundancy |
| AY register dumps | Transpose (stride = 14, one per register) + delta | Each register varies smoothly between frames |
| Colour ramps / gradients | 1st derivative | Linear or near-linear progression |
| Tile maps | Transpose (stride = map width) + delta | Spatial locality: adjacent tiles are similar |
| Bitmap font data | Separate bit-planes, or store as 1-bit + RLE | Lots of zero bytes in descenders |
| Particle positions | Sort by one axis, then delta-encode each axis | Sorted order maximises delta compression |

The key insight: **every byte you save with a free pre-transform is a byte you do not need a more expensive packer to save**. Transpose + delta + ZX0 (fast decompressor) often beats raw Exomizer (slow decompressor) on structured data. You get a better ratio *and* faster decompression.

---

## The Practical Pipeline

Understanding compression algorithms is useful. Integrating them into your build pipeline is essential.

### From asset to binary

The pipeline: source asset (PNG) --> converter (png2scr) --> compressor (zx0) --> assembler (sjasmplus) --> .tap file. The compressor runs on your development machine, not the Spectrum. For ZX0: `zx0 screen.scr screen.zx0`. Include the result with sjasmplus's INCBIN directive:

```z80 id:ch14_from_asset_to_binary
compressed_screen:
    incbin "assets/screen.zx0"
```

At runtime, decompress with a simple call:

```z80 id:ch14_from_asset_to_binary_2
    ld   hl, compressed_screen    ; source: compressed data
    ld   de, $4000                ; destination: screen memory
    call dzx0_standard            ; decompress
```

### Makefile integration

The compression step belongs in your Makefile, not in your head:

```makefile
%.zx0: %.scr
	zx0 $< $@

demo.tap: main.asm assets/screen.zx0
	sjasmplus main.asm --raw=demo.bin
	bin2tap demo.bin demo.tap
```

Change a source PNG, run `make`, and the compressed binary is regenerated automatically. No manual steps, no forgotten recompression.

### Example: loading screen with ZX0

A complete minimal example --- decompress a loading screen to video memory and wait for a keypress:

```z80 id:ch14_example_loading_screen_with
; loading_screen.asm — assemble with sjasmplus
        org  $8000
start:
        ld   hl, compressed_screen
        ld   de, $4000
        call dzx0_standard

.wait:  xor  a
        in   a, ($fe)
        cpl
        and  $1f
        jr   z, .wait
        ret

        include "dzx0_standard.asm"

compressed_screen:
        incbin "screen.zx0"

        display "Total: ", /d, $ - start, " bytes"
```

![ZX0 decompression demo -- a compressed loading screen unpacked to video memory in real time](../../build/screenshots/ch14_decompress.png)

Use sjasmplus's DISPLAY directive to print size information during assembly. Always know exactly how large your compressed data is --- the choice of packer, or of the pre-transform in the next section, can move a single loading screen by several hundred bytes, and over 8 scenes that adds up.

### Reorder the screen first: RCS

The loading-screen example above hands ZX0 the screen in memory order. For a Spectrum screen that is almost always the wrong order. Within each third of the bitmap, memory runs one pixel line at a time across all 32 columns: the eight bytes of one character cell sit 256 bytes apart, separated by the same line of every other cell in that third. Most Spectrum art is drawn on the 8x8 grid --- tiles, letters, bricks, dithered fills --- and the repeats an LZ compressor could exploit are repeats of whole cells. In memory order, they are scattered.

Einar Saukas's **RCS** ("Reverse Computer Screen") is a free pre-transform for exactly this case. It reorders the bitmap within each third so that each character cell's eight bytes are consecutive, cells running down one column and then the next; the 768 attribute bytes are left as they are. On the PC side it is one more step in the pipeline: `rcs screen.scr` writes `screen.scr.rcs`, and you compress that file with ZX0 as usual.

We measured it on thirteen loading screens of the games discussed in Chapter 8, taken from their Spectrum Computing catalogue entries (ZX0 v2.2 and RCS built from the official repositories; every result decompressed and decoded back to the original, byte for byte):

| Loading screen | ZX0 | RCS + ZX0 | Saved |
|----------------|----:|----------:|------:|
| Bozxle | 4,358 | 3,583 | 775 (17.8%) |
| MultiDude | 4,530 | 3,764 | 766 (16.9%) |
| Ringo | 2,647 | 2,061 | 586 (22.1%) |
| Old Tower | 2,820 | 2,342 | 478 (17.0%) |
| DreamWalker: Alter Ego 2 | 2,432 | 2,013 | 419 (17.2%) |
| GLUF | 2,219 | 1,817 | 402 (18.1%) |
| El Stompo | 2,726 | 2,354 | 372 (13.6%) |
| Yazzie | 2,146 | 1,779 | 367 (17.1%) |
| Buzzsaw+ | 1,680 | 1,351 | 329 (19.6%) |
| Rock, Paper, Scissors, Pudding, Drop! | 1,338 | 1,040 | 298 (22.3%) |
| Sun Bucket | 1,969 | 1,781 | 188 (9.5%) |
| Stormfinch | 1,875 | 1,731 | 144 (7.7%) |
| Sploids | 1,333 | 1,223 | 110 (8.3%) |
| **Total** | **32,073** | **26,839** | **5,234 (16.3%)** |

Every one of the thirteen gained more than 100 bytes; the median saving is 372 bytes. A screen captured from Eager went from 854 to 629 bytes.

The 30 ZX-Art pictures of this chapter's second benchmark corpus are a harder case --- dense, dithered competition artwork that ZX0 only gets down to 78% --- and the result is the same: every one came out smaller with RCS, by 267 to 995 bytes (162,372 bytes in total without it, 145,962 with it, 10.1% saved). Exomizer without RCS needed 162,324 bytes for the same pictures, and RCS + ZX0 beat it on all 30. The 19 plain screens in Introspec's corpus behave the same way: 284 to 748 bytes saved on each, 11.7% in total.

**When it does not help.** We ran the same comparison on the 21 screens this book's own examples leave on the display (fills, stripes, plasma, a wireframe cube, scrolling text). These are generated patterns that ZX0 already squeezes to between 7 and 778 bytes. Nine came out the same size, eight smaller (the wireframe cube by 128 bytes, the dot scroller by 75), and four larger, by 3 to 17 bytes; a screen captured from the Rain demo grew from 193 to 211. The losers were already tiny after ZX0 --- a single line of scrolling text, a repeated fill pattern --- and reordering by cell only breaks up runs that were already long. RCS is for real artwork laid out on the character grid, which is what most loading screens and game screens are. When in doubt, compress both ways in the Makefile and keep the smaller.

**What the decoder costs.** The reordering has to be undone on the Spectrum. The RCS repository offers several decoders; we assembled them with sjasmplus and timed a full screen in `mze`:

| Decoder | Bytes | T-states (full screen) | How it is used |
|---------|------:|-----------------------:|----------------|
| Buffered, compact (Arkannoyed & Saukas) | 27 | 727,381 | ZX0 into a 6,912-byte buffer, then decode to `$4000` |
| Buffered, rapid | 38 | 274,586 | same, about 2.6 times faster |
| On-screen | 58 | ~2.3 M | ZX0 straight to `$4000`, then fix in place; garbage is visible meanwhile unless the attributes hide it |
| Integrated RCS+ZX0 "smart" | 112 | 2.32--2.46 M | replaces `dzx0_standard` (68 bytes, 0.32--0.70 M T on the same screens) |

The 27-byte figure is real, but it buys you a buffer the size of the screen; it is the right choice when the program has a shadow screen or a work area anyway. The integrated "smart" decompressor needs no buffer: it costs 44 bytes more than the standard ZX0 decompressor and runs three to seven times slower, but it decodes straight into screen memory and behaves exactly like ordinary ZX0 when the destination is outside the screen, so one routine serves all your data:

```z80 id:ch14_rcs_smart
    ld   hl, compressed_screen    ; RCS-encoded, then compressed with zx0
    ld   de, $4000                ; destination: screen memory
    call dzx0_smartrcs            ; decompress and undo RCS in one pass
```

Against savings of 110 to 775 bytes per screen, a 44-byte decoder pays for itself with the first screen, and a program with several screens shares one copy. Speed is the only reason to hesitate: a screen decoded in two and a half million T-states takes about 0.7 seconds, which is invisible during a load but not during a scene change.

> **Credit:** This section was added in v31 following a note from Einar Saukas, author of ZX0 and RCS. RCS and its decoders: github.com/einar-saukas/RCS (the compact decoder is by Arkannoyed and Einar Saukas).

### Choosing the right compressor

Ask in order: (1) Size-coded intro? ZX0 --- the 68-byte decompressor is non-negotiable. (2) Real-time streaming? LZ4 --- nothing else is fast enough. (3) One-time load where every byte counts and seconds do not? Shrinkler --- maximum ratio, ~6,200 T/byte. (4) Need a balance? ZX0, or ZX0 Turbo when the unpacking time shows. (5) Data full of identical runs? Custom RLE. (6) Sequential animation frames? Delta coding first, then LZ. (7) A full Spectrum screen drawn on the character grid? RCS first (we measured it with ZX0; RCS's documentation recommends it before any compressor).

---

## What the Numbers Mean in Practice

**4K intro:** 4,096 bytes total. ZX0 decompressor: 68 bytes. Engine + music + effects: ~2,400 bytes. That leaves ~1,628 bytes for compressed data, which at the benchmark's average ratio decompress to ~3,400 bytes of raw assets. SerzhSoft's Megademica (1st place, Revision 2019) compressed tunnel effects, transitions, AY music, and rapid scene changes into exactly 4,096 bytes. It was nominated for Outstanding Technical Achievement at the Meteoriks.

**Real-time streaming:** You need 2 KB of data per frame at 50 fps. LZ4 at 34 T/byte decompresses 2,048 bytes in 69,632 T-states --- almost exactly one frame (69,888 T-states on 48K). Tight but feasible with overlapped border-time decompression. At the speeds we measured, ZX0 Turbo would need about 121,000 T-states for the same data --- nearly two frames --- and standard ZX0 153,000. Exomizer needs eight frames, Shrinkler three and a half seconds. And LZ4 itself measured 35 to 37 T/byte on our two corpora rather than 34, which puts 2,048 bytes just over a 48K frame: measure on your own data before promising 2 KB per frame. For streaming, LZ4 is still the only option.

**128K multi-scene demo:** Eight scenes, each with a 6,912-byte picture. On the 30 ZX-Art pictures we measured, the average was 5,412 bytes with ZX0, 5,411 with Exomizer, and 4,865 with RCS + ZX0. The choice between the two packers is worth one byte a screen; the reordering is worth 547 bytes a screen, about 4.4 KB across eight scenes, and the screen then unpacks in a fraction of Exomizer's time. (Game loading screens are far more compressible than competition artwork --- the thirteen in the RCS section averaged 2,065 bytes with RCS --- but the direction is the same.)

**256-byte intro:** ZX0's 68-byte decompressor leaves 188 bytes for everything. More commonly at this size, you skip LZ and generate data procedurally with LFSR generators and ROM calculator calls. But when you need specific non-algorithmic data --- a colour ramp, a bitmap fragment --- ZX0 remains the tool.

---

## Summary: The Compressor Cheat Sheet

| Your situation | Use this | Why |
|---|---|---|
| General purpose, good balance | ZX0 | 48.0% ratio, ~75 T/byte, 68-byte decompressor |
| Size-coded intro (256b--1K) | ZX0 | 68-byte decompressor |
| 4K intro | ZX0 | Tiny decompressor + good ratio |
| Compressed screen | RCS + ZX0 | Reordering saved 10--16%, on 62 of 62 real screens |
| Need speed + decent ratio | ZX0 Turbo | Same data, ~59 T/byte, 126-byte decompressor |
| Real-time streaming | LZ4 | ~35 T/byte, about 2 KB per frame |
| One-time load, maximum ratio | Shrinkler | 44.4% ratio, ~6,200 T/byte: two seconds per kilobyte, 2.5 KB of tables |
| One-time load, every byte counts, no seconds to spare | Exomizer and ZX0, keep the smaller | Exomizer usually wins on code and text, ZX0 on Spectrum data; 3.7x slower to unpack |
| Runs of identical bytes | RLE (custom) | Decompressor under 30 bytes |
| Sequential animation frames | Delta + LZ | Exploit inter-frame redundancy |

The numbers are the answer. Not opinions, not folklore, not "I heard Exomizer is the best." Introspec tested ten compressors across 1.2 megabytes of real Spectrum data, published the results, and updated the comparison when ZX0 arrived. Use his numbers. Choose the compressor that fits your constraints. Then move on to the hard part --- making something worth compressing.

---

## Try It Yourself

1. **Compress a loading screen.** Take any ZX Spectrum .scr file (grab one from zxart.ee or create your own in Multipaint). Compress it with ZX0 and Exomizer, then run it through RCS and compress it with ZX0 again. Compare the three sizes. Then write the minimal loader shown in this chapter to decompress and display it. Time the decompression using border-colour timing from Chapter 1.

2. **Measure the streaming limit.** Write a tight loop that decompresses data with the ZX0 standard decompressor and measures how many bytes it can decompress per frame. Compare with the LZ4 decompressor. Verify the numbers from the benchmark table against your own measurements.

3. **Build a delta compressor.** Take two ZX Spectrum screens that differ slightly (save a game screen, move a sprite, save again). Write a simple tool (in Python or your language of choice) that produces a delta stream: a list of (offset, new_value) pairs for bytes that differ. Compare the size of the delta stream to the size of the full second screen. Then compress the delta stream with ZX0 and compare again.

4. **Integrate compression into a Makefile.** Set up a project with a Makefile that automatically compresses assets as a build step. Change a source PNG, run `make`, and verify that the compressed binary is regenerated and the final .tap file is updated. This is the workflow you will use for every project from now on.

5. **Transpose and measure.** Create a 768-byte file of 256 (X, Y, Z) triplets where X is a sine wave, Y is a cosine, and Z is a linear ramp. Measure the entropy of the raw file. Then transpose it (all X values, then all Y, then all Z) and measure again. Apply delta encoding to both versions and compare. You should see the transposed+delta version drop below 3 bits/byte, while the raw+delta version stays above 7. Compress both with ZX0 and compare the actual sizes --- the entropy numbers predict the winner.

6. **The quadratic substitution.** Generate a 256-byte sine table and a 256-byte quadratic approximation (fit `ax² + bx + c` to one quarter-wave, mirror for the full cycle). Plot both --- they should be visually identical. Now compute the second derivative of each. The sine's second derivative has entropy ~1.5 bits/byte; the quadratic's is exactly 0. Compress both with ZX0. The quadratic version is smaller, and the animation looks the same.

> **Sources:** Introspec "Data Compression for Modern Z80 Coding" (Hype, 2017); Introspec "Compression on the Spectrum: MegaLZ" (Hype, 2019); Break Space NFO (Thesuper, 2016); Einar Saukas, ZX0 (github.com/einar-saukas/ZX0) and RCS (github.com/einar-saukas/RCS); Einar Saukas, corrections to the benchmark figures and the section order (personal communication, December 2026), citing Introspec's comparison in the "New cruncher: ZX0" thread on the CPCWiki forum (2021); our own benchmark of 20 December 2026 (`tools/depack_bench/`; Introspec's corpus from introspec.retroscene.org/hype/compression2017.7z; depackers from github.com/uniabis/z80depacker and the ZX0 repository; Exomizer 3.1.3, apultra 1.4.8, LZ4 1.9.4, Shrinkler built from github.com/askeksa/Shrinkler; second corpus from corpus.canterbury.ac.nz, zxart.ee and the Vortex Tracker test modules); loading screens from the Spectrum Computing catalogue entries listed in Chapter 8; Ped7g (Peter Helcmanovsky), self-modifying RLE depacker (contributed with permission, 2026)
