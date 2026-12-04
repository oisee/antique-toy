# Appendix P: Register Allocation as a Solved Game

> *83.6 million shapes enumerated. What a table can tell you, and what it cannot.*

> **Revised in v31 (December 2026).** Earlier editions presented the tables below as the register allocator of the MinZ compiler, with "O(1) allocation for 91% of functions". That was never true of the production compiler and has been withdrawn by the MinZ project itself (its prior-art audit, report 116): the 91% was the share of functions small enough to be *eligible* for a lookup, not a hit rate, and the tables do not drive production code generation. Sections P.1--P.5 and P.8--P.11 describe z80-optimizer's research results, attributed as such; P.6, P.7 and P.12 have been rewritten, and P.13 describes what the production allocator actually does.

---

## P.1 The Problem: 7 Registers, Infinite Demand

The Z80 has 7 general-purpose 8-bit registers: A, B, C, D, E, H, L. Every program needs more variables than that. The compiler must decide: which variable lives in which register, and when.

This decision is **register allocation** --- the single most impactful optimization a compiler makes. A good allocation eliminates 30--50% of move instructions. A bad one turns fast code into a shuffle of `LD` instructions.

### Why Z80 is Hard

Most modern CPUs have 16--32 general registers. x86-64 has 16. ARM has 31. Z80 has 7 --- and they're **not interchangeable**:

- **A** is the only accumulator. All ALU operations (ADD, SUB, AND, OR, XOR, CP) use A as one operand and destination. Cost: 4T.
- **H:L** is the only pair for indirect memory access `(HL)` and 16-bit ADD.
- **B** is the only register for `DJNZ` (loop countdown).
- **D:E** often holds pointers for `LDIR`/`LDDR` block operations.

If your variable needs an ADD but lives in register C, you pay 12T instead of 4T:

```z80
; Variable in A (natural):     ; Variable in C (expensive):
ADD A, B        ; 4T           LD A, C         ; 4T (move to A)
                               ADD A, B        ; 4T (the actual ADD)
                               LD C, A         ; 4T (move result back)
                               ; Total: 12T — 3× slower!
```

---

## P.2 Graph Coloring: The Classical Approach

Register allocation reduces to **graph coloring** --- a problem studied since 1852 (the four-color theorem for maps).

Two variables **interfere** if they're alive at the same time. If x and y are both needed for the same instruction, they can't share a register. Each node = variable, each edge = interference, coloring = assigning registers such that no edge connects two same-colored nodes.

**The catch:** graph coloring with k colors is NP-complete for general graphs (Karp, 1972). For k=7 (Z80), worst case is exponential. But real programs aren't worst case --- most interference graphs from real programs have low **treewidth** (Chaitin, 1981).

---

## P.3 The Exhaustive Tables (z80-optimizer)

Instead of solving graph coloring at compile time, the z80-optimizer project tried to **pre-compute every answer** for small functions.

The figures in this section are z80-optimizer's (its README and project notes, March 2026); they were not re-derived for this edition. For each variable count (2--6), the project enumerated all possible interference graph shapes, try all 7^N register assignments, check feasibility, and score cost. The result: a lookup table.

| Variables | Shapes | Feasible | Time |
|-----------|--------|----------|------|
| ≤4 | 156,506 | 123,453 (78.9%) | 40 seconds |
| ≤5 | 17,366,874 | 11,762,983 (67.7%) | 20 minutes |
| 6 (dense, treewidth ≥ 4) | 66,118,738 | 25,772,093 (38.9%) | ~6 hours |
| **Total** | **83,642,118** | **37,658,529** | |

### The Feasibility Cliff

As variables increase, feasibility drops dramatically --- a **phase transition** like water freezing:

```
Variables:  2     3     4     5     6     7     8
Feasible: 95.9%  89.2%  78.9%  67.7%  38.9%  ~5%   ~0.1%
```

Below 6 variables, almost everything fits. Above 7, almost nothing does. The cliff happens exactly where it matters: Z80 has 7 registers, and real functions have 3--8 live variables.

---

## P.4 The GPU Breakthrough

Checking 83.6M shapes sequentially takes days. On GPU, it takes hours.

Each GPU thread independently evaluates one shape: decode into interference graph, try all 7^N assignments, check constraints, keep minimum-cost feasible assignment.

**Performance:** 17.4M shapes × 7^5 = 2.9 trillion constraint checks. Two RTX 4060 Ti complete this in 20 minutes.

For shapes with 7+ variables (7^7 = 823K assignments per shape), a CPU backtracking solver prunes the search tree. Pruning factor: **1000--4000×** compared to brute force. A shape with 10 variables: 7^10 = 282 billion checks brute force vs ~70 million with pruning (4000× fewer).

---

## P.5 Enrichment: From "Feasible" to "Optimal for Your Code"

The original tables answer: "Can these variables fit in registers?" The enriched tables answer: "What's the **cheapest** way to fit them, given my operations?"

### The Register Cost Graph

Z80 registers are not equal. A is the hub (all ALU goes through it). H:L is the 16-bit accumulator for `ADD HL,rr`. IX halves are accessible but expensive (DD prefix = +4T). Moving between non-adjacent registers costs:

| Move | Cost | Notes |
|------|------|-------|
| A ↔ any r | 4T | Direct `LD` |
| B ↔ C, D ↔ E, H ↔ L | 4T | Within pair |
| H ↔ IXH | 16T | Via `EX DE,HL; LD IXH,D; EX DE,HL` |
| A ↔ IXH | 8T | Direct `LD IXH,A` (DD prefix) |

### Hidden Infeasibility

The original tables said 37.6M assignments are "feasible." But:

| Constraint | Shapes affected | Meaning |
|-----------|-----------------|---------|
| **No A** | 43% | u8 ALU impossible without extra moves (+8T per op) |
| **No HL** | 21% | u16 ADD impossible naturally (+13T per op) |
| **mul8 conflict** | 93% | multiply clobbers live variables |
| **B occupied** | 13% | DJNZ loop counter needs save/restore |

**Only 9% of assignments are "ideal"** --- have A, HL, are mul8-safe, and B-free.

The compiler that picks a random feasible assignment pays up to **60% overhead** compared to the optimal one.

---

## P.6 From Table to Compiler: What a Lookup Can Do

Every function has a computable **signature**: `(interference_graph_shape, operation_bag)`. The operation bag is order-independent --- `ADD A,B` costs 4T whether it is the first or last instruction --- and the order of liveness is already captured in the interference graph. So for a function small enough to fall inside the table, the best assignment *for the cost model the table was built with* is a hash lookup.

The research design proposed a five-level pipeline: split large functions at cut vertices, look up each ≤6-variable piece, use the EXX shadow bank for overflow, search partitions on the GPU, and fall back to an SMT solver. The numbers that went with it need care:

- **"91% of functions"** was the share of a corpus whose functions had few enough variables to be *eligible* for a lookup. It was never measured as the share that a compiler actually allocated from the table, and it should not be read as one.
- **The cost model is not the whole cost.** A table built from operation costs does not see the calling convention, the moves at block boundaries, or the instruction-selection choices that depend on which register a value is in. The MinZ allocator that does see them (P.13) is the one that ships.
- **The corpus.** The "820 functions, move = 34%, multiply = 0%, 3.8 live variables" statistics came from the now-retired VIR backend's corpus. They describe that corpus, not Z80 code in general.

The tables remain a useful research instrument: they show exactly where the feasibility cliff lies (P.3) and why hand-written Z80 code looks the way it does (P.11). MinZ keeps one narrow, opt-in use: with `--Osize --checked-local-table`, a small checked table can supply assignments for leaf functions, and every entry is checked before it is used.

---

## P.7 How Other Compilers Do It

| | SDCC | GCC/LLVM | MinZ (2026) | Exhaustive tables |
|--|------|----------|-------------|-------------------|
| Method | Tree-decomposition based, heuristic costs | Graph colouring / greedy with coalescing | PBQP with per-function calling conventions | Lookup by shape |
| Scope | Whole function | Whole function | Whole function, interprocedural contracts | ≤6 virtual registers |
| Offline cost | None | None | None | GPU hours |
| Used in production | Yes | Yes (llvm-z80) | Yes | No (research; opt-in checked leaf table only) |

**SDCC** allocates per function with heuristic costs and spilling. Earlier editions compared four tiny functions (abs\_diff, mul3, div10, gray\_encode) between SDCC 4.5.0 and "optimal" by instruction count. Those rows were not re-measured for this edition and have been removed; instruction counts on four hand-picked functions say little about an allocator. For a measured comparison of whole kernels see P.13.

**GCC/LLVM** use graph colouring with coalescing or greedy allocation (llvm-z80 is the LLVM-based Z80 compiler). These work well with 16+ registers; with the Z80's few, irregular registers the spill and move costs dominate.

**MinZ** used a Z3 SMT solver for allocation during 2026's experiments. That backend was removed from the compiler in August 2026 after it miscompiled an assert-checked `gcd` and lost to the existing allocator on the C test corpus; the solver survives as an offline oracle that reports what an optimal allocation *would* be, for comparison. The "645 functions in 36 seconds" figure quoted here earlier counted leaf functions only and has been withdrawn.

---

## P.8 Width-Aware Feasibility

Variable width dramatically changes register pressure:

- **u8:** 7 registers + IXH/IXL/IYH/IYL = 11 possible slots
- **u16:** only BC, DE, HL, IX/IY = 3--5 pairs
- **u32:** requires shadow banks via EXX --- HL:H'L', DE:D'E', BC:B'C'

**u8 ADD:** 11 possible source registers → hundreds of valid assignments.
**u16 ADD:** only HL as accumulator → 2--3 valid assignments.
**4+ u16 variables → INFEASIBLE** without IX/IY (only 3 register pairs).

The enriched tables include width-aware scoring: `u16_pair_count`, `u16_add_natural` (11T via HL+rr) vs `u16_add_via_u8` (24T decomposed), and `u16_slots_free`.

---

## P.9 The CALL Save Problem

Function calls destroy registers. The caller must save live variables before CALL and restore after. This is often the most expensive part of register allocation.

### Save Strategies (cheapest first)

| Channel | Method | Cost |
|---------|--------|------|
| 1. Free register | `LD r',r` | 8T |
| 2. EX AF,AF' | (A+F only) | 8T |
| 3. IX/IY halves | `LD IXH,r` | 16T |
| 4. PUSH/POP | Stack | 21T per pair |
| 5. Self-modify | `LD (imm),A` | 20T |

**Smart save strategy = 17T average** (50% less than naive PUSH/POP at 34T). On 500 functions × 2 CALLs = **17,000 T-states saved**.

---

## P.10 Wave Function Collapse: The Next Frontier

WFC (Wave Function Collapse) is a constraint propagation technique from procedural generation. Each instruction position starts with all possible instructions (~394 ops), then constraints eliminate impossibilities.

Constraint: input in B → position 0 collapses to `{LD A,B}`. Constraint: preserve DE → eliminates all DE-clobbering instructions. After propagation, the search space is reduced 90--99% before brute force begins.

Note: this is constraint propagation in the sense of arc consistency, applied to superoptimiser search. It is not a register allocator; an earlier "WFC register allocator" in MinZ's retired LIR backend was a renaming of the same idea and is gone with that backend.

**GPU-friendly:** reindexing (regenerate thread-to-candidate mapping) instead of runtime pruning (which causes warp divergence).

---

## P.11 Real-World Data: What Z80 Code Actually Looks Like

Instruction frequencies across real Z80 programs:

| Category | The Hobbit (1982) | ZX Demos | antique-toy book | Average |
|----------|------------------|----------|-----------------|---------|
| **LD/MOV** | 27% | 37% | 41% | **35%** |
| **ALU** | 19% | 25% | 20% | **22%** |
| **Branch** | 27% | 19% | 24% | **22%** |
| **Stack** | 8% | 10% | 4% | **7%** |
| **IX/IY** | 11% | 3% | 9% | **6%** |
| **Exchange** | 1% | 2% | 0.3% | **1%** |

**LD/MOV = 35% of all instructions** --- the overhead that register allocation directly eliminates. A perfect allocator removes most of these moves, saving ~30% of total execution time.

**IX/IY usage: 6--11%** in real code --- higher than expected. Used for structure field access, cross-bank bridging (not swapped by EXX), and cheap save slots (`LD IXH,r` = 8T, no stack).

---

## P.12 What the Tables Are Good For

For **research**: 83.6M enumerated shapes are an empirical map of register-allocation feasibility on the Z80, including the phase transition at 6--7 live variables (P.3) and the hidden infeasibility of assignments that lack A or HL (P.5).

For **retro computing**: the same tables explain *why* hand-written Z80 code looks the way it does. The Hobbit's 11% IX/IY usage isn't arbitrary --- it's the natural response to register pressure in functions with 5+ live variables.

For **compilers**: an upper bound and a sanity check. A production allocator can be compared against the table on the functions the table covers; it should not be replaced by it.

---

## P.13 What a Production Z80 Allocator Does (MinZ, December 2026)

The register allocator that MinZ ships is less exotic than the tables above, and better measured:

1. **Per-function calling conventions (PFCCO).** Before allocation, each function gets a contract: which registers carry its parameters and results, which it clobbers. Callers and callees are fitted to each other, so values arrive where the callee's body wants them.
2. **PBQP allocation.** Each value gets a vector of costs (one per register or register pair, from the instruction-selection consequences of placing it there) and each pair of interfering or connected values gets a cost matrix. A partitioned Boolean quadratic problem solver picks the assignment. Spills go to memory, to the stack, or --- in non-recursive Z80 code only --- into the immediate operand of the instruction that reloads them (the narrow form of TSMC, Chapter 23).
3. **Exact clobbers and save-free sequences.** Caller saves are narrowed to the registers a callee's emitted body actually writes, and saves of A and F are dropped where they are dead (Appendix Q.7).
4. **Per-function variant search.** Several code-generation variants of each function are produced and the cheapest by final Z80 cost is kept.
5. **eZ80 ADL.** The same allocator serves the eZ80, with one more fact per register pair: whether its upper byte is known zero, known sign-extended, or dead (Appendix Q.12).

Measured result, on the project's frozen set of 26 C leaf kernels (MinZ report 141, November 2026): MinZ's default output used 0.55 of the T-states of SDCC 4.6.0 with its speed flags and 0.76 of llvm-z80 at `-O2` (geometric means), at 0.91 of llvm's code size. The report warns that several changes were tuned on that same set, so the means are not an estimate for unseen programs, and llvm-z80 is still faster on 6 of the 26 kernels.

The register allocator is where the correctness campaign found most of its bugs: a spilled byte moved through an A that was still live, a saved value overwritten when its destination register was reused, a flag result that did not survive a branch, a carry lost across `EX AF,AF'`. Appendix Q describes the fuzzing method that found them.

---

*Tables: z80-optimizer project (github.com/oisee/z80-optimizer), figures as reported by the project. Production allocator: MinZ (github.com/oisee/minz), ADR 0043, 0047 and 0054, report 116 (prior-art and novelty audit), report 141 (benchmark).*
