#!/usr/bin/env bash
# Pre-build standalone diagrams: assets/fig-*.tex  ->  assets/fig-*.pdf
#
# Usage:
#   ./diagrams.sh               build diagrams that are new or changed
#   ./diagrams.sh all           force-rebuild every diagram
#   ./diagrams.sh fig-twos-wheel [fig-utf8 ...]   build specific diagrams
#   ./diagrams.sh clean         delete generated diagram PDFs and build files
#
# Each diagram is an independent LaTeX file, so you can edit and preview one
# diagram without compiling the whole module.  The module files pull the PDFs in
# with \figpdf{name}{caption}.

set -euo pipefail

cd "$(dirname "$0")/assets"
BUILD="build"
mkdir -p "$BUILD"

usage() {
  sed -n '2,11p' "$0" | sed 's/^# \{0,1\}//'
  exit 1
}

build_one() {
  local name="${1%.tex}"
  local src="${name}.tex"
  [[ -f "$src" ]] || { echo "!! assets/$src not found" >&2; return 1; }
  echo "==> Diagram $name"
  if ! pdflatex -interaction=nonstopmode -halt-on-error -output-directory "$BUILD" "$src" \
        >"$BUILD/$name.build.log" 2>&1; then
    echo "!! $src failed. Last lines of assets/$BUILD/$name.build.log:" >&2
    tail -n 20 "$BUILD/$name.build.log" >&2
    return 1
  fi
  cp -f "$BUILD/$name.pdf" "$name.pdf"
  echo "    OK -> assets/$name.pdf"
}

force=0
targets=()
case "${1:-}" in
  -h|--help) usage ;;
  clean)
    rm -f fig-*.pdf
    rm -rf "$BUILD"
    echo "Removed generated diagrams"
    exit 0 ;;
  all)  force=1 ;;
  "")   ;;
  *)    targets=("$@"); force=1 ;;
esac

if [[ ${#targets[@]} -eq 0 ]]; then
  for f in fig-*.tex; do
    [[ -e "$f" ]] && targets+=("$f")
  done
fi

fail=0
for t in "${targets[@]}"; do
  name="${t%.tex}"
  # skip if the PDF is newer than the source and the shared style files
  if [[ $force -eq 0 && -f "$name.pdf" \
        && "$name.pdf" -nt "$name.tex" \
        && "$name.pdf" -nt diagram-common.tex \
        && "$name.pdf" -nt colors.tex ]]; then
    continue
  fi
  build_one "$t" || fail=1
done
exit $fail
