#!/usr/bin/env bash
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
