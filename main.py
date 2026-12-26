#!/usr/bin/env python3
"""Write the one line meeting excuse entry to /output/entry.txt."""

import os
import tempfile

ENTRY = (
    "Sorry, I woke up nodding at the budget slide, so yes, I approve it. "
    "I just don't know what it is or what it costs."
)
OUTPUT_PATH = "/output/entry.txt"
MAX_CHARACTERS = 160


def validate(entry):
    if not entry.strip():
        raise ValueError("entry must not be blank")
    if entry != entry.strip():
        raise ValueError("entry must not have surrounding whitespace")
    if any(ord(char) < 32 or ord(char) == 127 for char in entry):
        raise ValueError("entry must be a single line without control characters")
    if len(entry) + 1 > MAX_CHARACTERS:
        raise ValueError("entry plus trailing newline exceeds 160 characters")


def main():
    validate(ENTRY)
    output_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(output_dir, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(dir=output_dir, prefix=".entry.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(ENTRY + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp_path, 0o644)
        os.replace(temp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(temp_path)
        except FileNotFoundError:
            pass
        raise


if __name__ == "__main__":
    main()
