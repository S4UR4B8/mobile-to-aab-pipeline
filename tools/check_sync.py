"""Compare web output with Android assets after cap sync. Run before Gradle."""
import argparse
from pathlib import Path
from filecmp import cmp


def files(root):
    return {p.relative_to(root) for p in root.rglob("*") if p.is_file() and not p.is_symlink()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("web", type=Path)
    parser.add_argument("assets", type=Path, nargs="?", default=Path("android/app/src/main/assets/public"))
    parser.add_argument("--strict", action="store_true", help="Fail on extra files including plugin output")
    args = parser.parse_args()
    if not args.web.is_dir() or not args.assets.is_dir():
        parser.error("Build and sync both directories first.")
    source, copied = files(args.web), files(args.assets)
    if Path("index.html") not in source:
        parser.error("Web output lacks index.html")
    failed = False
    for path in sorted(source | copied):
        if path not in source:
            print("Extra", repr(str(path)))
            failed |= args.strict
        elif path not in copied or not cmp(args.web / path, args.assets / path, shallow=False):
            print("Missing or stale", repr(str(path)))
            failed = True
    if failed:
        raise SystemExit(1)
    print("Web files match Android assets.")


if __name__ == "__main__":
    main()
