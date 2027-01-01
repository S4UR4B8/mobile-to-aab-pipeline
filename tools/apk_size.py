"""Report archive bytes and the largest compressed entries in an APK or AAB."""
import argparse
from pathlib import Path
from zipfile import ZipFile, BadZipFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--max-bytes", type=int, help="Exit 1 above this file size")
    args = parser.parse_args()
    if args.top < 1 or (args.max_bytes is not None and args.max_bytes < 0):
        parser.error("Expected positive top count and nonnegative size budget")
    try:
        size = args.archive.stat().st_size
        with ZipFile(args.archive) as archive:
            entries = [i for i in archive.infolist() if not i.is_dir()]
    except (OSError, BadZipFile) as exc:
        parser.error(str(exc))
    print(f"Archive: {size} bytes. Entry sizes exclude ZIP overhead.")
    for entry in sorted(entries, key=lambda i: -i.compress_size)[:args.top]:
        print(f"{entry.compress_size:>12} {entry.filename!r}")
    if args.max_bytes is not None and size > args.max_bytes:
        raise SystemExit("Archive exceeds size budget")


if __name__ == "__main__":
    main()
