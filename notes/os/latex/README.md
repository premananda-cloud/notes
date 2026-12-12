# Introduction to Operating System: LaTeX Study Notes

Course: **DCSE250042**, NIELIT Deemed to be University (B.Sc. Computer Science, Semester 3, 2025 draft syllabus).

## 1. Goal

Rebuild the old OS study-material PDFs as clean, printable LaTeX notes, **one module at a time**.
The notes should:

- follow the **official syllabus numbering and topics**;
- **fix the errors** found in the old notes (see section 9);
- cover **every syllabus topic**, including the ones the old notes skipped;
- tag anything outside the syllabus as **supplementary**;
- contain **solved answers** for every numerical and an answer key for every MCQ;
- compile with one command: `./run.sh <module>` or `./run.sh all`.

## 2. Folder layout

```
os/latex/
  README.md        <- this file
  run.sh           <- build script
  package.sh       <- copies finished PDFs into ./modules (optionally zips them)
  preamble.tex     <- shared style: packages, colours, code style, callouts, diagram and Gantt helpers
  module1.tex      <- one file per module
  module2.tex ...
  assets/          <- images, if any are ever needed (diagrams are drawn in TikZ, so usually empty)
  output/          <- generated PDFs and build files (safe to delete)
```

## 3. Building

```bash
chmod +x run.sh package.sh   # once
./run.sh module1             # one module (".tex" optional)
./run.sh module1 module3     # several modules
./run.sh all                 # every module*.tex
./run.sh clean               # remove aux files from output/, keep PDFs
./package.sh all --zip       # collect PDFs into ./modules
```

PDFs are written to `output/`. On failure the script prints the last 25 lines of `output/<name>.build.log`.

Debian/Ubuntu packages needed (`pgfgantt` lives in `texlive-pictures`):

```bash
sudo apt install latexmk texlive-latex-extra texlive-pictures texlive-fonts-recommended
```

Packages used by the preamble: `tikz` (+ libraries), `pgfgantt`, `tcolorbox`, `listings`, `tabularx`, `longtable`,
`multirow`, `booktabs`, `enumitem`, `titlesec`, `tocloft`, `needspace`, `fancyhdr`, `caption`, `float`,
`amsmath`, `hyperref`, `lmodern`, `microtype`.

## 4. Workflow

1. Compare the old PDF with the syllabus; list gaps, wrong numbers and wrong examples.
2. Rewrite the module in LaTeX in syllabus order, recomputing every numerical from scratch.
3. Draw diagrams in TikZ (structure) or `pgfgantt` (timelines). No ASCII art, no screenshots.
4. Compile, then check the rendered pages: tables, figures, header, no overfull boxes.
5. Tick the module off in section 5.

## 5. Module plan (syllabus numbering)

| File | Syllabus module | Status | Main work |
|---|---|---|---|
| `module1.tex` | 1. Introduction | Draft ready | Corrected multiprogramming example (34 ms, 76.5\%), Gantt charts, priority-inversion charts, solved numericals |
| `module2.tex` | 2. Operating System Structures | Draft ready | Services, system calls (with C examples), system programs, monolithic baseline, microkernel, client-server; layered, hybrid, VM and boot tagged supplementary; solved syscall-count and IPC-cost numericals |
| `module3.tex` | 3. Process Management | Draft ready | Rewritten: process concept and operations, threads with the three models, multicore and Amdahl's law, FCFS/SJF/SRTF/priority/RR/MLQ/MLFQ with computed Gantt charts, synchronisation (Peterson, semaphores, classic problems), deadlocks (Banker's, detection); 10 solved numericals |
| `module4.tex` | 4. Memory Management | Draft ready | Address binding added; contiguous allocation with corrected fit algorithms; paging (TLB, two-level tables); segmentation; demand paging and corrected EAT; FIFO/OPT/LRU/second-chance with generated frame tables and a Belady plot; frame allocation and thrashing tagged supplementary; 14 solved numericals |
| `module5.tex` | 5. File, I/O, Device Management and Security | Draft ready | File concept, access methods, directory structures, allocation and free space, **file servers** (new), I/O methods and **device drivers** (new), six disk-scheduling algorithms with generated head-movement plots, protection, authentication and authorisation, **policy enforcement** and reference monitor (new); 13 solved numericals |

Syllabus topics per module are in `IntrotoOs.pdf` (the course outline).

## 6. Conventions

**Structure**
- Every module file starts with `\documentclass[11pt,a4paper]{article}`, then `\input{preamble}`,
  then `\begin{document}`, `\moduletitle{N}{Title}{topics}`, `\tableofcontents`.
- `\moduletitle` makes sections number as `N.1`, `N.2`, ...
- Section pattern: concepts with worked examples, comparison/key-concepts tables, quick revision, practice questions,
  **answers and worked solutions**, references.

**Styling (all in `preamble.tex`)**
- Table header: `\hdr \hc{Col 1} & \hc{Col 2} \\`. Wrap **every** header cell in `\hc{}`. Use `\rowcolor{RowAlt}` on alternate rows.
- Callouts: `notebox`, `tipbox`, `warnbox` (common mistakes), `examtip` (likely exam questions),
  `suppbox` (supplementary material).
- **Supplementary tag:** anything not in the syllabus gets `\supptag` in its heading
  (`\section{Batch Systems \supptag}`) or sits inside a `suppbox`.
- Code: `lstlisting` with `language=C`, `bash` or `Pseudo`. Inline code: `\code{...}` (escape underscores).
- Multiple-choice: inside `enumerate`, use `\mcq{question}{a}{b}{c}{d}`.
- Do not redefine built-in LaTeX commands.

**Diagrams**
- Boxes and arrows: TikZ with the styles `osbox`, `osboxg`, `osboxo`, `osboxr`, `osboxp`, `osarrow`, `osarrowd`, `oslabel`.
- Timelines (CPU/I/O, scheduling Gantt charts): `pgfgantt` with the helpers
  `\grow{name}`, `\gcpu{text}{start}{end}`, `\gio`, `\gidle`, `\gwait`, `\gcol{text}{start}{end}{colour}` and `\glegend`.
  **A bar from slot `s` to slot `e` covers the interval `[s, e+1)`**, so a CPU burst from 0 to 5 ms is `{0}{4}`.
  Title labels show the start of each slot. Always compare the chart against the worked numbers in the text.

**Content rules**
- Every worked example states its assumptions (single CPU, tie-breaking rule, units).
- Recompute every number; never copy a result from the old PDFs.
- Put "likely exam question" material in `examtip` boxes.

## 7. How to continue

1. Pick the next module from section 5.
2. Copy `module1.tex` to `moduleN.tex`, keep the first lines and the structure, replace the content.
3. Compile often: `./run.sh moduleN`.
4. Check the PDF: header text, table headers white on blue, figures not cut off, no overfull tables.
5. Tick the module off in section 5 and commit.

Suggested `.gitignore`:

```
output/*
!output/*.pdf
```

## 8. Troubleshooting

| Problem | Fix |
|---|---|
| `File 'pgfgantt.sty' not found` | `sudo apt install texlive-pictures` |
| `Command \xyz already defined` | You named a macro after a built-in one; rename it |
| Missing `.sty` file | Install `texlive-latex-extra` (or the package named in the error) |
| TOC empty or numbers wrong | Run again; `latexmk` normally handles repeat passes |
| Gantt bar is one slot too long or short | Remember the bar covers `[start, end+1)`; end slot = last time unit minus 1 |
| Build fails silently | Read `output/<name>.build.log` and `output/<name>.log` |

## 9. Errata: what was wrong in the old PDFs

**Module 1**
- Multiprogramming example: with programs A (5/20/5), B (3/10/7), C (2/15/4) the sequential run takes 71 ms with
  26 ms of CPU work (36.6\% utilisation, 45 ms idle). Multiprogrammed it takes 34 ms (76.5\%), not "about 36 ms and 100\%".
- "The OS is the only software that touches hardware" was reworded (firmware and drivers).
- Unsourced real-time numbers (airbag, robot, fly-by-wire timings) removed; "firm" real-time is now defined.

**Module 2**
- Linux is monolithic with loadable modules, not "hybrid"; Windows NT and XNU are the hybrid examples.
- UEFI loads the bootloader from the EFI System Partition, not the MBR; LILO is obsolete.
- Parameter passing: the old table was fine for Linux (registers when they suffice, a memory block otherwise).
  An earlier version of this README wrongly called it an error; it was corrected.
- `sleep()` is a library function (the system call is `nanosleep()`); the file-creation call is `open()` with `O_CREAT`
  (`creat()` is the older form).
- "Microkernel read = 6+ context switches" had no basis; it is replaced by a stated cost model with a solved example.
- The THE layer list and "OS/2 is layered" were inaccurate and were removed; MS-DOS is described as having no protection.
- Layered architecture, hybrid kernels, virtual machines and the boot process are not in the syllabus (tagged supplementary).
  Monolithic design is kept untagged as the baseline against which the syllabus's microkernel is explained.

**Module 3**
- SRTF example: P3 waits 15 ms and the average is 6.5 ms.
- Round Robin, quantum 4: P1 finishes at 30, not 26; quantum 3 example: P3 finishes at 22.
- systemd is not PID 2; the process state diagram was garbled; a page-replacement problem was in the wrong module.
- Missing syllabus topic: multithreading models (the three models are many-to-one, one-to-one and many-to-many; one-to-many is not a standard model).
- Gantt charts and result tables in the rewritten module were generated from a scheduling simulation, then cross-checked by hand.

**Module 4**
- Optimal replacement for the reference string 1,2,3,4,1,2,5,1,2,3,4,5 with 3 frames gives **7** faults, not 8, and the old table evicted the wrong page.
- Best fit leaves the smallest remaining hole; worst fit leaves the largest.
- A 64-bit address space with 4 KB pages and 4-byte entries needs 16 PB of page table, not 4 PB.
- "p < 0.0001 is acceptable" was far too loose: a 10% slowdown needs p below about 2.5e-6 for the textbook numbers.
- Second chance is a FIFO variant and **can** show Belady's anomaly; the old notes said it cannot. Only stack algorithms (LRU, OPT) are immune.
- Removed "cache control" from the MMU's roles; added address binding (compile, load, execution time), which the syllabus topic "logical and physical address space" needs.
- The segmentation example used an undefined segment 0; it now has a full segment table with edge cases (offset equal to the limit).
- The fixed-partition example depended on arrival order without saying so; the assumption is now stated.
- The old practice section gave MCQ answers without the questions, and some numbered lists continued from the previous section (5-10, 11-20); both fixed.
- Page-replacement tables and the Belady plot are generated from a simulation, then cross-checked. Frame allocation, thrashing and the working-set model are tagged supplementary.

**Module 5**
- Contiguous allocation of a 200 KB file in 4 KB blocks uses exactly 50 blocks: internal fragmentation is 0, and the rest of the hole stays free as external space (the old notes counted 124 KB as internal fragmentation).
- The Bell-LaPadula example contradicted its own rule. Correct rules: no read up, no write down; a Secret subject reads U, C, S and writes S, TS (not downward).
- Missing syllabus topics added: file servers (remote file access, stateless vs stateful, caching), device drivers and the layered I/O stack with the life cycle of a blocking read, and policy enforcement (reference monitor, enforcement mechanisms).
- The old access-matrix and directory-evolution passages were garbled and are rewritten; the old table of contents was empty; it is now generated automatically.
- Direct access was described as keeping "no pointer"; it actually uses a relative block number.
- SSD "seek 0.1 ms" was wrong: an SSD has no seek time, only an access time of about 0.1 ms.
- The disk-capacity question needed an assumption (each platter has two surfaces); it is now stated. C-SCAN/C-LOOK totals count the return jump, and the convention is stated.
- The disk-scheduling totals in the old notes were verified and are correct; all head-movement figures are now generated from a simulation.

