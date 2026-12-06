# stage_note

Staging area for course-note PDFs. Normalises messy filenames, standardises them per semester, and publishes them into the website tree (`static/notes/`).

```
external PDFs
    │  you drop into messy/<code>/
    ▼
semesters/<sem>/messy/<code>/
    │  clean.py clean   (detect module #, rename, move)
    ▼
semesters/<sem>/clean/<code>/<subject>-module<N>.pdf
    │  clean.py publish (copy into website tree)
    ▼
../static/notes/<sem>/<code>/<subject>-module<N>.pdf
```

Dry-run is the default for every destructive command. Pass `--apply` to commit.

---

## Layout

```
stage_note/
├── clean.py            # the pipeline script
├── standard.yaml       # per-semester config (layout, subjects, filename template)
├── README.md           # this file
├── semesters/
│   └── 3sem/
│       ├── messy/      # inbox — you drop PDFs here, per subject
│       │   ├── ad/
│       │   ├── ca/
│       │   ├── java/
│       │   ├── os/
│       │   └── ps/
│       └── clean/      # standardised output
│           ├── ad/
│           ├── ca/
│           ├── java/
│           ├── os/
│           └── ps/
│
└── (../static/notes/3sem/<code>/  ← publish target, outside this repo)
```

---

## Quick start

```bash
cd ~/projects/notes/stage_note
chmod +x clean.py                    # once

./clean.py init 3sem                 # create messy/ + clean/ skeleton

# drop raw PDFs into  semesters/3sem/messy/<code>/
#   e.g. semesters/3sem/messy/ad/AD Module 1.pdf
#        semesters/3sem/messy/ad/advanced-db-m2.pdf

./clean.py clean   3sem              # dry-run: see the plan
./clean.py clean   3sem --apply      # rename + move into clean/

./clean.py publish 3sem              # dry-run: see what would copy
./clean.py publish 3sem --apply      # copy into ../static/notes/3sem/

# or the whole pipeline in one shot:
./clean.py all 3sem --apply
```

---

## Commands

| Command | What it does |
|---|---|
| `./clean.py list` | List configured semesters and their subjects |
| `./clean.py init <sem>` | Create `messy/<code>/` + `clean/<code>/` for every subject |
| `./clean.py status <sem>` | Per-subject counts across messy / clean / publish |
| `./clean.py clean <sem>` | Rename+move `messy/<code>/*.pdf` → `clean/<code>/` |
| `./clean.py publish <sem>` | Copy `clean/<code>/*.pdf` → `static/notes/<sem>/<code>/` |
| `./clean.py all <sem>` | `clean` then `publish` |

Flags:

- `--apply` — actually perform the operation (default is dry-run)
- `--move` — on `publish`, remove from `clean/` after copying (so `clean/` stops being a backup)

---

## `standard.yaml`

```yaml
defaults:
  filename: "{subject}-module{module}.pdf"   # tokens: {subject} {module} {module:02} {semester}
  messy:    "messy"
  clean:    "clean"

publish:
  root: "../static/notes"                    # relative to stage_note/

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

- `messy` / `clean` / `filename` can be overridden **per semester** — just add the key inside the semester block.
- Subject **keys** (`ad`, `ca`, …) are the folder names and the `{subject}` token.
- Subject **values** are display names, used only by `list` / `init`.

---

## Filename detection

For each PDF in `messy/<code>/`:

1. Module number is detected from the filename, in this order:
   - `module N`  → e.g. `AD Module 1.pdf`
   - `mod N`     → e.g. `advanced-db-mod2.pdf`
   - `mN`        → e.g. `comp-arch-m1.pdf`
   - otherwise, the **last** standalone 1–2 digit number
2. New filename is rendered from `filename` template:
   `ad-module1.pdf`, `ca-module3.pdf`, …
3. If the target already exists → **skipped** (never overwritten).
4. If no number is detected → **reported as `?? can't detect module`** and left in `messy/`.

Subject is *not* detected — you sort into `messy/<code>/` by hand. That's the whole point of the skeleton.

---

## Prerequisites

- Python 3.8+
- PyYAML:

```bash
sudo apt install python3-yaml
```

---

## Status

**Locked in — working.**

- [x] `standard.yaml` schema (defaults + per-semester overrides + publish root)
- [x] `clean.py init` — skeleton per subject
- [x] `clean.py clean` — module detection, rename, move
- [x] `clean.py publish` — copy into `../static/notes/<sem>/<code>/`
- [x] `clean.py all` — full pipeline
- [x] `clean.py status` / `list`
- [x] Dry-run default, `--apply` to commit, collision-safe

**Later / open questions**

- [ ] Auto-update `third_semester.html` (or whichever index) when new subjects/modules appear
- [ ] `4sem` config block (schema supports it; nothing defined yet)
- [ ] Optional `--from DIR` on `clean` to pull from `~/Downloads` without a manual copy
- [ ] `publish --prune` to remove stale files from `static/notes/` that no longer exist in `clean/`
- [ ] Consider dropping `clean.sh` / `standard.toml` from the tree (superseded — see below)

---

## Legacy files

These exist in the tree but are **superseded** by `clean.py` + `standard.yaml`:

- `clean.sh` — earlier bash version, alias-based detection. Keep as reference until you're sure nothing calls it, then delete.
- `standard.toml` — earlier config sketch. Same.

`standard.yaml` is the single source of truth now.
