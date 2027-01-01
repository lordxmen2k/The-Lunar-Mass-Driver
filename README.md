# The Lunar Mass Driver

**A Kit-by-Kit Manual for a Satellite Thrower**

The reference machine is ST-1: a lunar-surface electromagnetic launcher that
throws a 200 kg satellite at 2,400 m/s from a 14.7 km track at 20 g, one shot
every 90 seconds. This repository holds the book that builds it.

DOI: [10.5281/zenodo.25872271](https://doi.org/10.5281/zenodo.25872271)

## What is in the book

This edition prints all nine kits, in build order, each to the same six parts:
what it is, its bill of materials, its plate, its numbered steps, what it takes
on the Moon, and what it does not settle.

| Chapter | Contents |
| --- | --- |
| 1 | The machine: ST-1's baseline, what the Moon supplies, the acceleration trade, the nine kits, provenance |
| 2 | KIT 00 — The Site: a 20.6 km corridor, 293 ha surveyed, 145 datum markers, 1,233 kg of survey hardware |
| 3 | KIT 10 — The Track: 1,714 segments of 1.44 t, 41,088 bolts, 286 bench days with one crew, and the bench that is the bottleneck |
| 4 | KIT 20 — The Bucket: five parts summing to 400 kg, the 50 g catch, 117 shoe sets a year, 497 TJ a year in and 283 TJ back |
| 5 | KIT 30 — The Loader: a 24-satellite magazine, a 30 s insertion, a 240 s return, four buckets in service at 287 s of fleet time against 360 s of slack |
| 6 | KIT 40 — The Power: 45,011 m² of array, 29 buffer modules, 143 pulse units, 9.35 MW of heat and 18,708 m² of radiator |
| 7 | KIT 50 — The Control: a coil every 0.417 ms, 2,400 switchings a second, 5.15 × 10⁹ a year, and the interlock that decides |
| 8 | KIT 60 — The Payload: 200 kg in five parts, 960 satellites a day, 24.4 times what went to orbit in 2025 |
| 9 | KIT 70 — The Assembly: four benches, ten people, 22.7 t of tooling, 71 days instead of 286, 3,685 t of machine in 36.8 landings |
| 10 | KIT 80 — The Operations: a stop every 3.12 days, 468 h down, 94.7% availability, 9.6 t of spares a year and 66,388 t of payload |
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
DOI, the plates at full resolution, the covers, no blank pages, and the outline
matching the contents.

## Layout

```
design/baseline.py      the solver; the single source of every printed number
design/plates*.json     the prompts the plates were generated from
figures/plates/         the plates, 5024 x 3360 (covers, 3360 x 5024)
source/cover_*.tex      the front and back covers, typeset standalone
source/                 preamble, identity, kit chapters, appendix
build/                  make_numbers.py, count_words.py, set_pages.py,
                        make_covers.sh, verify.py
output/                 the built PDF
```

## Licence

Apache License 2.0. Text and plates (c) 2027 Gerald Enrique Nelson Mc Kenzie.
