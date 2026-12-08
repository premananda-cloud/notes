# Computer Architecture: LaTeX Study Notes

Course: **DCSE250026 Computer Architecture** (L3 T1 P0, 4 credits), NIELIT Deemed to be University
(B.Sc. Computer Science, 2025 draft syllabus). No labs/practicals.

## 1. Goal

Rebuild the old Computer Architecture PDFs (`CA_Module1..5`) as clean, printable LaTeX notes,
**one module at a time**. The notes:

- follow the **official syllabus topics** for each module;
- fix errors and vague passages found in the old notes;
- fill gaps (fractions, overflow detection, BCD, parity, rounding, ...);
- keep every **diagram as an independent file in `assets/`** so it can be edited and previewed alone.

Reference books (from the syllabus): Mano *Computer System Architecture*; Rajaraman & Radhakrishnan
*An Introduction to Digital Computer Design*; Stallings *Computer Organization and Architecture*.

## 2. Folder layout

```
latex/
  README.md          <- this file
  run.sh             <- compile modules          (./run.sh module1)
  diagrams.sh        <- compile diagrams         (./diagrams.sh)
  package.sh         <- copy finished PDFs to ./modules
  preamble.tex       <- shared style, colours, code style, callout boxes, title page
  module1.tex ...    <- one file per module
  assets/
    colors.tex           <- colour palette (used by preamble AND diagrams)
    diagram-common.tex   <- shared TikZ styles for diagrams
    fig-*.tex            <- one standalone diagram each
    fig-*.pdf            <- generated; included by the modules
  output/            <- generated PDFs and build files (safe to delete)
```

## 3. Building

```bash
chmod +x run.sh diagrams.sh package.sh   # once
./diagrams.sh                # build only new/changed diagrams
./diagrams.sh all            # rebuild every diagram
./diagrams.sh fig-utf8       # rebuild one diagram
./run.sh module1             # build a module (".tex" optional)
./run.sh all                 # every module*.tex
./run.sh clean               # remove aux files from output/, keep PDFs
./package.sh all --zip       # copy PDFs to ./modules (+ modules.zip)
```

Run `./diagrams.sh` **before** `./run.sh` whenever a diagram changed: the modules include the
generated `assets/fig-*.pdf`, they do not rebuild them.

Debian/Ubuntu packages:

```bash
sudo apt install latexmk texlive-latex-extra texlive-fonts-recommended texlive-pictures zip
```

## 4. Working on a diagram

1. Edit `assets/fig-name.tex` (a standalone `tikzpicture`; shared styles are in `diagram-common.tex`).
2. `./diagrams.sh fig-name` and open `assets/fig-name.pdf`.
3. In a module: `\figpdf{fig-name}{Caption}` or `\figpdf[width=0.6\linewidth]{fig-name}{Caption}`.
4. New diagram: copy any `fig-*.tex`, rename, keep the first 4 lines.

Change a colour once in `assets/colors.tex` and both the notes and all diagrams follow.

## 5. Module plan (syllabus numbering)

| File | Syllabus module | Status | Main work |
|---|---|---|---|
| `module1.tex` | 1. Data Representation and Basic Computer Arithmetic | Done | Added fractions, overflow rule, BCD/parity/Gray, rounding; fixed old errors; 6 diagrams |
| `module2.tex` | 2. Digital Logic Circuits | Done | Fixed 5 errors from old notes (NAND buffer, two wrong K-map answers, NAND-latch table); added characteristic tables, excitation/conversions, memory expansion; 19 diagrams |
| `module3.tex` | 3. Register Transfer Language and Basic Computer | To do | RTL, bus/memory transfer, micro-operations, basic computer, instruction cycle, interrupts |
| `module4.tex` | 4. Central Processing Unit | To do | Instruction formats, addressing, RISC/CISC, pipelining, Booth, restoring/non-restoring, FP/decimal |
| `module5.tex` | 5. Input-Output Interface and Memory Organization | To do | Async transfer, interrupts, DMA, IOP, serial, memory hierarchy, cache, virtual memory |

## 6. Conventions

**Structure**: `\documentclass[11pt,a4paper]{article}`, `\input{preamble}`, `\moduletitle{N}{Title}{topics}`,
TOC, then sections: overview/syllabus map, concepts with worked examples, quick reference, common mistakes,
likely exam questions (`examtip`), practice problems with answers, references.

**Styling** (all in `preamble.tex`)
- Table header: `\hdr \hc{A} & \hc{B} \\` (wrap *every* header cell in `\hc{}`); alternate rows `\rowcolor{RowAlt}`.
- Table column specs: **no** `@{}` at the ends (it makes the coloured header bleed past the margin) and **no** `|` rules (they break up next to `\rowcolor`).
- Tables and figures are placed with `[H]` (in place); no floating.
- Callouts: `notebox`, `tipbox`, `warnbox`, `examtip` (title is the optional argument; commas are fine).
- Listings: `style=work` for aligned arithmetic/tables of digits, `pycode`, `ccode`. Keep lines under ~80
  characters and plain ASCII. Short listings are kept on one page automatically.
- Helpers: `\bin{101}`, `\oct{17}`, `\hex{1F}`, `\dec{25}`, `\bits{0110}`, `\code{...}`.
- Do not name a TikZ style `step` (clashes with a built-in key).
- Logic diagrams: `\input{diagram-common}` (loads the TikZ circuit library; styles `lg`, `blk`, `wire`, `dot`). K-maps: `\input{kmap}` and use `\kmapframe`, `\kgroup`, `\kcell`, `\kmapvals`.
- Inside a TikZ node, `\\` must not be wrapped in an extra `{...}` group.

**Content**
- Mark anything outside the syllabus as *supplementary*.
- Every worked number must be checked by running it (Python), not by hand.
- Put exam-style material in `examtip` boxes; give answers to practice problems.

## 7. Git

```
output/*
!output/*.pdf
assets/build/
```
