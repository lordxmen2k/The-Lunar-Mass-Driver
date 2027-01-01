#!/bin/sh
# Build "The Lunar Mass Driver" to PDF.
# Usage: ./build.sh
set +e
cd "$(dirname "$0")"
SRC=source
OUT=output
NAME=The-Lunar-Mass-Driver-KIT10-sample
mkdir -p "$OUT"
. build/fonts_env.sh

# 1. The solver runs first. Every number the book prints is its output; a
#    solver that fails stops the build rather than printing a stale book.
python3 design/baseline.py >/dev/null
if [ $? -ne 0 ]; then echo "ERROR: design/baseline.py failed"; exit 1; fi
python3 build/make_numbers.py
if [ $? -ne 0 ]; then echo "ERROR: build/make_numbers.py failed"; exit 1; fi

# 2. Word count from the book's own source text.
python3 build/count_words.py

# 3. Typeset.
cd "$SRC"
xelatex -file-line-error -interaction=nonstopmode main.tex >/dev/null || true
xelatex -file-line-error -interaction=nonstopmode main.tex >/dev/null || true
xelatex -file-line-error -interaction=nonstopmode main.tex >/dev/null || true

# 4. Page count, then refresh the colophon. The count has to converge:
#    injecting it can repaginate the book, which changes the count.
WORDS=$(cat .wordcount)
PAGES=""
for attempt in 1 2 3 4 5; do
  TOTAL=$(pdfinfo main.pdf | awk '/^Pages:/{print $2}')
  if [ "$PAGES" = "$TOTAL" ]; then break; fi
  PAGES=$TOTAL
  python3 ../build/set_pages.py "$PAGES" "$WORDS"
  xelatex -file-line-error -interaction=nonstopmode main.tex >/dev/null || true
  xelatex -file-line-error -interaction=nonstopmode main.tex >/dev/null || true
done
TOTAL=$(pdfinfo main.pdf | awk '/^Pages:/{print $2}')
if [ "$PAGES" != "$TOTAL" ]; then
  echo "ERROR: the page count did not settle (colophon says $PAGES, book has $TOTAL)"
  exit 1
fi
cd ..
cp "$SRC/main.pdf" "$OUT/$NAME.pdf"
echo "PAGES=$TOTAL  WORDS=$WORDS"
pdfinfo "$OUT/$NAME.pdf" | head -10

# 5. The verification gate, applied to the finished PDF.
python3 build/verify.py
