#!/usr/bin/env python3
"""Word count of the book's own prose, written to source/.wordcount.

Listings and solver output are quoted source, not writing: the verbatim
blocks are removed before the count so that the colophon's word count
remains a count of the prose.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source"

files = (sorted(SRC.glob("chapters/*.tex")) + sorted(SRC.glob("appendices/*.tex"))
         + [SRC / "frontmatter.tex", SRC / "backmatter.tex"])

words = 0
for f in files:
    t = f.read_text(encoding="utf-8")
    t = re.sub(r"\\begin\{codeblock\}.*?\\end\{codeblock\}", " ", t, flags=re.S)
    t = re.sub(r"\\begin\{outblock\}.*?\\end\{outblock\}", " ", t, flags=re.S)
    t = re.sub(r"\\input\{[^}]*\}", " ", t)
    t = re.sub(r"\\(begin|end)\{[^}]*\}(\[[^\]]*\])?", " ", t)
    t = re.sub(r"\\[a-zA-Z@]+\\*?(\[[^\]]*\])?", " ", t)
    t = re.sub(r"[{}$^_&~\\]", " ", t)
    t = re.sub(r"\s+", " ", t)
    words += len([w for w in t.split() if re.search(r"[A-Za-z0-9]", w)])

(SRC / ".wordcount").write_text(str(words), encoding="utf-8")
print("prose words:", words)
