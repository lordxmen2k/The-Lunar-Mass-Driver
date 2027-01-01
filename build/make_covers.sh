#!/bin/sh
# Build the front and back covers at the 6 x 9 in trim.
# The plates are generated photographs (2:3, portrait); all typography and the
# legibility scrim are set in LaTeX, so the cover text is vector.
# Usage: ./build/make_covers.sh
set +e
cd "$(dirname "$0")/.."
. build/fonts_env.sh

for name in cover_front cover_back; do
  ( cd source && xelatex -interaction=nonstopmode -halt-on-error "$name.tex" >/dev/null \
    && xelatex -interaction=nonstopmode -halt-on-error "$name.tex" >/dev/null ) || {
    echo "FAILED: $name"; exit 1; }
  cp "source/$name.pdf" "figures/$name.pdf"
  pdftoppm -png -r 300 -singlefile "figures/$name.pdf" "figures/$name"
  echo "wrote figures/$name.pdf and figures/$name.png"
done
