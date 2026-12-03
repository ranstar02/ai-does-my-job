"""ai-does-my-job — entry for the make.fun competition
"One-Line Office Joke Laugh-Off" (slug:
u-pucuys-one-line-office-joke-laugh-off-6a6d93c1).

The program writes one original office-life joke to /output/entry.txt
(falling back to <cwd>/output/entry.txt), exactly as the harness
program/v1 expects. The gate requires UTF-8 text of 1-200 characters,
not whitespace-only.
"""

import os
import sys

ENTRY = "The office AI now writes my status updates, attends my meetings, and still has no idea what I do all day."

PRIMARY_PATH = "/output/entry.txt"
FALLBACK_PATH = os.path.join(os.getcwd(), "output", "entry.txt")


def validate(text):
    """Check the entry against the gate rules (explicit checks, not assert)."""
    if not isinstance(text, str):
        raise ValueError("entry is not a string")
    if len(text) < 1 or len(text) > 200:
        raise ValueError(
            "entry must be 1-200 characters, got %d" % len(text)
        )
    if text.strip() == "":
        raise ValueError("entry must not be whitespace-only")
    if "\n" in text:
        raise ValueError("entry must be a single line: contains a newline character (\\n)")
    if "\r" in text:
        raise ValueError("entry must be a single line: contains a carriage return character (\\r)")


def write_entry(path):
    """Write ENTRY atomically to path, verifying a round-trip read."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = path + ".tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8", newline="") as f:
            f.write(ENTRY)
        with open(tmp_path, "r", encoding="utf-8", newline="") as f:
            back = f.read()
        if back != ENTRY:
            raise ValueError("round-trip check failed: file differs from ENTRY")
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        raise


def main():
    validate(ENTRY)
    failures = []
    written_path = None
    for candidate in (PRIMARY_PATH, FALLBACK_PATH):
        try:
            write_entry(candidate)
            written_path = candidate
            break
        except Exception as exc:  # keep trying the fallback path
            failures.append("%s: %s" % (candidate, exc))
    if written_path is None:
        sys.stderr.write("Failed to write entry to any path:\n")
        for failure in failures:
            sys.stderr.write("  - %s\n" % failure)
        return 1
    print(ENTRY)
    print("Characters: %d" % len(ENTRY))
    print("Written to: %s" % written_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
