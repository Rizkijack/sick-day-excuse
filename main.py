#!/usr/bin/env python3
"""Hand-in for make.fun's "One Line: The Funniest Excuse for Calling in Sick".

This is a program/v1 entry: the whole deliverable is one text, written to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output). The text is a single line,
the funniest excuse for calling in sick to work, and the competition's gate
accepts it only as UTF-8 text of 1 to 160 characters that is not all white
space -- so this program checks the line before writing it, writes it
atomically, reads the file back and checks what actually landed on disk. A
run that exits 0 has proven the gate would accept the file it wrote.

Usage:
    python3 main.py            write entry.txt to the output directory
    python3 main.py --check    validate the line only, write nothing
    python3 main.py --print    print the line to stdout, write nothing
"""

import os
import sys
import tempfile

# One line, at most 160 characters: the funniest excuse for calling in sick.
EXCUSE = (
    "I'm calling in sick: I have a fever of 101, a manager who says "
    "'we're a family', and a doctor who says I should quarantine from both."
)

MIN_CHARS = 1
MAX_CHARS = 160


def output_dir():
    """The grader's /output, or whatever MAKEFUN_OUTPUT_DIR stands in for it."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def validate(text):
    """The reason the gate would refuse `text`, or None when it would pass."""
    if not text.strip():
        return "it is only white space"
    if "\n" in text or "\r" in text:
        return "it is more than one line"
    length = len(text)
    if length < MIN_CHARS or length > MAX_CHARS:
        return f"it is {length} characters, outside {MIN_CHARS}..{MAX_CHARS}"
    try:
        text.encode("utf-8")
    except UnicodeError:
        return "it is not UTF-8 text"
    return None


def write_atomically(path, text):
    """Write `text` to `path` through a temp file in the same folder."""
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix="entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    # The grader reads the output folder as another user than the program's:
    # a file left as mkstemp made it (0600) is not readable, and the run fails.
    os.chmod(path, 0o644)


def main(argv):
    if "--print" in argv:
        print(EXCUSE)
        return 0

    problem = validate(EXCUSE)
    if problem:
        print(f"refusing to write: {problem}", file=sys.stderr)
        return 1
    if "--check" in argv:
        print(f"ok: {len(EXCUSE)} characters")
        return 0

    path = os.path.join(output_dir(), "entry.txt")
    write_atomically(path, EXCUSE)
    with open(path, encoding="utf-8", newline="") as fh:
        landed = fh.read()
    problem = validate(landed)
    if problem:
        print(f"read-back refused: {problem}", file=sys.stderr)
        return 1
    if landed != EXCUSE:
        print("read-back differs from what was written", file=sys.stderr)
        return 1
    print(f"wrote {len(landed)} characters to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
