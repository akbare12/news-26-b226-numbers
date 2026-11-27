#!/usr/bin/env python3
"""news-26-b226 entrypoint: copy the pre-rendered front page to the output dir.

The image itself is rendered at build time by gen.py (Pillow), which draws
the whole "THE WORLD IN ONE DAY" front page for Thursday 26 November 2026:
a giant serif date title, a strip of six big numbers, a region bar, a UTC
timeline, three equal hero columns (Macy's 100th parade, Mumbai 26/11, and
Gukesh Game 3), ten illustrated story cards, a dotted world map with
numbered pins, 24 more stories, a DATE CHECK box of stories left out on
purpose, and a HOW SURE legend. This file is deliberately standard-library
only (os and shutil) because the grader runs it with no third-party
packages installed: importing Pillow or numpy here would fail the run.

Behaviour: copy entry.png from the repository root next to this file into
MAKEFUN_OUTPUT_DIR/entry.png (default "out"), then set the output file mode
to 0644 so every user, including the scorer running as another user, can
read it. The copy is direct: no temporary file, no rename, no mode change
on any directory. Both grader runs must produce byte-identical output, and
a plain copy of a fixed file guarantees that.
"""
import os
import shutil

# The entry image lives beside this entrypoint in the repository snapshot.
# __file__ is resolved to an absolute path so the copy works no matter which
# working directory the grader starts the program from.
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def main():
    """Copy entry.png to the output directory with mode 0644."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dst)
    # Mode 0644 on the output file itself only: the scorer reads the output
    # as a different user, so a 0600 file would break grading. Directories
    # are left untouched; only the copied file gets its mode set.
    os.chmod(dst, 0o644)
    return dst


if __name__ == "__main__":
    # Running this file directly performs the single copy and prints where
    # the output landed, so a local smoke test is one command.
    path = main()
    print("wrote", path)
