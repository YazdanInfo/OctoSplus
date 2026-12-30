"""Shared helpers for OctoSplus patch scripts. Written, not run here."""
import re
import sys
from pathlib import Path


def parse_args():
    if len(sys.argv) < 2:
        print("usage: patch.py /path/to/base-tree [--apply]")
        raise SystemExit(2)
    return Path(sys.argv[1]), "--apply" in sys.argv[2:]


def replace_in_file(tree: Path, rel: str, pattern: str, repl: str,
                    apply: bool, *, required: bool = True, flags=0) -> bool:
    """Regex-replace in tree/rel. Loud failure if pattern absent."""
    path = tree / rel
    if not path.exists():
        msg = f"NOT FOUND file: {rel}"
        if required:
            print(msg)
            raise SystemExit(1)
        print(msg + " (optional, skipped)")
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    new, n = re.subn(pattern, repl, text, flags=flags)
    if n == 0:
        msg = f"PATTERN NOT FOUND in {rel}: {pattern!r}"
        if required:
            print(msg)
            print("Base tree differs from template — finalize patch by hand.")
            raise SystemExit(1)
        print(msg + " (optional, skipped)")
        return False
    print(f"{rel}: {n} replacement(s)" + ("" if apply else " [dry-run]"))
    if apply:
        path.write_text(new, encoding="utf-8")
    return True


def find_files(tree: Path, glob: str):
    return sorted(tree.glob(glob))
