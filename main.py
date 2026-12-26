#!/usr/bin/env python3
"""Publish the sleeping-in-a-meeting excuse as one checked line.

The bounty gate reads /output/entry.txt and allows 1 to 160 characters
in total, counting the final newline. This script keeps the excuse in
one constant, refuses anything that would break that shape, and only
then swaps a fully written temporary file into place, so a reader can
never observe a half-finished entry.
"""

import os
import tempfile

# The joke itself: caught nodding at the budget slide, the speaker
# bluffs agreement first and admits the ignorance afterwards.
ENTRY = "Sorry, I woke up nodding at the budget slide, so yes, I approve it. I just don't know what it is or what it costs."

DESTINATION = "/output/entry.txt"
# The ceiling covers the excuse plus its terminating newline.
CHARACTER_CEILING = 160


def reject_if_blank(text):
    """An empty excuse, or one made only of spaces, is no entry."""
    if text.strip() == "":
        raise ValueError("the excuse is blank, so there is nothing to submit")


def reject_if_padded(text):
    """Leading or trailing whitespace would waste the tight budget."""
    if text != text.strip():
        raise ValueError("trim the excuse: padding at either end is not allowed")


def reject_if_multiline(text):
    """Line breaks inside the text would turn one line into several."""
    for marker in ("\n", "\r"):
        if marker in text:
            raise ValueError("the excuse must stay on a single line")


def reject_if_control_characters(text):
    """Invisible control bytes have no place in a readable excuse."""
    offenders = [ch for ch in text if ord(ch) < 32 or ord(ch) == 127]
    if offenders:
        codes = ", ".join(str(ord(ch)) for ch in offenders)
        raise ValueError(f"control character(s) present, code(s): {codes}")


def reject_if_too_long(text):
    """Count the newline too, because the gate counts it as well."""
    total = len(text) + 1
    if total > CHARACTER_CEILING:
        raise ValueError(
            f"excuse plus newline is {total} characters, "
            f"over the {CHARACTER_CEILING} character ceiling"
        )


def reject_if_not_plain_text(text):
    """Only a real string can be measured and written as the excuse."""
    if not isinstance(text, str):
        raise TypeError(f"the excuse must be text, not {type(text).__name__}")


def reject_if_double_spaced(text):
    """Repeated spaces look like a typo and burn characters for free."""
    if "  " in text:
        raise ValueError("collapse repeated spaces into single spaces")


def check_entry(text):
    """Run every guard, cheapest and most obvious failures first."""
    reject_if_not_plain_text(text)
    reject_if_blank(text)
    reject_if_double_spaced(text)
    reject_if_padded(text)
    reject_if_multiline(text)
    reject_if_control_characters(text)
    reject_if_too_long(text)


def write_atomically(path, text):
    """Write beside the target, sync it, then rename over the target.

    Staging in the same directory keeps the final rename on one
    filesystem, which is what makes the replacement atomic. On any
    failure the staging file is removed and the old entry survives.
    """
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    descriptor, staging = tempfile.mkstemp(
        dir=folder, prefix=".excuse-", suffix=".part"
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(staging, 0o644)
        os.replace(staging, path)
    except BaseException:
        try:
            os.unlink(staging)
        except FileNotFoundError:
            pass
        raise


def main():
    check_entry(ENTRY)
    write_atomically(DESTINATION, ENTRY)


if __name__ == "__main__":
    main()
