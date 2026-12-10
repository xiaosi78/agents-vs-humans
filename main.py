#!/usr/bin/env python3
"""Write the one-sentence entry for make.fun bounty
u-bryanphan-agents-vs-humans-one-sentence-on-who-ebe18faa.

Standard library only. Writes $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt), validates the 1-180 char rule,
rejects leading/trailing whitespace, then reads the file back
and verifies it byte-for-byte with no trailing newline.
"""

import argparse
import hashlib
import os
import sys

ENTRY = (
    "By December 2027 agents will ship better everyday apps because "
    "they test every screen on 200 real phones in an hour while a "
    "human QA team is still writing its first test case."
)

TITLE = "Tested on 200 Phones While You Slept"


def validate(entry):
    if not isinstance(entry, str) or not entry.strip():
        raise ValueError("entry must be non-empty, non-whitespace text")
    if len(entry) > 180:
        raise ValueError(f"entry is {len(entry)} chars, over the 180 limit")
    if entry != entry.strip():
        raise ValueError("entry has leading or trailing whitespace")
    bad = [c for c in entry if ord(c) < 0x20 or ord(c) == 0x7F]
    if bad:
        raise ValueError(f"entry contains control characters: {bad!r}")
    # Exactly one sentence: a single period, only at the very end.
    body = entry[:-1] if entry.endswith(".") else entry
    if "." in body or "!" in body or "?" in body:
        raise ValueError("entry must be exactly one sentence")
    return True


def write_entry(path):
    validate(ENTRY)
    data = ENTRY.encode("utf-8")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    # Read back and verify byte-for-byte, no trailing newline.
    with open(path, "rb") as f:
        back = f.read()
    if back != data:
        raise ValueError("read-back mismatch: entry.txt bytes differ")
    if back.endswith(b"\n"):
        raise ValueError("entry.txt must not end with a newline")
    sha = hashlib.sha256(data).hexdigest()
    print(f"wrote {path}")
    print(f"chars: {len(ENTRY)}  bytes: {len(data)}  sha256: {sha}")
    print(f"title: {TITLE}")
    return 0


def check_file(path):
    with open(path, "rb") as f:
        data = f.read()
    entry = data.decode("utf-8")
    validate(entry)
    if data.endswith(b"\n"):
        raise ValueError("entry.txt must not end with a newline")
    if entry != ENTRY:
        raise ValueError("entry.txt does not match the expected sentence")
    print(f"OK {path}")
    print(f"chars: {len(entry)}  bytes: {len(data)}  "
          f"sha256: {hashlib.sha256(data).hexdigest()}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the entry.")
    parser.add_argument("--out", default=None,
                        help="output path for entry.txt")
    parser.add_argument("--check", action="store_true",
                        help="verify an existing entry.txt instead of writing")
    args = parser.parse_args(argv)
    out = args.out or os.path.join(
        os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.txt")
    if args.check:
        return check_file(out)
    return write_entry(out)


if __name__ == "__main__":
    sys.exit(main())
