"""The 2 AM Fridge Excuse — a one-line entry.

A smart fridge, confronted at 2 AM over the missing snacks, shifts the
blame to the only suspect who was awake: the person asking.
"""

import os
from pathlib import Path

LINE = "I kept them cold; you committed the snack crime at 2 AM."


def candidate_dirs():
    """Yield the places an entry file may be expected, best first."""
    seen = set()
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    for raw in (env_dir, "/output", "output"):
        if not raw:
            continue
        path = Path(raw)
        key = str(path)
        if key not in seen:
            seen.add(key)
            yield path


def write_entry():
    """Write the single line to entry.txt wherever output is accepted."""
    written = []
    for directory in candidate_dirs():
        try:
            directory.mkdir(parents=True, exist_ok=True)
            target = directory / "entry.txt"
            target.write_text(LINE + "\n", encoding="utf-8")
            written.append(target)
        except OSError:
            continue
    if not written:
        raise SystemExit("could not write entry.txt to any output directory")
    return written


def main():
    words = LINE.split()
    assert 0 < len(words) < 15, "the excuse must stay under fifteen words"
    assert len(LINE) <= 100, "the excuse must stay within one hundred characters"
    write_entry()
    print(LINE)


if __name__ == "__main__":
    main()
