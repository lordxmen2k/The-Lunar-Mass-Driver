# The Lunar Mass Driver

**A Kit-by-Kit Manual for a Satellite Thrower**

The reference machine is ST-1: a lunar-surface electromagnetic launcher that
throws a 200 kg satellite at 2,400 m/s from a 14.7 km track at 20 g, one shot
every 90 seconds. This repository holds the book that builds it.

This edition prints one kit — **KIT 10, the track** — as a sample of the form:
bill of materials, exploded plate, numbered steps, and what assembly on the Moon
actually takes (1,714 segments, 1,712 joints, 41,088 bolts, 286 bench days with
one crew).

## What is in the book

| Chapter | Contents |
| --- | --- |
| 1 | The machine: ST-1's baseline, what the Moon supplies, the acceleration trade, the eight kits, provenance |
| 2 | KIT 10 — The Track: the bill of materials, the 12 m segment, eight build steps, the assembly take-off, acceptance |
| A | The baseline solver: its inputs, its run, and what it asserts |

## Every number comes from the solver

`design/baseline.py` holds the machine's inputs in one dataclass and prints the
arithmetic. `build/make_numbers.py` turns its JSON into the LaTeX macros the pages
print, so a figure in the prose cannot disagree with the figure the solver
computes.

```sh
python3 design/baseline.py             # the report
python3 design/baseline.py --json      # the same numbers, machine-readable
python3 build/make_numbers.py          # regenerate the macros the book prints
python3 build/make_numbers.py --check  # fail if the book is out of date
./build.sh                             # solve, count, typeset, verify
```

## Build

Requires XeLaTeX with the fonts in `fonts/`, `pdfinfo`, `pdffonts`,
`pdftotext`, `pdftoppm` and `qpdf`.

```sh
./build.sh
```

The gate in `build/verify.py` is applied to the finished PDF: no LaTeX
errors, no overfull boxes, fonts embedded, trim size, the colophon's page count,
the printed numbers against a fresh solver run, every part number present, the
plates at full resolution, no blank pages, and the outline matching the contents.

## Layout

```
design/baseline.py      the solver; the single source of every printed number
design/plates.json      the prompts the plates were generated from
figures/plates/         the plates, 5024 x 3360
source/                 preamble, identity, chapters, appendix
build/                  make_numbers.py, count_words.py, set_pages.py, verify.py
output/                 the built PDF
```

## Licence

Apache License 2.0. Text and plates (c) 2027 Gerald Enrique Nelson Mc Kenzie.
