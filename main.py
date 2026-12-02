"""Funniest One-Line Programmer Horoscope -- Akun 2 v2 entry (reviser rewrite).

Reviser rewrite of the builder's ``main.py``: same entry bytes, different
code shape. The line is no longer assembled from four flat constants by a
``%`` format string; it is rendered from a labelled fragment table by a
small loop, and the checks (length, single line, digest) live in one
validator instead of two helpers. Behaviour is unchanged: the program
writes exactly one line plus a trailing newline to
``$MAKEFUN_OUTPUT_DIR/entry.txt`` (default ``/output/entry.txt``) and
refuses to write anything else. Standard library only.
"""

import hashlib
import os

# Pinned digest of the exact bytes written (line + trailing newline).
# Any change to a fragment below makes the validator fail loudly.
EXPECTED_SHA256 = "c433ffb8fd0c245c7f32031118dd1e1827ff9f6fb6d2dcec194b3a512726ceae"
CHAR_LIMIT = 159
OUTPUT_ENV = "MAKEFUN_OUTPUT_DIR"
DEFAULT_OUTPUT_DIR = "/output"

# Labelled fragments, in order. The renderer treats the "sign" fragment
# specially (it takes the colon); every other fragment is joined with a
# single space, so the rendered line is exactly:
# Virgo: Mercury promises your pull request will be approved today -- by the
# reviewer who wrote the bug you are fixing.  (the "--" here stands for the
# single em-dash character U+2014 used in the "dash" fragment below)
FRAGMENTS = [
    ("sign", "Virgo"),
    ("forecast", "Mercury promises your pull request will be approved today"),
    ("dash", "\u2014"),
    ("punchline", "by the reviewer who wrote the bug you are fixing."),
]


def build_line(table):
    """Render the entry line from the labelled fragment table."""
    rendered = []
    for label, text in table:
        if label == "sign":
            rendered.append(text + ":")
        else:
            rendered.append(text)
    return " ".join(rendered)


def digest_of(line):
    """SHA-256 hex digest of the bytes that will be written (line + newline)."""
    return hashlib.sha256((line + "\n").encode("utf-8")).hexdigest()


def check_entry(line):
    """One validator for every gate: length, single line, digest."""
    if not 1 <= len(line) <= CHAR_LIMIT:
        raise ValueError(
            "entry must be 1-%d characters, got %d" % (CHAR_LIMIT, len(line))
        )
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    digest = digest_of(line)
    if digest != EXPECTED_SHA256:
        raise ValueError("entry digest mismatch: got %s" % digest)
    return line


def output_dir():
    """Output directory from the environment, defaulting to /output."""
    return os.getenv(OUTPUT_ENV, DEFAULT_OUTPUT_DIR)


def save_line(directory, line):
    """Write the validated line plus trailing newline, mode 0644."""
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line + "\n")
    os.chmod(path, 0o644)
    return path


def run():
    """Build, validate, then write the entry; return process exit code."""
    save_line(output_dir(), check_entry(build_line(FRAGMENTS)))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
