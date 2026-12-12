#!/usr/bin/env python3
"""
make.py — scaffolding for LaTeX notes, and hand-off to stage_note.

Usage:
  ./make.py list                          list semesters and subjects
  ./make.py init 3sem [code] [--force]    create semesters/<sem>/<code>/ with
                                          run.sh, package.sh, README.md
  ./make.py status 3sem                   show what exists per subject
  ./make.py stage 3sem [code] [--apply] [--overwrite]
                                          copy <code>/modules/*.pdf into
                                          ../stage_note/semesters/<sem>/messy/<code>/

Semesters and subjects come from <git top level>/stage_note/standard.yaml
(same file as clean.py).
Dry-run is the default for stage; pass --apply to actually copy.
init never overwrites existing files unless --force.

Typical loop, per subject:
  cd semesters/3sem/ad && ./run.sh module1 && ./package.sh all
  cd ../../.. && ./make.py stage 3sem --apply
  cd ../stage_note && ./clean.py all 3sem --apply
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("error: PyYAML required.  sudo apt install python3-yaml\n")
    sys.exit(1)

HERE = Path(__file__).resolve().parent


def project_root():
    """Top level of the git repo containing this script (fallback: parent dir)."""
    try:
        out = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, check=True)
        return Path(out.stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return HERE.parent


PROJECT_ROOT = project_root()
STAGE_ROOT = PROJECT_ROOT / "stage_note"
CONFIG_PATH = STAGE_ROOT / "standard.yaml"


# ── config ───────────────────────────────────────────────────────────────────
def load_config():
    if not CONFIG_PATH.exists():
        sys.stderr.write(f"error: {CONFIG_PATH} not found\n")
        sys.exit(1)
    with CONFIG_PATH.open() as f:
        return yaml.safe_load(f) or {}


def paths_for(cfg, sem):
    sems = cfg.get("semesters", {}) or {}
    if sem not in sems:
        sys.stderr.write(f"error: semester '{sem}' not in {CONFIG_PATH.name}\n")
        sys.stderr.write(f"  defined: {', '.join(sems) or '(none)'}\n")
        sys.exit(1)
    defaults = cfg.get("defaults", {}) or {}
    sec = sems[sem] or {}
    subjects = sec.get("subjects", {}) or {}
    if not subjects:
        sys.stderr.write(f"error: semester '{sem}' has no subjects\n")
        sys.exit(1)
    messy = sec.get("messy", defaults.get("messy", "messy"))
    return {
        "base": HERE / "semesters" / sem,
        "stage_messy": STAGE_ROOT / "semesters" / sem / messy,
        "subjects": subjects,
    }


def pick_subjects(p, code):
    if code is None:
        return p["subjects"]
    if code not in p["subjects"]:
        sys.stderr.write(f"error: subject '{code}' not defined. "
                         f"defined: {', '.join(p['subjects'])}\n")
        sys.exit(1)
    return {code: p["subjects"][code]}


def rel(path):
    try:
        return path.relative_to(HERE)
    except ValueError:
        return path


# ── templates (written into each subject dir by `init`) ─────────────────────
RUN_SH = r'''#!/usr/bin/env bash
# Compile LaTeX module notes into ./output
#
# Usage:
#   ./run.sh module1          compile module1.tex  (".tex" is optional)
#   ./run.sh module1 module3  compile several modules
#   ./run.sh all              compile every module*.tex
#   ./run.sh clean            remove auxiliary files from ./output (keeps PDFs)

set -euo pipefail

cd "$(dirname "$0")"
OUT="output"
mkdir -p "$OUT"

usage() {
  sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'
  exit 1
}

build() {
  local name="${1%.tex}"
  local src="${name}.tex"
  if [[ ! -f "$src" ]]; then
    echo "!! $src not found" >&2
    return 1
  fi
  echo "==> Compiling $src"
  if command -v latexmk >/dev/null 2>&1; then
    latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$OUT" "$src" >"$OUT/$name.build.log" 2>&1 \
      || { echo "!! $src failed. Last lines of $OUT/$name.build.log:"; tail -n 25 "$OUT/$name.build.log"; return 1; }
  else
    # Fallback: two passes of pdflatex so the table of contents is correct
    for _ in 1 2; do
      pdflatex -interaction=nonstopmode -halt-on-error -output-directory "$OUT" "$src" >"$OUT/$name.build.log" 2>&1 \
        || { echo "!! $src failed. Last lines of $OUT/$name.build.log:"; tail -n 25 "$OUT/$name.build.log"; return 1; }
    done
  fi
  echo "    OK -> $OUT/$name.pdf"
}

clean() {
  find "$OUT" -type f ! -name '*.pdf' -delete
  echo "Cleaned auxiliary files in $OUT/"
}

[[ $# -ge 1 ]] || usage

case "$1" in
  clean) clean; exit 0 ;;
  -h|--help) usage ;;
esac

targets=()
if [[ "$1" == "all" ]]; then
  for f in module*.tex; do
    [[ -e "$f" ]] && targets+=("$f")
  done
  [[ ${#targets[@]} -gt 0 ]] || { echo "No module*.tex files found" >&2; exit 1; }
else
  targets=("$@")
fi

fail=0
for t in "${targets[@]}"; do
  build "$t" || fail=1
done
exit $fail
'''

PACKAGE_SH = r'''#!/usr/bin/env bash
# Package compiled module PDFs from ./output into ./modules
#
# Usage:
#   ./package.sh module1          copy module1.pdf into ./modules
#   ./package.sh module1 module3  copy several modules
#   ./package.sh all              copy every module*.pdf from ./output
#   ./package.sh all --zip        also create ./modules/modules.zip
#   ./package.sh clean            remove ./modules entirely

set -euo pipefail

cd "$(dirname "$0")"
OUT="output"
DEST="modules"
ZIP=0

usage() {
  sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'
  exit 1
}

package_one() {
  local name="${1%.pdf}"
  local src="$OUT/${name}.pdf"
  if [[ ! -f "$src" ]]; then
    echo "!! $src not found (run ./run.sh $name first)" >&2
    return 1
  fi
  cp -f "$src" "$DEST/"
  echo "    OK -> $DEST/${name}.pdf"
}

clean() {
  rm -rf "$DEST"
  echo "Removed $DEST/"
}

[[ $# -ge 1 ]] || usage

case "$1" in
  clean) clean; exit 0 ;;
  -h|--help) usage ;;
esac

# pull --zip out of the argument list wherever it appears
args=()
for a in "$@"; do
  case "$a" in
    --zip) ZIP=1 ;;
    *)     args+=("$a") ;;
  esac
done
set -- "${args[@]}"

targets=()
if [[ "$1" == "all" ]]; then
  for f in "$OUT"/module*.pdf; do
    [[ -e "$f" ]] && targets+=("$(basename "$f" .pdf)")
  done
  [[ ${#targets[@]} -gt 0 ]] || { echo "No module*.pdf files in $OUT/" >&2; exit 1; }
else
  targets=("$@")
fi

mkdir -p "$DEST"

fail=0
for t in "${targets[@]}"; do
  package_one "$t" || fail=1
done

if [[ $ZIP -eq 1 && $fail -eq 0 ]]; then
  if command -v zip >/dev/null 2>&1; then
    ( cd "$DEST" && zip -q -FS modules.zip ./*.pdf )
    echo "    OK -> $DEST/modules.zip"
  else
    echo "!! 'zip' not installed; skipping archive (sudo apt install zip)" >&2
  fi
fi

exit $fail
'''

README = r'''# @COURSE@: notes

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
'''

# ── commands ─────────────────────────────────────────────────────────────────
def cmd_list(cfg):
    for sem, sec in (cfg.get("semesters") or {}).items():
        sec = sec or {}
        print(f"{sem:8s} {sec.get('name', ''):25s} "
              f"subjects: {', '.join(sec.get('subjects', {}))}")


def cmd_init(cfg, sem, code, force):
    p = paths_for(cfg, sem)
    for c, title in pick_subjects(p, code).items():
        d = p["base"] / c
        d.mkdir(parents=True, exist_ok=True)
        files = {
            "run.sh": (RUN_SH, True),
            "package.sh": (PACKAGE_SH, True),
            "README.md": (README.replace("@COURSE@", title), False),
        }
        print(f"{rel(d)}/   ({title})")
        for name, (text, exe) in files.items():
            f = d / name
            if f.exists() and not force:
                print(f"  == exists, skipping: {name}")
                continue
            f.write_text(text)
            if exe:
                f.chmod(0o755)
            print(f"  wrote {name}")


def cmd_status(cfg, sem):
    p = paths_for(cfg, sem)
    print(f"semester: {sem}")
    print(f"  {'code':6s} {'init':>5s} {'tex':>4s} {'pdf':>4s} {'packed':>7s} {'staged':>7s}")
    for c in p["subjects"]:
        d = p["base"] / c
        n = lambda g, base=d: len(list(base.glob(g))) if base.exists() else 0
        init = "yes" if (d / "run.sh").exists() else "-"
        print(f"  {c:6s} {init:>5s} {n('module*.tex'):4d} {n('output/module*.pdf'):4d} "
              f"{n('modules/*.pdf'):7d} {n('*.pdf', p['stage_messy'] / c):7d}")


def cmd_stage(cfg, sem, code, apply, overwrite):
    p = paths_for(cfg, sem)
    placed = replaced = skipped = 0
    for c in pick_subjects(p, code):
        src_dir = p["base"] / c / "modules"
        if not src_dir.exists():
            continue
        dst_dir = p["stage_messy"] / c
        for pdf in sorted(src_dir.glob("*.pdf")):
            dest = dst_dir / pdf.name
            exists = dest.exists()
            if exists and not overwrite:
                print(f"  == exists, skipping: {dest}")
                skipped += 1
                continue
            tag = "REPLACE" if exists else "COPY"
            action = tag if apply else f"WOULD {tag}"
            print(f"  {action:14s} {rel(pdf)}  ->  {dest}")
            if apply:
                dst_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(str(pdf), str(dest))
            if exists:
                replaced += 1
            else:
                placed += 1
    verb = "staged" if apply else "would stage"
    print(f"\n{placed} {verb}, {replaced} replaced, {skipped} skipped")
    if not apply and (placed or replaced):
        print("(dry-run — re-run with --apply)")
    if apply and placed + replaced:
        print(f"next: cd {STAGE_ROOT.name} && ./clean.py all {sem} --apply")


# ── CLI ──────────────────────────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser(
        description="LaTeX notes scaffolding and hand-off to stage_note",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list configured semesters")
    for name in ("init", "status", "stage"):
        sp = sub.add_parser(name)
        sp.add_argument("semester")
        if name in ("init", "stage"):
            sp.add_argument("code", nargs="?", help="one subject (default: all)")
        if name == "init":
            sp.add_argument("--force", action="store_true",
                            help="overwrite existing run.sh/package.sh/README.md")
        if name == "stage":
            sp.add_argument("--apply", action="store_true",
                            help="actually copy (default: dry-run)")
            sp.add_argument("--overwrite", action="store_true",
                            help="replace files already in stage_note messy/")
    a = ap.parse_args()
    cfg = load_config()
    if   a.cmd == "list":   cmd_list(cfg)
    elif a.cmd == "init":   cmd_init(cfg, a.semester, a.code, a.force)
    elif a.cmd == "status": cmd_status(cfg, a.semester)
    elif a.cmd == "stage":  cmd_stage(cfg, a.semester, a.code, a.apply, a.overwrite)


if __name__ == "__main__":
    main()
