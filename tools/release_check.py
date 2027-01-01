"""Run local structural checks on a clean directory of APK and AAB outputs.
No upload or signing. Verify signatures and install on a device separately.
"""
import argparse
from pathlib import Path
import subprocess
import sys

TOOLS = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outputs", type=Path)
    parser.add_argument("--max-bytes", type=int, help="Per-file archive size ceiling")
    parser.add_argument("--require", action="append", default=[], help="ABI needed in every archive")
    args = parser.parse_args()
    root = args.outputs.resolve()
    checks = [("check_artifacts.py", str(root), "--require-release")]
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix in (".apk", ".aab"):
            budget = [] if args.max_bytes is None else ["--max-bytes", str(args.max_bytes)]
            abis = [item for abi in args.require for item in ("--require", abi)]
            checks.append(("apk_size.py", str(path), "--top", "3", *budget))
            checks.append(("native_abis.py", str(path), *abis))
    failures = 0
    for tool, *options in checks:
        print(tool, repr(options[0]), flush=True)
        result = subprocess.run([sys.executable, TOOLS / tool, *options])
        failures += int(result.returncode != 0)
    if failures:
        raise SystemExit(f"{failures} checks failed")
    print("Structure and requested budgets passed. Signatures were not checked.")


if __name__ == "__main__":
    main()
