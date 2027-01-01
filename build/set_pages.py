#!/usr/bin/env python3
"""Write source/generated.tex with the extent the colophon prints."""
import pathlib
import sys

pages, words = sys.argv[1], int(sys.argv[2])
out = pathlib.Path(__file__).resolve().parent.parent / "source" / "generated.tex"
out.write_text(
    "\\newcommand{\\bookPages}{" + pages + "}\n"
    "\\newcommand{\\bookWords}{" + f"{words:,}" + "}\n",
    encoding="utf-8")
