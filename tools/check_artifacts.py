"""Run python3 tools/check_artifacts.py [outputs-dir] [--require-release].

Check extracted CI artifacts or local Gradle outputs without unpacking APKs.
This checks archive structure only. It cannot confirm signing or installability.
"""

import argparse
from pathlib import Path
from zipfile import BadZipFile, ZipFile


def inspect(path):
    required = ({"AndroidManifest.xml"} if path.suffix == ".apk" else
                {"BundleConfig.pb", "base/manifest/AndroidManifest.xml"})
    try:
        with ZipFile(path) as archive:
            entries = archive.infolist()
            for name in sorted(required):
                matches = [item for item in entries if item.filename == name]
                if len(matches) != 1 or matches[0].file_size == 0:
                    yield f"{path}: missing, empty or duplicate {name}"
    except (OSError, BadZipFile) as error:
        yield f"{path}: {error}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path,
                        default=Path("android/app/build/outputs"))
    parser.add_argument("--require-release", action="store_true",
                        help="Require an AAB in addition to the APK.")
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error(f"Not a directory: {args.directory}")
    errors = []
    for suffix in (".apk", ".aab"):
        paths = sorted(p for p in args.directory.rglob("*" + suffix) if p.is_file())
        if not paths and (suffix == ".apk" or args.require_release):
            errors.append(f"No {suffix} found in {args.directory}")
        for path in paths:
            errors.extend(inspect(path))
    if errors:
        raise SystemExit("\n".join(errors))
    print("Artifact structure OK. Signing has not been checked.")


if __name__ == "__main__":
    main()
