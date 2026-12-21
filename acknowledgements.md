# Acknowledgements

This book is better for the people who read it and told us what was wrong or missing. Corrections are credited where they appear in the text; this page collects them.

- **Ped7g** (Peter Helcmanovsky) --- sjasmplus maintainer. Signed multiply gap (Ch.4), fix-unsigned technique and Z80N implementation (Ch.4), self-modifying RLE depacker (Ch.14), Z80N T-state audit, shadow register warnings, extensive code review.
- **Introspec** --- Illusion reverse-engineering (Hype, 2017), compression articles, Eager source discussion. Core narrative source.
- **Einar Saukas** --- author of the BIFROST* and NIRVANA multicolor engines and of the ZX0 and RCS tools. Corrections to the history and attribution of multicolor in Chapter 8; the suggestion to reorder screen data with RCS before compressing it with ZX0 (Ch.14); the corrected and extended compressor figures (Hrum, Hrust 1, ZX0, ZX0 Turbo, Shrinkler), the updated recommendations and the new section order of Chapter 14; permission to draw on his 2012 *Jogos 80* article on multicolor (Ch.8); the faster pixel-to-attribute address routine (Ch.2); and the report that many figures were missing from the PDF editions. The 12-byte RLE decompressor in Chapter 14 and Appendix C, replacing a 13-byte routine printed under a 12-byte caption.
- **Art-top** (Artem Topchiy) --- optimised UP_HL and pixel-to-attribute conversion (Ch.2), CMWC seeding advice (Ch.4).
- **Rombor** --- pixel row bug in the Ch.2 screen layout illustration (first external bug report).
- **Aki** --- relayed SinDiKat Slack feedback: AY chip history corrections (Investronica/8912), PSG terminology.
- **mborik** --- AY playback frequency clarification, constant-T VGM player concept.
- **Sergio Morales** --- pixel_addr RRA/RLA bug in Ch.2 (character row calculation).
- **n1k-o** --- GABBA/Unspoken sync workflow details, demoplan spreadsheet for the Ch.12 illustration.

## Works we learned from

The measurements in Appendix R and in Chapters 8, 9, 10, 12 and 13 come from running other people's productions in an emulator and timing what they do. No code from them is reproduced in the book; the ideas are theirs, and the descriptions (and any mistakes in them) are ours. Credits are given as the scene databases (Demozoo, Pouet) and the productions' own info files give them. Where we do not know who in a group wrote a particular routine, we credit the production and say no more.

- **Triebkraft & 4th Dimension** --- *kkolor* (Chaos Constructions 2005; code psndcj, 2D/3D and design prof4d, diver and G.D., music C-jeff and fatalsnipe): colour by attribute cells under thick black outlines (Ch.8). Also *Sabotage* (2001), *Detroyt* (2003), *WeeD* (2003), *TraumWerk* (2004), *ElectroGodzilla & Pink Socks* (2006), *ugly kid, magic star* (2007) and *aeon* (2008): output routines measured in Appendix R, per-scanline screen switching in Ch.13. For these we do not know the authorship of individual parts.
- **Exploder / Extreme Entertainment** --- *Goa 4k* (Funtop 1998; its source is public in the Open Source ZX archive): one output path, generated tables, pair-addressed chunk output (Ch.13, Appendix R).
- **Introspec / Life On Mars** --- *Eager (to live)* (2015), *Down* (2014), *Andy W. 50%* (2014), *Down with Rules!* (2014), *MGDMA* (with thesuperb, 2013), *Wonderball* (Triebkraft and introspec, 2014), and above all the making-of and info-file texts that say what the code does and what it costs, which is what made checking possible.
- **Thesuper** --- *Break Space* (Chaos Constructions 2016; the info file credits the code to psndcj, sq and introspec): the map-byte-is-opcode rows and threaded tile procedures in Appendix R. We do not know which coder wrote which part.
- **Stardust** --- *Elysium State* (2022) and *devolver* (2021): planar tile catalogues and stream players (Appendix R). Authorship of individual parts not known to us.
- **skrju** --- *asterisk\** (2017) and *PRECALCULATED* (2015): LDI chains with computed entry (Appendix R). Authorship of individual parts not known to us.
- **Hype Allstars** --- *MmcM --- The Blossoming Years* (2015): stack copy (Appendix R).
- **DenisGrachev** --- the "Tiles and RET" article (Hype, 2025) behind RET-chaining in Chapter 3 and the threaded procedures of Appendix R, and the multicolor articles and games of Chapter 8.
