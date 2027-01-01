"""Compare two build archives by compressed size. No extraction required."""
import argparse
from collections import Counter
from zipfile import ZipFile, BadZipFile


def sizes(path):
    result = Counter()
    with ZipFile(path) as archive:
        for entry in archive.infolist():
            if not entry.is_dir():
                result[entry.filename] += entry.compress_size
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    args = parser.parse_args()
    try:
        old, new = sizes(args.before), sizes(args.after)
    except (OSError, BadZipFile) as exc:
        parser.error(str(exc))
    changes = [(new[k] - old[k], k) for k in old.keys() | new.keys()]
    print("Compressed payload delta (bytes):", sum(new.values()) - sum(old.values()))
    for delta, name in sorted(changes, key=lambda row: (-abs(row[0]), row[1])):
        if delta or name not in old or name not in new:
            state = "added" if name not in old else "removed" if name not in new else "changed"
            print(f"{delta:+12} {state} {name!r}")


if __name__ == "__main__":
    main()
