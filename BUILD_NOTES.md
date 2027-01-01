# Build notes

## The pipeline

1. `design/baseline.py` runs first and writes `design/baseline.json`. A solver that
   fails stops the build.
2. `build/make_numbers.py` reads the JSON and writes four generated files into
   `source/`: `numbers.tex` (every printed number, as macros), `sensitivity.tex`
   (the acceleration-trade rows and its closing rule), `solverout.tex` (the
   report, verbatim) and `inputsout.tex` (the input dataclass, cut out of the
   live file). `--check` fails if any of the four is stale.
3. `build/make_covers.sh` typesets the front and back covers, which are two
   standalone documents; `source/main.tex` includes them as full-bleed plates on
   the first and last page.
4. `build/count_words.py` counts prose with the verbatim blocks removed.
5. XeLaTeX runs, then the page count is written into `source/generated.tex` and
   the book is re-typeset until the colophon's extent settles. The count is the
   interior pages: the two cover leaves are subtracted.
5. `build/verify.py` checks the finished PDF and exits non-zero on any failure.

## Traps that cost time here

- **A macro name cannot end in a digit.** `
SolarM2` is `
SolarM` followed by the
  character 2. Every number macro is letters only (`
SolarArea`).
- **`tabularx` inside an environment definition** runs away when the end code
  holds `end{tabularx}`: the package scans the input stream for that token. Use
  `	abularx ... endtabularx` — and not inside a `breakable` tcolorbox, which
  re-collects its body. The spec strip is built from `parbox` cells instead.
- **Fragile macros in captions.** `prov`, `pn`, `kit` and `	hd` are
  `DeclareRobustCommand` because captions are moving arguments, and
  `ile{}` (`path`) may not appear inside a caption at all.
- **A `ottomrule` straight after an `input`** is not at the start of a row, so
  the generated table file carries its own closing rule.
- **A plate and its caption split across pages.** The `plate` environment is a
  `minipage`, and step cards are not breakable.
- **A `input` file with a trailing `\` on its last row** is fine; the rule must not
  follow it on the outer file.

## Adding a kit

1. Add the kit's inputs to `class Inputs` in `design/baseline.py`, with `[assumed]`
   or `[study]` on the line, and derive its outputs in `solve()`.
2. Add the macros to `NUM` in `build/make_numbers.py` (letters only).
3. Write `source/chapters/chNN.tex` to the six-part pattern: what it is, bill of
   materials, exploded plate, numbered steps, what it takes, what it does not
   settle. Steps are `egin{step}{NN}{imperative}{you need}`.
4. Add the chapter to `source/body.tex`, run `./build.sh`, and look at the pages.
