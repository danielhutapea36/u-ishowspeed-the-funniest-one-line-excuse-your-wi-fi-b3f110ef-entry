#!/usr/bin/env python3
"""Write one funny line: the Wi-Fi router's excuse for dropping.

The competition gate requires /output/entry.txt to be UTF-8 text of
1 to 200 characters, not only whitespace. This program writes a single
deterministic line in the router's own voice, validates it against that
gate (plus the brief's one-line rule) before writing, and proves the
write with a byte-for-byte read-back.
"""

import os
import sys

LINE = (
    "I didn't drop you, I fainted: forty-one devices were shouting "
    "through my 2.4GHz band at once, and then the printer asked for "
    "a firmware update."
)

MAX_CHARS = 200


def validate(text):
    """Raise ValueError unless text passes the gate and the brief."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry must be 1 to {MAX_CHARS} characters")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be one line")
    # Reject control characters (tab included: one spoken line needs none).
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        raise ValueError("entry must not contain control characters")
    text.encode("utf-8")  # must be encodable as UTF-8
    return text


def output_path():
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(directory, "entry.txt")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ["--self-test"]:
        return self_test()
    if argv:
        print(f"usage: {sys.argv[0]} [--self-test]", file=sys.stderr)
        return 2

    text = validate(LINE)
    data = text.encode("utf-8")
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp_path = path + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)

    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        print("read-back mismatch", file=sys.stderr)
        return 1
    # Re-run the gate on what actually landed on disk, decoded as UTF-8,
    # so a truncated or re-encoded write can never slip through silently.
    validate(written.decode("utf-8"))
    print(text)
    return 0


def self_test():
    good = [LINE, "x", "a" * MAX_CHARS, "  padded but valid  "]
    bad = ["", "   ", "a" * (MAX_CHARS + 1), "two\nlines", "carriage\rreturn",
           "tab\there", "bell\x07here"]
    for text in good:
        validate(text)
    for text in bad:
        try:
            validate(text)
        except ValueError:
            continue
        print(f"self-test failed: accepted {text!r}", file=sys.stderr)
        return 1
    print(f"self-test ok: {len(good) + len(bad)} cases, line is {len(LINE)} chars")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
