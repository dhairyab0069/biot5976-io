#!/usr/bin/env python3
"""Assemble index.html and style.css from their source modules.

The page is served static from GitHub Pages, so what ships must be ONE html file and ONE
stylesheet -- no imports to resolve, no fetch() that would break `file://`. The sources are
split so they stay editable:

    sections/*.html   ->  index.html
    css/*.css         ->  style.css

Concatenated in filename order, which is why they carry numeric prefixes. Nothing is
transformed -- the build is a join, so a partial reads exactly as it will ship. JS is not
built: js/*.js are loaded with <script src>.

    python3 build_io_page.py            # build
    python3 build_io_page.py --check    # verify no drift, write nothing (CI)

EDIT THE PARTIALS, NOT THE OUTPUT. Charts are injected into the PARTIALS, between
<!-- chart:NAME --> and <!-- /chart:NAME --> markers (make_charts.py for the benchmark's own
figures), then rebuilt here. An empty marker pair is a slot for a chart still to come.
"""
import argparse
import glob
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TARGETS = [
    (os.path.join(ROOT, "sections", "*.html"),
     os.path.join(ROOT, "index.html")),
    (os.path.join(ROOT, "css", "*.css"),
     os.path.join(ROOT, "style.css")),
]


def assemble(pattern):
    parts = sorted(glob.glob(pattern))
    if not parts:
        sys.exit(f"no source modules matched {pattern}")
    sep = "\n" if pattern.endswith(".css") else ""
    return sep.join(open(p, encoding="utf-8").read() for p in parts), parts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="fail if the committed output differs from a fresh build")
    a = ap.parse_args()

    drift = False
    for pattern, out in TARGETS:
        built, parts = assemble(pattern)
        current = open(out, encoding="utf-8").read() if os.path.exists(out) else None
        rel = os.path.relpath(out, ROOT)
        if a.check:
            if built != current:
                drift = True
                print(f"  DRIFT  {rel}: built {len(built)} bytes, committed "
                      f"{len(current) if current is not None else 0}")
            else:
                print(f"  ok     {rel}  ({len(parts)} modules, {len(built)} bytes)")
        else:
            if built == current:
                print(f"  unchanged  {rel}  ({len(parts)} modules)")
            else:
                open(out, "w", encoding="utf-8").write(built)
                print(f"  wrote      {rel}  ({len(parts)} modules, {len(built)} bytes)")
    if a.check and drift:
        sys.exit("build output is stale -- run build_io_page.py")


if __name__ == "__main__":
    main()
