#!/usr/bin/env python3
"""Ship the bundled popup line to the grader's output folder.

The artefact for this entry is the single sentence stored in
entry.txt alongside this script.  The grader executes this file
from a read-only mount in a minimal Python image, so the job here
is deliberately narrow: place an identical copy of that file where
MAKEFUN_OUTPUT_DIR points (falling back to /output), then prove
the copy is faithful and within the size limit the scorer applies.

Only os and shutil are used; nothing is written beside the script.
"""

import os
import shutil

# Resolve the source relative to this file, never the working dir,
# because the grader launches with CWD=/.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_PATH = os.path.join(BASE_DIR, "entry.txt")
OUTPUT_NAME = "entry.txt"
MIN_CHARS = 1
MAX_CHARS = 199


def destination():
    """Return the full path the entry should be written to."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, OUTPUT_NAME)


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def check_text(raw):
    """Decode as UTF-8 and enforce the 1-199 character gate.

    A decode failure is reported with the offending byte offset so
    a broken entry can be diagnosed from the grader log alone.
    """
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SystemExit(
            "entry.txt is not valid UTF-8 (byte %d: %s)" % (exc.start, exc.reason)
        )
    count = len(decoded)
    if count < MIN_CHARS or count > MAX_CHARS or not decoded.strip():
        raise SystemExit(
            "entry length %d is outside the allowed %d-%d characters"
            % (count, MIN_CHARS, MAX_CHARS)
        )
    return decoded


def run():
    target = destination()
    shutil.copyfile(SOURCE_PATH, target)
    os.chmod(target, 0o644)

    # Byte-for-byte confirmation that the copy survived intact.
    if read_bytes(target) != read_bytes(SOURCE_PATH):
        raise SystemExit("copied entry.txt differs from the bundled original")

    text = check_text(read_bytes(target))
    print("entry.txt ready: %d chars at %s" % (len(text), target))


if __name__ == "__main__":
    run()
