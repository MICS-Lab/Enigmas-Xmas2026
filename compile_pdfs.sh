#!/bin/sh
# Compile every enigmas/*.tex and print/*.tex (run build.py first).
# Each file is compiled with pdflatex, unless one of its first 5 lines is
# the magic comment "% !TEX program = lualatex".
set -e
cd "$(dirname "$0")"

for f in enigmas/*.tex print/*.tex; do
  [ -e "$f" ] || continue
  if head -n 5 "$f" | grep -qiE '^%[[:space:]]*!TEX[[:space:]]+program[[:space:]]*=[[:space:]]*lualatex'; then
    engine=-lualatex
  else
    engine=-pdf
  fi
  echo "=== $f ($engine)"
  latexmk $engine -cd -interaction=nonstopmode -halt-on-error "$f"
done

# PNG version of each enigma statement (first page only, 200 dpi).
for pdf in enigmas/*.pdf; do
  [ -e "$pdf" ] || continue
  pages=$(pdfinfo "$pdf" | awk '/^Pages:/ {print $2}')
  [ "$pages" = 1 ] || echo "WARNING: $pdf has $pages pages, only the first one goes in the PNG"
  pdftoppm -png -r 200 -singlefile "$pdf" "${pdf%.pdf}"
  echo "=== ${pdf%.pdf}.png"
done
