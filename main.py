"""Gold or Bitcoin: one line, one year out.

One year from now, nothing about the old rivalry has changed — it has
only settled into its natural shape. Gold is the quiet survivor: it does
not shout, it does not crash, it just endures, and that endurance is what
keeps the crown on its head. Bitcoin is the loud one: every rally, every
dip, every wild swing pulls the cameras and the conversation toward it.
The line still splits the honours — gold keeps the crown, Bitcoin steals
the headlines — but after a week in which Bitcoin crashed 15% in a day
while gold held near its highs, it picks a side: patience beats drama,
so back the crown.

This script holds that one line, validates it, and writes it to
``/output/entry.txt`` (falling back to ``./output/entry.txt`` when the
absolute path is unavailable), then reads it back to confirm the file
contains exactly what was intended.
"""

from __future__ import annotations

import os

ENTRY_LINE = (
    "One year out: gold keeps the crown, Bitcoin steals the headlines. "
    "After a 15% crash, patience beats drama — back the crown."
)

MAX_CHARS = 140


def validate_line(line: str) -> str:
    """Check the entry line: non-empty, not whitespace-only, UTF-8, <=140 chars."""
    if not line:
        raise ValueError("entry line must not be empty")
    if not line.strip():
        raise ValueError("entry line must not be whitespace-only")
    line.encode("utf-8")  # raises UnicodeEncodeError if not encodable
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    return line


def write_entry(line: str) -> str:
    """Write the validated line and read it back to verify it matches."""
    validate_line(line)
    last_error: Exception | None = None
    for base in ("/output", "./output"):
        path = os.path.join(base, "entry.txt")
        try:
            os.makedirs(base, exist_ok=True)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(line)
            # The bytes on disk are the entry itself, so they must pass the
            # same gate as the line: read them back raw, reject any trailing
            # newline byte, and re-validate the decoded text.
            with open(path, "rb") as handle:
                raw = handle.read()
            if raw.endswith(b"\n"):
                raise ValueError(
                    f"entry file {path} ends with a trailing newline byte"
                )
            stored = raw.decode("utf-8")
            if stored != line:
                raise ValueError(f"read-back mismatch in {path}")
            validate_line(stored)
            return path
        except Exception as exc:  # noqa: BLE001 - fall back to the next location
            last_error = exc
    raise RuntimeError(f"could not write entry: {last_error}")


def main() -> None:
    path = write_entry(ENTRY_LINE)
    print(f"Wrote entry to {path} ({len(ENTRY_LINE)} chars):")
    print(ENTRY_LINE)


if __name__ == "__main__":
    main()
