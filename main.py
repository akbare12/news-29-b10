#!/usr/bin/env python3
"""Entry point for Sunday 29 November 2026 — The World in One Day.

Uses Python standard library only (os, shutil). Copies the pre-rendered
entry.png located beside this script to MAKEFUN_OUTPUT_DIR/entry.png.
"""

import os
import shutil


def main() -> None:
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if not os.path.isfile(src):
        raise FileNotFoundError(f"Expected pre-rendered image at {src}")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out") or "out"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()
