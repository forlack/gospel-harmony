#!/usr/bin/env bash
# Download the source documents the build pipeline needs (~85 MB), none of which are
# committed to this repository. Safe to re-run: existing files are left alone.
set -euo pipefail
cd "$(dirname "$0")/.."

get() {  # get <url> <destination>
  if [ -f "$2" ]; then echo "  have $2"; return; fi
  echo "  fetching $2"
  curl -fsSL -o "$2" "$1"
}

unpack() {  # unpack <url> <zip> <directory>
  if [ -d "$3" ]; then echo "  have $3/"; return; fi
  get "$1" "$2"
  mkdir -p "$3" && unzip -oq "$2" -d "$3" && rm -f "$2"
}

echo "Harmony source: Sutherland's parallel gospels PDF"
get https://ebible.org/eng-web/helps/ParallelGospels.pdf ParallelGospels.pdf

echo "Bible texts (USFM, public domain, from eBible.org)"
unpack https://ebible.org/Scriptures/eng-kjv_usfm.zip kjv.zip kjv-usfm
unpack https://ebible.org/Scriptures/engbsb_usfm.zip   bsb.zip bsb-usfm

echo "Extracting text layers from the PDF"
[ -f pg-layout.txt ] || pdftotext -layout ParallelGospels.pdf pg-layout.txt
[ -f pg-bbox.xml ]   || pdftotext -bbox-layout ParallelGospels.pdf pg-bbox.xml

echo
echo "Done. Now run:"
echo "  python3 build/parse_toc.py && python3 build/parse_usfm.py \\"
echo "    && python3 build/extract_rows.py && python3 build/compile.py \\"
echo "    && python3 build/build_site.py"
