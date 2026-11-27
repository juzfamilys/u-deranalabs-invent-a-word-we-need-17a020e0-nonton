#!/usr/bin/env python3
"""Invent a Word We Need: Appnesia.

The whole program does a single job: put one line, exactly as
written here, into ``entry.txt`` inside the output directory the
grader hands us through ``MAKEFUN_OUTPUT_DIR`` (``/output`` when the
variable is not set).

The line is the entry itself: a brand-new word, its part of speech,
and a one-line definition. Nothing is imported beyond the standard
library, and the line is never decorated, wrapped, or given a trailing
newline: the file holds the line and nothing else.
"""

from __future__ import annotations

import os
import sys

# The invented word. "Appnesia" (app + amnesia): the moment you
# unlock your phone and forget why you picked it up. One line,
# 80 characters.
ENTRY = (
    "Appnesia (n.): the moment you unlock your phone and forget "
    "why you picked it up."
)

# The entry is one line, so keep it well under the 200-character
# title-style cap the competition's requirements use.
CHAR_LIMIT = 200

FILENAME = "entry.txt"
DEFAULT_DIR = "/output"


class EntryProblem(Exception):
    """Raised when the entry fails any of the entry rules."""


def _complain(reason: str) -> EntryProblem:
    return EntryProblem(f"entry rejected: {reason}")


def check_entry(line: str) -> None:
    """Refuse any line that is not a clean single line.

    The checks, in order: the string must exist at all, it must not
    start or end with a space, it must not hide a line break anywhere,
    it must fit under the character limit, it must name the word first
    and carry its definition after the colon, and it must finish with
    a full stop.
    """
    if line == "":
        raise _complain("the entry is blank")

    if line.strip() != line:
        raise _complain("there is stray whitespace at the start or end")

    if any(ch in line for ch in ("\n", "\r")):
        raise _complain("the entry spans more than one line")

    if len(line) > CHAR_LIMIT:
        raise _complain(
            f"{len(line)} characters is longer than the {CHAR_LIMIT} allowed"
        )

    if ": " not in line:
        raise _complain("the entry does not separate the word from its definition")

    if not line.endswith("."):
        raise _complain("the entry does not end with a full stop")


def output_path() -> str:
    """Work out where entry.txt should live."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_DIR
    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, FILENAME)


def save_entry(line: str, path: str) -> bytes:
    """Write the line as raw bytes, then prove it landed intact.

    The file is opened in binary mode on purpose: no platform line
    ending, no trailing newline, no encoding surprise. What comes
    back from the disk is compared byte for byte with what was sent.
    """
    payload = line.encode("utf-8")

    with open(path, "wb") as handle:
        handle.write(payload)

    with open(path, "rb") as handle:
        stored = handle.read()

    if stored != payload:
        raise _complain("what was read back is not what was written")

    check_entry(stored.decode("utf-8"))
    return payload


def run(argv: list[str]) -> int:
    if argv == ["--check"]:
        # Dry run: prove the entry passes every rule without
        # touching the filesystem.
        check_entry(ENTRY)
        print(f"entry OK: {len(ENTRY)} characters, one line, ends with a period")
        return 0

    if argv:
        raise _complain(f"unknown arguments: {' '.join(argv)}")

    check_entry(ENTRY)
    path = output_path()
    payload = save_entry(ENTRY, path)
    print(f"{len(payload)} bytes written to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
