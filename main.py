#!/usr/bin/env python3
"""Write the entry: one excuse, three escalating things being held up."""

import os
import stat
import tempfile
from pathlib import Path

# The joke turns on scale: two objects you can literally hold, then a
# relationship you can only hold together -- revealed in the final words.
ENTRY = (
    "Sorry I'm late; my neighbor's 'one quick favor' meant holding "
    "a ladder, a flashlight, and eventually his entire marriage together."
)
MIN_CHARS = 1
MAX_CHARS = 200
FILE_MODE = 0o644


def checked_payload(text):
    """Return the UTF-8 payload after enforcing the one-line contract."""
    problems = []
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        problems.append(f"length {len(text)} outside {MIN_CHARS}-{MAX_CHARS}")
    if not text.strip():
        problems.append("line is only whitespace")
    if any(mark in text for mark in ("\n", "\r")):
        problems.append("line contains an internal newline")
    if problems:
        raise ValueError("; ".join(problems))
    return text.encode("utf-8")


def publish(payload, output_dir):
    """Atomically publish entry.txt with mode 0644 inside output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.txt"
    fd, staging = tempfile.mkstemp(
        dir=str(output_dir), prefix=".entry-", suffix=".part"
    )
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(staging, FILE_MODE)
        os.replace(staging, destination)
    except BaseException:
        Path(staging).unlink(missing_ok=True)
        raise
    # Re-assert the mode on the final name in case of umask surprises.
    if stat.S_IMODE(destination.stat().st_mode) != FILE_MODE:
        destination.chmod(FILE_MODE)
    return destination


def main():
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    publish(checked_payload(ENTRY), output_dir)


if __name__ == "__main__":
    main()
