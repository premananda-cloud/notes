# make_notes

LaTeX source for the course notes, one folder per subject. `make.py` sets up the folders, and each subject builds its own PDFs. Finished PDFs are then handed to `stage_note/` for renaming and publishing.

```
semesters/<sem>/<code>/        stage_note/semesters/<sem>/      static/notes/<sem>/<code>/
  moduleN.tex                    messy/<code>/                    <code>-moduleN.pdf
     │ ./run.sh                     │ clean.py clean                  ▲
     ▼                              ▼                                 │
  output/moduleN.pdf             clean/<code>/ ───── clean.py publish ┘
     │ ./package.sh                 ▲
     ▼                              │
  modules/moduleN.pdf ── make.py stage
```

`stage` is a dry run by default. Pass `--apply` to commit.

## Layout

```
make_notes/
├── make.py                 # scaffolding + hand-off to stage_note
├── README.md
└── semesters/
    └── 3sem/
        └── ad/             # one folder per subject (ca, java, os, ps ...)
            ├── run.sh          # build modules
            ├── package.sh      # collect PDFs into modules/
            ├── README.md       # general workflow guidance
            ├── module1.tex     # you write these, each with its own preamble/style
            ├── output/         # build files + PDFs (safe to delete)
            └── modules/        # packaged PDFs, ready to stage
```

## Quick start

```bash
cd ~/projects/notes/make_notes
chmod +x make.py                    # once

./make.py init 3sem                 # create every subject folder
# or one subject: ./make.py init 3sem ad

cd semesters/3sem/ad
# write module1.tex (any preamble/style you like)
./run.sh module1                    # build -> output/module1.pdf
./package.sh all                    # copy PDFs -> modules/

cd ../../..
./make.py stage 3sem                # dry run: preview
./make.py stage 3sem --apply        # copy into stage_note/.../messy/<code>/

cd ../stage_note
./clean.py all 3sem --apply         # rename + publish to static/notes/
```

## `make.py` commands

| Command | What it does |
|---|---|
| `list` | List configured semesters and their subjects |
| `init <sem> [code]` | Create `semesters/<sem>/<code>/` with `run.sh`, `package.sh`, `README.md` (all subjects if no code) |
| `status <sem>` | Per subject: initialised?, `.tex` files, built PDFs, packed PDFs, staged PDFs |
| `stage <sem> [code]` | Copy `<code>/modules/*.pdf` into `stage_note/semesters/<sem>/messy/<code>/` |

| Flag | Applies to | Effect |
|---|---|---|
| `--force` | `init` | Overwrite existing `run.sh`, `package.sh`, `README.md` |
| `--apply` | `stage` | Actually copy (default is dry run) |
| `--overwrite` | `stage` | Replace files already in `messy/` (default: skip them) |

`init` never overwrites existing files unless you pass `--force`, so it is safe to re-run after adding a subject. Your `.tex` files are never touched.

## Per-subject scripts

Run these from inside the subject folder.

| Command | Effect |
|---|---|
| `./run.sh module1` | Build one module (`.tex` optional) |
| `./run.sh module1 module3` | Build several |
| `./run.sh all` | Build every `module*.tex` |
| `./run.sh clean` | Remove aux files from `output/`, keep PDFs |
| `./package.sh module1` / `all` | Copy PDFs from `output/` into `modules/` |
| `./package.sh all --zip` | Also create `modules/modules.zip` |
| `./package.sh clean` | Remove `modules/` |

On a build failure, `run.sh` prints the last 25 lines of `output/<name>.build.log`.

## Configuration

`make.py` has no config of its own. It reads `stage_note/standard.yaml`, the same file `clean.py` uses, so the subject lists always match.

- The project root is found with `git rev-parse --show-toplevel`, so `make.py` works wherever it sits in the repo. If git is unavailable it falls back to the folder above `make_notes/`.
- `semesters.<sem>.subjects` gives the folder names. The values are display names, shown by `list` and `init`.
- The `messy` folder name comes from the same file (default `messy`).

To add a semester or subject, edit `stage_note/standard.yaml`, then run `./make.py init <sem>`.

## Requirements

- Python 3.8+ and PyYAML: `sudo apt install python3-yaml`
- LaTeX: `sudo apt install latexmk texlive-latex-extra texlive-fonts-recommended`
- `zip` only if you use `package.sh --zip`

## Suggested `.gitignore`

```
make_notes/semesters/*/*/output/*
!make_notes/semesters/*/*/output/*.pdf
```

## Notes

- `make.py` does not provide a shared preamble: each note carries its own style, since every subject differs.
- The module filename drives the module number: `module3.tex` → `module3.pdf` → `<code>-module3.pdf` after `clean.py`. Keep the `moduleN` naming.
- `stage` copies rather than moves, so `modules/` keeps your packaged PDFs.
