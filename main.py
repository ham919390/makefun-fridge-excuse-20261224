"""The 2 AM Fridge Excuse — a one-line entry.

A smart fridge, confronted at 2 AM over the missing snacks, shifts the
blame to the only suspect who was awake: the person asking.

Running this module validates the excuse against the competition limits
(one line, under fifteen words, at most one hundred characters), writes it
to ``entry.txt`` in every writable output directory, and prints it.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

LINE = "I kept them cold; you committed the snack crime at 2 AM."

MAX_WORDS = 14  # the excuse must stay under fifteen words
MAX_CHARS = 100
ENTRY_NAME = "entry.txt"


def validate_line(line: str) -> str:
    """Return ``line`` unchanged, or raise ValueError if it breaks a rule.

    Explicit checks are used instead of ``assert`` so validation still runs
    when Python is invoked with ``-O``.
    """
    if not line or line != line.strip():
        raise ValueError("the excuse must be non-empty with no padding")
    if "\n" in line or "\r" in line:
        raise ValueError("the excuse must be a single line")
    words = line.split()
    if not 0 < len(words) <= MAX_WORDS:
        raise ValueError(
            f"the excuse must be 1-{MAX_WORDS} words, got {len(words)}"
        )
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"the excuse must be at most {MAX_CHARS} characters, "
            f"got {len(line)}"
        )
    return line


def candidate_dirs() -> list[Path]:
    """Return the places an entry file may be expected, best first.

    The grader-provided ``MAKEFUN_OUTPUT_DIR`` comes first, then the
    conventional ``/output`` mount, then a local ``output`` folder so the
    program also works when run by hand. Duplicates (including the same
    directory spelled two ways) are dropped.
    """
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    ordered: list[Path] = []
    seen: set[str] = set()
    for raw in (env_dir, "/output", "output"):
        if not raw:
            continue
        path = Path(raw).expanduser()
        key = os.path.normpath(os.path.abspath(path))
        if key not in seen:
            seen.add(key)
            ordered.append(path)
    return ordered


def write_entry_file(directory: Path, payload: str) -> Path:
    """Atomically write ``payload`` to ``entry.txt`` inside ``directory``.

    The text goes to a temporary file in the same directory first and is
    then moved into place with ``os.replace``, so a reader never sees a
    half-written entry. The result is read back and compared before the
    path is reported as written.
    """
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / ENTRY_NAME
    fd, tmp_name = tempfile.mkstemp(
        dir=directory, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
        # mkstemp creates mode 0600; make the entry world-readable like a
        # plain write would, in case the grader reads it as another user.
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    if target.read_text(encoding="utf-8") != payload:
        raise OSError(f"verification failed after writing {target}")
    return target


def write_entry(line: str) -> list[Path]:
    """Write the line to ``entry.txt`` wherever output is accepted.

    Every candidate directory is attempted; unwritable ones (for example
    ``/output`` on a machine without that mount) are skipped. Only if no
    directory accepts the entry is the run treated as a failure, and the
    individual errors are included in the message.
    """
    payload = line + "\n"
    written: list[Path] = []
    errors: list[str] = []
    for directory in candidate_dirs():
        try:
            written.append(write_entry_file(directory, payload))
        except OSError as exc:
            errors.append(f"{directory}: {exc}")
    if not written:
        detail = "; ".join(errors) if errors else "no candidate directories"
        raise SystemExit(f"could not write {ENTRY_NAME} anywhere ({detail})")
    return written


def main() -> None:
    line = validate_line(LINE)
    write_entry(line)
    print(line)


if __name__ == "__main__":
    main()
