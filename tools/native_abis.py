"""List bundled native libraries and check required ABIs per module and library."""
import argparse
from collections import defaultdict
import re
from zipfile import ZipFile, BadZipFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--require", action="append", default=[], metavar="ABI")
    args = parser.parse_args()
    libraries = defaultdict(set)
    try:
        with ZipFile(args.archive) as archive:
            for path in archive.namelist():
                match = re.fullmatch(r"([^/]+/)?lib/([^/]+)/([^/]+\.so)", path)
                if match:
                    module, abi, library = match.groups()
                    libraries[(module or "") + library].add(abi)
    except (OSError, BadZipFile) as exc:
        parser.error(str(exc))
    if not libraries:
        print("No native libraries found")
    failed = False
    for name, abis in sorted(libraries.items()):
        print(repr(name), sorted(abis))
        missing = set(args.require) - abis
        if missing:
            print("  Missing:", sorted(missing))
            failed = True
    if failed or (args.require and not libraries):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
