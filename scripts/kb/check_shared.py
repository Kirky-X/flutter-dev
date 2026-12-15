"""Read-only check of vendored KB releases. No consumer is imported or changed.

From flutter-dev:
    python3 -m scripts.kb.check_shared ../hap-dev ../element-dev
Pass the actual skill roots if these repositories are not siblings.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
BUNDLE = ("_shared.py", "tests/test_shared_core.py")


def compare(root: Path) -> list[str]:
    errors = []
    for name in BUNDLE:
        source, copy = SOURCE / name, root / "scripts/kb" / name
        try:
            if copy.is_symlink() or not copy.resolve().is_relative_to(root.resolve()):
                errors.append(f"{copy}: expected a local file, not a link")
            elif source.samefile(copy):
                errors.append(f"{copy}: expected an independent copy")
            elif source.read_text(encoding="utf-8") != copy.read_text(encoding="utf-8"):
                errors.append(f"{copy}: release mismatch")
        except (OSError, UnicodeError, RuntimeError) as exc:
            errors.append(f"{copy}: {exc}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", nargs="+", type=Path, help="consumer skill roots")
    errors = [issue for root in parser.parse_args().roots for issue in compare(root)]
    for issue in errors:
        print(issue, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
