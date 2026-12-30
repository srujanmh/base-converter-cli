#!/usr/bin/env python3
"""baseconv - convert integers between any bases from 2 to 36.

Examples:
    python baseconv.py 255 --from 10 --to 16      # -> ff
    python baseconv.py 0xff --to 2                # -> 11111111
    python baseconv.py 42 --all                   # bin / oct / dec / hex table
"""
from __future__ import annotations

import argparse
import sys

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"
PREFIXES = {"0b": 2, "0o": 8, "0x": 16}


class ConversionError(ValueError):
    """Raised when a value cannot be parsed or a base is invalid."""


def _check_base(base: int) -> None:
    if not isinstance(base, int) or not 2 <= base <= 36:
        raise ConversionError(f"base must be an integer from 2 to 36, got {base!r}")


def parse(text: str, base: int | None = None) -> int:
    """Parse *text* into an int.

    If *base* is None, a 0b/0o/0x prefix selects the base (default 10).
    Underscores are allowed as digit separators, and a leading '-' is accepted.
    """
    s = text.strip().lower().replace("_", "")
    negative = s.startswith("-")
    if negative or s.startswith("+"):
        s = s[1:]

    prefix = s[:2]
    if prefix in PREFIXES:
        prefixed_base = PREFIXES[prefix]
        if base is not None and base != prefixed_base:
            raise ConversionError(f"prefix {prefix!r} conflicts with --from {base}")
        base = prefixed_base
        s = s[2:]
    if base is None:
        base = 10
    _check_base(base)

    if not s:
        raise ConversionError(f"no digits in {text!r}")

    value = 0
    for ch in s:
        digit = DIGITS.find(ch)
        if digit == -1 or digit >= base:
            raise ConversionError(f"invalid digit {ch!r} for base {base} in {text!r}")
        value = value * base + digit
    return -value if negative else value


def to_base(value: int, base: int) -> str:
    """Render integer *value* in *base* (lower-case digits, '-' for negatives)."""
    _check_base(base)
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    n = abs(value)
    out = []
    while n:
        n, r = divmod(n, base)
        out.append(DIGITS[r])
    return sign + "".join(reversed(out))


def group(digits: str, size: int, sep: str = "_") -> str:
    """Group digits from the right, e.g. group('11111111', 4) -> '1111_1111'."""
    sign = "-" if digits.startswith("-") else ""
    body = digits.lstrip("-")
    chunks = []
    while body:
        chunks.append(body[-size:])
        body = body[:-size]
    return sign + sep.join(reversed(chunks))


def table(value: int) -> list[tuple[str, str]]:
    """The common representations of *value*."""
    return [
        ("bin", group(to_base(value, 2), 4)),
        ("oct", to_base(value, 8)),
        ("dec", f"{value:,}"),
        ("hex", to_base(value, 16)),
    ]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="baseconv",
        description="Convert integers between bases 2-36.",
    )
    p.add_argument("values", nargs="+", help="numbers to convert (0b/0o/0x prefixes ok)")
    p.add_argument("-f", "--from", dest="src", type=int, help="input base (default: auto)")
    p.add_argument("-t", "--to", dest="dst", type=int, default=10, help="output base (default 10)")
    p.add_argument("-a", "--all", action="store_true", help="show bin/oct/dec/hex table")
    p.add_argument("-u", "--upper", action="store_true", help="upper-case letter digits")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        for raw in args.values:
            value = parse(raw, args.src)
            if args.all:
                width = max(len(raw), 3)
                print(f"{raw:>{width}}")
                for name, rendered in table(value):
                    print(f"  {name}  {rendered.upper() if args.upper else rendered}")
            else:
                out = to_base(value, args.dst)
                print(out.upper() if args.upper else out)
    except ConversionError as exc:
        print(f"baseconv: error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
