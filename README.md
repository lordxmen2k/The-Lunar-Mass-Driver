# The Lunar Mass Driver

**A Kit-by-Kit Manual for a Satellite Thrower**

The reference machine is ST-1: a lunar-surface electromagnetic launcher that
throws a 200 kg satellite at 2,400 m/s from a 14.7 km track at 20 g, one shot
every 90 seconds. This repository holds the book that builds it.

DOI: [10.5281/zenodo.25872271](https://doi.org/10.5281/zenodo.25872271)

## What is in the book

This edition prints the kits in order; KIT 10 and KIT 20 are written out in full.

| Chapter | Contents |
| --- | --- |
| 1 | The machine: ST-1's baseline, what the Moon supplies, the acceleration trade, the nine kits, provenance |
| 2 | KIT 10 — The Track: 1,714 segments of 1.44 t, 41,088 bolts, 286 bench days with one crew, and the bench that is the bottleneck |
| 3 | KIT 20 — The Bucket: five parts summing to 400 kg, the 50 g catch, 117 shoe sets a year, 497 TJ a year in and 283 TJ back |
| A | The baseline solver: its inputs, its run, and what it asserts |

The remaining kits (00 site, 30 loader, 40 power, 50 control, 60 payload,
70 assembly, 80 operations) follow the same six-part pattern.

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
DOI, the plates at full resolution, no blank pages, and the outline matching the
contents.

## Layout

```
design/baseline.py      the solver; the single source of every printed number
design/plates*.json     the prompts the plates were generated from
figures/plates/         the plates, 5024 x 3360
source/                 preamble, identity, kit chapters, appendix
build/                  make_numbers.py, count_words.py, set_pages.py, verify.py
output/                 the built PDF
```

## Licence

Apache License 2.0. Text and plates (c) 2027 Gerald Enrique Nelson Mc Kenzie.
