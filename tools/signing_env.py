"""Check signing variable presence in a trusted CI job. No values are printed.
Export secrets to the step environment. Use --release to require all four.
Presence alone cannot validate the keystore, password or signing certificate.
"""
import argparse
import os

NAMES = ("ANDROID_KEYSTORE_BASE64", "KEYSTORE_PASSWORD", "KEY_ALIAS", "KEY_PASSWORD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true")
    args = parser.parse_args()
    missing = [key for key in NAMES if not os.environ.get(key, "").strip()]
    if not args.release and len(missing) == len(NAMES):
        print("Debug only. No signing variables set.")
    elif missing:
        raise SystemExit("Missing signing variables: " + ", ".join(missing))
    else:
        print("All signing variables present.")


if __name__ == "__main__":
    main()
