# Appendix R: How Demos Put Pixels on Screen --- A Measured Catalogue of Output Routines

> *"We measured the effect. Then we measured the loop that shows it, and that was where the frame went."*

---

Chapter 3 teaches the primitives: PUSH as a data pipe, LDI chains, code generation, RET-chaining. This appendix is what happens when you go looking for those primitives in the wild. In December 2026 we ran about thirty ZX Spectrum demos and intros from 1998--2025 in an emulator, cut each one into parts by watching which code writes to screen memory, and timed the routine that does the writing. The result is a catalogue of ten families of output routine, each with the cost per screen byte that real productions achieve, and each with a small routine of our own that shows the idea.

Two rules apply to everything below. First, **there is no code from the demos here**. The techniques belong to the people named beside them; the listings are ours, written from scratch for this book to illustrate each family, and they are not reconstructions of anybody's routine. Second, every number carries a mark:

- **m** --- *measured*: T-states spent inside the routine during one frame or one picture, divided by the screen bytes it wrote, in an emulator model of a Pentagon 128 (71,680 T-states per frame, no contended memory).
- **c** --- *counted*: instruction timings added up from the code path, not timed in a run.
- **e** --- *estimated*: derived from other numbers; treat as a guess.

Nothing here was checked on real hardware. A Pentagon has no contended memory; on a 48K or 128K Spectrum every routine that touches $4000--$7FFF during the visible part of the frame will be slower, and the stack routines will be slower by different amounts than the LDI ones (Chapter 15).

**How our own listings were measured.** Each family has a complete program in `appendices/examples/appr_*.a80`. The script `appendices/examples/measure.sh` assembles each one three ways with sjasmplus --- with the routine, without it, and with a self-check that compares the screen against a plain reference loop --- and runs them on `mze` (the MinZ emulator) with `--cycles`. The figure quoted is the first run minus the second: the cost of one `CALL` to the routine, including the `CALL` and `RET`. The self-check must exit with A = 0. (Use an `mze` built from December 2026 or later; an older binary reports 0 T-states for these programs.)

---

## R.1 The yardstick: T-states per screen byte

A full bitmap is 6,144 bytes, the attributes 768. At 71,680 T per frame, the arithmetic is unforgiving:

| Cost per byte | Full bitmap | Frames at 50 Hz |
|---|---|---|
| 5.5 T (PUSH, registers preloaded) | 33,800 T | 0.47 |
| 8 T | 49,200 T | 0.69 |
| 16 T (LDI) | 98,300 T | 1.37 |
| 21 T (LDIR) | 129,000 T | 1.80 |
| 30 T | 184,000 T | 2.57 |

So the families below sort into three bands. Under 8 T per byte you can repaint the whole bitmap every frame and still play music. Between 12 and 20 T you repaint a part of the screen, or all of it at 25 Hz. Above that you are drawing objects, not screens, and the question becomes how few bytes you can get away with touching.

The band is set by one thing: **how many T-states the routine spends deciding what the next byte is.** PUSH from a preloaded register decides nothing. A tile blitter decides once per eight bytes. A bit-stream decoder decides once per bit.

---

## R.2 Periodic rows by POP and PUSH

**The idea.** If a pixel line repeats with a period of 2, 4 or 8 bytes, load one period into register pairs and PUSH it across the line. With an 8-byte period, four POPs fetch the pattern and sixteen PUSHes write 32 bytes. The decision cost is the four POPs, shared by a whole line.

```z80 id:appr_push_rows
    ld   sp, pattern        ; 10 T  this line's 8 bytes
    pop  bc                 ; 10 T
    pop  de                 ; 10 T
    pop  hl                 ; 10 T
    pop  af                 ; 10 T  F is just data here
    ld   sp, $4020          ; 10 T  end of the pixel line
    push af                 ; 11 T  \
    push hl                 ; 11 T   | four times:
    push de                 ; 11 T   | 16 PUSHes, 32 bytes
    push bc                 ; 11 T  /
    ; ... three more groups of four
```

**Our measurement.** `appr_push_rows.a80` unrolls this for the eight pixel lines of one character row: 1,945 T for the call, 236 T per pixel line, **7.4 T per byte**.

**In the wild.** This is the fastest family we met. A mosaic background in *kkolor* runs at 5.9 T per byte (m) from 3.7 KB of unrolled code. A tiled background in *aeon* runs at 6.2 (m), colour bars in *Elysium State* at 7.0 (m), a kaleidoscope in *aeon* at 8.1 (m). When the pattern is one byte wide, one register pair is enough: the stripes in *ElectroGodzilla & Pink Socks* write a leading byte and ten PUSHes of the same pair per span, 11.3 T per byte (m) only because the spans are short.

**Use it when** the picture has horizontal period, or can be designed to have it. Using AF as a fourth data pair is safe as long as nothing between the POP and the PUSH changes flags or A. Interrupts must be off, or the handler must tolerate two bytes of the screen or the pattern being overwritten under SP (Chapter 3).

---

## R.3 Stack copies

**The idea.** A general copy through the stack: POP a few words from the source, move SP, PUSH them to the destination. With both register sets you carry eight bytes per round trip.

```z80 id:appr_stack_copy
    ld   sp, source         ; 10 T
    pop  bc                 ; 10 T
    pop  de                 ; 10 T
    exx                     ;  4 T
    pop  bc                 ; 10 T
    pop  de                 ; 10 T
    ld   sp, dest + 8       ; 10 T
    push de                 ; 11 T
    push bc                 ; 11 T
    exx                     ;  4 T
    push de                 ; 11 T
    push bc                 ; 11 T  = 112 T for 8 bytes
```

**Our measurement.** `appr_stack_copy.a80` copies a 768-byte attribute frame with 96 such steps: 10,809 T, **14.0 T per byte**. Adding HL, HL' and the index registers to the round trip amortises the two `LD SP` further; the limit of the method is 10.5 T per byte (POP 10 + PUSH 11 per word).

**In the wild.** The attribute copy in *Eager (to live)* costs 11,274 T for 768 bytes, 14.7 T per byte (m) --- the author's making-of gives a figure under 15 T per byte, and the measurement agrees. *Down* copies 3,072 bitmap bytes of alternate lines at 14.9 (m). *MmcM --- The Blossoming Years* reaches 12.3 (m). A variant that reads with `POP HL` and stores with `LD (nn),HL` (16 T, address inside the instruction) needs no second `LD SP` at all: 13.0 T per byte (m) in *devolver*, 13.3 (m) in the 256-byte intro *Down with Rules!*, where the copy code is generated at start-up because an intro of that size cannot carry it unrolled.

**Use it when** the frame was prepared somewhere else and has no structure to exploit. 14 T against LDIR's 21 is a third of a frame saved on a full bitmap. This is also the family where symmetry is nearly free (R.11).

---

## R.4 LDI chains

**The idea.** A run of `LDI` instructions copies one byte each for 16 T with no loop overhead (Chapter 3). The useful refinement is the *computed entry*: one chain of 32 LDIs serves every span length, because you jump into it at the point that leaves exactly the right number of instructions.

```z80 id:appr_ldi_sled
; HL = source, DE = destination, A = length 1..32
copy_span:
    neg                     ;  8 T
    add  a, 32              ;  7 T  LDIs to skip
    add  a, a               ;  4 T  two bytes each
    ld   (.entry + 1), a    ; 13 T
.entry:
    jr   .sled              ; 12 T  operand patched above
.sled:
    DUP 32
    ldi                     ; 16 T
    EDUP
    ret                     ; 10 T
```

**Our measurement.** `appr_ldi_sled.a80`: 21 bytes in 407 T --- 336 T of LDI and 71 T of entry, call and return.

**In the wild.** Plain chains measure 16.0--16.3 T per byte (m) in *PRECALCULATED*, *TraumWerk*, *ElectroGodzilla & Pink Socks* and *Break Space*; the fraction above 16 is the entry. A chain with computed entry in *asterisk\** averages 20.3 (m) because its spans are short, and *devolver* reaches 22.8 (m) on a part with still shorter ones.

**Use it when** source and destination both move in ways a stack cannot follow: windows, clipped spans, scroll bands of varying width. It never beats 16 T per byte, so it is the wrong tool for a full screen and the right one for a 12-byte-wide strip.

---

## R.5 Compiled frames

**The idea.** Stop copying data; execute it. The picture lives in the operands of `LD rr,nn` instructions, each followed by a PUSH (the LD/PUSH method of Chapter 8, here applied to the bitmap). Changing the picture means patching operands.

```z80 id:appr_compiled_frame
show_line:
    ld   sp, $4020          ; end of the pixel line
    ld   bc, $0A09          ; 10 T  screen bytes 30, 31
    push bc                 ; 11 T
    ld   bc, $0807          ; 10 T  screen bytes 28, 29
    push bc                 ; 11 T
    ; ... 16 words, rightmost first: 21 T per word
```

**Our measurement.** `appr_compiled_frame.a80`: one 32-byte line in 403 T, **10.5 T per byte**; its self-check also patches one operand and confirms that the next call draws the new word.

**In the wild.** A flat-colour composition in *Break Space* is a compiled frame at 12.1 T per byte (m; 10.5 c for the inner pair). The same idea applied to *differences* gives compiled delta frames: code that writes only the bytes that change from the previous frame of an animation. *ugly kid, magic star* plays such an animation at 16.4 T per byte written (m), *ElectroGodzilla & Pink Socks* a compiled picture at 18.9 (m). Per byte that is no better than LDI --- the gain is that most bytes are not written at all.

**Use it when** memory is cheaper than time: the code is twice the size of the data it draws (4 bytes per word). For a handful of key pictures, or for attributes (768 bytes become 1.5 KB of code), that is a good trade. *Elysium State* generates such code for attribute blocks and writes 6,144 attribute bytes per frame at 7.0 T per byte (m) by keeping one value in DE across many PUSHes.

---

## R.6 Threaded tile procedures

**The idea.** RET-chaining (Chapter 3, after DenisGrachev's article on Dice Legends) makes the render list a table of procedure addresses walked by SP. The procedures can be *the tiles themselves*: each one is eight `LD (HL),n` with the tile's bytes as literals. No tile data is fetched, because the procedure is the data.

```z80 id:appr_thread_tiles
tile_edge:                  ; one 8x8 tile as code
    ld   h, b               ;  4 T  B = top pixel line of this row
    ld   (hl), $80          ; 10 T
    inc  h                  ;  4 T
    ld   (hl), $C0
    inc  h
    ; ... eight rows in all
    ld   (hl), $FF
    inc  l                  ;  4 T  next cell
    ret                     ; 10 T  = 126 T, enters the next procedure

tile_solid:                 ; common byte kept in C
    ld   h, b
    ld   (hl), c            ;  7 T instead of 10
    inc  h
    ; ...
    ret                     ; = 102 T

tile_skip:                  ; cell unchanged since last frame
    inc  l
    ret                     ; = 14 T
```

**Our measurement.** `appr_thread_tiles.a80` draws a character row of 32 cells --- 16 literal tiles, 8 solid, 8 skipped --- in 3,042 T. Counted per procedure: 126 T literal, 102 T solid, 14 T skip; the sum plus set-up matches the measurement to the T-state.

**In the wild.** A woven pattern in *Break Space* is drawn by a small set of such procedures at 17.3 T per byte (m), 126 T per cell (c). *Andy W. 50%* threads half-height procedures, 80 T per four rows plus attribute (c), 16.5 T per byte (m). *Detroyt* threads a cell stream whose edge cells cost about 263 T and whose solid cells cost 21 T (c), 42.9 T per byte (m) overall because the picture is mostly edges.

**Use it when** the screen is made of a limited alphabet of cells: 26 bytes of code per tile, two bytes per cell in the list. Our own engine's threaded list measures 130 T per cell (m), within 4 T of the best we found, so this family is close to its floor --- see R.13 for where the remaining gains are.

---

## R.7 The map byte is the opcode

**The idea.** `PUSH BC`, `PUSH DE`, `PUSH HL` and `PUSH AF` are the single bytes $C5, $D5, $E5, $F5. If a tile map uses *those four values* as its tile numbers, a row of the map is already a program. Copy it into a strip of instructions, load the four pairs with this pixel line's four 16-pixel patterns, and run the strip; reload the pairs and run it again for the next pixel line.

```z80 id:appr_opcode_strip
.line:
    exx
    ld   sp, hl             ; HL' walks the pattern table
    add  hl, bc             ; 8 bytes per pixel line
    exx
    pop  bc                 ; this line's pattern for tile "$C5"
    pop  de                 ;                     ... "$D5"
    pop  hl                 ;                     ... "$E5"
    pop  af                 ;                     ... "$F5"
    ld   sp, ix             ; end of the screen line
.strip:
    DS   16                 ; 16 map bytes copied here = 16 PUSHes, 176 T
    inc  ixh                ; next pixel line (after the strip: INC changes F)
    dec  iyl
    jp   nz, .line          ; = 277 T per pixel line
```

**Our measurement.** `appr_opcode_strip.a80`: a row of sixteen 16x8 tiles in 2,972 T including the strip build (619 T); 277 T per pixel line, **8.7 T per byte**, 11.6 with the build.

**In the wild.** We found this in a pipe-maze part of *Break Space*: 8.0 T per byte (m) for the bitmap, about 101 T to build a row per two map cells (c), a whole 6,144-byte picture 24 times a second. Per 8x8 cell that is roughly 89 T (e) --- cheaper than any tile blitter in this appendix.

**Use it when** four tile shapes per row are enough and tiles may be 16 pixels wide. The vocabulary can change between rows (different pattern tables), so "four" is less tight than it sounds. Note the trap our listing documents: with AF carrying pixels, nothing that alters flags may sit between the POPs and the strip.

---

## R.8 Planar tile catalogues and stream players

**The idea.** Store tiles *by row*: row *r* of tile *c* lives at `base + r*256 + c`. Then the tile number sits in a low register for the whole cell and `INC` of the high register steps to the next row --- of the tile and, because screen addresses within a character cell also differ by 256, of the screen. No multiply by 8, no pointer per tile.

On top of that sits a *stream player*: the frame is a byte stream of tile numbers with control codes for "skip *n* cells", and a separate fixed list of screen addresses gives the drawing order.

```z80 id:appr_planar_tiles
    ld   c, a               ; tile number from the stream
    ld   b, high CATALOGUE  ; row 0
    ld   e, (hl)            ; next screen address from the fixed list
    inc  hl
    ld   d, (hl)
    inc  hl
    ld   a, (bc)            ;  7 T
    ld   (de), a            ;  7 T
    inc  b                  ;  4 T  next row of the tile
    inc  d                  ;  4 T  next pixel line
    ld   a, (bc)
    ld   (de), a
    ; ... eight rows: 22 T each after the first
```

**Our measurement.** `appr_planar_tiles.a80`: **250 T per drawn cell**, 95 T per skip of any length (six cells and two skips in 1,785 T).

**In the wild.** *Elysium State* draws a plasma from such a catalogue at 189 T per cell (c), 24.3 T per byte with attributes (m), and plays tile-stream animations at about 260 T per cell (c), 40--47 T per byte (m), with control codes for single cells, skips and runs and a separate attribute stream. *devolver* keeps a catalogue of whole rows at 20.9 (m).

**Use it when** the alphabet is too large for one procedure per tile. 240 tiles cost 1,920 bytes of data against 6,240 bytes as threaded procedures. The price is 60--120 T per cell over R.6, so the sensible design is mixed: procedures for the few dozen commonest tiles, the catalogue for the long tail.

---

## R.9 Pair-addressed chunk output

**The idea.** For chunky effects (Chapter 7) the usual inner loop combines two texels into one screen byte with shifts or a table lookup. The lookup can be folded into the fetch: store each texel as a byte in the range `$C0..$C7`, and two neighbouring texels, popped as one word, *are* the address of the finished screen byte inside an 8x8 square of 64 bytes.

```z80 id:appr_pair_c2p
    ld   sp, texels         ; 64 texels = 32 pairs
    ld   de, $4000
    pop  hl                 ; 10 T  L = left texel, H = right texel
    ldi                     ; 16 T  (HL) is the finished byte
    pop  hl
    ldi
    ; ... 26 T per screen byte, no arithmetic at all
```

**Our measurement.** `appr_pair_c2p.a80`: 32 screen bytes in 909 T, **26 T per byte**.

**In the wild.** This is the shared output routine of *Goa 4k*: every effect in the intro draws into a 64x38 byte buffer and one routine turns it into 256x152 pixels, 70,288 T per picture for 2,432 bytes written, 28.9 T per byte (m), 26 (c) in the inner pair. The inner pair is not stored 64 times in the file; it is replicated when a part is installed (Chapter 13).

**Use it when** bytes matter more than T-states. A stack-driven chunk blitter with a ready procedure per cell is faster, but this one is two instructions and a 64-byte table, and it leaves every effect free to be nothing but "fill a small byte buffer".

---

## R.10 Attribute-only fields

**The idea.** Draw nothing. Fill the bitmap once with a fixed pattern and animate the 768 attribute bytes (Chapter 9). The whole frame is a tenth of the bitmap, so even a table lookup per cell is affordable --- and an indirection through a small table turns palette animation into a 64-byte job.

```z80 id:appr_attr_cellmap
    ld   b, high COLOURS    ; 64-entry colour table, page-aligned
    ; per cell:
    ld   c, (hl)            ;  7 T  cell code from the prepared map
    ld   a, (bc)            ;  7 T  its colour this frame
    ld   (de), a            ;  7 T
    inc  l                  ;  4 T
    inc  e                  ;  4 T  = 29 T per cell
```

**Our measurement.** `appr_attr_cellmap.a80`: 768 cells in 23,258 T, a third of a frame, with the row unrolled 32 times.

**In the wild.** The stripes in *Eager (to live)* are a prepared map of cell codes pushed through a 64-entry colour table at 29 T per cell (c); the table is rebuilt from an 8-colour row, and shifting that row every fourth frame is the whole animation. *Sabotage* generates code for a field of 770 cells with two writes per cell, 78 T per cell (c), and spends 66,254 of its 71,680 T per frame inside that generated code (m). *Down* fills all 768 attributes with one value by PUSH in 4,827 T, 6.3 T per byte (m).

**Use it when** you can accept 32x24 resolution, or hide it (Chapter 8's thick outlines, Chapter 9's dithered bitmap). Nothing else on the machine gives a full-screen 50 Hz effect with two thirds of the frame to spare.

---

## R.11 Symmetry at copy time, and a correction

**The idea.** If the picture has four-fold symmetry, generate one quadrant and make the other three *while copying*. Vertical mirroring is free in a stack copy --- the same word is stored at two addresses. Horizontal mirroring of attributes is a byte swap. For bitmap bytes it needs bit reversal, which is one lookup in a 256-byte table.

```z80 id:appr_mirror_copy
    ld   d, high REV        ; REV[b] = b with its bits reversed
    pop  hl                 ; 10 T  one source word
    ld   ($4700), hl        ; 16 T  vertical mirror, same order
    ld   e, l
    ld   a, (de)            ; reversed left byte ...
    ld   e, h
    ld   h, a               ; ... becomes the right one
    ld   a, (de)
    ld   l, a
    ld   ($401E), hl        ; 16 T  horizontal mirror
    ld   ($471E), hl        ; 16 T  both  = 88 T for six bytes written
```

**Our measurement.** `appr_mirror_copy.a80`: 88 T per source word, **14.7 T per byte written** (eight words in 778 T).

**In the wild.** *Wonderball* builds a kaleidoscope this way at 15.2 T per byte (m). *Eager*'s mirrored attribute copy costs about 11,500 T, practically the same as its plain copy (m) --- which is the point: the symmetry halves or quarters the *generation* cost and adds nothing to the output.

**A correction to our own notes.** An earlier pass over *Wonderball* recorded "121 T per 8x8 chunk" and filed it under chunk blitters. It was the mirror copier above: 15.1 T per byte times eight bytes. The actual chunk blitter in that demo is a threaded one --- a short stub per cell that writes the cell's two attribute bytes and jumps to a shared body --- and it costs 174 T per cell including the attributes (m; about 120 T of that is the body, c). We mention it because the wrong figure looked plausible and sat in a comparison table next to our own 130 T. A number without the name of the routine it belongs to is not a measurement.

---

## R.12 Thick-stroke fills

**The idea.** A thick line or a filled convex shape is, per pixel line, one horizontal span: a masked byte at each end and whole bytes between. The whole bytes go through a computed-entry chain, as in R.4 but with `LD (HL),A : INC L` (11 T per byte) because the value is constant.

```z80 id:appr_stroke_span
    ex   af, af'            ; A = left mask, from a table indexed by x0 & 7
    or   (hl)
    ld   (hl), a            ; left end
    inc  l
    ld   a, 31
    sub  e                  ; E = last byte - first byte
    add  a, a               ; two bytes of code per whole byte
    ld   (.entry + 1), a
    ld   a, $FF
.entry:
    jr   .sled              ; operand patched above
.sled:
    DUP 30
    ld   (hl), a            ;  7 T
    inc  l                  ;  4 T
    EDUP
    ld   a, d               ; D = right mask
    or   (hl)
    ld   (hl), a            ; right end
```

**Our measurement.** `appr_stroke_span.a80`: 245 T plus 11 T per whole byte for one call --- a 13-pixel span across three bytes in 256 T, a 196-pixel span across 26 bytes in 509 T. The self-check redraws each span pixel by pixel and compares.

**In the wild.** The outlines in *kkolor* cost 64--84 T per byte written (m), a windowed fill in *TraumWerk* 62 (m). Per byte these are the most expensive routines in the catalogue, and deservedly: the bytes are few and every one of them is an edge.

**Use it when** the picture is lines and flat faces. And budget it from a real renderer, not from a bare loop --- the next section is about how we got that wrong.

---

## R.13 Three of our own estimates, and what the measurements said

These come from a port we are working on: a renderer for flat-shaded pictures with thick black strokes, running in the same Pentagon model. They are in the book because the wrong estimates are more instructive than the right ones.

**A bare loop is not a renderer.** A span loop on its own, with the edge positions already in registers, costs about 168 T per pixel line for a typical stroke. The same strokes inside the working renderer cost about 370 T per exactly computed line. The other 200 T are the kind of work a benchmark leaves out: stepping the edges, finding the line address, and the end masks when the span is too short to have whole bytes to amortise them over. Our span routine in R.12 shows the same shape in miniature: 245 T of fixed cost before the first whole byte is written.

**Halving the precision does not halve the cost.** If strokes cost so much per exact line, compute every second line and repeat it. We expected a large gain. Coarser vertical precision saved between 10 % and 24 % of the picture time, depending on the scene, and no more --- because strokes are only about half of a picture's cost, and of that half only the edge stepping gets cheaper. The clearing, the colour, and the bytes actually written stay exactly where they were.

**A display list of tiles has a floor.** Precomputing each picture into a list of 8x8 cells (R.6) gave 147 T per cell with an inline list and 130 T with a threaded one (both m). The best threaded routine we found in any demo is 126 T (c). There is no faster way to put eight literal bytes into a column: 80 T of the 126 are the eight stores themselves. The gains past that point are not in the cell routine at all:

| Change | Effect | Mark |
|---|---|---|
| Solid cells with the byte in a register | 102 T instead of 126 | m (R.6) |
| Common bytes ($00, $FF) kept in registers inside literal tiles | about 3 T per such row | c |
| Runs of solid cells through an unrolled chain | about 11 T per cell | e |
| Skip codes for unchanged cells | 14 T instead of 126 | m (R.6) |
| PUSH-opcode rows where the tile set allows (R.7) | about 90 T per cell | e |

*The first two figures of this section (168 T and 370 T) and the 10--24 % range are from our project's working notes and were not re-measured for this appendix.*

---

## R.14 The table

Costs in T-states per screen byte written, Pentagon 128 model, uncontended. "ours" is the listing in this appendix. Demo figures are for one part of the production, not the whole of it.

| Family | Production (part) | T / byte | Mark |
|---|---|---|---|
| Periodic rows, POP/PUSH | *kkolor* (mosaic) | 5.9 | m |
| | *aeon* (tiled background) | 6.2 | m |
| | *Elysium State* (bars) | 7.0 | m |
| | ours (R.2) | 7.4 | m |
| | *aeon* (kaleidoscope) | 8.1 | m |
| | *ElectroGodzilla & Pink Socks* (stripes) | 11.3 | m |
| Map byte is the opcode | *Break Space* (pipes) | 8.0 | m |
| | ours (R.7) | 8.7 | m |
| Compiled frame | ours (R.5) | 10.5 | m |
| | *Break Space* (flat composition) | 12.1 | m |
| | *ugly kid, magic star* (delta frames) | 16.4 | m |
| | *ElectroGodzilla & Pink Socks* (picture) | 18.9 | m |
| Stack copy | *MmcM --- The Blossoming Years* | 12.3 | m |
| | *devolver* (POP / LD (nn),HL) | 13.0 | m |
| | *Down with Rules!* | 13.3 | m |
| | ours (R.3) | 14.0 | m |
| | *Eager (to live)* (attributes) | 14.7 | m |
| | *Down* (alternate lines) | 14.9 | m |
| Mirror copy | ours (R.11) | 14.7 | m |
| | *Wonderball* | 15.2 | m |
| LDI chain | *PRECALCULATED* | 16.0 | m |
| | *TraumWerk*, *ElectroGodzilla & Pink Socks* | 16.2 | m |
| | *Break Space* (portrait) | 16.3 | m |
| | *asterisk\** (computed entry) | 20.3 | m |
| | *devolver* | 22.8 | m |
| Threaded tile procedures | ours (R.6), literal cell: 126 T | 15.8 | c |
| | *Andy W. 50%* | 16.5 | m |
| | *Break Space* (weave): 126 T per cell | 17.3 | m |
| | *Wonderball* (chunks): 174 T per cell with attributes | 21.8 | m |
| | *Detroyt* (cell stream) | 42.9 | m |
| Planar catalogue | *devolver* (rows) | 20.9 | m |
| | *Elysium State* (plasma): 189 T per cell | 24.3 | m |
| | ours (R.8): 250 T per cell | 31.3 | m |
| | *Elysium State* (stream player): about 260 T per cell | 40--47 | m |
| Pair-addressed chunks | ours (R.9) | 26.0 | m |
| | *Goa 4k* | 28.9 | m |
| Thick strokes | *TraumWerk* (window) | 62 | m |
| | *kkolor* (outlines) | 64--84 | m |
| Bit-stream cells | *WeeD* | about 107 | m |
| Attribute field, per cell | ours (R.10) | 29 | c |
| | *Eager (to live)* (stripes) | 29 | c |
| | *Sabotage* | 78 | c |

Two cautions on reading it. The per-byte figure for tile families divides by eight bitmap bytes per cell; where a routine also writes attributes we say so. And a low figure is not a better routine --- *WeeD* at 107 T per byte is decoding its picture from a bit stream as it draws, and what it buys with that time is disk space.

---

## R.15 Choosing

- **The whole bitmap, every frame:** only R.2, R.7 and (just) R.5 fit. All three require the *picture* to be designed for the routine: periodic, or four shapes per row, or precompiled.
- **The whole bitmap at 25 Hz, or half of it at 50:** stack copy (R.3) from a buffer, with symmetry (R.11) if the effect has any.
- **A screen of tiles:** threaded procedures (R.6) for the common tiles, with solid and skip procedures; a planar catalogue (R.8) for the rest.
- **A chunky effect in very few bytes:** pair addressing (R.9).
- **Full-screen colour at 50 Hz with time to spare:** attributes (R.10).
- **Lines and faces:** spans (R.12), and measure the renderer, not the loop (R.13).

And before optimising any of them, do what this appendix did: find out which routine the frame is actually spent in. More than once we found a part whose output routine cost more than the effect that fed it.

---

## Sources and credits

Productions measured, with credits as the scene databases (Demozoo, Pouet) list them: *kkolor* (Triebkraft & 4th Dimension, 2005), *aeon* (Triebkraft & 4th Dimension, 2008), *Detroyt* (2003), *WeeD* (2003), *TraumWerk* (2004), *ElectroGodzilla & Pink Socks* (2006), *ugly kid, magic star* (2007), *Sabotage* (2001), all Triebkraft & 4th Dimension; *Elysium State* (2022) and *devolver* (2021) by Stardust; *asterisk\** (2017) and *PRECALCULATED* (2015) by skrju; *Goa 4k* (Extreme Entertainment, 1998; code by Exploder); *Eager (to live)* (2015), *Down* (2014) and *Andy W. 50%* (2014) by Life On Mars; *Down with Rules!* (introspec, 2014); *Wonderball* (Triebkraft and introspec, 2014); *MmcM --- The Blossoming Years* (Hype Allstars, 2015); *Break Space* (Thesuper, 2016). Where a production's info file names the coder of a part we say so in the chapter that discusses it; for most parts above we do not know which member of the group wrote the routine, and we credit the production.

- Introspec, "Making of Eager," Hype, 2015 (hype.retroscene.org/blog/demo/261.html) --- the attribute frame copy, its cost, and the frame ring
- Introspec, file_id.diz texts in Eager (to live), Down and Wonderball --- the stack chunk blitter and its acknowledged models
- DenisGrachev, "Tiles and RET," Hype, 2025 --- RET-chaining (see Chapter 3)
- Source of Goa 4k, public in the Open Source ZX archive (opensourcezx.untergrund.net, entry "Goa 4K") --- we describe the method; no part of the source is reproduced

## See Also

- Chapter 3 --- the primitives: PUSH, LDI chains, code generation, RET-chaining
- Chapter 7 --- chunky pixels; Chapter 8 --- LD/PUSH for multicolor, and colour by cells under thick outlines
- Chapter 9 --- attribute effects, measured; Chapter 13 --- one output path in a 4K intro
- Chapter 15 --- why every figure here grows on a machine with contended memory
- Appendix D --- measuring a routine with sjasmplus and mze
