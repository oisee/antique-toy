# Appendix Q: Idioms a Compiler Taught Us, and How to Test a Compiler

> *"Every rule here was found because a machine got it wrong first, or because a machine did it better than the code we expected."*

---

Between March and December 2026 the MinZ compiler (Chapter 23) went through a long correctness and code-quality campaign aimed at closing the gap to SDCC, llvm-z80 and hand-written assembly. Most of what came out of it is compiler engineering. Some of it, though, is plain Z80 and eZ80 technique: small rewrites that an experienced coder does by instinct, now written down with the exact condition under which each one is safe. This appendix collects those rules as hand-assembly idioms, and then describes the testing method that kept the compiler honest while it learned them.

**How the numbers were measured.** Every Z80 listing below was assembled with sjasmplus and run on `mze` (the MinZ emulator) with `--cycles`; the figure given is the cost of the listing alone (the run with the listing minus the run without it). eZ80 listings were assembled with `mza -t agon` and run on `mze80` in ADL mode; eZ80 figures are CPU cycles with zero wait states, as the eZ80 user manual (UM0077) counts them. Real Agon memory may add wait states; the ratios between two listings are what matter.

---

## Q.1 Compare a word byte by byte

The textbook 16-bit compare preserves HL by subtracting and adding back:

```z80 id:appq_word_cmp_classic
; Classic: carry set if HL < DE (unsigned). HL kept, A kept.
    or   a              ; 4T
    sbc  hl, de         ; 15T
    add  hl, de         ; 11T   restore HL; carry recomputed (see text)
```

`ADD HL,DE` recomputes carry, and it happens to reproduce the borrow of the `SBC` (HL − DE borrowed exactly when (HL − DE) + DE carries out of 16 bits), which is why the idiom works. `ADD HL,rr` leaves Z alone, so Z still reports equality from the `SBC`. It costs 30 T and 4 bytes.

When the compare only feeds a branch and A is free, compare the bytes instead:

```z80 id:appq_word_cmp_bytes
; Byte-wise: carry set if HL < DE (unsigned). Writes only A and F.
    ld   a, l           ; 4T
    sub  e              ; 4T   borrow from the low bytes
    ld   a, h           ; 4T
    sbc  a, d           ; 4T   carry = HL < DE
```

16 T and 4 bytes, against 30 T. Z reflects only the high bytes, so this answers `<` and `>=`, not `==`. For a signed compare, flip the sign bit of both high bytes (`XOR $80`) before the subtraction and test carry as before, or test S xor V after the `SBC`.

**When it is safe:** the result is consumed only by a branch on carry (or sign/overflow), and A holds nothing live.

## Q.2 Read the bound straight from memory

A loop bound kept in memory usually gets staged into a register pair first:

```z80 id:appq_bound_staged
; Staged: carry set if HL < (bound). Clobbers DE.
    ld   de, (bound)    ; 20T
    or   a              ; 4T
    sbc  hl, de         ; 15T
    add  hl, de         ; 11T
```

50 T, 8 bytes, and DE is gone. `LD A,(nn)` does not touch the flags, so the borrow of the low-byte subtraction survives the load of the high byte:

```z80 id:appq_bound_direct
; Direct: carry set if (bound) < HL, i.e. HL > bound. DE untouched.
    ld   a, (bound)     ; 13T
    sub  l              ; 4T
    ld   a, (bound+1)   ; 13T  LD leaves the borrow alone
    sbc  a, h           ; 4T   carry = bound < HL
```

34 T, 8 bytes. Note that the operands are swapped (there is no `SUB (nn)`), so carry now means *bound < HL*; write the loop test as "continue while HL ≤ bound" (no carry) or adjust the bound by one.

## Q.3 A signed range test is one unsigned compare

`if (x >= 0 && x < K)` for a signed byte x and a constant 0 < K ≤ 128:

```z80 id:appq_range_two_tests
; Two tests: in range falls through.
    bit  7, a           ; 8T   negative?
    jr   nz, out        ; 7T
    cp   K              ; 7T
    jr   nc, out        ; 7T   29T on the in-range path, 8 bytes
```

Every negative byte is 128..255 when read as unsigned, which is not below K, so the first test is redundant:

```z80 id:appq_range_one_test
; One unsigned test: same result for every x.
    cp   K              ; 7T
    jr   nc, out        ; 7T   14T, 4 bytes
```

The same holds for words with Q.1: `HL >= 0 && HL < 1000` measured 62 T / 13 bytes as two tests and 29 T / 8 bytes as one byte-wise unsigned compare (`LD A,L / SUB 1000&255 / LD A,H / SBC A,1000>>8 / JR NC`). The rule is exact for any constant K between 1 and the largest positive value of the type.

## Q.4 Fractions that live in bytes

An 8.8 fixed-point position updated by a small unsigned step does not need 16-bit arithmetic: the integer part changes only when the fraction overflows, and the carry says exactly when.

```z80 id:appq_frac_word
; Word form: (pos) += C, a zero-extended byte. Uses HL and B.
    ld   hl, (pos)      ; 16T
    ld   b, 0           ; 7T
    add  hl, bc         ; 11T
    ld   (pos), hl      ; 16T   50T, 9 bytes
```

```z80 id:appq_frac_bytes
; Byte form: fraction byte at pos, integer byte at pos+1.
    ld   hl, pos        ; 10T
    ld   a, (hl)        ; 7T
    add  a, c           ; 4T
    ld   (hl), a        ; 7T
    jr   nc, .no        ; 12/7T
    inc  hl             ; 6T
    inc  (hl)           ; 11T  carry into the integer byte
.no:                    ; 40T without carry, 52T with, 10 bytes
```

On the Z80 this is a win only on the common path (a small step rarely carries) and because B stays free. On the eZ80 in ADL mode it is a clear win: a 16-bit word in memory cannot be loaded and stored as a word without reading or writing a third byte, so the word form becomes a widening, a `.S` add and two byte stores (26 cycles, 21 bytes measured), against 12 cycles without carry and 16 with (11 bytes) for the byte form.

**Why it is exact:** the low byte of a 9-bit sum is the byte sum, and bit 8 is the carry. A compiler may do this whenever the word sum of two zero-extended bytes is only read through `>> 8`, `& 255` or a truncation.

## Q.5 A 17-bit sum without a wider register

When two 16-bit partial products of a 16×16 multiply are added, the sum can need 17 bits. Instead of widening to 24 or 32 bits, keep bit 16 in the carry:

```z80 id:appq_mid_sum_carry
; eZ80 (ADL): HL = (HL + DE) >> 8, the sum taken to 17 bits.
    add.s hl, de        ; 16-bit add, carry = bit 16
    ld   l, h
    ld   h, 0
    rl   h              ; H = carry       -- 7 cycles, 7 bytes
```

The 24-bit alternative (`ADD HL,DE` on zero-extended operands, then shift right by 8 through the stack with `PUSH HL / INC SP / POP HL / DEC SP`) measured 11 cycles, before counting the zero-extensions it needs. The same carry trick works on the Z80 (`ADD HL,DE` then `LD L,H / LD H,0 / RL H`, 30 T).

## Q.6 Walk a pointer instead of indexing

```z80 id:appq_indexed_loop
; Indexed: buf[i] = i for i = 0..15
    ld   b, 0
.loop:
    ld   hl, buf
    ld   e, b
    ld   d, 0
    add  hl, de         ; recompute buf + i every time
    ld   (hl), b
    inc  b
    ld   a, b
    cp   16
    jr   c, .loop       ; 1058T, 16 bytes
```

```z80 id:appq_pointer_walk
; Pointer walk: same stores, same order.
    ld   hl, buf
    ld   b, 16
    xor  a
.loop:
    ld   (hl), a
    inc  hl
    inc  a
    djnz .loop          ; 496T, 11 bytes
```

Less than half the time. Every coder does this; the point is *when it is allowed*. The rewrite is exact when the index steps by ±1 and provably never wraps (an 8-bit index that walks past 255 wraps to 0, while the pointer keeps going). On the eZ80 there is one more condition: the start address must be the exact 24-bit address, because a 16-bit index wraps at 65536 while a 24-bit pointer does not.

## Q.7 Keep a value in a free pair, not on the stack

```z80 id:appq_save_push
    push de             ; 11T
    ld   de, $1234      ; ... DE needed for something else
    ld   a, (de)
    pop  de             ; 10T   38T total
```

```z80 id:appq_save_pair
    ld   b, d           ; BC is free here
    ld   c, e
    ld   de, $1234
    ld   a, (de)
    ld   d, b
    ld   e, c           ; 33T total, 2 bytes longer
```

On the Z80 the saving is small (16 T for the four `LD r,r'` against 21 T for `PUSH/POP`, 5 T measured here) and costs two bytes. On the eZ80 it is larger: `PUSH rr / POP rr'` is 8 cycles against 2 for `LD D,H / LD E,L`. Two conditions: the other pair must be dead at the save point and untouched until the restore, and no instruction in between may use it implicitly (`EX DE,HL`, `DJNZ`, `LDIR`, `CPIR` all do).

For A alone, `EX AF,AF'` (4 T each way, 15 T for save-load-restore here) beats `PUSH AF / POP AF` (28 T) when A' holds nothing live. And the cheapest save is none: a compiler that knows A and F are dead across a sequence simply drops the `EX AF,AF'` pair; hand code should do the same.

## Q.8 Small constant steps: INC, not ADD

```z80 id:appq_ptr_inc
; HL += 3
    ld   de, 3          ; 10T
    add  hl, de         ; 11T  21T, 4 bytes, clobbers DE and carry
; versus
    inc  hl             ; 6T each
    inc  hl
    inc  hl             ; 18T, 3 bytes, no flags touched
```

Up to three `INC rr` beat the `LD/ADD` pair on the Z80, and on the eZ80 (3 cycles against 5). `INC rr` does not set flags, so this is also the rewrite to use when the flags must survive the step. Only for non-negative steps known at assembly time.

## Q.9 Sink stores out of loops

A value carried around a loop in memory is often reloaded and stored every iteration:

```z80 id:appq_store_in_loop
    ld   b, 10
.loop:
    ld   a, (acc)       ; 13T
    add  a, 3
    ld   (acc), a       ; 13T  every iteration
    djnz .loop          ; 455T
```

```z80 id:appq_store_sunk
    ld   b, 10
    ld   a, (acc)
.loop:
    add  a, 3
    djnz .loop
    ld   (acc), a       ; once, on the exit edge -- 221T
```

The rule a compiler needs: every reload of the cell must still see a store that dominates it. If something inside the loop reads the cell (an interrupt handler, a called routine, a reload the code generator put there), the store cannot move. The MinZ fuzzers found exactly that case: a store moved onto a loop exit edge whose branch instruction itself read the cell.

## Q.10 eZ80: LEA is a 24-bit register copy

```z80 id:appq_lea_copy
; eZ80 ADL: copy IX to HL, all 24 bits, flags unchanged
    push ix             ; \  9 cycles, 3 bytes
    pop  hl             ; /
    lea  hl, ix+0       ;    3 cycles, 3 bytes
```

In ADL mode, copying a pair by halves (`LD H,D / LD L,E`) moves only 16 bits; the upper byte stays whatever it was. `PUSH / POP` copies all 24 bits, and `LEA rr,IX+0` (or `IY+0`) does the same at a third of the cost when the source is an index register.

## Q.11 eZ80: stage MLT operands directly

```z80 id:appq_mlt_staging
; eZ80: B*C from H and L
    push hl
    pop  bc
    mlt  bc             ; 14 cycles
; versus
    ld   b, h
    ld   c, l
    mlt  bc             ; 8 cycles
```

`MLT` itself is 6 cycles; the staging around it often costs more. Order the two loads so that neither overwrites the source of the other, and commute the operands (B×C = C×B) when that saves a move.

## Q.12 eZ80: upper bytes are a liveness problem

In ADL mode, a register pair holding a 16-bit value has an unspecified upper byte. Code that must treat the pair as 24 bits (an address, `LDIR`'s BC count) must zero- or sign-extend it first: `OR A / SBC HL,HL / LD L,A` widens A into HL in 4 cycles. The cheap way is to know when the widening is unnecessary:

- the upper byte is already known zero (after `LD rr,nn` with a small constant, after `MLT`, after an earlier widening that nothing has disturbed);
- the upper byte is dead (nobody reads the pair as 24 bits before it is overwritten).

MinZ tracks both facts per register pair over the final assembly text and deletes or hoists widenings accordingly. By hand, the same reasoning tells you when `LD BC,count` before `LDIR` needs the full 24-bit form and when an inner loop can use 16-bit `.S` arithmetic safely.

## Q.13 No-wrap facts

Several of the rewrites above need "this index never wraps". The facts that prove it are cheap: a constant bound, a mask (`AND 63` cannot exceed 63), a shift, a zero-extension from a narrower type, or a dominating unsigned branch (`if i < n` with n known). A rewrite that folds `table + i + k` into `(table + k) + i` needs `i + k ≤ $FFFF` for a 16-bit index; without the fact, the folded form computes a different address when `i + k` wraps.

---

## Q.14 Testing a compiler for a retro target

Every idiom above was at some point implemented wrongly. The bugs were not exotic: a flag result that did not survive a terminator, a spilled byte moved through an A that was still live, a carry lost across `EX AF,AF'`, a sign extension missing on a narrow signed value, a range proof that held for one definition of a variable but not another, a switch join edge, a store sunk past the read of its own cell, an index fold that wrapped. What caught them was a method, not a clever test.

**Differential fuzzing.** A seeded generator writes a small random program in the compiler's source language: functions over `u8`/`u16`/`i8`/`i16` with arithmetic, shifts, compares, branches, calls and, for the pointer variant, memory regions. An independent oracle computes the expected result of each function call (a Python interpreter of the same semantics, or the program translated to host C and run under address and undefined-behaviour sanitisers). The expected value becomes an `assert`. The compiler then builds the program for the real target and runs it on the emulator; any disagreement is a bug, and the failing program is shrunk by deleting statements until nothing more can go without losing the failure.

Separate generators target separate weaknesses: direct calls with run-time arguments (so nothing is constant-folded away), signed arithmetic, byte shifts, pointer programs, index ranges near the 16-bit wrap, and register-pinned arguments permuted through a forwarding function. The pinned-argument generator is a good example of a narrow fuzzer paying off: 150 of its first 200 seeds failed on the compiler of the day.

**One mode is not enough.** A program whose arguments are literals is mostly folded at compile time, so it tests the constant folder, not the code generator. The MinZ fuzzer has a "folded" mode and a "direct-call" mode for exactly that reason; only the second really exercises register allocation.

**Test the tests.** A fuzzer that never fails proves nothing until you have seen it fail. Two mutation checks keep it honest:

1. Break the compiler on purpose (the MinZ check swaps an XOR for an OR in a copy of the compiler) and confirm that the assert matrix fails and that a previously passing seed now disagrees between the emulator and the reference VM.
2. Break the checker on purpose: flip a bit in every expected value of the assert corpus and confirm that every such "negative control" fails. A control that passes means the assert was never actually checked.

**Poison what the machine does not promise.** On the eZ80, a register holding a 16-bit value has an unspecified upper byte. An emulator that starts every register at zero hides every bug that reads it. The eZ80 test runs start each pair with a distinct non-zero 24-bit pattern, rotated per test, so code that relies on an upper byte it never wrote fails instead of passing by luck.

**Run it everywhere, every night.** In MinZ a short window of seeds is a blocking check on every change; a longer window, plus a rolling one that moves forward each night, runs on all three targets (Z80, Z80N and eZ80). The reported state on the Z80 is 20,000/20,000 direct-call seeds, 4,000/4,000 signed and 1,000/1,000 folded; on the eZ80, 3,000/3,000 direct-call, 1,000/1,000 signed and 1,000/1,000 byte-shift seeds, and 2,000/2,000 pointer programs. These are bounded measurements of the generated program classes, not a proof that the compiler is correct.

The method transfers to any tool that turns one program into another: an assembler (compare against a second assembler byte for byte, as `test_mza_compat.sh` does for this book), a packer (decompress and compare), a music converter (render both and compare register streams).

---

## See Also

- **Chapter 23** --- the MinZ case study and its current state.
- **Appendix E** --- eZ80 instruction timings.
- **Appendix K** --- GPU-proven arithmetic sequences; the compare and carry idioms here are their compiler-side relatives.
- **Appendix P** --- register allocation.

*Sources: MinZ repository (github.com/oisee/minz), `scripts/README.md`, ADR 0054, reports 139--141, and the repository history listed in the v31 changelog. All cycle counts in this appendix were re-measured for this edition with `mze` and `mze80` built from MinZ main of 2 December 2026.*
