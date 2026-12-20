# Chapter 8: Multicolor --- Breaking the Attribute Grid

> *"The multicolor will be conquered."*
> --- DenisGrachev, Hype, 2019

---

Every ZX Spectrum coder knows the rule. Two colours per 8x8 cell. Ink and paper. That is what the ULA gives you, and that is all it gives you. If your character has a red hat and a blue coat and the two colours fall inside the same attribute cell, one of them loses. The result --- garish fringing, miscoloured sprites, characters that change colour as they walk past scenery --- is attribute clash, and it is the defining visual constraint of the platform.

Attribute clash is so fundamental to the Spectrum's identity that many coders simply accept it. They design around it. They pick their palettes to minimise it. They restrict sprite sizes or avoid certain colour combinations. For thirty years, the 8x8 grid has been a fact of life.

But the ULA does not know this.

The ULA reads attribute bytes as it draws the screen, one scanline at a time. It does not read all 768 attribute bytes at once. It reads each row of 32 attributes exactly when it needs them, eight scanlines later it reads the same row again for the next pixel line within that character row, and so on. The attribute for any given cell is read eight times per frame --- once for each pixel row in that cell.

The trick is obvious once you see it: if you change the attribute byte between reads, the ULA will apply a different colour to different pixel rows within the same cell. Instead of two colours for all eight rows, you get two colours per *group of rows*. The 8x8 grid does not break because the hardware was redesigned. It breaks because you rewrote the data faster than the hardware could consume it.

This is multicolor. It is almost as old as the commercial Spectrum games scene: the Spectrum Computing catalogue's "Multicolour (Rainbow Graphics)" group starts with a game from 1984 and lists 105 titles, 43 of them dated before 2000 --- Uridium (1986) and Action Force II (1988) among them. For most of that time it was a demo effect, or an effect confined to part of a game, because the CPU spent so many T-states changing attributes that little was left for game logic.

![Normal 8x8 attributes vs multicolour 8x2 beam-racing — the right panel shows how rewriting attributes between scanlines multiplies colour resolution](../../build/screenshots/proto_ch08_multicolor.png)

That changed in the 2010s, when coders started packaging multicolor as reusable game engines. The section "A Short History of Multicolor in Games" below gives the dates and the engines; most of this chapter then looks at the techniques those engines share and at one particularly well documented example, the renderers DenisGrachev wrote for his games Old Tower and GLUF.

---

## The ULA's Perspective

To understand multicolor, you need to see the screen from the ULA's point of view.

The ULA draws 192 visible scanlines per frame, top to bottom. Each scanline takes 224 T-states (on Pentagon). For each scanline, the ULA reads 32 pixel bytes and 32 attribute bytes from memory. The pixel bytes determine which dots are ink and which are paper. The attribute bytes determine which colours "ink" and "paper" actually are.

Within a character row (8 pixel lines), the ULA reads the same 32 attribute bytes for every scanline. It does not cache them --- it reads them fresh each time. This means you have a window of opportunity between one scanline's attribute read and the next to change the attribute data.

The "traditional" multicolor approach exploits this directly. After a HALT (which synchronises the CPU with the frame interrupt), you count T-states to know exactly when the ULA will read each attribute row. Then, in the gap between reads, you overwrite the attribute bytes with new values. When the ULA reads them for the next scanline, it sees the new colours.

The limitation is brutal: counting T-states precisely, changing 32 bytes between scanlines, then waiting for the next opportunity. The CPU spends almost all its time on this bookkeeping. In a typical traditional multicolor engine, you can change attributes every 2 or 4 scanlines, giving 8x2 or 8x4 colour resolution. But the cycle budget consumed by the attribute-changing code itself leaves almost nothing for game logic, sprite rendering, or sound.

This is why, for its first quarter-century, multicolor mostly stayed in demos and in small parts of game screens. Demos can afford to spend 100% of the CPU on visual effects. Games cannot.

---

## A Short History of Multicolor in Games

Release dates, authors and multicolor dimensions below are taken from the Spectrum Computing catalogue entries (links under Sources); the technical remarks come from the engines' published source code and documentation. "18x18" means 18 character columns by 18 character rows of multicolor area.

| Year | Title | Author | Multicolor | Notes |
|------|-------|--------|-----------|-------|
| 1984--1990s | Pi-In'Ere (1984), Uridium (1986), Action Force II (1988), and others | various | effects | Commercial games with multicolor areas or effects; 43 catalogued titles before 2000 |
| 2011 (Oct) | Buzzsaw+ (Foxton Locks Mix) | Jason J. Railton | in-game | A modern game built around a "multi-colour rainbow generator" (its read-me) |
| 2011 | ZXodus Engine | Andrew S. Owen | 8x1, 18x18 | The earliest game engine in the catalogue's multicolour group; used by Bozxle (Polomint, 2011) |
| 2012 | BIFROST* ENGINE | Einar Saukas (catalogue also credits Dave Hughes) | 8x1, 18x18 | Inspired by and compatible with ZXodus; animated tiles, more CPU left for the game; four catalogued games |
| 2013 | NIRVANA ENGINE | Einar Saukas | 8x2, 30x22 | Nearly full-screen 8x2; ten catalogued programs, the first four from 2014 |
| 2015 | NIRVANA+ ENGINE | Einar Saukas | 8x2, 32x23 | Full width; 14 catalogued programs as of December 2026, among them Snake Escape (2016) |
| 2016 | BIFROST*2 ENGINE | Einar Saukas | 8x1, 20x22 | |
| 2018 (Nov) | Old Tower | DenisGrachev (RetroSouls) | own routine | Multicolor zone 12 characters wide (his 2019 article) |
| 2019 (Jan) | GLUF | DenisGrachev (RetroSouls) | own routine, 8x2 | 24x16-character game area, 128K |
| 2022 (Dec) | Ringo-8 | DenisGrachev | 64x48 "pixels" | Engine with a colour per 4x4 block; used by the game Ringo (2022) |

The first four NIRVANA games, all from 2014, were DreamWalker: Alter Ego 2 and MultiDude by DenisGrachev's group RetroSouls, and El Stompo and Sun Bucket by Dave Hughes (Stonechat Productions). RetroSouls used NIRVANA again for Yazzie (December 2019). For Old Tower and GLUF, DenisGrachev wrote a dedicated multicolor routine for each game rather than an engine; the one engine he has released is Ringo-8.

So multicolor was practical for games well before 2019: by the end of 2018 there were three engine families (ZXodus, BIFROST*, NIRVANA) and more than a dozen released games built on them.

### The View from 2012

The moment the engines arrived is recorded first-hand. In July 2012 Einar Saukas, who had just released BIFROST*, explained multicolor to the readers of the Brazilian magazine *Jogos 80* ("Multicolor no ZX Spectrum", issue 9, pp. 16--19). The article is in Portuguese; what follows is our summary, made with the author's permission.

**The problem, and the machine that did not have it.** Every game designer on the Spectrum had to plan around the one-attribute-per-cell rule, and some turned the compromise into an option: Three Weeks in Paradise lets the player choose whether the character's colours or the scenery's win when they collide. The article sets this against the Timex Sinclair TS2068, whose "Extended Color" video mode doubled the display memory and gave every 8x1 group of pixels its own attribute. That is the hardware answer to attribute clash, and it sold too poorly in the United States for much software to be written for it. Multicolor, in this telling, is the attempt to get Extended Color out of a machine that does not have it.

**The trick.** The beam draws one line at a time, so a character cell takes eight passes, and on each pass the ULA consults the same attribute byte. The ULA cannot be changed. But "entre uma passagem e outra do feixe de elétrons, basta trocar o valor dos atributos para que cada linha de pixels tenha cores diferentes" --- between one pass of the beam and the next, it is enough to change the attribute values for each pixel line to have different colours. The article credits the first use to Jonathan "Joffa" Smith in Hyper Sports (1985) and its spread to Dominic Robinson's Uridium a year later. (The catalogue group we cite above lists one title from 1984; either way the effect dates from the mid-1980s.) In the 1980s it was called "rainbow graphics", the name the catalogue group still carries.

**Why it stayed in title screens.** The article's list of difficulties is the best short statement of the problem we know:

- the code must replace each attribute at an exact instant, in perfect synchronisation with the beam;
- memory contention delays the CPU, and differently on each Spectrum model;
- the same machine can behave differently once it has warmed up, its interrupt timing drifting after a few minutes of use;
- the beam is so fast that only part of the screen can be treated this way;
- and even then the processor is so busy changing colours every frame that little time remains for the game.

So until 2012 only two games used multicolor in the game itself, both released in the first week of October 2011: Buzzsaw+, which took Jason "joefish" Railton two years, and Bozxle, which took one week.

**What an engine changes.** The week is the point. Bozxle was written on top of the ZXodus Engine, released by Andrew Owen the month before. The engine takes over a region of the screen and performs the colour changes on every frame; the programmer draws 16x16 tiles in any editor that understands the Timex Extended Color format (the article names ZX Paintbrush) and then places a tile with a single POKE of a tile number into a numbered position. The price, as the article gives it: programs run about six times slower than normal, only static images are supported and one can take more than half a second to appear, only the 48K model is supported, and the synchronisation is imperfect, which is why Bozxle's multicolor area trembles at its edges.

BIFROST* (March 2012) is described as the successor, made with the approval of ZXodus's author. Its claims are the same list turned around: programs "only" 3.5 times slower, animated tiles as well as static ones, static tiles updated in half the time, every official Spectrum model supported through a new synchronisation mechanism, and interfaces for interpreted BASIC, the ZX BASIC compiler, assembly and C. The name is the rainbow bridge of Norse mythology --- a layer between the video timing and the game.

Two things in this account are worth carrying into the rest of the chapter. First, the measure that matters to a game is not the multicolor resolution but **how much slower everything else runs**: six times, then 3.5 times; the NIRVANA engines and the code-as-buffer technique below are further steps along the same axis. Second, the hard part was never the idea, which fits in one sentence, but synchronisation that holds on every model and every frame. That is what an engine packages.

> **Credit:** This history was corrected in v31 following a note from Einar Saukas, author of the BIFROST* and NIRVANA engines. Earlier versions of this chapter dated multicolor to the early 2000s and presented DenisGrachev's 2019 article as the origin of the code-and-data technique below. Dates and dimensions are taken from the catalogue entries listed under Sources.

---

## Data Inside the Code: LD/PUSH

In January 2019, DenisGrachev published an article on Hype titled "Multicolor Will Be Conquered" (Mul'tikolor budet pobezhdon), about the renderers of his games Old Tower (released November 2018) and GLUF (released January 2019). He does not present the output method as new: he calls it the fastest way to output a buffer, "colloquially known as ldpush", and the article starts from his own 2016 review of the multicolor engines that already existed. It is still one of the clearest descriptions of how a game uses the method, so we will follow it here.

The idea is one of those that seems inevitable in hindsight: the code that outputs the data *is* the buffer.

A straightforward renderer separates code and data. You have a buffer of bytes somewhere in memory, and rendering code that copies them to the screen at the right moment. The LD/PUSH method fuses the two. The "buffer" is a sequence of Z80 instructions --- `LD DE,nn` followed by `PUSH DE` --- and executing those instructions writes the data directly to screen memory via the stack pointer.

The multicolor engines were doing this years before 2019. The published source of the ZXodus Engine (2011) builds its attribute rewrites from unrolled `LD rr,nn` / `PUSH rr` blocks, one per pixel row, and its tile routine writes the tile colours straight into the immediate operands; BIFROST* (2012) and NIRVANA (2013) use the same structure for their 8x1 and 8x2 attribute output. DenisGrachev's GLUF applies the method to the *pixel* data of the playfield as well.

Here is how it works.

### LD DE,nn / PUSH DE

The instruction `LD DE,nn` loads a 16-bit immediate value into register pair DE. It takes 10 T-states and is 3 bytes long: the opcode byte `$11`, followed by two data bytes (the value to load, low byte first). The instruction `PUSH DE` decrements SP by 1, writes the high byte of DE, decrements SP by 1 again, then writes the low byte. The result: SP ends up 2 lower, with the high byte at the higher address and the low byte at the lower address. It takes 11 T-states.

Together, `LD DE,nn : PUSH DE` costs 21 T-states, is 4 bytes long, and writes 2 bytes of data to the screen. The "data" is the immediate operand of the LD instruction. To change what gets drawn, you do not rewrite a display buffer --- you patch the operand bytes inside the LD instructions themselves.

```z80 id:ch08_ld_de_nn_push_de
; One LDPUSH pair: writes 2 bytes to screen memory
    ld   de,$AA55       ; 10 T  load pixel data
    push de             ; 11 T  write to (SP), SP = SP - 2
                        ; ---
                        ; 21 T total, 2 bytes output
```

A scanline of pixel data is 32 bytes wide. But you cannot fill all 32 bytes with PUSH alone, because PUSH writes downward (SP decrements) and you need the data to appear left-to-right on screen. The Spectrum's screen memory layout handles this: within a single scanline, consecutive bytes are at ascending addresses. PUSH writes to descending addresses. So the data comes out backwards --- the last byte pushed appears at the lowest address, which is the leftmost byte on screen.

This means you build your LDPUSH sequence in reverse display order. The first `LD DE,nn : PUSH DE` in the code writes the rightmost two bytes of the scanline. The last writes the leftmost two bytes. When executed, the pushes fill the scanline right-to-left.

### How much fits in a scanline?

GLUF does not fill all 32 bytes. Its game area is 24 characters wide, padded with a border on each side. That is 24 bytes per scanline in the game area. (Old Tower, the earlier game, has a multicolor zone only 12 characters wide.)

At 4 bytes of code per 2 bytes of output, you need 48 bytes of code to fill 24 bytes of screen, plus the `LD SP,nn` that points the stack at the scanline. DenisGrachev's article gives 51 bytes of code per screen line.

The beauty of this approach: there is no separate rendering pass. The instructions that populate the screen ARE the executable code. When you need to update a tile or sprite, you patch the immediate operands of the LD instructions. When the display code runs, it outputs the patched data. Code is data. Data is code.

### The stack pointer as a cursor

During execution, SP is pointed at the right edge of the current scanline in screen memory. Each PUSH writes 2 bytes and decrements SP by 2, moving the "write cursor" leftward across the scanline. At the end of one scanline's output, SP points to the left edge. The code then adjusts SP to the right edge of the next scanline and repeats.

The fundamental constraint: interrupts must be disabled while SP is hijacked. If an interrupt fired, the CPU would push the return address into screen memory, corrupting the display. This means the multicolor rendering code runs with `DI` and re-enables interrupts with `EI` only after SP is restored to the real stack. The entire rendering pass --- all 192 visible scanlines --- happens in one uninterruptible block.

> **Multicolor and contention (48K/128K Spectrum).** The LDPUSH technique writes directly to screen memory via SP, so every PUSH hits contended addresses ($4000--$5AFF). On a standard 48K or 128K Spectrum, the ULA inserts wait states during the active display period, adding ~1 T per PUSH. More critically, cycle-exact beam racing --- aligning attribute changes to specific scanlines --- has to account for contention delays, which shift the timing depending on the ULA's pixel clock phase, and for the different frame lengths of the 48K, 128K and Pentagon. It can be done: NIRVANA targets the 48K and 128K, and its start-up code reads a ROM byte to tell the two apart and patches its delay loop accordingly; NIRVANA+ ships a separate Pentagon build. The cycle counts in this chapter assume Pentagon timing; verify on each model you target. See Chapter 15.2 for the contention model.

---

## GLUF: Multicolor in a Real Game

Old Tower (2018) and GLUF (2019) are two separate, complete games by DenisGrachev, each with its own multicolor routine; GLUF's renderer grew out of Old Tower's, switching to 8x2 attributes to make the multicolor area wider. Neither is an engine or framework released for others to use. Here are GLUF's numbers, from his article:

| Parameter | Value |
|-----------|-------|
| Multicolor resolution | 8x2 (attributes change every 2 pixel rows) |
| Game area | 24x16 characters (192x128 pixels) |
| Buffering | Double-buffered (two sets of display code) |
| Sprite size | 16x16 pixels |
| Tile size | 16x16 pixels |
| Sound | 25 Hz (every other frame) |
| Frame budget | ~70,000 T; a full-height multicolor area takes ~43,000, leaving ~27,000 |

The 8x2 resolution means the engine changes attributes four times per character row instead of once. Each character row is 8 scanlines tall; changing attributes every 2 scanlines gives four distinct colour bands within a single character cell. A character that would normally be limited to ink-on-paper suddenly has up to eight colours (two per band, four bands). In practice, the effect is striking --- sprites and tiles display far more colour detail than the Spectrum's architecture was designed to allow.

### Double buffering

GLUF maintains two complete sets of LDPUSH display code. While one set executes (drawing the current frame), the other is being patched with new tile and sprite data for the next frame. This eliminates the flicker that would result from modifying display code while it is executing.

The cost is memory. Each set of display code covers the 24x16 character game area at 51 bytes per scanline times 128 scanlines: roughly 6,500 bytes per buffer. Two buffers consume about 13,000 bytes. On a 128K Spectrum with banked memory, this is manageable but significant --- it means careful memory planning for the rest of the game's assets.

### The two-frame architecture

Here is where the engineering gets brutal. Of the ~27,000 T-states the multicolor leaves free, GLUF has to fit pixel scrolling, redrawing changed tiles, the hero and all game logic --- which does not fit. So GLUF does not render a complete frame every 1/50th of a second; it splits the work over two frames. In outline:

**Frame 1:** Change attributes for the multicolor effect, then render as many tiles as possible into the display code buffer. The attribute changes are the time-critical part --- they must happen at precisely the right moment relative to the raster beam.

**Frame 2:** Finish rendering any remaining tiles, then overlay sprites onto the display code buffer.

The split is necessary because the workload simply does not fit in one frame. Rendering tiles into the LDPUSH buffer means patching operand bytes inside the display code --- for each tile pixel, you calculate which LD instruction it affects and write the new value into the right byte offset. This is not a simple block copy. The interleaved structure of the display code (opcode-data-data-opcode-data-data...) means tile rendering involves scattered writes, not sequential ones.

The multicolor display alone takes about 43,000 of the roughly 70,000 T-states in a frame (DenisGrachev's figures). Spreading everything else over two frames doubles the time available for it.

Sound runs at 25 Hz instead of 50 Hz. Every other frame, the engine skips the sound update entirely to reclaim those T-states for rendering. The player does not notice the halved update rate for simple sound effects. For music, the 25 Hz rate means each note lasts twice as many frames, which requires the music engine to be written specifically for this constraint.

### What the player sees

The player does not see any of this. They see a side-scrolling game with more colour than a Spectrum should have. Sprites move over scenery without the usual attribute clash. Tiles display shading, texture, and multi-coloured detail that would be impossible with standard 8x8 attributes. The game feels like it belongs on a more capable platform.

The engines of the 2010s had already shown that multicolor games were possible; GLUF shows what a routine written for one game can buy when every trade-off is made for that game. The engineering is extreme --- double buffers, two-frame rendering, 25 Hz sound --- but the result is a playable game with visuals that genuinely break the Spectrum's perceived limits.

![Multicolour effect — 8x2 attribute resolution gives each character cell up to eight colours instead of two](../../build/screenshots/ch08_multicolor.png)

---

## Ringo: A Different Kind of Multicolor

In December 2022, DenisGrachev published a second article on Hype: "Ringo Render 64x48." The renderer was released the same month as the engine Ringo-8 and used in his game Ringo. Where GLUF extended the attribute grid to 8x2, Ringo threw it away entirely and built something closer to a chunky-pixel framebuffer with per-pixel colour.

The approach is conceptually simple and technically devious.

### The 11110000b pattern

Fill every pixel byte in screen memory with the value `$F0` --- binary `11110000`. The left four pixels of each byte are set (ink colour), and the right four are clear (paper colour). Now, if you change the attribute for that cell, the left half displays the ink colour and the right half displays the paper colour. A single 8-pixel-wide cell displays two distinct colours, side by side.

With standard 8x8 attributes, this gives you a 64x24 grid of independently coloured "pixels," each 4 real pixels wide and 8 real pixels tall. Not bad, but not revolutionary.

### Two-screen switching

The trick that makes Ringo work: the ZX Spectrum 128K has two screen buffers. Screen 0 lives at `$4000`, Screen 1 at `$C000` (in bank 7). A single `OUT` to port `$7FFD` switches which screen the ULA displays.

Ringo prepares both screens with the `11110000b` pattern but with *different* attributes on each screen. It then switches between the two screens every 4 scanlines. The effect: within each 8-pixel-tall character row, the top 4 scanlines show Screen 0's attributes, and the bottom 4 show Screen 1's. Each half can specify independent ink and paper colours.

Combined with the `11110000b` pixel pattern, this gives:

- 2 colour columns per character cell (left 4 pixels = ink, right 4 = paper)
- 2 colour rows per character cell (top 4 scanlines from Screen 0, bottom 4 from Screen 1)
- Total: 4 independently coloured sub-cells per 8x8 character cell

Over the full screen: 64 columns x 48 rows = **3,072 independently coloured pixels**, each 4x4 real pixels in size. The effective resolution is 64x48 with full per-pixel colour from the Spectrum's 15-colour palette.

![Dual-screen multicolour on the 128K Spectrum — Ringo's two-screen switching produces a 64x48 grid with independent per-pixel colour](../../build/screenshots/ch08_multicolor_dualscreen.png)

This is a fundamentally different approach from GLUF's 8x2 multicolor. GLUF changes attributes in sync with the beam, requiring precise timing and consuming massive cycle budgets. Ringo uses dual-screen hardware switching, which requires only a single `OUT` instruction every 4 scanlines. The CPU overhead for the screen switching itself is minimal.

### Where the T-states go

The cheap screen switching means more T-states are available for game logic. But rendering into two screens simultaneously is not free. Every tile and sprite update must be written to both Screen 0 and Screen 1, because the player sees a composite of both.

Ringo's sprites are 12x10 "pixels" in the 64x48 grid, which means 12 attribute bytes wide and 10 attribute rows tall (split across the two screens). Each sprite occupies 120 bytes of data. Sprite rendering uses fixed-cycle macros --- sequences of instructions with known, constant execution time, critical for maintaining synchronisation with the screen switching.

Tile rendering is more involved. DenisGrachev pre-generates tile rendering code in memory pages, using `pop af : or (hl)` patterns:

```z80 id:ch08_where_the_t_states_go
; Tile rendering fragment (conceptual)
    pop  af             ; 10 T  load tile data from stack-based source
    or   (hl)           ;  7 T  combine with existing screen data
    ld   (hl),a         ;  7 T  write back
    inc  l              ;  4 T  next attribute column
                        ; ---
                        ; 28 T per attribute byte
```

The `pop af` is a stack trick: the tile data is arranged as a stack-format table in memory. SP points to the tile data, and POP reads two bytes at a time. The `or (hl)` combines the tile colour with whatever is already on screen, allowing transparent tiles and layered backgrounds.

### Horizontal scrolling

Ringo implements horizontal scrolling with half-character displacement. Since each "pixel" in the 64x48 grid is 4 real pixels wide, scrolling by one "pixel" means shifting the `11110000b` pattern by 4 bits. But the pattern is fixed --- you cannot easily shift it without corrupting the colour trick.

Instead, DenisGrachev scrolls by moving the attribute data. A one-pixel scroll shifts all attributes one column to the left or right and draws the new column at the edge. Because the attributes are the only thing that changes (the pixel pattern stays fixed at `$F0`), the scroll is just a block copy of attribute bytes. For the 64x48 grid, this is 48 bytes per column shift (one byte per row), far cheaper than pixel-level scrolling.

For sub-"pixel" scrolling --- smooth movement within a 4-pixel-wide column --- DenisGrachev alternates between `$F0` and `$E0` (or similar shifted patterns) in the pixel data. This requires more bookkeeping but achieves half-character displacement, giving the illusion of 128-column horizontal resolution.

---

## Traditional Multicolor: The Interrupt-Driven Approach

Before we move to the practical, it is worth understanding the "classic" approach that the engines improved on. Traditional multicolor is conceptually the simplest: change attributes at precisely the right moment, and the ULA will display different colours on different scanlines.

The technique works like this:

1. Execute `HALT` to synchronise with the frame interrupt. After HALT, the CPU is at a known T-state position relative to the start of the display.

2. Count T-states from the HALT. The ULA reads each row of 32 attributes at a known point in each scanline. By padding with `NOP`s or other known-length instructions, you can position your code at exactly the right moment.

3. At the precise T-state when the ULA has finished reading attributes for the current scanline (but before it reads them for the next), overwrite the 32 attribute bytes with new values.

4. Wait for the ULA to read the new values, then overwrite again for the next change.

The timing is brutal. Each scanline takes 224 T-states on Pentagon. The ULA reads 32 attribute bytes early in each scanline, and the CPU must change all 32 bytes in the gap before the next read. With `LD (HL),A : INC L` at 11 T-states per byte, writing 32 bytes takes 352 T-states --- more than one entire scanline. You cannot change every scanline. At best, you can change every other scanline (8x2 resolution) if you use the fastest possible output method (PUSH-based), and even then the timing margins are razor-thin.

<!-- figure: ch08_multicolor_beam_racing -->
```mermaid id:ch08_traditional_multicolor_the
sequenceDiagram
    participant CPU
    participant ULA as ULA (electron beam)
    participant ATTR as Attribute RAM ($5800)

    Note over ULA: Scanline N begins (224T)
    ULA->>ATTR: Read 32 attribute bytes for row
    Note over ULA: Display scanline N using attrs

    rect rgb(200, 230, 255)
        Note over CPU: ← Window: CPU rewrites attributes
        CPU->>ATTR: Write 32 new attribute bytes
        Note over CPU: (must complete before next read!)
    end

    Note over ULA: Scanline N+2 begins
    ULA->>ATTR: Read 32 attribute bytes (sees NEW values)
    Note over ULA: Display scanline N+2 with new colours

    rect rgb(200, 230, 255)
        Note over CPU: ← Window: CPU rewrites again
        CPU->>ATTR: Write 32 more attribute bytes
    end

    Note over ULA: Scanline N+4 begins
    ULA->>ATTR: Read attrs (sees NEWEST values)
    Note over ULA: Display with third colour band
```

> **The race:** At 224 T-states per scanline, writing 32 bytes via `LD (HL),A : INC L` costs 352T — more than one scanline. This is why engines narrow the multicolor area (18, 20 or 30 columns) or drop to 8×2, and why they write attributes with LD/PUSH, where the data costs no separate fetch.

The practical result: multicolor consumes most of the CPU on attribute management. In a demo, where the multicolor *is* the effect, this is acceptable. In a game, every T-state spent on it is missing from game logic, collision detection, or sound.

The engines attack the cost from several sides. Writing attributes with LD/PUSH puts the colours in the instructions, so there is no separate load from a buffer. Keeping the code unrolled and positioned by construction removes the counting loops. Narrowing the multicolor area and choosing 8x2 over 8x1 cuts the number of bytes rewritten per frame. And the work that is not tied to the beam --- drawing tiles, which here means patching operands --- is done while the beam is in the border. Even so, NIRVANA's documentation puts the CPU left to the game at about 14,300 T-states per frame with all 22 multicolor rows: the game runs 4.8 times slower than it would without multicolor.

---

## Sidebar: Black Crow #05 --- Early Multicolor

The technique of changing attributes between scanlines was explained in 2001 in Black Crow #05, a Russian ZX Spectrum scene magazine distributed on TRD disk images. The article presented the basic algorithm --- synchronise with the raster, count T-states, change attributes --- along with working example code.

Black Crow did not introduce the effect --- commercial games had used it since the mid-1980s --- but it is a good marker of how the knowledge travelled. By 2001, the ZX Spectrum demoscene had evolved well past the platform's commercial lifespan, and coders were systematically cataloguing tricks that pushed the hardware beyond its design specifications. Multicolor was one of many techniques shared through the scene magazine ecosystem: Spectrum Expert, ZX Format, Born Dead, Black Crow, and later the online platform Hype.

A decade later the step from documented trick to reusable tool was taken by the engines in the history table above.

---

## The Spectrum's Palette and Multicolor

A brief note on colour mechanics, because multicolor's visual impact depends entirely on the palette.

The ZX Spectrum has 15 colours: 8 base colours (black, blue, red, magenta, green, cyan, yellow, white) and 7 BRIGHT variants (bright black is the same as black, so only 7 additional). Each attribute byte specifies an ink colour (3 bits), a paper colour (3 bits), a BRIGHT flag (1 bit, applies to both ink and paper simultaneously), and a FLASH flag (1 bit).

With 8x2 multicolor, each character cell gets four attribute rows instead of one. Each row specifies independent ink and paper colours. That is up to eight colours per cell (two per row, four rows) --- though in practice, the BRIGHT constraint (it applies to both ink and paper) limits the effective combinations.

With Ringo's 64x48 approach, each sub-cell is fully independent. The 15-colour palette is available at every one of the 3,072 positions. The result is closer to what 8-bit home computers with more capable hardware --- the MSX2, the Amstrad CPC --- could achieve natively. On the Spectrum, it is achieved entirely in software, by exploiting the timing relationship between the CPU and the ULA.

---

## Practical: A Multicolor Game Screen

Let us build a simplified multicolor renderer. The goal: a 24-character-wide game area with 8x2 colour resolution and one moving sprite on top. This will not match GLUF's full feature set, but it will demonstrate the core LDPUSH technique and the two-frame rendering approach.

### Step 1: The display code buffer

First, we need a block of memory filled with LDPUSH instruction pairs. For each scanline in the 24-character game area, we need 12 pairs of `LD DE,nn : PUSH DE` (each pair outputs 2 bytes, 12 pairs output 24 bytes = the full game area width).

```z80 id:ch08_step_1_the_display_code
; Structure of one scanline's display code (conceptual)
; SP is pre-set to the right edge of this scanline in screen memory

    ld   de,$0000       ; 10 T  rightmost 2 bytes (will be patched)
    push de             ; 11 T
    ld   de,$0000       ; 10 T  next 2 bytes leftward
    push de             ; 11 T
    ld   de,$0000       ; 10 T
    push de             ; 11 T
    ; ... 12 pairs total ...
    ld   de,$0000       ; 10 T  leftmost 2 bytes
    push de             ; 11 T
    ; --- 252 T per scanline (12 x 21) ---

    ; Then: adjust SP for the next scanline
    ; Then: change attributes (every 2nd scanline)
```

The total display code for 128 scanlines (16 character rows x 8 scanlines each) at approximately 51 bytes per scanline is about 6,500 bytes.

### Step 2: Attribute changes within the display code

Every two scanlines, the display code must include attribute writes. Between the LDPUSH sequences for scanlines N and N+2, insert code that overwrites the 32 attribute bytes for the current character row:

```z80 id:ch08_step_2_attribute_changes
; After outputting scanline N...
; Attribute change for the next 2-scanline band

    ld   sp,attr_row_end       ; point SP at end of attribute row
    ld   de,attr_data_0        ; 10 T  rightmost 2 attribute bytes
    push de                    ; 11 T
    ld   de,attr_data_1        ; 10 T
    push de                    ; 11 T
    ; ... 16 pairs for 32 attribute bytes ...

    ld   sp,next_scanline_end  ; point SP at next scanline's right edge
    ; Continue with pixel LDPUSH pairs for scanlines N+2, N+3
```

The attribute changes are embedded directly in the display code stream. They execute at exactly the right moment because they are *positioned* at exactly the right point in the instruction sequence. No T-state counting required. No NOP padding. The structure of the code guarantees the timing.

### Step 3: Tile rendering via operand patching

To draw a tile into the game area, you must patch the operand bytes of the LD instructions in the display code buffer. A 16x16 pixel tile covers 2 bytes wide and 16 scanlines tall. In the display code, those 2 bytes are the operand of a specific LD DE instruction. To update the tile:

```z80 id:ch08_step_3_tile_rendering_via
; Patch one scanline of a 16x16 tile into the display buffer
; IX points to the LD DE instruction for this position in the buffer
; HL points to the tile's pixel data for this scanline

    ld   a,(hl)             ;  7 T  read tile byte 0
    ld   (ix+1),a           ; 19 T  patch into LD DE operand (low byte)
    inc  hl                 ;  6 T
    ld   a,(hl)             ;  7 T  read tile byte 1
    ld   (ix+2),a           ; 19 T  patch into LD DE operand (high byte)
    inc  hl                 ;  6 T
    ; advance IX to the next scanline's LD DE instruction
    ; (stride depends on display code structure)
```

At 19 T-states per IX-indexed write, this is not cheap. For a full 16x16 tile (16 scanlines x 2 bytes x 2 patches per byte): roughly 1,200 T-states per tile. In a 24x16 character game area with 2-character-wide tiles, there are up to 192 tiles. Even with partial updates (only redrawing tiles that changed), tile rendering dominates the budget.

This is why GLUF splits rendering across two frames. Frame 1 handles the time-critical attribute changes and renders as many tiles as possible. Frame 2 finishes tiles and composites sprites on top.

### Step 4: Sprite overlay

Sprites are rendered on top of tiles using the same operand-patching technique, but with an additional step: save the original operand bytes before overwriting them, so the sprite can be erased on the next frame by restoring the saved data.

```z80 id:ch08_step_4_sprite_overlay
; Sprite rendering: save background, patch sprite data
    ld   a,(ix+1)           ; read current (background) byte
    ld   (save_buffer),a    ; save for later restoration
    ld   a,(sprite_data)    ; load sprite pixel
    ld   (ix+1),a           ; patch into display code
```

The save/restore mechanism is the multicolor equivalent of dirty-rectangle sprite rendering. You save what was there, draw the sprite, display it, then restore the saved bytes to erase the sprite before drawing it in its new position.

### Step 5: The main loop

```z80 id:ch08_step_5_the_main_loop
main_loop:
    halt                    ; synchronise with frame

    ; --- Frame 1: attributes + tiles ---
    di
    ld   (restore_sp+1),sp  ; save real SP
    call execute_display     ; run the LDPUSH display code
restore_sp:
    ld   sp,$0000           ; restore SP
    ei

    call update_tiles        ; patch changed tiles into buffer B
    call read_input          ; handle player input
    call update_game_logic   ; move entities, check collisions

    halt                    ; synchronise with next frame

    ; --- Frame 2: remaining tiles + sprites ---
    di
    ld   (restore_sp2+1),sp
    call execute_display     ; display the current frame
restore_sp2:
    ld   sp,$0000
    ei

    call finish_tiles        ; patch any remaining tiles
    call erase_old_sprite    ; restore saved bytes
    call render_sprite       ; patch sprite into new position
    call update_sound        ; sound at 25 Hz (every other frame pair)

    jr   main_loop
```

This skeleton captures the essential rhythm: two frames per logical game frame, display code executing with interrupts disabled, tile and sprite rendering happening between display passes. The interleaving of rendering and game logic within the two-frame structure is the engineering heart of a multicolor game engine.

---

## Hiding the Grid Instead of Breaking It

Everything so far in this chapter spends CPU time to beat the 8x8 attribute cell. There is an opposite answer that spends none: keep one colour per cell, and draw the picture so that nobody can see where the cells are.

*kkolor* (Triebkraft & 4th Dimension, first place at Chaos Constructions 2005; code by psndcj, 2D/3D and design by prof4d, diver and G.D., music by C-jeff and fatalsnipe) is the cleanest example we know. Its screens are large flat-coloured polygons with heavy black outlines, rotating in what looks like real-time 3D, with no attribute clash anywhere. We ran it in an emulator model of a Pentagon 128 (71,680 T-states per frame) and took its display apart by watching what it writes where. What follows is our description of the method; the numbers are marked as measured in that model or as geometry, and none of it was checked on real hardware.

### Two layers

The picture is two independent layers.

- **Colour is paper, one value per 8x8 cell.** Ink is black everywhere. A face of the object is simply a region of cells set to that face's paper colour. The coloured area is 30x22 cells and a scene shows up to 15 distinct attribute values.
- **Black is bitmap.** Every edge between two faces is drawn as a thick black stroke, about 14 pixels wide, with a filled disc of about 16 pixels at each vertex so that the joints are round.

The rule that makes it work: **two colours never meet inside a cell; there is always black between them.** The stroke is not decoration. It is exactly as wide as the mistake the colour layer makes.

How wide is that? A cell can only have one paper colour, so a cell cut by an edge is coloured wholly as one side or the other. The worst-placed wrongly coloured pixel sits in the far corner of such a cell, and the far corner is at most half a cell diagonal from the true edge: 4 x sqrt(2), about 5.7 pixels (geometry, not a measurement). A black stroke that extends 6 pixels to either side of the edge --- 12 pixels wide --- covers every such pixel. *kkolor* uses about 14 and has a margin. Thinner than 12 and the staircase of cell boundaries starts to show at the edges of the stroke; that is the whole constraint.

The cost in style is obvious: a quarter to nearly half of the screen is black (28--42 % in the scenes we measured). The demo turns that into its look.

### The 3D is a loop of prepared pictures

The objects are not transformed at run time. Each scene is a loop of 28--32 prepared pictures, and a picture is stored as very little:

- the vertices, already in screen coordinates (15--80 bytes per picture in the scenes we looked at);
- the cell colours as runs --- colour and run length --- over the 30x22 cell grid (52--111 bytes per picture).

So a whole rotating solid costs a few kilobytes, and the run-time work is purely *output*: clear, stroke, colour. This is the precalculation philosophy of Chapter 9 applied to vector graphics, and it is why the demo can afford 14-pixel strokes at all.

### What a picture costs

Measured per picture, in T-states (m):

| Stage | Simple scene (6 edges) | Busy scene (20 edges) |
|---|---|---|
| Clear the bitmap by PUSH | 36,350 | 36,350 |
| Prepare the edges | 51,000 | 130,000 |
| Fill the stroke spans | 40,000 | 127,000 |
| Vertex discs | 15,000 | 56,000 |
| Colour runs into attributes | 21,000 | 21,000 |
| **Total** | **about 171,000** | **about 376,000** |

Music takes about 4,700 T per frame on top of that, and 20--31 % of the time is idle. The demo draws into the hidden screen and flips every 4 to 8 frames, which gives between 5.6 and 12.5 pictures a second. The strokes are the expensive part --- 64--84 T-states per bitmap byte written, the costliest output routine in the catalogue of Appendix R --- and the colour, the part that carries the picture, is nearly free.

### Palette rules

Reading the scenes for what they have in common:

- Black is the outline and the separator, never a face colour.
- Colour lives only in paper. Ink stays black, so a cell never shows two colours.
- Light and shadow are the BRIGHT and normal versions of the same hue.
- One hue family per scene, plus at most one accent colour.
- No gradients and no dithering inside a face.

These are observations about one demo, not laws; but each of them removes a way for the cell grid to become visible, and together they are a usable recipe for flat-shaded graphics on this machine.

### When to use it

Colour-by-cell with covering strokes is the right tool when you want large moving colour areas at several pictures a second and have no frame time for multicolor: it needs no cycle-exact code, works on every model, and leaves the attribute file as an ordinary frame buffer. It is the wrong tool for fine detail --- nothing thinner than the stroke can carry a colour boundary --- and for anything that must run at 50 Hz with exact geometry. Our own renderer in this style, measured in the same model, is discussed in Appendix R (R.12--R.13), including two estimates we got wrong.

---

## Who Did What

Multicolor itself is a 1980s effect. Turning it into something a game could be built on took a series of engines: ZXodus (Andrew S. Owen, 2011) showed an 18-column 8x1 playfield with tiles as a reusable package; BIFROST* (Einar Saukas, 2012) kept the format and left more of the CPU to the game; NIRVANA (2013) and NIRVANA+ (2015) widened the area to 30 and then 32 columns by switching to 8x2; BIFROST*2 (2016) reached 20 columns at 8x1. All of them generate their attribute output as LD/PUSH code with the colours in the operands, and the catalogue lists around thirty programs written with ZXodus, BIFROST* and the two NIRVANA engines.

DenisGrachev's games span both approaches: two of the first NIRVANA games, then dedicated routines for Old Tower and GLUF, then Ringo-8. What GLUF adds is a worked example of fitting multicolor rendering, a scrolling tile playfield, sprites, double buffering, sound and game logic into one game's budget --- the two-frame split, the code-as-data playfield and the 25 Hz sound compromise are decisions made for that game. Ringo went a different way, trading colour resolution (64x48 vs GLUF's 192x128 pixel grid) for a cheaper rendering path via dual-screen switching.

---

## Summary

- **Attribute clash** (two colours per 8x8 cell) is the Spectrum's defining visual constraint. The ULA reads attributes per scanline, not per frame --- if you change them between reads, you get more colours per cell.
- Multicolor appears in Spectrum games from 1984 on; the catalogue lists over a hundred titles with some multicolor effect, about 40% of them from before 2000.
- The **game engines** came in the 2010s: ZXodus (2011, 8x1), BIFROST* (2012, 8x1), NIRVANA (2013, 8x2, 30 columns), NIRVANA+ (2015, 32 columns), BIFROST*2 (2016, 8x1, 20 columns). The first NIRVANA games appeared in 2014.
- The **LD/PUSH method** fuses data with executable code: `LD rr,nn : PUSH rr` sequences write to screen memory when executed, and the immediate operands serve as the buffer. Patching the operands changes what gets drawn. The engines above use it for their attribute output; GLUF also uses it for pixels.
- **GLUF** (DenisGrachev, 2019) has its own 8x2 routine for a 24x16 character game area with double-buffered display code, 16x16 sprites and tiles, and a two-frame architecture that splits the work across 2/50ths of a second. Old Tower (2018) is a separate game with its own, narrower routine.
- **Ringo** uses the `11110000b` pixel pattern with dual-screen switching every 4 scanlines to achieve a 64x48 grid with per-pixel colour --- a fundamentally different trade-off that favours colour independence over spatial resolution. DenisGrachev released it as the Ringo-8 engine.
- **Traditional multicolor** (counted attribute changes after HALT) is conceptually simpler but leaves very little CPU for anything else.
- The distinction between "possible in a demo" and "usable in a game" is an engineering problem, and the engines show it can be solved for a whole genre, not just one game.

---

## Try It Yourself

1. **Build the display buffer.** Write a program that generates a block of `LD DE,nn : PUSH DE` pairs in memory, points SP at screen memory, and executes the block. You should see a pattern on screen corresponding to the immediate values you chose. Change the values and re-execute to see the screen update.

2. **Add attribute changes.** Extend your display buffer to include attribute writes every 2 scanlines. Fill alternate bands with different colours. You should see horizontal colour stripes within a single character row --- proof that the multicolor effect is working.

3. **Patch a tile.** Write a routine that takes a 16x16 pixel tile and patches it into the display buffer at a specified position by modifying the LD operand bytes. Draw several tiles to fill the game area.

4. **Move a sprite.** Implement save/restore background patching: before drawing the sprite, save the operand bytes it will overwrite. After displaying the frame, restore the saved bytes. Move the sprite one character per frame and verify it moves cleanly without leaving trails.

5. **Measure the budget.** Use the border-colour timing harness from Chapter 1 to measure how much of the frame your display code consumes. In DenisGrachev's figures, a full-height multicolor area takes about 43,000 of the roughly 70,000 T-states in a frame; NIRVANA's documentation gives about 14,300 T-states per frame left to the game. See how much room remains for game logic in yours.

---

> **Sources:** DenisGrachev, "Multicolor Will Be Conquered" (Hype, 2019, hype.retroscene.org/blog/dev/768.html); DenisGrachev, "Ringo Render 64x48" (Hype, 2022); Black Crow #05 (ZXArt, 2001). Einar Saukas, "Multicolor no ZX Spectrum", Jogos 80 no. 9 (July 2012), pp. 16--19 (archive.org/details/jogos80), summarised with the author's permission. Spectrum Computing catalogue: "Multicolour (Rainbow Graphics)" group (spectrumcomputing.co.uk/list?group_id=1019, 105 titles on 3 December 2026); entries for Buzzsaw+ (Foxton Locks Mix) (/entry/27057), ZXodus Engine (/entry/26639), Bozxle (/entry/27065), BIFROST* ENGINE (/entry/27405), BIFROST*2 ENGINE (/entry/30003), NIRVANA ENGINE (/entry/30001), NIRVANA+ ENGINE (/entry/30002), Old Tower (/entry/34458), GLUF (/entry/34649), Ringo-8 (/entry/39007), Ringo (/entry/38916), and the NIRVANA games' entries. Engine source code and documentation as published on those entries (ZXodus `zxodus.asm`, BIFROST* `BIFROST_H.asm`, NIRVANA `nirvana.asm` and `NIRVANAENGINE.txt`). Buzzsaw+ read-me.
