# base-converter-cli

A tiny, dependency-free Python CLI that converts integers between any bases from 2 to 36.

## Features

- Convert between any two bases from 2 to 36 (`--from`, `--to`)
- Auto-detects `0b`, `0o` and `0x` prefixes
- Handles negative numbers and `_` digit separators (`1_000_000`)
- `--all` prints a binary / octal / decimal / hex table, with grouped binary digits
- `--upper` for upper-case letter digits
- Clear error messages and a non-zero exit code for invalid input
- Unit tests using only the standard library

## Usage

```bash
python baseconv.py 255 --to 16            # ff
python baseconv.py 0xff --to 2            # 11111111
python baseconv.py zz --from 36           # 1295
python baseconv.py 0b1010 0o17 0x1f       # 10, 15, 31 (one per line)
python baseconv.py 42 --all
#  42
#   bin  10_1010
#   oct  52
#   dec  42
#   hex  2a
```

## Run the tests

```bash
python -m unittest -v
```

## Tech

Python 3.8+ standard library only (`argparse`, `unittest`).
