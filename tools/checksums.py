"""Write SHA-256 records for handoff. Redirect to SHA256SUMS and use sha256sum -c.
Compare with a trusted copy of the manifest. Checksums do not prove authorship.
"""
import argparse
import hashlib
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifacts", type=Path, nargs="+")
    args = parser.parse_args()
    rows = []
    for path in sorted(set(args.artifacts)):
        if path.suffix not in (".apk", ".aab") or any(c in str(path) for c in "\r\n\\"):
            parser.error("Expected APK/AAB paths without backslashes or line breaks")
        digest = hashlib.sha256()
        try:
            with path.open("rb") as source:
                for chunk in iter(lambda: source.read(1024 * 1024), b""):
                    digest.update(chunk)
        except OSError as error:
            parser.error(str(error))
        rows.append(f"{digest.hexdigest()}  {path}")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
