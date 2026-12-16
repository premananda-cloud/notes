#!/usr/bin/env bash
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
