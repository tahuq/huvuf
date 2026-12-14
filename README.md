# huvuf

Use huvuf when you want iptc caption on image metadata to fail loudly in CI instead of quietly in production.

Iptc caption checks for image metadata (python, single file, no dependencies)

## Documentation

- [Usage](./USAGE.md)
- [Design](./DESIGN.md)
- [Releases](https://github.com/tahuq/huvuf/releases)
- [Wiki](https://github.com/tahuq/huvuf/wiki)

## Setup

```sh
pip install git+https://github.com/tahuq/huvuf
```

Zero dependencies; requires Python 3.10 or newer.

## Quick start

```sh
python -m huvuf sample.exif
```

From code:

```python
from main import run

code = run(["--stop", "sample.exif"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## Command-line options

| Option | Effect |
|---|---|
| `--no-output` | only the exit status matters |
| `--stop` | halt after the first failing check |
| `--json` | emit a JSON array of findings |
| `--first N` | check only the first N tags |
| `--from-stdin` | take input on standard input |

## The problem

Edge cases drive this project. Example one: metadata can leak location and device details when images are shared. Example two: EXIF orientation means stored pixels may be rotated relative to display.

## Checks

- XMP and IPTC can hold conflicting values for the same field.
- EXIF date-times have no time zone unless the offset tags are present.
- GPS coordinates in EXIF are rationals in degrees, minutes and seconds.

## Common questions

**Same input, same output?**
Yes, byte for byte.

**Does it touch the original image metadata?**
Never. Fixes, if requested, go to a new file.


## Reporting issues

Please paste the exact input; most bugs are edge cases.

## Reference

Metadata can leak location and device details when images are shared. EXIF orientation means stored pixels may be rotated relative to display. XMP and IPTC can hold conflicting values for the same field. EXIF date-times have no time zone unless the offset tags are present. GPS coordinates in EXIF are rationals in degrees, minutes and seconds. Resizing tools often drop metadata silently.

## Example run

```
[WARN] huvuf tag=1 metadata can leak location and device details when images ar
[OK] huvuf tag=2 EXIF orientation means stored pixels may be rotated relative
[FIXABLE] huvuf tag=3 XMP and IPTC can hold conflicting values for the same field
[OK] huvuf tag=4 EXIF date-times have no time zone unless the offset tags are
[OK] huvuf tag=5 GPS coordinates in EXIF are rationals in degrees, minutes an
[FIXABLE] huvuf tag=6 resizing tools often drop metadata silently
[FIXABLE] huvuf tag=7 metadata can leak location and device details when images ar
[OK] huvuf tag=8 EXIF orientation means stored pixels may be rotated relative
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Unclear input is flagged rather than interpreted. Everything is a command-line option. Fails closed; options open it up.

## Releases

- No release yet.
