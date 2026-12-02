"""Funniest One-Line Programmer Horoscope -- v2 entry by @wantorieta15 (Akun 2).

The entry line is assembled from named fragments and checked (length +
SHA-256 digest) before it is written to ``$MAKEFUN_OUTPUT_DIR/entry.txt``
(default ``/output/entry.txt``). Pure Python standard library: no network,
no secrets, no third-party dependencies.

v2 differs from v1 (Scorpio / Friday deploy / on-call teammate) in sign,
angle and punchline: Virgo, a code-review forecast, and the twist that the
approving reviewer wrote the bug being fixed.
"""

import hashlib
import os

# --- Named fragments of the entry line -------------------------------------
SIGN = "Virgo"
FORECAST = "Mercury promises your pull request will be approved today"
EM_DASH = "\u2014"
PUNCHLINE = "by the reviewer who wrote the bug you are fixing."

# Digest of the exact bytes written (line + trailing newline), pinned so a
# silent change to any fragment fails loudly instead of submitting wrong text.
EXPECTED_SHA256 = "c433ffb8fd0c245c7f32031118dd1e1827ff9f6fb6d2dcec194b3a512726ceae"
MAX_CHARS = 159


def assemble():
    """Build the one-line horoscope from its named fragments."""
    return "%s: %s %s %s" % (SIGN, FORECAST, EM_DASH, PUNCHLINE)


def validate_length(text):
    """The gate wants UTF-8 text of 1 to 159 characters, a single line."""
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError("entry must be 1-159 characters, got %d" % len(text))
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    return text


def verify_digest(text):
    """The written bytes (line + newline) must match the pinned digest."""
    digest = hashlib.sha256((text + "\n").encode("utf-8")).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("entry digest mismatch: got %s" % digest)
    return digest


def resolve_output_dir():
    """Output directory from the environment, defaulting to /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def write_entry(directory, text):
    """Write the validated line (plus trailing newline) to entry.txt."""
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text + "\n")
    os.chmod(path, 0o644)
    return path


def main():
    text = validate_length(assemble())
    verify_digest(text)
    write_entry(resolve_output_dir(), text)


if __name__ == "__main__":
    main()
