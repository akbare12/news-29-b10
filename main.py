"""Entry point for news-image-20261129 (Sunday 29 November 2026).

Standard library only: copies the pre-rendered entry.png shipped in this
repository to $MAKEFUN_OUTPUT_DIR/entry.png. Runs with no network, in a
read-only repository, from any working directory. The copy is byte-exact,
so the two grader runs produce identical output.
"""
import os
import shutil


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        raise FileNotFoundError("entry.png missing next to main.py: " + src)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    return dst


if __name__ == "__main__":
    main()
