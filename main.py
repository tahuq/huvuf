"""Iptc caption checks for image metadata (python, single file, no dependencies)"""
import sys


NAME = "huvuf"


CAPTION_KEYS = {"caption-abstract", "caption", "description"}
CAPTION_LIMIT = 2000


def split_tag(text):
    if ":" not in text:
        return None, text
    key, value = text.split(":", 1)
    return key.strip().lower(), value


def scan(items, everything):
    seen = {}
    for no, text in everything:
        key, value = split_tag(text)
        if key in CAPTION_KEYS:
            seen.setdefault(key, set()).add(value.strip())
    out = []
    for no, text in items:
        key, value = split_tag(text)
        if key is None:
            out.append((no, "line is not 'Tag: value'"))
        elif key in CAPTION_KEYS:
            if not value.strip():
                out.append((no, "caption is empty"))
            elif len(value.strip()) > CAPTION_LIMIT:
                out.append((no, "caption is longer than %d characters" % CAPTION_LIMIT))
            elif value != " " + value.strip():
                out.append((no, "caption has extra leading or trailing whitespace"))
            if len(seen.get(key, ())) > 1:
                out.append((no, "caption field %s is given with conflicting values" % key))
    return out


def read_source(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def parse_items(text):
    return [(no, line) for no, line in enumerate(text.splitlines(), 1) if line.strip()]


def run(args: list[str]) -> int:
    paths = []
    use_stdin = False
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--from-stdin":
            use_stdin = True
        elif arg == "-" or not arg.startswith("--"):
            paths.append(arg)
        else:
            print(NAME + ": unsupported option " + arg, file=sys.stderr)
            return 2
        i += 1
    if use_stdin:
        paths.append("-")
    if not paths:
        print("usage: python -m %s [options] FILE..." % NAME, file=sys.stderr)
        return 2
    findings = []
    for path in paths:
        try:
            text = read_source(path)
        except (OSError, UnicodeDecodeError) as exc:
            print("%s: cannot read %s: %s" % (NAME, path, exc), file=sys.stderr)
            return 2
        src = "<stdin>" if path == "-" else path
        everything = parse_items(text)
        items = everything
        findings.extend((src, no, msg) for no, msg in sorted(scan(items, everything)))
    for src, no, msg in findings:
        print(f"[huvuf] {src}:{no} {msg}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
