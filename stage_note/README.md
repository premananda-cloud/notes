# stage_note

Staging area for course-note PDFs. It normalises messy filenames, applies a per-semester naming standard, and publishes the results into the website tree (`../static/notes/`).

```
messy/<code>/   →   clean/<code>/   →   ../static/notes/<sem>/<code>/
  (you drop)        (clean.py clean)      (clean.py publish)
```

Every command that changes files is a **dry run by default**. Pass `--apply` to commit.

## Layout

```
stage_note/
├── clean.py          # pipeline script
├── standard.yaml     # per-semester config
├── README.md
└── semesters/
    └── 3sem/
        ├── messy/    # inbox: drop raw PDFs here, one folder per subject
        │   └── ad/ ca/ java/ os/ ps/
        └── clean/    # standardised output (same subject folders)
```

Publish target (outside this repo): `../static/notes/3sem/<code>/`

## Quick start

```bash
cd ~/projects/notes/stage_note
chmod +x clean.py                 # once

./clean.py init 3sem              # create messy/ and clean/ skeleton

# drop PDFs into semesters/3sem/messy/<code>/
#   e.g. messy/ad/AD Module 1.pdf, messy/ad/advanced-db-m2.pdf

./clean.py clean 3sem             # dry run: preview renames
./clean.py clean 3sem --apply     # rename + move into clean/

./clean.py publish 3sem           # dry run: preview copies
./clean.py publish 3sem --apply   # copy into ../static/notes/3sem/

./clean.py all 3sem --apply       # clean + publish in one go
```

## Commands

| Command | What it does |
|---|---|
| `list` | List configured semesters and their subjects |
| `init <sem>` | Create `messy/<code>/` and `clean/<code>/` for every subject |
| `status <sem>` | Show PDF counts per subject for messy / clean / published |
| `clean <sem>` | Rename and move `messy/<code>/*.pdf` → `clean/<code>/` |
| `publish <sem>` | Copy `clean/<code>/*.pdf` → `static/notes/<sem>/<code>/` |
| `all <sem>` | `clean`, then `publish` (copy only) |

### Flags

| Flag | Applies to | Effect |
|---|---|---|
| `--apply` | `clean`, `publish`, `all` | Actually do it (default is dry run) |
| `--move` | `publish` | Delete from `clean/` after publishing |
| `--overwrite` | `publish` | Replace files that already exist in `static/` |

`publish` is additive by default: existing files in `static/` are skipped, never replaced, and nothing else in `static/` is touched.

## Configuration (`standard.yaml`)

```yaml
defaults:
  filename: "{subject}-module{module}.pdf"
  messy: "messy"
  clean: "clean"

publish:
  root: "../static/notes"        # relative to stage_note/

semesters:
  3sem:
    name: "Third semester"
    subjects:
      ad:   "Advanced Databases"
      ca:   "Computer Architecture"
      java: "Java Programming"
      os:   "Operating Systems"
      ps:   "Probability & Statistics"
```

- **Subject keys** (`ad`, `ca`, …) are the folder names and the `{subject}` token. Values are display names, used only by `list` and `init`.
- **Filename tokens:** `{subject}`, `{module}`, `{module:02}` (zero-padded).
- `messy`, `clean` and `filename` can be overridden per semester by adding the key inside the semester block, e.g. `filename: "{subject}-M{module:02}.pdf"`.

## How module numbers are detected

For each PDF in `messy/<code>/`, the first match wins:

1. `module N` — `AD Module 1.pdf`
2. `mod N` — `advanced-db-mod2.pdf`
3. `mN` — `comp-arch-m1.pdf`
4. Otherwise, the last standalone 1–2 digit number in the name

The detected number is rendered through the `filename` template (e.g. `ad-module1.pdf`).

- If the target already exists, the file is **skipped** (never overwritten).
- If no number is found, it is reported as `?? can't detect module` and left in `messy/`.
- The subject is **not** detected: you sort files into `messy/<code>/` by hand.

## Requirements

- Python 3.8+
- PyYAML: `sudo apt install python3-yaml`

## Status

Working: config schema, `init`, `clean`, `publish` (with `--move` / `--overwrite`), `all`, `status`, `list`, dry-run default.

Open ideas:

- [ ] Auto-update `third_semester.html` (or the relevant index) when subjects or modules change
- [ ] Add a `4sem` block (schema supports it; none defined yet)
- [ ] `--from DIR` on `clean` to pull from `~/Downloads` without a manual copy
- [ ] `publish --prune` to remove files from `static/notes/` that no longer exist in `clean/`

## Legacy files

`clean.sh` and `standard.toml` are superseded by `clean.py` and `standard.yaml`. Delete them once nothing references them.
