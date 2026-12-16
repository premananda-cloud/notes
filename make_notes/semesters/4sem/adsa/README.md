# Advanced Data Structures and Algorithms: notes

Build and packaging workspace for this subject. Created by `make.py init`.
How each note is written is up to you; this folder only needs `.tex` files named `moduleN.tex`.

## Files

```
run.sh          build:   ./run.sh module1 | module1 module3 | all | clean
package.sh      collect: ./package.sh module1 | all [--zip] | clean
moduleN.tex     your sources, one per module (any extra files they need can live here too)
output/         generated PDFs and build files (safe to delete)
modules/        packaged PDFs, ready for `make.py stage`
```

## Workflow

1. Write `moduleN.tex` here, with whatever preamble, style and packages it needs.
2. `./run.sh moduleN`, then open `output/moduleN.pdf` and check it.
3. `./package.sh all` copies the PDFs into `modules/`.
4. From `make_notes/`: `./make.py stage <sem> --apply` copies them into `stage_note/.../messy/<code>/`.
5. From `stage_note/`: `./clean.py all <sem> --apply` renames and publishes them.

## Rules the tooling relies on

- Name sources `moduleN.tex` (`module1.tex`, `module2.tex`, ...). `run.sh all` builds `module*.tex`, and `clean.py` reads the number from the PDF name.
- Sources must compile with `latexmk` (or `pdflatex`) run from this folder, so shared files should be referenced relative to it.

## Needed packages

```bash
sudo apt install latexmk texlive-latex-extra texlive-fonts-recommended
```

## Troubleshooting

- Build fails: read `output/<name>.build.log` (the last 25 lines are also printed).
- TOC empty or numbers wrong: run the build again.
- Missing `.sty` file: install `texlive-latex-extra` or the package named in the error.
