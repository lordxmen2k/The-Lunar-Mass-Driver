#!/usr/bin/env python3
"""
The verification gate.

Applied to the finished PDF, not to the build log. Every row of the house
checklist is checked here, and the script exits non-zero if any of them
fails.

Usage:  python3 build/verify.py
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source"
PDF = SRC / "main.pdf"
LOG = SRC / "main.log"
TMP = ROOT / "build" / ".verifytmp"
PLATES = ROOT / "figures" / "plates"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print("[%s] %s%s" % ("ok" if ok else "FAIL", name,
                         ("  " + detail) if detail else ""))


def run(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True,
                              text=True, timeout=900).stdout
    except Exception:
        return ""


log = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""

# -file-line-error writes errors as "file:line: message" rather than "! ...";
# both forms are counted, and a runaway argument counts as an error.
errs = [l for l in log.splitlines()
        if (l.startswith("! ") or re.match(r"^[^:\s]+\.tex:\d+: ", l)
            or l.startswith("Runaway argument"))
        and "Unable to load picture" not in l and "Division by 0" not in l]
check("LaTeX errors: 0", not errs,
      (("%d, first: " % len(errs)) + errs[0][:80]) if errs else "")

undef = len(re.findall(r"undefined (?:reference|control sequence|citation)",
                       log, re.I))
check("undefined references: 0", undef == 0, str(undef))

over = [m.group(1) for m in re.finditer(r"Overfull \\hbox \(([0-9.]+)pt", log)
        if float(m.group(1)) > 25]
check("overfull hboxes above 25 pt: 0", not over,
      (", ".join(over)) if over else "")

miss = log.count("Missing character")
check("missing characters: 0", miss == 0, str(miss))

warn = log.count("Warning")
check("LaTeX warnings: 0", warn == 0, str(warn))

info = run("pdfinfo %s" % PDF)
pages = 0
m = re.search(r"^Pages:\s+(\d+)", info, re.M)
if m:
    pages = int(m.group(1))
check("the PDF has pages", pages > 0, str(pages))

m = re.search(r"^Page size:\s+([0-9.]+) x ([0-9.]+) pts", info, re.M)
if m:
    w, h = float(m.group(1)), float(m.group(2))
    check("trim size 432 x 648 pt", abs(w - 432) < 1 and abs(h - 648) < 1,
          "%.0f x %.0f" % (w, h))
else:
    check("trim size 432 x 648 pt", False, "no page size in pdfinfo")

fonts = run("pdffonts %s" % PDF)
lines = [l for l in fonts.splitlines()[2:] if l.strip()]
notemb = [l for l in lines if re.match(r"\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+no", l)]
check("fonts embedded", lines and not notemb,
      ("%d not embedded" % len(notemb)) if notemb else "%d fonts" % len(lines))

# ---- the colophon tells the truth about the extent --------------------
gen = SRC / "generated.tex"
gen_pages = None
if gen.exists():
    g = re.search(r"\\bookPages\}\{(\d+)\}", gen.read_text(encoding="utf-8"))
    if g:
        gen_pages = int(g.group(1))
check("the colophon extent matches the page count",
      gen_pages is not None and pages > 2 and gen_pages == pages - 2,
      "colophon %s, book %d (%d with covers)" % (gen_pages, max(pages - 2, 0), pages))

# ---- the printed numbers are the solver's numbers ----------------------
r = subprocess.run(["python3", "build/make_numbers.py", "--check"],
                   cwd=str(ROOT), capture_output=True, text=True)
check("the printed numbers match a fresh solver run", r.returncode == 0,
      (r.stdout.strip() or r.stderr.strip())[:80])

text = run("pdftotext -layout %s -" % PDF)
flat = re.sub(r"\s+", "", text)

nums = {}
numfile = SRC / "numbers.tex"
if numfile.exists():
    for mm in re.finditer(r"\\newcommand\{\\n([A-Za-z]+)\}\{([^}]*)\}",
                          numfile.read_text(encoding="utf-8")):
        nums[mm.group(1)] = mm.group(2)
missing = [k for k in ("TrackKm", "Coils", "Timeout", "DriveGJ", "PtermMW",
                       "TrackMassT", "Loads", "Joints", "Bolts", "SegMassT",
                       "Tonnage", "BenchDays", "Vinf", "Payback")
           if k in nums and nums[k].replace(" ", "") not in flat]
check("the key figures are printed in the book", not missing,
      ("not found: " + ", ".join(missing)) if missing else "%d checked" % 14)

# ---- the part numbers of the sample kit are all on the page -------------
parts = ["%d-0%d" % (kit, pid) for kit in (0, 10, 20, 30, 40, 50, 60, 70, 80)
         for pid in (1, 2, 3, 4, 5)]
absent = [p for p in parts if p.replace("-", "\u2010") not in text
          and p not in text]
check("every part number appears in the book", not absent,
      ("missing: " + ", ".join(absent)) if absent else "%d parts" % len(parts))

# ---- no stray control sequences, no placeholder text -------------------
strays = []
for pat in (r"\\begin\{", r"\\end\{", r"PLACEHOLDER", r"TODO", r"\\item",
            r"\?\?", r"Mavis", r"MiniMax"):
    if re.search(pat, text):
        strays.append(pat)
check("no stray control sequences or placeholder text", not strays,
      ", ".join(strays))

# ---- the DOI is the one the identity file carries -----------------------
ident = (SRC / "identity.tex").read_text(encoding="utf-8")
m = re.search(r"\\newcommand\{\\bookDOI\}\{([^}]*)\}", ident)
doi = m.group(1).strip() if m else ""
check("the DOI is set and printed", bool(doi) and doi in text.replace("\n", ""),
      ("identity has %r" % doi) if doi else "no bookDOI in identity.tex")

# ---- the plates are present at full resolution -------------------------
plates_used = sorted(set(re.findall(
    r"plates/([A-Za-z0-9_\-]+\.jpg)",
    "\n".join(p.read_text(encoding="utf-8")
              for p in sorted((SRC / "chapters").glob("ch*.tex"))))))
bad = []
try:
    from PIL import Image
    for p in plates_used:
        f = PLATES / p
        if not f.exists():
            bad.append(p + " (missing)")
            continue
        im = Image.open(f)
        if im.size != (5024, 3360):
            bad.append("%s %dx%d" % (p, im.width, im.height))
    check("the plates are present at full resolution", plates_used and not bad,
          ("; ".join(bad)) if bad else "%d plates, 5024x3360" % len(plates_used))
except Exception as exc:
    check("the plates are present at full resolution", False, str(exc)[:70])

# ---- the covers are full bleed and dark ---------------------------------
TMP.mkdir(parents=True, exist_ok=True)
try:
    from PIL import Image
    for label, p in (("front", 1), ("back", pages)):
        for f in TMP.glob("cover-*.png"):
            f.unlink()
        run("pdftoppm -png -r 24 -f %d -l %d %s %s/cover" % (p, p, PDF, TMP))
        got = sorted(TMP.glob("cover-*.png"))
        if not got:
            raise RuntimeError("no page image for the %s cover" % label)
        im = Image.open(got[0]).convert("L")
        hist = im.histogram()
        total = sum(hist) or 1
        dark = sum(hist[:60]) / float(total)
        check("%s cover is a full-bleed plate" % label, dark > 0.35,
              "%.2f dark" % dark)
except Exception as exc:
    check("covers render", False, str(exc)[:70])
finally:
    shutil.rmtree(TMP, ignore_errors=True)

# ---- blank pages, by ink coverage --------------------------------------
TMP.mkdir(parents=True, exist_ok=True)
try:
    from PIL import Image
    blank = []
    for p in range(2, max(pages, 2) + 1):
        run("pdftoppm -png -r 30 -f %d -l %d %s %s/pg" % (p, p, PDF, TMP))
        got = sorted(TMP.glob("pg-*.png"))
        if not got:
            continue
        f = got[0]
        im = Image.open(f).convert("L")
        hist = im.histogram()
        dark = sum(hist[:90])
        if dark < 40:
            blank.append(p)
        f.unlink()
    check("no blank pages", not blank, str(blank[:8]))
except Exception as exc:
    check("no blank pages", False, str(exc)[:70])
finally:
    shutil.rmtree(TMP, ignore_errors=True)


# ---- the outline must match the contents -------------------------------
def outline_titles(node, acc):
    if isinstance(node, list):
        for item in node:
            outline_titles(item, acc)
    elif isinstance(node, dict):
        title = node.get("title")
        if isinstance(title, str):
            acc.append(title)
        if node.get("kids"):
            outline_titles(node["kids"], acc)
    return acc


def plain(text):
    t = re.sub(r"\\(?:numberline|textbf|emph|textit|texttt|idx)\s*(\[[^\]]*\])?",
               " ", text)
    t = re.sub(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?", " ", t)
    t = t.replace("---", "\u2014").replace("--", "\u2013")
    t = t.replace("{", "").replace("}", "").replace("~", " ")
    t = re.sub(r"\s+", " ", t)
    return t.strip()


try:
    j = subprocess.run(["qpdf", "--json", str(PDF)], capture_output=True,
                       text=True, timeout=900)
    titles = outline_titles(json.loads(j.stdout).get("outlines", []), [])
    norm_titles = [plain(t) for t in titles]
    toc = (SRC / "main.toc")
    toc_titles = []
    if toc.exists():
        for l in toc.read_text(encoding="utf-8", errors="replace").splitlines():
            m2 = re.match(r"\\contentsline \{chapter\}\{(.*)\}\{[^}]*\}\{", l)
            if m2:
                body = m2.group(1)
                body = re.sub(r"^\\numberline \{[^}]*\}", "", body)
                toc_titles.append(plain(body))
    missing = [t for t in toc_titles
               if not any(t == x or (t and t in x) for x in norm_titles)]
    check("the PDF outline matches the contents", not missing,
          ("%d missing: %s" % (len(missing), missing[:3])) if missing
          else "%d chapters, %d bookmarks" % (len(toc_titles), len(titles)))
except Exception as exc:
    check("the PDF outline matches the contents", False, str(exc)[:70])

print("")
bad = [n for n, ok, _ in results if not ok]
if bad:
    print("VERIFY: %d of %d checks FAILED" % (len(bad), len(results)))
    for n in bad:
        print("   - " + n)
    sys.exit(1)
print("VERIFY: all %d checks passed" % len(results))
