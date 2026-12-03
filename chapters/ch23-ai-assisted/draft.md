# Chapter 23: AI-Assisted Z80 Development

> "Z80 they still don't know."
> -- Introspec (spke), Life on Mars, 2024

This book was partially written with AI assistance. The chapter you are reading was drafted by Claude Code. The book's examples are assembled with sjasmplus and cross-checked with MinZ's `mza`, an assembler that was itself built with AI assistance. The "Antique Toy" companion demo that this book documents was coded in a feedback loop between a human and an AI agent. If that makes you uncomfortable, good. That discomfort is worth examining.

This is the most self-aware chapter in the book. We are going to look honestly at what AI assistance means for Z80 development in 2026 -- where it genuinely helps, where it confidently fails, and where the answer is a frustrating "it depends." We will do this with real examples, real code, and real failure cases, because the demoscene has never had patience for hype.

---

## 23.1 The Historical Parallel: HiSoft C on ZX Spectrum

Before we talk about AI, let us talk about another attempt to bring higher-level tools to the ZX Spectrum.

In 1998, *Spectrum Expert* #02 -- the same issue where Dark and STS published their midpoint 3D method (Chapter 5) -- reviewed the HiSoft C compiler for ZX Spectrum. The verdict was mixed. The compiler produced code that ran "10--15x faster than BASIC." It supported 33 reserved keywords, offered a stdio.lib that provided graphics at BASIC capability levels, and included `gam128.h` for 128K memory bank access.

But it had no floating-point support.

Think about that for a moment. A C compiler. On a machine where floating-point is already handled by the ROM's RST $28 calculator, sitting there in 16K of free code. And the compiler could not use it.

The conclusion from the *Spectrum Expert* reviewer was precise: "useful for speed-critical work where float isn't needed." A tool with clear strengths and hard limits, evaluated honestly.

HiSoft Pascal HP4D told a similar story. The compiler occupied 12K, leaving roughly 21K for programs. It supported real types and trig functions -- SIN, COS, SQRT -- and was "suitable for data processing and computational mathematics." But 21K for your program, on a machine where a single uncompressed screen takes 6,912 bytes, means you are writing small programs or nothing.

Higher-level languages on constrained hardware have always been a compromise. They accelerate certain tasks enormously. They make other tasks impossible. The question was never "is HiSoft C good or bad?" but "what is it good *for*, and what should you still write in assembly?"

AI-assisted Z80 development is the same kind of compromise. Different shape, same question.

---

## 23.2 The Claude Code Feedback Loop

Here is how AI-assisted Z80 development actually works in practice. It is not magic. It is a loop.

### The Loop

```text
prompt --> code --> assemble --> error? --> fix --> assemble --> run --> wrong? --> fix --> run --> correct
  ^                                                                                                |
  +------------------------------------------------------------------------------------------------+
```

<!-- figure: ch23_ai_feedback_loop -->
```mermaid id:ch23_the_loop_2
graph LR
    A["Prompt<br>(describe what you want)"] --> B["Generate Code<br>(AI writes Z80 asm)"]
    B --> C["Assemble<br>(sjasmplus / mza)"]
    C --> D{"Errors?"}
    D -- Yes --> E["Paste errors<br>back to AI"]
    E --> B
    D -- No --> F["Run in mzx<br>(--screenshot)"]
    F --> G{"Output<br>correct?"}
    G -- No --> H["Describe what's wrong<br>(or paste DeZog state)"]
    H --> B
    G -- Yes --> I{"Optimise?"}
    I -- Yes --> J["Profile with DeZog<br>(measure T-states)"]
    J --> A
    I -- No --> K["Done!"]

    style A fill:#ffd,stroke:#993
    style B fill:#ddf,stroke:#339
    style K fill:#dfd,stroke:#393
    style D fill:#fee,stroke:#933
    style G fill:#fee,stroke:#933
```

You describe what you want. The AI generates Z80 assembly. You assemble it. It fails -- wrong syntax, wrong label format, wrong assembler dialect. You paste the error back. The AI fixes it. You assemble again. This time it compiles. You run it in the emulator. The output is wrong -- the screen fills with garbage, the border is the wrong colour, nothing appears at all. You describe what you see. The AI adjusts. You run again.

This loop is not fundamentally different from how a human programmer works, except for one critical detail: the AI generates its first attempt much faster and gets some classes of errors much more predictably.

### A Concrete Example

Suppose you ask Claude Code to write a routine that fills the ZX Spectrum attribute area with a diagonal stripe pattern. Here is a plausible first attempt:

```z80 id:ch23_a_concrete_example
; Fill attributes with diagonal stripes
; Pattern: alternating INK colours along diagonals
    ORG $8000

fill_diagonal:
    ld   hl, $5800          ; attribute memory start
    ld   b, 24              ; 24 rows

.row_loop:
    ld   c, 32              ; 32 columns per row
    ld   a, 24
    sub  b                  ; A = row index (0-23)

.col_loop:
    push af
    add  a, c               ; A = row + column
    and  7                  ; clamp to 0-7 (INK colours)
    or   $40                ; set BRIGHT bit
    ld   (hl), a            ; write attribute
    inc  hl
    pop  af
    dec  c
    jr   nz, .col_loop

    djnz .row_loop
    ret
```

This is reasonable code. It assembles. It runs. But there are problems. The column counter `C` counts down from 32, not up from 0, so the diagonal goes the wrong direction. The `or $40` sets bit 6 (BRIGHT), which is correct, but the visual effect has diagonals running top-right to bottom-left instead of the more natural top-left to bottom-right. And the PUSH/POP AF in the inner loop costs 22 T-states per attribute byte -- unnecessary overhead if you restructure the calculation.

None of these are *wrong* in the sense that the code crashes. They are *wrong* in the sense that a Z80 programmer would not write the code this way. A human who has filled attributes hundreds of times would compute the diagonal index differently, avoid the PUSH/POP, and get the direction right on the first attempt because the pattern of row + column is second nature.

Here is the version you arrive at after two iterations:

```z80 id:ch23_a_concrete_example_2
fill_diagonal:
    ld   hl, $5800
    ld   d, 0               ; row index

.row_loop:
    ld   e, 0               ; column index
    ld   b, 32

.col_loop:
    ld   a, d
    add  a, e               ; diagonal = row + col
    and  7
    or   $40                ; BRIGHT + INK colour
    ld   (hl), a
    inc  hl
    inc  e
    djnz .col_loop

    inc  d
    ld   a, d
    cp   24
    jr   nz, .row_loop
    ret
```

Cleaner. No PUSH/POP. Diagonals run the right direction. The inner loop costs 4 + 4 + 7 + 4 + 7 + 7 + 6 + 4 + 13 = 56 T-states per byte -- not brilliant, but functional for a fill routine that runs once.

![AI-generated diagonal fill pattern showing bright colour stripes across the ZX Spectrum attribute grid](../../build/screenshots/ch23_diagonal_fill.png)

The point is not that the AI wrote bad code. The point is that the *loop* -- prompt, generate, assemble, test, fix, test again -- is the actual workflow. AI assistance does not eliminate the need to understand Z80. It shifts the bottleneck from writing code to evaluating code.

### What Makes the Loop Fast

The loop is faster with AI than without for specific categories of work:

**Boilerplate.** The ORG directive, the HALT loop, the border colour timing harness from Chapter 1, the attribute fill skeleton, the AY register write subroutine, the LDIR setup, the interrupt mode setup. Every Z80 project starts with the same 30-50 lines. The AI generates these correctly and instantly. A human types them from memory. The AI is faster.

**Iteration on a known pattern.** "Now make the diagonal go the other direction." "Add a frame counter so it animates." "Make the colours cycle through BRIGHT and non-BRIGHT." Each iteration is a small delta on existing code. The AI applies the delta faster than manual editing, and the changes are usually correct.

**Test harness generation.** "Write a test that fills memory at $C000 with values 0-255, calls the multiply routine at $8000, and checks the results against a table." The AI generates this kind of scaffolding code quickly and reliably. The structure of a test -- set up inputs, call routine, compare outputs -- is well within AI competence.

**Documentation and comments.** "Add cycle counts to every instruction in this inner loop." The AI knows the Z80 timing tables and applies them correctly in straightforward cases. This is tedious human work that machines handle well.

### What Makes the Loop Slow

**Novel algorithms.** When you ask for something the AI has not seen -- a new unrolling strategy, a trick that exploits Z80 flag behaviour in a specific way, a code generation scheme tailored to your exact data layout -- the AI generates plausible-looking code that is often subtly wrong. Worse, it is wrong in ways that compile and run but produce incorrect results. You spend more time debugging AI-generated code than you would have spent writing it yourself.

**Cycle counting under pressure.** The AI can count cycles for isolated instructions. But when you need to know the exact cost of a routine that spans contended and uncontended memory, involves conditional branches with different taken/not-taken costs, and must fit within a budget of 2,340 T-states (one scanline minus a few instructions), the AI's estimates are unreliable. It will tell you "approximately 2,200 T-states" when the actual cost depends on branch probabilities and memory alignment. This is where DeZog becomes essential.

**Creative effect design.** "Design a visual effect that looks good and fits in 8,000 T-states" is a question the AI cannot answer. It can implement an effect you describe. It cannot invent one. The creative core of demoscene work -- finding a computation scheme that produces compelling visuals within a tight budget -- remains entirely human.

---

## 23.3 DeZog Integration: The Other Half of the Loop

If the AI generates the code, DeZog tells you whether it works.

DeZog is a VS Code extension that provides a Z80 debugger interface. It connects to emulators (ZEsarUX, CSpect, MAME) or its own internal Z80 simulator and gives you breakpoints, memory inspection, register watches, call stacks, and disassembly views -- the standard debugging experience that modern developers expect, applied to Z80 code.

### The AI + DeZog Workflow

The most productive workflow for AI-assisted Z80 development combines Claude Code with DeZog in a tight loop:

1. **Claude Code generates a routine** -- say, an 8x8 multiply.
2. **You assemble it** with `mza` and load it into the DeZog-connected emulator.
3. **You set a breakpoint** at the entry point and step through.
4. **You watch the registers** at each step. Does A contain the right intermediate value after the first `ADD A,B`? Does the carry flag get set when it should?
5. **You spot a divergence** -- the high byte of the result is wrong. You take a screenshot of the register state or copy the values.
6. **You paste the divergence back to Claude Code** -- "After 6 iterations of the shift loop, A = $3C but should be $78. Here are the register values at the breakpoint."
7. **Claude Code identifies the bug** -- usually a missing shift, a wrong register choice, or an off-by-one in the loop count.
8. **You fix, reassemble, retest.**

This workflow is powerful because it gives the AI what it lacks: ground truth. The AI is good at reasoning about code structure but poor at mentally simulating Z80 execution over many iterations. DeZog provides the actual execution state. The AI reasons about the gap between expected and actual state. Together, they converge on correct code faster than either alone.

### Memory Inspection for Data-Heavy Code

For routines that manipulate memory -- screen fills, table generation, buffer operations -- DeZog's memory view is indispensable. You can set a breakpoint after your sine table generation routine and inspect the 256 bytes at the table address. Are they symmetric? Do they peak at the right value? Do they cross zero at the right position?

This is especially valuable for AI-generated lookup tables. Claude Code can generate a routine that computes a 256-byte sine table using the parabolic approximation from Chapter 4. The routine will usually *almost* work -- the shape is right, the range is right, but there might be an off-by-one in the index that shifts the entire table by one position, or a sign error that inverts one quadrant. DeZog lets you see the table directly and compare it to known-good values.

### What DeZog Cannot Do (Yet)

DeZog does not currently integrate with AI agents programmatically. You, the human, are the bridge -- reading register values, pasting them into the prompt, applying fixes. An AI agent that could set breakpoints and iterate autonomously would close the loop for well-defined problems. For creative and architectural work, the human remains in the loop.

---

## 23.4 When AI Helps, When It Does Not

Let us be specific. Not "AI is good at some things" -- specific categories with specific assessments.

### AI Helps: High Confidence

**Instruction encoding and cycle counts.** The AI has the Z80 instruction set memorised: opcodes, byte counts, T-state costs. `DJNZ` taken = 13T, not taken = 8T. `LDIR` per byte = 21T except last = 16T. It gets these right consistently, with the caveat that it sometimes confuses Pentagon and 48K contended timing.

**Boilerplate and scaffolding.** ORG directives, HALT loops, AY register writes, screen clear routines, interrupt setup. Patterns seen thousands of times. Generated correctly, saves typing.

**Dialect translation and code explanation.** Converting between sjasmplus, mza, and z80asm syntax. Explaining what a block of Z80 assembly does -- tracing logic, identifying patterns. Reading Z80 is easier than writing it, and the AI reads well.

### AI Helps: Medium Confidence

**Standard algorithms.** Shift-and-add multiply, restoring division, Bresenham line drawing, LDIR-based scrolling. The AI generates working implementations of these, but they are usually textbook versions -- correct but not optimised. A human would squeeze out 5-15% more speed through register allocation tricks, flag exploitation, and unrolling that the AI does not think to apply.

**Memory layout and addressing.** "Set up a 256-byte aligned table at $xx00" or "calculate the attribute address for screen position (row, col)." The AI understands the Spectrum's screen layout and generates correct address calculations, though it occasionally gets the third-boundary crossing wrong in the pixel memory interleave.

**Simple self-modifying code.** Patching an immediate operand, changing a jump target, swapping an instruction. The AI understands the concept and generates correct examples for simple cases. Complex self-modification -- where the modified code's behaviour depends on multiple patches interacting -- is unreliable.

### AI Does Not Help: Low Confidence

**Novel inner loop optimisation.** This is the big one. When you need to shave 3 T-states off an inner loop that runs 6,144 times per frame -- when 3 T-states is the difference between 50 fps and 48 fps -- the AI cannot reliably find the optimisation. It will suggest standard approaches (unrolling, table lookup, register substitution) but will not discover the *specific* trick that this *specific* data layout and register allocation permit.

Introspec's `ld a,(hl) : inc l : dec h : add a : add a : add (hl)` rotozoomer inner loop from his Illusion analysis (Chapter 7) is 95 T-states for 4 chunky pixels. The genius is in the choice to use `inc l` instead of `inc hl` (saving 2 T-states, 6 for the pair) and to exploit the fact that `add a` (a doubling) is 4T while `sla a` (a shift, which does the same thing) is 8T. These are the kinds of micro-decisions that accumulate into the difference between a demo that runs and a demo that does not. AI does not make these decisions well, because they require understanding the *global* context of register pressure, memory alignment, and frame budget simultaneously.

**Contended memory timing.** The delay pattern on original Spectrums (6, 5, 4, 3, 2, 1, 0, 0 extra T-states per 8-T-state period) interacts with instruction timing in ways the AI cannot reliably predict. Introspec documented this in "GO WEST" (Hype, 2015). The AI knows the facts but cannot apply them to calculate actual runtime of mixed contended/uncontended routines.

**Flag-based tricks and aesthetic judgement.** The AI knows that `ADD A,A` sets carry from bit 7 -- usable as both branch condition and multiplication -- but does not spontaneously combine such facts into novel optimisations. And it cannot make creative decisions: which colours work for a plasma, how a tunnel should feel, whether a scroller should bounce or sine-wave.

---

## 23.5 Case Study: Building MinZ

MinZ is a compiler toolchain for Z80-family systems, built by Alice with substantial AI assistance from 2024 onwards. It is real and open-source (`github.com/oisee/minz`). This section was revised for the v31 edition of the book (December 2026) against MinZ's main branch; the last tagged release at that point was v0.25.4 (October 2026).

MinZ is relevant to this chapter for two reasons. First, it is a case study in AI-assisted development of Z80-targeting tools. Second, it is itself an example of the HiSoft C pattern -- a higher-level language on constrained hardware, with familiar strengths and limits.

### What MinZ Is

The project started as a language called MinZ. Its main language today is **Nanz**, a small C-like systems language with `u8`/`u16`/`i8`/`i16`/`bool` types, structs, pointers, functions with multiple returns, lambdas, iterator chains and simple generators; a C frontend and several experimental frontends share the same middle and back end. Every frontend lowers to the same intermediate form (HIR, then MIR2). From there the production path is fixed: per-function calling-convention selection, PBQP register allocation, and one Z80 code generator that has three target modes:

- **Z80** --- the default, for the ZX Spectrum, CP/M, MSX and similar machines;
- **Z80N** --- the ZX Spectrum Next's extended instruction set (`mz -b z80n`, or `-t next`), which lets the code generator choose `MUL D,E`, the barrel shifts, `ADD rr,A` and `TEST n` when they are cheaper;
- **eZ80 ADL** --- native 24-bit mode for the Agon Light 2 (`mz -b ez80`), with 24-bit pointers, `MLT`-based multiplies and a pass that tracks the upper bytes of register pairs (see Chapter 22 and Appendix Q).

The toolchain around the compiler:

- **mza** --- assembler with Z80, Z80N (`-t next`) and eZ80 (`-t agon`) instruction sets and output formats .bin, .sna, .tap, .com and Agon executables. It is tested byte-for-byte against sjasmplus on a golden corpus and assembles 27 of this book's 30 example files to identical bytes (December 2026); it accepts symbolic index displacements, `LOW`/`HIGH`, `:`-separated statements, `ASSERT`, a minimal `DEVICE`/`SAVESNA` and the undocumented index-copy forms. It refuses, with a message that says why, what it cannot do: `LUA` blocks, `SAVEBIN`/`SAVETAP`, and a redefinition of a target-predefined symbol with a different value. Appendix D lists the three examples affected.
- **mze** --- headless Z80 emulator for tests: `--cycles` prints the T-states of a run, `--cpu z80n` adds the Next instructions, `--model 128k|pentagon` gives banked memory, `--console-io` connects a port to stdout. This book's new cycle counts were measured with it.
- **mze80** --- headless eZ80 emulator (ADL or Z80 mode, cycle counter, optional wait states, poisoned registers).
- **mzx** --- ZX Spectrum emulator with a headless mode for screenshots and automated runs. `mzx --model next` selects a headless ZX Spectrum Next subset (Z80N, MMU, CPU speeds, Layer 2, palettes, TurboSound, `.nex` loading). Its sprites, copper, tilemap and esxDOS traps were written from memory of the hardware and are documented in the package as not yet verified against the Next documentation; treat them as a sketch, not a reference.
- **mzd** --- disassembler with recursive-descent analysis, T-state annotation (`--cycles`), register-usage analysis (`--regs`), a check of compiled code against the compiler's declared calling convention (`--verify-abi`), and eZ80 (`--ez80`) and Z80N (`--z80n`) decoding. It shows the copy register of the undocumented index forms (`RL (IX+$05),H`), so its output assembles back to the same bytes.
- **Block profiles** --- opt-in and off by default: `mz --profile-map` writes a map that locates every compiler block in the output, `mzprof` folds execution counts from an emulator run into measured block weights, and `mz --profile-use` feeds them back to the allocator in place of the compiler's loop-depth guesses. Measured weights are only as good as the workload that produced them.

A Nanz function looks like this:

```nanz
fun clamp_add(a: u8, b: u8) -> u8 {
    let s: u16 = a as u16 + b as u16
    if s > 255 { return 255 }
    return s as u8
}

assert clamp_add(200, 100) == 255
assert clamp_add(20, 10) == 30
```

The `assert` lines are part of the source: `mz` runs them while compiling, on its own reference VM and, with `--asserts-force z80` (or `z80n`, `ez80`), on an emulated CPU of the target. The listing above compiles and passes its asserts on all three targets with the December 2026 compiler. The code it produces for this function is correct but not yet clever --- it still shuffles the comparison constant through the stack. That is a fair picture of where a young compiler stands: correctness first, then the long tail of code quality.

The higher-level features are worth stating precisely, because earlier write-ups about MinZ repeated claims from an older, since-retired pipeline. Per MinZ's iteration audit of October 2026: iterator chains --- `map`, `filter`, `forEach`, `fold`/`reduce`, `mapInPlace`, ranges, `skip`, `take`, `zip`, `count`, `sum` --- compile on the production path and give the same results on the reference VM and on the Z80; methods that are not supported are compile errors rather than silent miscompiles; there is no early exit from a chain except `take`. Two defects were still open: a reversed slice that iterates the wrong number of times, and a capturing lambda with an early return. Generators (`gen`/`yield`) exist in their simple scalar form, with the caller owning the generator's frame; fusing a generator into the loop that consumes it is experimental (`--fuse-generators`) and off by default. The old "11/11 end-to-end iterator tests" figure belonged to the retired pipeline and does not hold.

### Where AI Helped Build MinZ

**The compiler itself.** MinZ's compiler is written in Go. The bulk of the code generation -- translating MinZ's intermediate representation to Z80 assembly -- was written in an AI-assisted loop. The pattern: describe the semantics of a language feature, generate the code generator, test against the emulator, fix discrepancies. For standard features like arithmetic expressions, function calls, and control flow, this loop converged quickly. Claude Code generated correct code generators for `if/else` and `while` loops on the first or second attempt.

**The assembler.** `mza`, the MinZ Z80 assembler, was built with AI assistance. It supports the full Z80 instruction set (and, since late 2026, the Z80N and eZ80 sets), macros, multiple output formats, and multi-pass assembly. The instruction encoding table -- which maps mnemonics to opcodes, handling all the Z80's irregular prefix byte patterns (CB, DD, ED, FD) -- was generated by the AI and verified against the Z80 data sheet. This is exactly the kind of systematic, table-driven code that AI handles well.

**The emulators.** The Z80 core shared by `mze` and `mzx` passes all 1,335 tests of the FUSE emulator test suite, including the undocumented opcodes (ED prefix NOPs, DDCB/FDCB indexed bit operations). The AI generated the initial implementation for each instruction from the Z80 manual; the test suite (also AI-generated) caught edge cases -- flag behaviour on overflow, the half-carry flag on DAA, interrupt timing. But mzx's most useful feature -- built entirely through the AI feedback loop -- is its headless CLI mode:

```text
mzx --run program.bin@8000 --frames 100 --screenshot output.png
mzx --load code.bin@8000,data.bin@C000 --set PC=8000,SP=FFFF,EI,IM=1
mzx --model 128k --tap demo.tap --exec 'LOAD ""' --frames 500
mzx --run effect.bin@8000 --frames DI:HALT --dump-keyframes ./frames/
mzx --model pentagon --trd disk.trd --type "RUN\n" --screenshot grab.png
```

The `--run` flag loads a binary at a given address and starts execution -- no ROM, no BASIC, no loading screen. The `--frames DI:HALT` trigger captures the screenshot at the exact moment the code signals "frame complete" by disabling interrupts before a HALT. The `--dump-keyframes` flag saves only frames where the screen changed -- an automated visual regression test. The `--exec` and `--type` flags inject BASIC commands and keystrokes, allowing fully automated testing of programs that expect user interaction.

This book's screenshot pipeline uses mzx directly. Every code example screenshot in these pages was generated by:

```text
sjasmplus --nologo --raw=build/example.bin example.a80
mzx --run build/example.bin@8000 --frames 50 --screenshot build/ch09_plasma.png
```

Twenty-two examples, zero manual intervention, reproducible with `make screenshots` (re-run for v31 with the December 2026 `mzx`; seven further examples are skipped because they are audio-only, wait for a key press, or need the ROM font).

**The disassembler.** `mzd` performs recursive descent analysis -- the same technique used by IDA Pro. Analysis is on by default (`--linear` turns it off). Given a binary, it traces all execution paths from entry points, separates code from data, detects strings, generates cross-references, and auto-labels jump targets:

```text
mzd illusion.bin --org $6000 --target spectrum --cycles --labels
```

The `--cycles` flag adds T-state counts to every instruction -- automating the exact work that Introspec did by hand in his 2017 teardown of X-Trade's Illusion. The `--target spectrum` flag annotates system calls (RST $10 for character output, port $FE for border/keyboard). The `-R` flag produces reassemblable output, closing the disassemble-modify-reassemble loop.

The AI built both `mzd`'s instruction decoder (systematic table-driven work) and its analysis engine (recursive descent, control flow graph construction). The platform-specific ABI knowledge (which ZX Spectrum ROM calls do what) was partly AI-generated, partly pulled from existing documentation.

**The standard library and peephole optimiser.** Standard library modules for maths, graphics, input, sound and memory, and a set of assembly-level peephole rules ("replace `LD A,0` with `XOR A` when the flags are dead"). Both were AI-generated and human-refined. The AI knows the instruction set well enough to suggest valid simplifications; the human verifies semantic correctness.

### Where AI Did Not Help Build MinZ

**True Self-Modifying Code (TSMC).** MinZ's most distinctive idea is TSMC -- compiled code that rewrites its own instructions at run time. What the production code generator actually emits today is the narrowest form of it: a spilled value is stored straight into the immediate operand of the instruction that reloads it (`LD (reload+1),A` ... `reload: LD A,0`), which saves a separate memory slot and a load. It is used only in non-recursive functions, only for values that are not live across a call, and never in eZ80 ADL code; the broader design (opcode patching, "tunnels" that carry a value across a `CALL`) is written up as a proposal but is not what the compiler emits. The *concept* of TSMC was Alice's invention, not the AI's. The AI could not have proposed "what if the compiled code patched its own opcodes to change behaviour at runtime?" because the idea requires understanding both the compilation model and the Z80's instruction encoding at a level the AI does not reach unprompted.

**The parser.** MinZ originally used tree-sitter for parsing but hit out-of-memory issues on large files. The replacement -- a native Go parser built on the Participle parser library, with no C dependencies -- was chosen by Alice after AI consultation (GPT-4, o4-mini, and Claude were all asked for architectural advice), and tree-sitter's test corpus was kept. But the parser's actual grammar design -- how MinZ's syntax maps to AST nodes -- was human work. The AI could generate parser code for individual grammar rules but could not design the grammar itself.

**Register allocation for the code generator.** Deciding which variables live in which Z80 registers, when to spill to memory, and how to handle the Z80's irregular register file (only certain registers can be used with certain instructions) is a constraint satisfaction problem that the AI handles poorly. It generates code that works but wastes registers, uses unnecessary memory stores, and misses opportunities to keep hot values in registers across basic blocks.

The register allocator went through several designs. Two of them --- a Z3 SMT-solver backend and a precomputed-table approach (Appendix P) --- produced impressive-looking numbers that did not survive measurement: the solver backend compiled an assert-checked `gcd` wrongly and lost to the existing allocator on the C test corpus, and several published claims had to be withdrawn in an audit. Production today uses PBQP allocation with per-function calling conventions; the solver lives on only as an offline research oracle. The lesson is the subject of this chapter in miniature: the AI is happy to build an elaborate optimiser, and it will report success in the same confident register whether or not the output is right. Only an independent check tells the two apart.

### The MinZ Verdict

MinZ could not exist without AI assistance. The sheer volume of systematic code -- the instruction encoder, the emulator, the disassembler's analysis engine, the standard library, the peephole patterns -- would have taken one developer years to write manually. With AI assistance, MinZ went from concept to a four-tool ecosystem in roughly 18 months; the following year went into making it correct and fast.

But MinZ's *interesting* features -- TSMC, the zero-cost lambda-to-function transform, the UFCS method dispatch, mzx's `DI:HALT` trigger, mzd's platform-aware ABI annotations -- are human inventions. The AI implemented them, but did not conceive them.

The second half of 2026 added the part that the first 18 months lacked: a systematic correctness campaign. Differential fuzzers generate random programs, compute the expected results with an independent interpreter, and compare them with the compiled code running on the emulators; mutation checks make sure the fuzzers can fail; the same tests run nightly on Z80, Z80N and eZ80. They found more than twenty classes of wrong code --- lost carries, flags that did not survive a branch, live registers overwritten during spills, pointer arithmetic that dropped the upper byte on the eZ80 (Appendix Q lists the method and the idioms that came out of it). The AI wrote most of the fuzzers too. What it did not do unprompted was distrust its own compiler.

On a frozen set of 26 small C benchmarks, the December 2026 compiler produced code that ran in 0.55 of the T-states of SDCC 4.6.0 (speed flags) and 0.76 of llvm-z80 at `-O2` (geometric means; MinZ report 141). The report itself warns that several optimisations were tuned on that same set, and llvm-z80 is still faster on six of the 26 cases. Those are measurements of 26 leaf functions, not of compilers in general.

This maps precisely to the HiSoft C pattern. The tool accelerates the routine work enormously. The creative work remains human. The compromise is real and worth making.

---

## 23.5b Sidebar: The Other AI — Brute-Force Superoptimisation

MinZ's peephole optimiser knows rules like "replace `LD A,0` with `XOR A`." But how do you *find* such patterns? And how do you know which ones are actually safe?

Consider `LD A, 0` → `XOR A`. Both set A to zero. Both take fewer bytes in the XOR form (1 byte vs 2). But `XOR A` clears the carry flag and sets the zero flag; `LD A, 0` preserves all flags. If the code after this instruction tests carry, the "optimisation" is a bug. A human expert knows this. A neural-network-based AI *usually* knows this but sometimes forgets. A brute-force superoptimiser *proves* it by testing every possible input state.

**z80-optimizer** (by oisee, 2025) takes the brute-force approach to its logical conclusion. It enumerates every pair of Z80 instructions — all 406 opcodes × 406 opcodes = 164,836 pairs — and for each pair, tests whether a shorter replacement produces identical output across all possible register and flag states. No heuristics. No training data. No neural networks. Just exhaustive enumeration with full state equivalence verification.

The results: **602,008 provably correct optimisation rules** from a single run on an Apple M2 (34.7 billion comparisons in 3 hours 16 minutes). Some highlights:

| Original sequence | Replacement | Savings |
|---|---|---|
| `SLA A : RR A` | `OR A` | 3 bytes, 12T |
| `LD A, 0 : NEG` | `SUB A` | 3 bytes, 11T |
| `SCF : RRCA` | `RRCA` | 1 byte, 4T |
| `SCF : RRC B` | `RRC B` | 1 byte, 4T |

(Rows checked against the project's published `rules.json`. Earlier editions also listed `LD A,B : ADD A,0` → `LD A,B : OR A`, which is not in the rule set and is not an equivalence --- `ADD` clears P/V as overflow, `OR` sets it as parity --- and `SCF : RR A` → `SCF : RRA`, which is not equivalent either, because `RRA` leaves S, Z and P/V alone.)

A later complete length-2 run lists about 739,000 rules (project README, v1.0.0). The rules cluster into **83 unique transformation patterns** (as reported by the project) — families of replacements that share the same structural logic. For instance, the "load-then-test" family: `LD A, r : ADD A, 0` → `LD A, r : OR A` applies to all register sources because the optimisation exploits flag behaviour, not register identity.

What makes z80-optimizer interesting for this chapter is not the specific rules — any experienced Z80 coder knows most of the common ones. It is the *methodology*. This is AI in the original sense: a machine that finds knowledge through search, not through learned patterns. The 602,008 rules include thousands that no human has catalogued, because they involve obscure opcode pairs that nobody writes deliberately but that compilers and code generators *do* produce.

The obvious next step — length-3 sequences — requires GPU brute force (406³ = 67 million triples × all input states). That step has now been taken: by early 2026, GPU search at depth 11 had found **501 provably optimal arithmetic sequences** — 254 constant multiplies and 247 constant divisions, covering every non-trivial 8-bit constant (see Appendix K). The average constant multiply is 8× faster than Dark's general loop from 1997. The average constant division is 2.6× faster than a general loop. `div10 = 124T` matches the hand-optimised sequence from *Hacker's Delight* — found automatically by GPU in 11 seconds.

Beyond arithmetic, the GPU discovered 15 branchless idioms (Appendix K), BCD operations via DAA (Appendix M), and short programs that *generate* 256-byte lookup tables at runtime — a 20:1 compression ratio through computation rather than data (Appendix N). The meta-analysis of all 755 sequences (Appendix O) revealed that just 21 instructions — 2.7% of the Z80's ~700 opcodes — generate ALL optimal arithmetic.

For practical Z80 development, z80-optimizer complements the AI feedback loop from this chapter: Claude Code generates correct-but-unoptimised code, then z80-optimizer can mechanically verify whether any instruction pairs have shorter equivalents. One AI writes the code; the other AI proves how to shrink it.

**Source:** `github.com/oisee/z80-optimizer` (MIT license)

---

## 23.5c Sidebar: The Compiler That Targets Both Z80 and GPU

The z80-optimizer verification pipeline raises an interesting question: how do you test billions of Z80 instruction sequences on a GPU? You need a way to express the verification logic in GPU compute shaders --- and ideally, you want the same compiler that targets Z80 to also target the GPU.

MinZ's Nanz compiler can do that: besides Z80 assembly, `mz --emit` produces CUDA, OpenCL, Vulkan and Metal compute kernels from the same MIR2 intermediate form (`mz --gpu-run` compiles and runs one). The idea is to write a checking kernel once, run it on the GPU to search, and run the same source on the Z80 emulator as the reference:

```text
Nanz source → MIR2 → Z80 (reference) + GPU kernel (search)
                         ↓                    ↓
                    CPU verifies          GPU enumerates
                    survivors             billions of candidates
```

Earlier editions said that this pipeline produced the arithmetic tables of Appendix K and quoted the size of the GPU backend and a 256/256 cross-vendor check. The tables in Appendices K, M and N come from z80-optimizer, whose search kernels live in that repository (CUDA, Metal, OpenCL and Vulkan sources); for this edition we could not confirm which of them, if any, were generated from Nanz, and we did not re-run the cross-vendor check. The shared-source route is a capability of the compiler, not the provenance of those tables. The same goes for the "SQL on ZX Spectrum" client mentioned in v27--v30: its register choices came from the Z3-based backend that MinZ has since retired (Section 23.5), so it is no longer a showcase of the production compiler.

What did survive is the calling-convention idea behind it. MinZ's PFCCO pass (per-function calling-convention optimisation) chooses, for each function, which registers carry its parameters and results, based on how the function is used. A function whose arguments already arrive in the registers its body needs gets no moves at all.

The broader point stands, with a correction learned the hard way: AI-assisted Z80 development is not one tool but a *toolchain* --- language, compiler, superoptimiser, emulators, fuzzers --- where each component checks the others. The loop only closes when the checks are independent of the thing being checked.

**Source:** `github.com/oisee/minz` (Nanz compiler and GPU backends)

---

## 23.6 Honest Take: "Z80 They Still Don't Know"

Introspec's scepticism about AI's Z80 capabilities is not generic technophobia. It comes from decades of experience pushing the Z80 to its absolute limits. When he says "Z80 they still don't know," he means something specific.

Consider the rotozoomer inner loop from his Illusion analysis. The effect walks through a texture at an angle, producing rotated and zoomed 2x2 chunky pixels. The inner loop is:

```z80 id:ch23_honest_take_z80_they_still
    ld   a, (hl)    ; 7T   read texture byte
    inc  l          ; 4T   next column (no carry needed: 256-aligned!)
    dec  h          ; 4T   previous row
    add  a,a        ; 4T   double (same as SLA A but 4T not 8T)
    add  a,a        ; 4T   quadruple
    add  a,(hl)     ; 7T   combine with second texture sample
                    ; --- 30T per pixel pair
```

The key insight is `inc l` instead of `inc hl`. This saves 2 T-states but only works because the texture is aligned to a 256-byte boundary, so incrementing just L never needs to carry into H. The AI would use `inc hl` -- the safe, general choice -- and lose 2 T-states per iteration. Over 3,072 pixel pairs per frame, that is 6,144 T-states -- nearly 10% of the frame budget on a 48K Spectrum.

This is what "Z80 they still don't know" means. Not that the AI cannot write Z80 assembly -- it can. Not that it gets the instructions wrong -- it usually does not. But that it does not understand the *context* in which each instruction choice matters. It does not think in budgets. It does not see that `inc l` is safe here because of the alignment constraint three abstraction layers up. It does not know that 2 T-states per iteration, multiplied by thousands of iterations, is the difference between fitting in one frame and needing two.

### What the AI Gets Wrong, Specifically

We tested Claude Code on several Z80 tasks from the demoscene domain. Here are representative results.

**Task: Write a DOWN_HL routine.** DOWN_HL moves the screen pointer in HL one pixel row down in the Spectrum's interleaved video memory. It is the most commonly used graphics primitive on the platform. Introspec wrote a definitive article about it (Hype, 2020).

The AI's first attempt:

```z80 id:ch23_what_the_ai_gets_wrong
down_hl:
    inc  h              ; 4T   move down one pixel row
    ld   a, h           ; 4T
    and  7              ; 7T
    ret  nz             ; 11T/5T  still within the character row
    ld   a, l           ; 4T
    add  a, 32          ; 7T   next character row
    ld   l, a           ; 4T
    ret  c              ; 11T/5T  if carry, crossed into next third
    ld   a, h           ; 4T
    sub  8              ; 7T
    ld   h, a           ; 4T
    ret                 ; 10T
```

This is actually correct -- it handles all three screen thirds properly, including the boundary transitions. The AI can get standard routines like DOWN_HL right because the pattern is well-documented and appears in many Z80 references. The routine works: `inc h` advances the pixel row, `add a, 32` advances the character row when needed, the carry from the L addition correctly detects third boundaries, and `sub 8` undoes the spurious TT increment for the common case.

But "correct" is not the same as "good." Introspec's article presents a version by RST7 using a dual-counter approach that handles all boundaries in 2,343 T-states for a full-screen traverse. The naive approach above -- the standard textbook version -- costs 5,922 T-states. The gap between "works" and "works well" is a factor of 2.5x, and the AI does not bridge that gap. It produces the first version any competent programmer would write, not the version an expert would optimise toward.

**Task: Generate an unrolled screen fill.** Asked to generate an unrolled PUSH-based screen fill (the technique from Chapter 3), the AI produced correct code -- PUSH pairs writing two bytes at a time, DI/EI to protect the stack pointer manipulation. But it did not think to arrange the data in reverse order (PUSH writes high byte first, to lower addresses), which means the fill pattern was backwards. A human who has written PUSH fills before accounts for this automatically.

**Task: Optimise a given inner loop.** Given a working inner loop and asked to make it faster, the AI suggested standard optimisations: unrolling, lookup tables, register substitution. These are valid. But it did not find the non-obvious optimisation -- the one where you rearrange memory layout to enable `inc l` instead of `inc hl`, or use the carry flag from an addition as a branch condition instead of a separate comparison. The non-obvious optimisation requires understanding the full context of the routine, and the AI's context window, while large, does not capture the *spatial* and *temporal* structure of a Z80 program the way a human expert's mental model does.

### Where Introspec Is Right

The deepest Z80 optimisations are not about knowing instructions. They are about understanding the interplay between memory layout, register allocation, instruction encoding, timing constraints, and visual output -- simultaneously. This interplay is what Introspec means by "evolving a computation scheme" (Chapter 1). A computation scheme is a holistic design where every decision affects every other decision. The AI operates on code locally. The expert operates on the scheme globally.

The AI does not know Z80 in the sense that Introspec knows Z80. It has memorised the instruction set but not internalised the machine.

### Where Introspec Is Not Quite Right

But "Z80 they still don't know" implies the AI is useless for Z80 work, and that is not true either.

The AI is not trying to replace Introspec. It is trying to help Alice -- a programmer who understands Z80 well enough to evaluate AI output but does not have decades of inner-loop optimisation experience. For Alice, the AI's output is a starting point that is better than a blank screen. She does not need the AI to find the `inc l` trick. She needs it to generate the first 80% of the routine so she can spend her time on the last 20%.

The demoscene has always been about the last 20%. The AI does not change that. It changes how fast you get through the first 80%.

---

## 23.7 The "Antique Toy" Demo: AI in Practice

The companion demo for this book -- "Antique Toy" -- is a deliberate experiment: build a ZX Spectrum demo with AI assistance and document what happens.

The name is a nod to Introspec's *Eager* (2015, 1st place at 3BM openair). We are implementing effects inspired by Eager -- the attribute tunnel with 4-fold symmetry, the chaos zoomer, 4-phase colour animation -- plus Dark's midpoint 3D engine from *Spectrum Expert* #02.

**What has worked:** Effect prototyping -- Claude Code generates working first drafts fast enough to try ideas that would otherwise not be worth the typing time. "What if the tunnel used 8-fold symmetry instead of 4-fold?" takes 15 minutes with AI-generated code instead of 2 hours manually. Tooling -- the build system, asset pipeline, Makefile rules, and test harnesses were all AI-generated and work reliably. Code review -- feeding the AI a routine and asking "what is wrong?" catches obvious mistakes (off-by-one errors, forgotten DI/EI, wrong port numbers) before they cost debugging hours.

**What has not worked:** Dark's midpoint 3D engine. The virtual processor with packed 2-bit opcodes and 6-bit point numbers was incorrectly decoded. The averaging instruction computed `(A+B)/2` using `ADD A,B : SRA A`, which overflows for signed coordinates. Three debugging sessions, longer than writing it from scratch. Music integration failed similarly -- the AI generated a player that conflicted with the effect code's use of shadow registers (EXX, EX AF,AF'). Both the player and the effect used shadow BC for different purposes, and the EXX in the interrupt handler swapped in stale values. This class of bug -- system-level register conflicts across interrupt boundaries -- requires understanding full system architecture, not just individual routines.

**The honest assessment:** "Antique Toy" is not finished. The effects work individually. Integration is ongoing. But AI assistance made the project *feasible* for a solo developer working evenings and weekends. The right question is not "does AI match a dedicated human team?" but "does AI assistance let more people make demos?" The answer, provisionally, is yes.

---

## 23.8 The Feedback Loop in Practice

A concrete example from the "Antique Toy" project: implementing 4-fold symmetry for the tunnel effect by copying the top-left 16x12 attribute quadrant to the other three quadrants with mirroring.

The prompt was specific: "Write a Z80 routine that copies the top-left 16x12 quadrant of the ZX Spectrum attribute area ($5800) to the other three quadrants with appropriate mirroring." Claude Code generated 47 lines that assembled on the first attempt.

Testing revealed the top-right quadrant was offset by one column. DeZog showed the problem: after the mirror loop decremented DE 16 times, the row-advance calculation forgot that DE had already been moved backwards. The code advanced DE by 32 (one row width) instead of the needed 48 (32 for the row + 16 to compensate for the mirror traversal). Pasting the register values into Claude Code -- "After row 1, DE = $581F (should be $582F)" -- produced the fix immediately. The bottom-right quadrant had the same error compounded. One more iteration fixed it.

Total: three iterations, roughly 25 minutes. Manual estimate for an experienced Z80 programmer: 40-60 minutes. For a newcomer: 2-3 hours. The AI saved time on initial generation. The debugging took the same time regardless of who wrote the code.

---

## 23.9 Building Your Own AI-Assisted Workflow

The practical setup: VS Code with Z80 Macro Assembler extension and Z80 Assembly Meter. Claude Code (or any code-capable LLM). An assembler (`mza` or sjasmplus). DeZog connected to an emulator. A Makefile.

The workflow: **Start with the AI** -- describe what you want with specifics (target machine, memory addresses, assembler syntax). **Assemble immediately** -- do not read the AI's code carefully; assemble it, paste errors back. **Test with border colours** -- wrap AI-generated routines in the timing harness from Chapter 1. **Debug with DeZog** -- set breakpoints, find the first register divergence, report it to the AI. **Iterate** -- usually 2-5 rounds for moderate complexity; more than 5 means the AI is failing and you should write it yourself. **Optimise yourself** -- once correct, profile and apply the techniques from Chapters 1-14.

### Prompt Engineering for Z80

**Good prompt:** "Write a Z80 routine for ZX Spectrum 128K (Pentagon timing) that copies 16 bytes from the address in HL to screen memory at (DE), with the screen address following the Spectrum interleave pattern. After each byte, advance DE to the next pixel row using the standard down_hl method. Use mza syntax. Include cycle counts."

**Bad prompt:** "Write a sprite routine for the Spectrum."

The good prompt specifies machine, assembler, addresses, behaviour, and output format. The bad prompt leaves everything ambiguous, and the AI will fill the gaps with wrong assumptions.

For optimisation prompts, give a concrete target: "This routine takes ~3,200 T-states. I need it under 2,400. Do not change the interface (HL = source, DE = destination, B = height). Pentagon timing." A performance target and interface constraint force the AI to look for real optimisations instead of restructuring the calling convention.

---

## 23.10 The Broader Picture

AI assistance does not change the abstraction level of the output -- the Z80 still executes the same instructions at the same speeds. What it changes is the speed of the input: how fast you go from idea to working (if unoptimised) code. The demoscene's experts will still write better inner loops than any AI, but AI-assisted tooling lowers the entry barrier enough that more people can start making demos and learn the deep tricks for themselves.

---

## Summary

- **AI-assisted Z80 development follows a feedback loop:** prompt, generate, assemble, test, debug, iterate. The AI generates the first draft fast; the human evaluates and refines. The loop typically takes 2-5 iterations for a routine of moderate complexity.

- **AI is reliable for** instruction encoding, cycle counts, boilerplate, dialect translation, and code explanation. It is moderately reliable for standard algorithms and simple self-modifying code. It is unreliable for novel optimisation, contended memory timing, creative effect design, and deep flag-based tricks.

- **DeZog integration** closes the gap between AI output and correct code. The human reads register states from the debugger and feeds divergences back to the AI, which reasons about the mismatch. Programmatic AI-debugger integration does not yet exist but is the obvious next step.

- **The MinZ case study** shows the pattern clearly: AI assistance made it possible for one developer to build a complete language toolchain (compiler, assembler, emulator, standard library) in 18 months. The routine work -- instruction encoding, test generation, standard library functions -- was AI-generated. The creative work -- TSMC, zero-cost abstractions, grammar design -- was human. The year after showed the other half of the lesson: impressive optimiser results meant nothing until independent fuzzers and emulators checked them, and some had to be withdrawn.

- **Introspec's scepticism is valid:** AI does not understand Z80 the way an expert does. It does not think in budgets, does not see cross-cutting constraints, does not find non-obvious optimisations. The deepest demoscene work remains beyond AI's reach.

- **The historical parallel holds:** HiSoft C was "10-15x faster than BASIC" but had no floats. AI-assisted Z80 development is dramatically faster for scaffolding and iteration but cannot match human experts for inner loop optimisation. Higher-level tools on constrained hardware have always been a compromise. The question is not "good or bad?" but "good *for what*?"

- **The practical workflow** combines Claude Code for code generation, DeZog for debugging, `mza` or sjasmplus for assembly, and a Makefile for build automation. Start with AI, assemble immediately, test with border colours, debug with DeZog, optimise yourself.

- **The broader effect** is positive: AI assistance lowers the entry barrier to Z80 development without lowering the ceiling. More people can start; the experts are still needed for the deep work. This is good for the demoscene.

---

## Try It Yourself

1. **The boilerplate test.** Ask your AI assistant to generate a ZX Spectrum 128K boot template: ORG at $8000, disable interrupts, set up IM1, HALT loop with border colour timing harness. Assemble and run it. How many iterations did it take?

2. **The optimisation test.** Write (or AI-generate) a working attribute fill loop. Measure its cost with border colour timing. Then ask the AI to make it faster. Measure again. Now optimise it yourself using techniques from Chapters 1-3. Compare all three versions: original, AI-optimised, human-optimised.

3. **The DOWN_HL challenge.** Ask the AI to write a DOWN_HL routine. Test it on all 192 pixel rows. Does it handle the third-boundary transitions correctly? Compare to Introspec's analysis (Hype, 2020). This is a litmus test for AI Z80 competence.

4. **The MinZ experiment.** Install the MinZ toolchain (`mza`, `mzx`, `mzd`). Assemble a screen fill with `mza`, run it headless with `mzx --run fill.bin@8000 --frames 5 --screenshot fill.png`, then disassemble a demo binary with `mzd demo.bin --cycles --target spectrum`. Compare the AI-built disassembler's T-state counts to your own hand-counted totals from Chapter 1, and then measure the same routine with `mze prog.bin --cycles` (end it with `DI : HALT`; the pair costs 8 T).

5. **The automated pipeline.** Write an effect, assemble it, and add it to a `Makefile` that runs `mzx --screenshot` for every binary. Run `mzx --dump-keyframes` to see exactly which frames produce visible changes. This is the same pipeline that generated every screenshot in this book.

6. **Build something.** Pick an effect from an earlier chapter. Use AI assistance to write the first draft. Iterate until it works. Profile it. Optimise the inner loop by hand. Document each step. You have just experienced the workflow this entire chapter describes.

---

*This is the final technical chapter. What follows are the appendices -- reference tables, setup guides, and the instruction reference you will reach for every time you write Z80 assembly.*

> **Sources:** HiSoft C review (Spectrum Expert #02, 1998); Introspec "Technical Analysis of Illusion" (Hype, 2017); Introspec "DOWN_HL" (Hype, 2020); Introspec "GO WEST Parts 1-2" (Hype, 2015); z80-optimizer (oisee, 2025, `github.com/oisee/z80-optimizer`)
