#!/usr/bin/env python3
"""Sum up Saturday 28 November 2026's world news in one image.

The entry image is the pre-rendered version-A front page, stored in the
repository at versions/A.png (1024x1024 PNG, "THE WORLD — SATURDAY,
28 NOVEMBER 2026": four main stories on top, each with a big image —
U.S. disables the Iran-blockade ship Pacific Archer; Ukraine's Operation
Bear Trap retakes 14 settlements in Kharkiv; Netanyahu offers Eisenkot
first turn as premier; Myanmar airstrikes / Afghan school blast — plus
four illustrated supporting stories, an "Also:" line and a Markets line).

This program is STANDARD LIBRARY ONLY: it copies that image to the
output path and nothing else. It must run in the grader's pinned
Python 3.13 image, where nothing is installed before it runs, so it
imports no third-party package (no Pillow) and uses no network.

It finds the image by its own location, not by the working directory:
the grader runs it from / with the repository at /bot, so a relative
path would not resolve. Writes /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png). Deterministic: the output bytes are
the image's bytes, so two runs write identical files.
"""

import os
import shutil
import sys

IMAGE = os.path.join("versions", "A.png")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, IMAGE)
    if not os.path.isfile(src):
        print("missing entry image: %s" % src, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out)
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
