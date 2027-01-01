#!/bin/sh
# Resolve the book's fonts from the repository rather than from the machine.
# The preamble refers to the faces by name; fontconfig is pointed at fonts/,
# with the system configuration included so that maths and fallback faces
# remain available. Source this file; it exports FONTCONFIG_FILE.

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$ROOT/build/.fccache"
cat > "$ROOT/build/.fonts.conf" <<EOF
<?xml version="1.0"?>
<fontconfig>
  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>
  <dir>$ROOT/fonts</dir>
  <cachedir>$ROOT/build/.fccache</cachedir>
</fontconfig>
EOF
FONTCONFIG_FILE="$ROOT/build/.fonts.conf"
export FONTCONFIG_FILE
fc-cache -f >/dev/null 2>&1 || true
